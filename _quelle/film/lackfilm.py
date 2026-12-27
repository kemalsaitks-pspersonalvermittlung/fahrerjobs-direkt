# Clip 341087 (Lkw im Nebel, Sicht von schraeg hinten auf das Fuehrerhaus): ruhig stellen, gelb lackieren, beschriften
import cv2,numpy as np,sys,subprocess
from lack import *
von,bis,ziel=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
cv2.setNumThreads(1)
S=2/3; w,h=1440,2518
z=np.load('spur2_341087.npz'); Sk=np.diag([S,S,1.])
WAND[1]=(2260,-2); WAND[2]=(2260,2349)
def kl(m): return cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA)
kab=kl(np.clip(maske(KABINE)+maske(SCHUERZE),0,1)); fen=kl(maske(FENSTER))
def breit(poly,extra=140):   # Wandmaske mit Rand rechts, damit nach dem Nachfuehren nichts fehlt
    m=np.zeros((Hh,B+extra),np.uint8); cv2.fillPoly(m,[np.int32(np.round(np.array(poly)*16))],255,lineType=cv2.LINE_AA,shift=4); return cv2.GaussianBlur(m,(0,0),1.1)
wm=np.maximum(breit(PFOSTEN),breit(WAND)); wn=breit(WAND)
t=schrift(px=1800); th,tw=t.shape; A=np.float32([[0,0],[tw,0],[tw,th],[0,th]]); Z=np.float32([wandpunkt(0,0),wandpunkt(2.2,0),wandpunkt(2.2,1),wandpunkt(0,1)]); Mt=cv2.getPerspectiveTransform(A,Z)
t=cv2.GaussianBlur(t,(0,0),.8)
L=lin(np.arange(256,dtype=np.uint8)).astype(np.float32); LL=np.dstack([L,L,L]).reshape(1,256,3)
Lref=np.array([.665,.70,.755],np.float32); Yv=np.array([.2126,.7152,.0722],np.float32)
# Kartonzeichen: Feld in Wandkoordinaten, wird je Bild weich ueberdeckt
kx=np.zeros((Hh,B+140),np.uint8); cv2.rectangle(kx,(1238,1888),(1492,2232),255,-1); kx=cv2.GaussianBlur(kx,(0,0),10)
cap=cv2.VideoCapture('gross/341087.mp4'); cap.set(1,von)
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','11','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-threads','1',ziel],stdin=subprocess.PIPE)
for k in range(von,bis):
    ok,f=cap.read()
    if not ok: break
    f=cv2.cvtColor(cv2.resize(f,(w,round(3778*S)),interpolation=cv2.INTER_AREA)[:h],cv2.COLOR_BGR2RGB)
    Hk=Sk@z['kab'][k]@np.linalg.inv(Sk); f=cv2.warpPerspective(f,np.linalg.inv(Hk),(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    Hr=Sk@np.linalg.inv(z['kab'][k])@z['wand'][k]
    W=cv2.warpPerspective(wm,Hr,(w,h),flags=cv2.INTER_LINEAR).astype(np.float32)/255; Wn=cv2.warpPerspective(wn,Hr,(w,h),flags=cv2.INTER_LINEAR).astype(np.float32)/255
    T=cv2.warpPerspective(t,Hr@Mt,(w,h),flags=cv2.INTER_AREA).astype(np.float32)/255*Wn
    K=cv2.warpPerspective(kx,Hr,(w,h),flags=cv2.INTER_LINEAR)
    # Zeichen wegretuschieren: dunkle Linien durch die helle Umgebung ersetzen
    ys,xs=np.nonzero(K>8); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; c=f[y0:y1,x0:x1]
    hell=cv2.GaussianBlur(cv2.dilate(c,np.ones((13,13),np.uint8)),(0,0),7).astype(np.float32); g=cv2.cvtColor(c,cv2.COLOR_RGB2GRAY).astype(np.float32); gh=cv2.cvtColor(np.clip(hell,0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32)
    d=cv2.dilate(np.clip((gh-g-5)/9,0,1),np.ones((5,5),np.uint8)); d=cv2.GaussianBlur(d,(0,0),1.3)*(K[y0:y1,x0:x1].astype(np.float32)/255)
    f[y0:y1,x0:x1]=np.clip(c*(1-d[...,None])+(hell-2)*d[...,None],0,255).astype(np.uint8)
    s=cv2.LUT(f,LL); d=s/Lref; Y=d@Yv; Y0=s@Yv
    P=np.clip(kab+W,0,1)*(1-np.clip((.30-Y0)/.16,0,1)*fen)
    form=np.power(np.clip(Y,0,1.6),1.25)[...,None]; gl=np.clip((Y-1.02)*.9,0,.5)[...,None]
    lk=GELB*form*(.55+.45*d/np.maximum(Y[...,None],1e-3))*.97+np.array([.032,.036,.042],np.float32)*form+gl*np.array([.45,.475,.5],np.float32)
    lk=lk*(1-T[...,None])+T[...,None]*(np.array([.0085,.0082,.0085],np.float32)*(.5+.9*form)+.0075*form)
    o=s*(1-P[...,None])+lk*P[...,None]
    o=(srgb(o)*255+.5).astype(np.uint8); ff.stdin.write(o.tobytes())
    if k%50==0: print(k,flush=True)
ff.stdin.close(); ff.wait()

