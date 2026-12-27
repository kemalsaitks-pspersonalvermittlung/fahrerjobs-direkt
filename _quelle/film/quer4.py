# Querformat der zweiten Szene: Nebel und Fahrbahn nach rechts aus dem Zeitschnitt am rechten Bildrand
import cv2,numpy as np,sys,subprocess
W,H=1440,720; s=720/2300.; Y0=1000; N=288; HR=740
cap=cv2.VideoCapture('roh/zwei_roh.mp4'); R=[]
while True:
    ok,f=cap.read()
    if not ok: break
    g=cv2.resize(f,(round(2160*s),round(3840*s)),interpolation=cv2.INTER_AREA); y=round(Y0*s); R.append(g[y:y+HR])
R=np.array(R); n=len(R); print(R.shape); K=R[12:12+N].copy() if n>=300 else R[:N].copy()
for i in range(12): a=(i+1)/13.; K[N-12+i]=np.clip(R[N+i]*(1-a)+R[i]*a,0,255).astype(np.uint8)
wq=K.shape[2]; VX,VY=5994*s,(2284-Y0)*s; print('Fluchtpunkt',VX,VY,wq)
sl=K[:,:,wq-14:wq-9].astype(np.float32).mean(2); cv2.imwrite('schnitt2.png',sl.transpose(1,0,2)[380:].astype(np.uint8))
# senkrechtes Schwanken am Rand messen und herausnehmen, damit Linien gerade weiterlaufen
g=sl.mean(2); g=g-cv2.GaussianBlur(g,(1,0),sigmaX=.1,sigmaY=.1) if False else g; med=np.median(g,axis=0); hp=lambda a:a-np.convolve(np.pad(a,10,'edge'),np.ones(21)/21,'valid'); mh=hp(med)[470:560]; off=[]
fein=np.arange(-9,9.01,.25)
for t in range(N):
    a=hp(g[t]); off.append(fein[int(np.argmax([np.dot(np.interp(np.arange(470,560)+d,np.arange(HR),a),mh) for d in fein]))])
from scipy.ndimage import gaussian_filter1d
off=gaussian_filter1d(np.array(off),1.0,mode='wrap'); print('Schwanken',off.min(),off.max())
sl=np.stack([np.stack([np.interp(np.arange(HR)+off[t],np.arange(HR),sl[t,:,c]) for c in range(3)],1) for t in range(N)]).astype(np.float32)
m=np.median(sl,axis=0)
for c in range(3):
    a=np.convolve(np.pad(m[:,c],12,'edge'),np.ones(25)/25,'valid'); b=np.convolve(np.pad(m[:,c],60,'edge'),np.ones(121)/121,'valid'); w=np.clip((np.arange(HR)-520)/50.,0,1); m[:,c]=a*(1-w)+b*w
Rz=sl-m[None]; nb=m[int(VY)-6]; T=np.clip((nb.mean()-m.mean(1))/(nb.mean()-m[HR-30:].mean()),.02,1)
V=float(sys.argv[2]) if len(sys.argv)>2 else 1.6e-4
def st(a): return [a]+[np.stack([cv2.GaussianBlur(np.concatenate([a,a,a],0)[:,:,c],(0,0),sigmaX=.6,sigmaY=q)[N:2*N] for c in range(3)],2) for q in (2.5,9,30)]
S=st(Rz); XB=wq-12; X0=wq-60; X,Y=np.meshgrid(np.arange(X0,W,dtype=np.float32),np.arange(H,dtype=np.float32)); dy=np.maximum(Y-VY,1.); th=np.arctan2(dy,VX-X); yb=VY+np.tan(th)*(VX-XB); tief=yb>HR-3; yb=np.minimum(yb,HR-3); z=1/dy; zb=1/np.maximum(yb-VY,1); D=(z-zb)/V
gr=(1/dy**2)/V; gn=np.clip(np.interp(Y[:,0],np.arange(HR),T)[:,None]/np.interp(yb,np.arange(HR),T),0,1.2); mY=np.stack([np.interp(Y[:,0],np.arange(HR),m[:,c]) for c in range(3)],1)[:,None,:]; sg=np.clip(np.log2(np.maximum(gr,1)/1.2)*.85,0,3)
bl=np.clip((X-X0)/40.,0,1); bl=(bl*bl*(3-2*bl))[...,None]
def bild(t):
    o=np.zeros((H,W,3),np.float32); o[:,:wq]=K[t,:H]; tt=np.mod(t+D,N).astype(np.float32); ybt=(yb-off[t]*np.exp(-(X-XB).clip(0)/90.)).astype(np.float32); q=np.zeros((H,W-X0,3),np.float32)
    for i,a in enumerate(S): q+=cv2.remap(np.concatenate([a,a[:1]],0),ybt,tt,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*np.clip(1-np.abs(sg-i),0,1)[...,None]
    e=mY+q*gn[...,None]*np.clip((Y-VY)/8,0,1)[...,None]; alt=o[:,X0:]; o[:,X0:]=alt*(1-bl)+e*bl; return np.clip(o,0,255).astype(np.uint8)
if sys.argv[1]=='probe': cv2.imwrite('quer4.jpg',np.concatenate([bild(20),bild(150)],0),[1,90])
else:
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','11','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','roh/zwei_quer.mp4'],stdin=subprocess.PIPE)
    for t in range(N): ff.stdin.write(bild(t).tobytes())
    ff.stdin.close(); ff.wait()

