"""Wo steht das F der Wandschrift in jedem Bild? Ergebnis: Abweichung vom Mittel, alle 4 Bilder, in Zehntel Bildpunkten (für kino.js)"""
import cv2,numpy as np,json
Z='/home/claude/fahrerjobs-direkt/_quelle/src/film/'
def miss(name,ecken,rand):
    c=cv2.VideoCapture(Z+name); F=[]
    while True:
        ok,f=c.read()
        if not ok: break
        F.append(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32))
    xs=[e[0] for e in ecken]; ys=[e[1] for e in ecken]; x0,x1,y0,y1=int(min(xs))-rand,int(max(xs))+rand,int(min(ys))-rand,int(max(ys))+rand
    ref=F[100][y0:y1,x0:x1]; r=rand+6; P=[]
    for f in F:
        s=f[y0-r:y1+r,x0-r:x1+r]; m=cv2.matchTemplate(s,ref,cv2.TM_CCOEFF_NORMED); _,q,_,(a,b)=cv2.minMaxLoc(m)
        def sub(u,v,w): d=u-2*v+w; return 0 if abs(d)<1e-9 else .5*(u-w)/d
        a2=a+(sub(m[b,a-1],m[b,a],m[b,a+1]) if 0<a<m.shape[1]-1 else 0); b2=b+(sub(m[b-1,a],m[b,a],m[b+1,a]) if 0<b<m.shape[0]-1 else 0); P.append((a2-r,b2-r,q))
    P=np.array(P); print(name,len(P),'x',P[:,0].min().round(2),P[:,0].max().round(2),'y',P[:,1].min().round(2),P[:,1].max().round(2),'Guete',P[:,2].min().round(3)); return P
a=miss('nebel-m.mp4',[(620.3,402.8),(661.6,378.3),(620,613)],10); b=miss('nebel.mp4',[(780.6,177.8),(807.2,162),(780.4,313.5)],8)
print('Verhaeltnis quer/hoch',np.polyfit(a[:,0],b[:,0],1).round(3),np.polyfit(a[:,1],b[:,1],1).round(3))
g=lambda p:np.array([np.convolve(np.r_[p[-2:,i],p[:,i],p[:2,i]],np.ones(5)/5,'valid') for i in (0,1)]).T
A=g(a); print(json.dumps([int(round(v*10)) for v in A[::4,0]]).replace(' ','')); print(json.dumps([int(round(v*10)) for v in A[::4,1]]).replace(' ',''))

