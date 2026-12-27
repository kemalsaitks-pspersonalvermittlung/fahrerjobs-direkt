# Zwei getrennte Spuren: Fuehrerhaus+Schuerze und Aufliegerwand; voll aufgeloest, viele Merkmale, zeitlich geglaettet
import cv2,numpy as np,sys
from lack import KABINE,SCHUERZE,PFOSTEN,WAND,B,Hh
cap=cv2.VideoCapture('gross/341087.mp4'); fr=[]
while True:
    ok,f=cap.read()
    if not ok: break
    fr.append(cv2.resize(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(1080,1889),interpolation=cv2.INTER_AREA))
ref=fr[30]; cl=cv2.createCLAHE(4,(8,14)); G=[cl.apply(f) for f in fr]; R=G[30]
def bereich(polys,rand):
    m=np.zeros((1889,1080),np.uint8)
    for p in polys: cv2.fillPoly(m,[np.int32(np.array(p)*.5)],255)
    return cv2.dilate(m,np.ones((rand,rand),np.uint8))
rad=np.zeros((1889,1080),np.uint8); cv2.ellipse(rad,(362,1361),(62,150),0,0,360,255,-1); cv2.ellipse(rad,(825,1490),(120,210),0,0,360,255,-1)
MA=cv2.bitwise_and(bereich([KABINE,SCHUERZE],9),cv2.bitwise_not(rad)); MW=bereich([PFOSTEN,WAND,[(1152,650),(1215,590),(2160,0),(2160,2500),(1152,2390)]],5)
erg={}
for name,M in (('kab',MA),('wand',MW)):
    p0=cv2.goodFeaturesToTrack(R,900,.004,8,mask=M); print(name,len(p0))
    out=[None]*len(fr); q=[]
    for rng in (range(30,len(fr)),range(30,-1,-1)):
        H=np.eye(3)
        for k in rng:
            g=cv2.perspectiveTransform(p0,H.astype(np.float32)).astype(np.float32)
            kw=dict(winSize=(27,27),maxLevel=2,flags=cv2.OPTFLOW_USE_INITIAL_FLOW,criteria=(3,50,.003))
            p,s1,_=cv2.calcOpticalFlowPyrLK(R,G[k],p0,g.copy(),**kw); b,s2,_=cv2.calcOpticalFlowPyrLK(G[k],R,p,p0.copy(),**kw)
            ok=(s1[:,0]==1)&(s2[:,0]==1)&(np.linalg.norm(b-p0,axis=2)[:,0]<.5)
            A,i=cv2.findHomography(p0[ok],p[ok],cv2.RANSAC,.9,maxIters=4000,confidence=.999)
            H=A/A[2,2]; out[k]=H
            e=np.linalg.norm(cv2.perspectiveTransform(p0[ok],H)-p[ok],axis=2)[:,0]; q.append((k,int(ok.sum()),int(i.sum()),float(np.median(e)),float(np.percentile(e,90))))
    T=np.diag([2,2,1.]); Ti=np.diag([.5,.5,1.]); Hs=np.array([T@h@Ti for h in out]); Hs/=Hs[:,2:,2:]
    # leicht glaetten ueber die vier Eckpunkte
    from scipy.ndimage import gaussian_filter1d
    c=np.float32([[[1152,640]],[[2160,60]],[[2160,2490]],[[484,2799]]]) if name=='wand' else np.float32([[[590,1000]],[[1075,760]],[[1385,3050]],[[484,2790]]])
    P=np.array([cv2.perspectiveTransform(c,h)[:,0] for h in Hs]); Pg=gaussian_filter1d(P,1.2,axis=0,mode='nearest')
    erg[name]=np.array([cv2.getPerspectiveTransform(c[:,0],pp.astype(np.float32)) for pp in Pg])
    q=sorted(q); print(name,'schlechteste 90%-Fehler px(halb):',sorted([(round(x[4],2),x[0]) for x in q])[-4:], 'glatt weg',float(np.abs(P-Pg).max()))
np.savez('spur2_341087.npz',**erg)

