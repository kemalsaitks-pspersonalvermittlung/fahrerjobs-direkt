# Leeres Autobahnschild in der Abenddaemmerung: Alu-Profile, Reflexfolie, weisser Rand, Rohrpfosten, Gegenlicht am Rand
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
def rund(w,h,x0,y0,x1,y1,r,ss=3):
    m=Image.new('L',(w*ss,h*ss),0); ImageDraw.Draw(m).rounded_rectangle([x0*ss,y0*ss,x1*ss-1,y1*ss-1],r*ss,fill=255); return np.array(m.resize((w,h),Image.LANCZOS)).astype(np.float32)/255
def schild(B,H,post,pfx,rand=26):
    """B,H Schildflaeche, post Laenge der Pfosten darunter, pfx Lage der Pfosten (Anteile). Liefert RGBA float"""
    W,G=B+2*rand,H+rand*2+post; a=np.zeros((G,W,4),np.float32); yy,xx=np.mgrid[0:G,0:W].astype(np.float32); rng=np.random.default_rng(7)
    for p in pfx:       # Rohrpfosten hinter dem Schild
        x=rand+B*p; r=B*.019; t=(xx-x)/r; m=np.clip(r-np.abs(xx-x)+.5,0,1)*(yy>rand+H*.5)
        n=np.sqrt(np.clip(1-t*t,0,1)); c=np.stack([.055+.075*n+.42*np.exp(-((t+.86)/.10)**2),.058+.075*n+.27*np.exp(-((t+.86)/.10)**2),.070+.085*n+.13*np.exp(-((t+.86)/.10)**2)],2)
        a[...,:3]=a[...,:3]*(1-m[...,None])+c*m[...,None]; a[...,3]=np.maximum(a[...,3],m)
    pl=rund(W,G,rand,rand,rand+B,rand+H,B*.020); v=(yy-rand)/H; u=(xx-rand)/B
    br=B*.0085; ab=B*.016; aus=rund(W,G,rand+ab,rand+ab,rand+B-ab,rand+H-ab,B*.032); inn=rund(W,G,rand+ab+br,rand+ab+br,rand+B-ab-br,rand+H-ab-br,B*.032-br)
    weiss=np.clip(aus-inn,0,1)
    licht=1.02-.20*np.clip(v,0,1)+.05*np.cos((u-.35)*2.2)
    wolke=cv2.resize(rng.normal(0,1,(5,9)).astype(np.float32),(W,G),interpolation=cv2.INTER_CUBIC); staub=cv2.GaussianBlur(rng.normal(0,1,(G,W)).astype(np.float32),(0,0),1.1)
    lauf=cv2.GaussianBlur(cv2.resize(rng.normal(0,1,(3,W//5)).astype(np.float32),(W,G),interpolation=cv2.INTER_LINEAR),(0,0),2)
    licht=licht*(1+.028*wolke+.012*staub+.014*lauf)
    n=max(2,round(H/ (B*.115)))      # waagerechte Stoesse der Hohlkastenprofile
    for i in range(1,n):
        y=rand+H*i/n; licht=licht*(1-.16*np.exp(-((yy-y)/1.0)**2)+.07*np.exp(-((yy-y-2.2)/1.2)**2))
    blau=np.array([.030,.235,.480],np.float32); ws=np.array([.80,.835,.86],np.float32)
    f=(blau*(1-weiss[...,None])+ws*weiss[...,None])*licht[...,None]
    d=cv2.distanceTransform((pl>.5).astype(np.uint8),cv2.DIST_L2,5); oben=np.exp(-((yy-rand)/(H*.05)).clip(0)); 
    kante=np.exp(-d/1.6)*pl; f=f*(1-.55*kante[...,None])+kante[...,None]*np.array([.50,.44,.37],np.float32)
    f+=(np.exp(-d/(B*.012))*(.30+.70*oben))[...,None]*np.array([.17,.105,.05],np.float32)      # Himmel strahlt ueber die Kante
    for sx in (.035,.965):           # Schrauben
        for sy in (.14,.86):
            r=B*.0042; m=np.clip(r-np.hypot(xx-rand-B*sx*1.0-(0 if sx<.5 else 0),yy-rand-H*sy)+.5,0,1)*0; f=f*(1-m[...,None])+.5*m[...,None]
    a[...,:3]=a[...,:3]*(1-pl[...,None])+f*pl[...,None]; a[...,3]=np.maximum(a[...,3],pl); return np.clip(a,0,1)
if __name__=='__main__':
    for n,(B,H,p,pf) in dict(hoch=(980,430,520,(.24,.76)),quer=(860,380,520,(.24,.76))).items():
        s=schild(B,H,p,pf); Image.fromarray((s*255+.5).astype(np.uint8),'RGBA').save(f'roh/schild_{n}.png'); print(n,s.shape)

