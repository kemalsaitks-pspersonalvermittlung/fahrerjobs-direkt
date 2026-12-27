import cv2,numpy as np,sys,subprocess
from lack import GELB,lin,srgb,wandpunkt
cv2.setNumThreads(2)
probe=len(sys.argv)>1 and sys.argv[1]=='probe'
W,H=1920,1080; s=1080/3345.; AX=380; Y0=255; k15=s*1.5; VX,VY=55.71,606.29; V=1.25e-4; N=288; HR=1137
cap=cv2.VideoCapture('roh/nebel_roh.mp4'); R=[]
for i in range(300):
    ok,f=cap.read(); g=cv2.resize(f,(round(1440*k15),round(2518*k15)),interpolation=cv2.INTER_AREA); y=round(Y0*s); R.append(g[y:y+HR])
R=np.array(R)          # 300 x 1137 x 697
K=R[12:300].copy()     # Schleife: Ende blendet in den Anfang
for i in range(12):
    a=(i+1)/13.; K[276+i]=np.clip(R[288+i]*(1-a)+R[i]*a,0,255).astype(np.uint8)
np.save('roh/quer_loop.npy',K); wq=K.shape[2]
sl=K[:,:,2:7].astype(np.float32).mean(2)     # Zeitschnitt: t x y x 3
m=np.median(sl,axis=0); 
for c in range(3): m[:,c]=cv2.GaussianBlur(m[:,c:c+1],(1,0),sigmaX=0.1,sigmaY=6)[:,0] if False else np.convolve(np.pad(m[:,c],12,'edge'),np.ones(25)/25,'valid')
Rz=sl-m[None]; nebel=m[int(VY)-4]
Tq=np.clip((nebel.mean()-m.mean(1))/(nebel.mean()-m[1100:].mean()),0.02,1)
hellweg=np.minimum(Rz,10.)                   # ohne Fahrbahnstriche
def stufen(a): return [a]+[np.stack([cv2.GaussianBlur(np.concatenate([a,a,a],0)[:,:,c],(1,0) if False else (0,0),sigmaX=.6,sigmaY=sg)[N:2*N] for c in range(3)],2) for sg in (2.5,9,30)]
S1,S2=stufen(Rz),stufen(hellweg)
LB=AX+44
X,Y=np.meshgrid(np.arange(LB,dtype=np.float32),np.arange(H,dtype=np.float32)); dy=np.maximum(Y-VY,1.0); dx=np.abs(X-VX)+.5; th=np.arctan2(dy,dx); tm=np.arctan2(HR-3-VY,AX+4-VX)
sp=(th>tm)|(X<VX); th=np.where(th>tm,2*tm-th,th); th=np.clip(th,.0,tm); yb=VY+np.tan(th)*(AX+4-VX); z=1/dy; zb=1/np.maximum(yb-VY,1); D=(z-zb)/V
grad=(1/dy**2)/V; Tv=np.interp(Y[:,0],np.arange(HR),Tq)[:,None]; Tb=np.interp(yb,np.arange(HR),Tq); gn=np.clip(Tv/Tb,0,1.2)
mY=np.stack([np.interp(Y[:,0],np.arange(HR),m[:,c]) for c in range(3)],1)[:,None,:]
st=np.clip(np.log2(np.maximum(grad,1)/1.2)*.85,0,3); blend=np.clip((LB-X)/40.,0,1); blend=blend*blend*(3-2*blend)
def links(t):
    out=np.zeros((H,LB,3),np.float32); tt=np.mod(t+D,N)
    for S,mk in ((S1,~sp),(S2,sp)):
        if not mk.any(): continue
        L=[cv2.remap(np.concatenate([a,a[:1]],0),yb.astype(np.float32),tt.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) for a in S]
        q=np.zeros_like(out)
        for i in range(4): q+=L[i]*np.clip(1-np.abs(st-i),0,1)[...,None]
        out+=q*mk[...,None]
    o=mY+out*gn[...,None]*np.clip((Y-VY)/14,0,1)[...,None]
    return o
# rechts: Wand, untere Schiene, Unterseite
XR=AX+wq-34; WR=W-XR; xx=np.arange(XR,W,dtype=np.float32); yy=np.arange(H,dtype=np.float32); GX,GY=np.meshgrid(xx,yy)
def q(x): return (x-AX)/s
lin_o=lambda x:(2278+.0661*(q(x)-1192)-Y0)*s; lin_u=lambda x:(2380+.1092*(q(x)-1152)-Y0)*s
ref=K[::12].astype(np.float32).mean(0); rl=ref[:H]
kol=np.median(rl[:,wq-33:wq-15],axis=1)   # Farbe der Wand rechts neben der Schrift
wy=np.stack([np.convolve(np.pad(kol[:640,c],60,'edge'),np.ones(121)/121,'valid') for c in range(3)],1); wy=np.concatenate([wy,np.repeat(wy[-1:],H-640,0)],0)
rechts=np.repeat(wy[:,None,:],WR,1)*(1+.05*np.clip((GX-XR)/WR,0,1))[...,None]
rng=np.random.default_rng(3); n=cv2.resize(rng.normal(0,1,(9,14)).astype(np.float32),(WR,H),interpolation=cv2.INTER_CUBIC); rechts*=(1+n*.006)[...,None]
for u in (3,4):
    x=wandpunkt(u,.5)[0]*s+AX; br=1.1+u*.35; rechts*=(1-.10*np.exp(-((GX-x)/br)**2)+.045*np.exp(-((GX-x-br*2.2)/(br*1.3))**2))[...,None]
    for v in np.arange(.03,1,.047):   # Nieten entlang der Naht
        px,py=wandpunkt(u,v); cv2.circle(rechts,(int(px*s+AX-XR-br*3.2),int((py-Y0)*s)),2,tuple(float(c)*.80 for c in wy[min(H-1,max(0,int((py-Y0)*s)))]),-1,cv2.LINE_AA)
def feld(o,a): return np.clip(o,0,1)[...,None]*a
oben,unten=lin_o(GX),lin_u(GX); rel=(GY-oben)/(unten-oben)
xs=wq-26; so=lin_o(np.float32(xs+AX)); su=lin_u(np.float32(xs+AX)); prof=rl[:,xs-6:xs+6].mean(1)
schiene=np.stack([np.interp(so+np.clip(rel,-.2,1.12)*(su-so),np.arange(H),prof[:,c]) for c in range(3)],2)
schiene*=(1+n*.02)[...,None]
a=np.clip((GY-oben)*1.0+.5,0,1)[...,None]; rechts=rechts*(1-a)+schiene*a
for u in np.arange(2.45,4.6,.25):
    px=wandpunkt(u,.5)[0]*s+AX-XR
    if 0<px<WR:
        for rr in (.33,.72): cv2.circle(rechts,(int(px),int(lin_o(px+XR)+rr*(lin_u(px+XR)-lin_o(px+XR)))),2 if u<3.4 else 3,(70,68,66),-1,cv2.LINE_AA)
# darunter: Schatten, Unterfahrschutz aus zwei Alu-Profilen
dunkel=np.zeros((H,WR,3),np.float32)+np.array([13,11,10],np.float32); tief=np.clip((GY-unten)/190.,0,1); dunkel*=(1.15-.35*tief)[...,None]
b=np.clip((GY-unten)*.9+.3,0,1)[...,None]; rechts=rechts*(1-b)+dunkel*b
# gelbe Seitenverkleidung unter der Schiene (wie bei neuen Aufliegern), Kanten laufen zum selben Fluchtpunkt
boden=((2133+.4593*(q(GX)+1004.4))-Y0)*s; hoch=boden-unten; so_=unten+hoch*.035; su_=boden-hoch*.29
vorn=wandpunkt(2.55,.5)[0]*s+AX; p=(GY-so_)/(su_-so_); kante=vorn+np.clip(p,0,1)**2*16
ma=np.clip((GY-so_)*.9+.5,0,1)*np.clip((su_-GY)*.9+.5,0,1)*np.clip((GX-kante)*.8+.5,0,1)
gb=np.array([44,178,234],np.float32); sh=1.0-.17*np.clip(p,0,1)+n*.008; sh+=.10*np.exp(-((p-.03)/.018)**2)-.10*np.exp(-((p-.36)/.010)**2)+.06*np.exp(-((p-.385)/.014)**2)-.08*np.exp(-((GX-kante)/3.5)**2)
for u in (3.35,4.3):
    x=wandpunkt(u,.5)[0]*s+AX; sh+=-.22*np.exp(-((GX-x)/1.3)**2)+.07*np.exp(-((GX-x-3)/1.8)**2)
fl=gb*sh[...,None]
for u in (2.95,3.85):      # seitliche Markierungsleuchten
    x=wandpunkt(u,.5)[0]*s+AX; w_=9+u*3.2; h_=w_*.52; j=int(x-XR)
    if 0<j<WR:
        yc=so_[0,j]+.17*(su_[0,j]-so_[0,j]); d1=np.clip((w_/1-np.abs(GX-x))+.5,0,1)*np.clip((h_-np.abs(GY-yc-(GX-x)*.16))+.5,0,1)
        lf=np.array([22,98,214],np.float32)*(1.08-.35*np.clip((GY-yc)/h_*.5+.5,0,1))[...,None]; rand=np.clip((w_-2-np.abs(GX-x)),0,1)*np.clip((h_-2-np.abs(GY-yc-(GX-x)*.16)),0,1); lf=lf*(.55+.45*rand[...,None]); fl=fl*(1-d1[...,None])+lf*d1[...,None]
rechts=rechts*(1-ma[...,None])+fl*ma[...,None]
# Fahrbahn unter dem Auflieger: gleiche Zeile, Muster gespiegelt am rechten Rand
bl=np.clip((GX-XR)/26.,0,1); bl=(bl*bl*(3-2*bl))[...,None]
mir=np.clip(wq-14-np.abs(GX-XR-2),0,wq-1)
strich=np.clip((GY-(VY+ (1015-VY)*(GX-VX)/(AX+wq-VX)*0+905))/70.,0,1)
def bild(t):
    o=np.zeros((H,W,3),np.float32); kern=K[t,:H].astype(np.float32); o[:,AX:AX+wq]=kern
    L=links(t); bb=blend[...,None]; o[:,:LB]=o[:,:LB]*(1-bb)+L*bb; o[:,:AX]=L[:,:AX]
    st_r=cv2.remap(cv2.GaussianBlur(kern,(9,1),0),mir.astype(np.float32),GY,cv2.INTER_LINEAR); r=rechts.copy(); g=strich[...,None]; r=r*(1-g)+np.minimum(st_r,60)*g
    o[:,XR:]=o[:,XR:]*(1-bl)+r*bl
    return np.clip(o,0,255).astype(np.uint8)
if probe:
    cv2.imwrite('quer_probe.jpg',np.concatenate([bild(50),bild(200)],0),[1,90])
else:
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','11','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','roh/nebel_quer.mp4'],stdin=subprocess.PIPE)
    for t in range(N): ff.stdin.write(bild(t).tobytes())
    ff.stdin.close(); ff.wait(); print('fertig')

