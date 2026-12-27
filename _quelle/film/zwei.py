# Clip 336725 (Lkw faehrt nach rechts): nachfuehren, lackieren, beschriften
import cv2,numpy as np,sys,subprocess
from scipy.ndimage import gaussian_filter1d
from lack import lin,srgb,GELB,schrift
B,Hh=2160,3840
KAB=[(1153,1316),(1187,1322),(1231,1341),(1276,1374),(1320,1411),(1364,1452),(1413,1501),(1464,1517),(1542,1541),(1631,1571),(1698,1593),(1742,1613),(1776,1641),(1800,1680),(1814,1719),(1826,1752),(1840,1800),(1856,1850),(1878,1969),(1897,2100),(1903,2126),(1922,2150),(1932,2190),(1935,2250),(1946,2285),(1946,2436),(1933,2459),(1914,2468),(1889,2468),(1889,2497),(1900,2503),(1936,2530),(1938,2785),(1919,2802),(1914,2829),(1855,2850),(1772,2868),(1792,2843),(1786,2700),(1784,2608),(1760,2546),(1720,2496),(1672,2470),(1613,2462),(1553,2472),(1503,2500),(1482,2522),(1407,2509),(1213,2492),(1149,2484),(1126,2470),(1121,2443),(1121,2100),(1131,1669),(1140,1402)]
SCH=[(615,2609),(707,2603),(876,2594),(1134,2585),(1297,2578),(1305,2570),(1302,2538),(1360,2546),(1464,2553),(1444,2591),(1423,2685),(1411,2780),(1402,2892),(1339,2903),(1192,2930),(981,2960),(813,2981),(685,2996),(688,2906),(685,2822),(669,2727),(642,2654)]
WA=[(-140,1121),(976,1333),(989,2365),(-140,2383)]; PF=[(976,1333),(1025,1346),(1031,2441),(989,2442),(989,2365)]
FE=[(1364,1738),(1531,1764),(1700,1784),(1800,1798),(1822,1850),(1856,2110),(1842,2132),(1700,2088),(1578,2049),(1403,1999),(1384,1947)]
VPx,VPy=5994.,2284.
def wp(u,v):      # u laeuft vom vorderen Pfosten nach hinten (links), in Feldern
    x=VPx-1/(1/(VPx-989)-u*UF); return (x,(1148+.1895*x)+((2381-.0162*x)-(1148+.1895*x))*v)
UF=(1/(VPx-989)-1/(VPx-498))      # Naht im Bild bei x=498
def spuren():
    cap=cv2.VideoCapture('gross/336725.mp4'); fr=[]
    while True:
        ok,f=cap.read()
        if not ok: break
        fr.append(cv2.resize(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(1080,1920),interpolation=cv2.INTER_AREA))
    cl=cv2.createCLAHE(4,(8,14)); G=[cl.apply(f) for f in fr]; R=G[30]; print(len(G))
    def ber(ps,r):
        m=np.zeros((1920,1080),np.uint8)
        for p in ps: cv2.fillPoly(m,[np.int32(np.array(p)*.5)],255)
        return cv2.dilate(m,np.ones((r,r),np.uint8))
    rad=np.zeros((1920,1080),np.uint8); cv2.ellipse(rad,(798,1374),(80,130),0,0,360,255,-1)
    erg={}
    for name,M in (('kab',cv2.bitwise_and(ber([KAB,SCH],9),cv2.bitwise_not(rad))),('wand',ber([WA,PF,[(0,1070),(1024,1290),(1032,2445),(0,2480)]],5))):
        p0=cv2.goodFeaturesToTrack(R,900,.004,8,mask=M); out=[None]*len(G); q=[]
        for rng in (range(30,len(G)),range(30,-1,-1)):
            H=np.eye(3)
            for k in rng:
                g=cv2.perspectiveTransform(p0,H.astype(np.float32)).astype(np.float32); kw=dict(winSize=(27,27),maxLevel=2,flags=cv2.OPTFLOW_USE_INITIAL_FLOW,criteria=(3,50,.003))
                p,s1,_=cv2.calcOpticalFlowPyrLK(R,G[k],p0,g.copy(),**kw); b,s2,_=cv2.calcOpticalFlowPyrLK(G[k],R,p,p0.copy(),**kw)
                ok=(s1[:,0]==1)&(s2[:,0]==1)&(np.linalg.norm(b-p0,axis=2)[:,0]<.5); A,i=cv2.findHomography(p0[ok],p[ok],cv2.RANSAC,.9,maxIters=4000,confidence=.999); H=A/A[2,2]; out[k]=H
                e=np.linalg.norm(cv2.perspectiveTransform(p0[ok],H)-p[ok],axis=2)[:,0]; q.append((round(float(np.percentile(e,90)),2),k))
        T=np.diag([2,2,1.]); Ti=np.diag([.5,.5,1.]); Hs=np.array([T@h@Ti for h in out]); Hs/=Hs[:,2:,2:]
        c=np.float32([[[0,1150]],[[1020,1346]],[[1030,2440]],[[0,2470]]]) if name=='wand' else np.float32([[[1153,1316]],[[1820,1740]],[[1936,2790]],[[690,2990]]])
        P=np.array([cv2.perspectiveTransform(c,h)[:,0] for h in Hs]); Pg=gaussian_filter1d(P,1.2,axis=0,mode='nearest'); erg[name]=np.array([cv2.getPerspectiveTransform(c[:,0],a.astype(np.float32)) for a in Pg]); print(name,len(p0),sorted(q)[-3:],'groesste Bewegung',float(np.abs(P-c[:,0]).max()))
    np.savez('spur2_336725.npz',**erg)
def mk(poly,b=1.1,ex=0):
    m=np.zeros((Hh,B+ex),np.uint8); cv2.fillPoly(m,[np.int32(np.round((np.array(poly,float)+[ex,0])*16))],255,lineType=cv2.LINE_AA,shift=4); return cv2.GaussianBlur(m,(0,0),b)
def film(von,bis,ziel,einzel=None):
    cv2.setNumThreads(1); S=.5; w,h=1080,1920; z=np.load('spur2_336725.npz'); Sk=np.diag([S,S,1.]); kl=lambda m:cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    kab=np.clip(kl(mk(KAB))+kl(mk(SCH)),0,1); fen=kl(mk(FE)); EX=160; E=np.array([[1,0,-EX],[0,1,0],[0,0,1.]]); wm=np.maximum(mk(PF,ex=EX),mk(WA,ex=EX)); wn=mk(WA,ex=EX); kx=np.zeros((Hh,B+EX),np.uint8); cv2.rectangle(kx,(545+EX,1525),(820+EX,1790),255,-1); kx=cv2.GaussianBlur(kx,(0,0),9)
    t=cv2.GaussianBlur(schrift(breite=1.93,px=1800),(0,0),.8); th,tw=t.shape; ub=1.93; Mt=cv2.getPerspectiveTransform(np.float32([[0,0],[tw,0],[tw,th],[0,th]]),np.float32([wp(ub,0),wp(.0,0),wp(.0,1),wp(ub,1)]))
    L=lin(np.arange(256,dtype=np.uint8)).astype(np.float32); LL=np.dstack([L,L,L]).reshape(1,256,3); Lref=np.array([.70,.735,.785],np.float32); Yv=np.array([.2126,.7152,.0722],np.float32)
    cap=cv2.VideoCapture('gross/336725.mp4'); cap.set(1,von); ff=None
    if not einzel: ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','11','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','1',ziel],stdin=subprocess.PIPE)
    for k in range(von,bis):
        ok,f=cap.read()
        if not ok: break
        f=cv2.cvtColor(cv2.resize(f,(w,h),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB); Hk=Sk@z['kab'][k]@np.linalg.inv(Sk); f=cv2.warpPerspective(f,np.linalg.inv(Hk),(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        Hr=Sk@np.linalg.inv(z['kab'][k])@z['wand'][k]; W=cv2.warpPerspective(wm,Hr@E,(w,h)).astype(np.float32)/255; Wn=cv2.warpPerspective(wn,Hr@E,(w,h)).astype(np.float32)/255; T=cv2.warpPerspective(t,Hr@Mt,(w,h),flags=cv2.INTER_AREA).astype(np.float32)/255*Wn; K=cv2.warpPerspective(kx,Hr@E,(w,h))
        ys,xs=np.nonzero(K>8); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; c=f[y0:y1,x0:x1]; hell=cv2.GaussianBlur(cv2.dilate(c,np.ones((11,11),np.uint8)),(0,0),6).astype(np.float32); g=cv2.cvtColor(c,cv2.COLOR_RGB2GRAY).astype(np.float32); gh=cv2.cvtColor(np.clip(hell,0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32)
        d=cv2.dilate(np.clip((gh-g-4)/8,0,1),np.ones((5,5),np.uint8)); d=cv2.GaussianBlur(d,(0,0),1.2)*(K[y0:y1,x0:x1].astype(np.float32)/255); f[y0:y1,x0:x1]=np.clip(c*(1-d[...,None])+(hell-2)*d[...,None],0,255).astype(np.uint8)
        s=cv2.LUT(f,LL); d=s/Lref; Y=d@Yv; Y0=s@Yv; P=np.clip(kab+W,0,1)*(1-np.clip((.30-Y0)/.16,0,1)*fen); form=np.power(np.clip(Y,0,1.6),1.25)[...,None]; gl=np.clip((Y-1.02)*.9,0,.5)[...,None]
        lk=GELB*form*(.55+.45*d/np.maximum(Y[...,None],1e-3))*.97+np.array([.032,.036,.042],np.float32)*form+gl*np.array([.45,.475,.5],np.float32); lk=lk*(1-T[...,None])+T[...,None]*(np.array([.0085,.0082,.0085],np.float32)*(.5+.9*form)+.0075*form)
        o=(srgb(s*(1-P[...,None])+lk*P[...,None])*255+.5).astype(np.uint8)
        if einzel: cv2.imwrite(einzel,cv2.cvtColor(o,cv2.COLOR_RGB2BGR)); return
        ff.stdin.write(o.tobytes())
    ff.stdin.close(); ff.wait()
if __name__=='__main__':
    a=sys.argv[1]
    if a=='spur': spuren()
    elif a=='bild': film(int(sys.argv[2]),int(sys.argv[2])+1,None,sys.argv[3])
    else: film(int(sys.argv[2]),int(sys.argv[3]),sys.argv[4])

