import cv2,numpy as np
cap=cv2.VideoCapture('gross/148077.mp4'); n=int(cap.get(7)); idx=list(range(0,n,12)); ref=None; A=[]
cap.set(1,456); ok,r=cap.read(); R=cv2.cvtColor(r,cv2.COLOR_BGR2GRAY)
m=np.full(R.shape,255,np.uint8); m[:1250,590:900]=0; p0=cv2.goodFeaturesToTrack(R,700,.01,10,mask=m)
k=-1; bew=[]
while True:
    ok,f=cap.read() if k>=0 else (cap.set(1,0) and False,None)
    if k<0: k=0; ok,f=cap.read()
    if not ok: break
    if k%12==0 or 410<=k<=500:
        g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY); p,s,_=cv2.calcOpticalFlowPyrLK(R,g,p0,None,winSize=(31,31),maxLevel=4); s=s[:,0]==1
        H,_=cv2.findHomography(p[s],p0[s],cv2.RANSAC,1.5); w=cv2.warpPerspective(f,H,(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        q=cv2.perspectiveTransform(np.float32([[[540,960]],[[60,60]]]),H)[:,0]; bew.append((k,round(float(q[0][0]-540),1),round(float(q[0][1]-960),1)))
        if k%12==0: A.append(w)
        if 410<=k<=500: cv2.imwrite(f'roh/ob_{k}.png',w) if k in (428,440,456,470,480) else None
    k+=1
print(k,len(A),bew[::20]); A=np.array(A); med=np.median(A,axis=0).astype(np.uint8); cv2.imwrite('roh/oben_leer.png',med)
# Restzittern/Schaerfe: Mittel der dem Median nahen Werte
d=np.abs(A.astype(np.int16)-med).max(axis=3)<14; s=(A*d[...,None]).sum(0)/np.maximum(d.sum(0)[...,None],1); s=np.where(d.sum(0)[...,None]>6,s,med); cv2.imwrite('roh/oben_leer2.png',s.astype(np.uint8))
o=np.concatenate([cv2.resize(med,(540,960)),cv2.resize(s.astype(np.uint8),(540,960)),cv2.resize(r,(540,960))],1); cv2.imwrite('oben_leer.jpg',o,[1,90])

