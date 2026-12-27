import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from m_lib import *
from abendprobe import stimmung
B='/home/claude/fahrerjobs-direkt/_quelle/src/bild/'
# Unterseitenkopf: Sonnenuntergang, Quellbild 660 (keine Fahrzeuge in der Naehe)
f=next(lies('gross/230577.mp4',"select='eq(n,660)'",n=1))
def kopf(x0,y0,bw,bh,w,h,name,q):
    a=cv2.resize(f[y0:y0+bh,x0:x0+bw],(w,h),interpolation=cv2.INTER_AREA)
    r=np.random.default_rng(5).random((h,w,1),np.float32)-.5
    Image.fromarray(np.clip(stimmung(a)*255+r+.5,0,255).astype(np.uint8)).save(B+name,quality=q,method=6)
kopf(0,190,3840,1728,2000,900,'strasse.webp',82); kopf(560,0,2640,2160,1000,818,'strasse-m.webp',82)
# Teilen-Bild: Nebel, Lkw nach rechts geschoben, links Platz fuer den Satz
g=next(lies('roh/nebel_quer.mp4',"select='eq(n,144)'",n=1))
P=360; g=cv2.copyMakeBorder(g,0,0,P,0,cv2.BORDER_REPLICATE)
weich=cv2.GaussianBlur(g[:,:P+120],(0,0),sigmaX=1,sigmaY=5); al=np.clip((P+60-np.arange(P+120))/120.,0,1)[None,:,None]
g[:,:P+120]=(g[:,:P+120]*(1-al)+weich*al).astype(np.uint8)
g=cv2.resize(g[30:30+1008,:1920],(1200,630),interpolation=cv2.INTER_AREA)
im=Image.fromarray(g); d=ImageDraw.Draw(im); F=ImageFont.truetype('/home/claude/fahrerjobs-direkt/_quelle/fonts_ttf/DINish-800.ttf',82)
for i,t in enumerate(('Dein nächster','Job fährt','schon.')): d.text((54,56+i*88),t,font=F,fill=(20,26,34))
im.save(B+'teilen.jpg',quality=86,optimize=True,progressive=True)

