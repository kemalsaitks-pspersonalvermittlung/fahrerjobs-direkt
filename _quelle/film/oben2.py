import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
p=cv2.cvtColor(cv2.imread('roh/oben_leer2.png'),cv2.COLOR_BGR2RGB).astype(np.float32); f=cv2.cvtColor(cv2.imread('roh/ob_456.png'),cv2.COLOR_BGR2RGB).astype(np.float32)
F='/home/claude/fahrerjobs-direkt/_quelle/fonts_ttf/DINish-800.ttf'
def farbe(a):   # gemeinsame Farbstimmung: klarer Morgen, kuehle Fahrbahn, sattes Gruen statt braun
    a=np.clip(a,0,255)/255; l=a@np.array([.2126,.7152,.0722],np.float32)
    a=a*np.array([.965,1.0,1.075],np.float32); a=np.clip(a,0,1)
    sat=1.16; a=l[...,None]+(a-l[...,None])*sat
    a=np.clip(a,0,1); a=a*a*(3-2*a)*.42+a*.58            # Kontrast
    a=np.power(np.clip(a,0,1),.86)                        # heller, wie nach dem Nebel
    # trockenes Gras etwas ins Gruene ziehen
    r,g,b=a[...,0],a[...,1],a[...,2]; tro=np.clip((r-g)*7,0,1)*np.clip((g-b)*6,0,1)*np.clip((.75-r)*4,0,1)
    a=a.copy(); a[...,0]=r-(r-g*.93)*.65*tro; return a*255
def schaerfe(a,s,m): return np.clip(a+(a-cv2.GaussianBlur(a,(0,0),s))*m,0,255)
# linke Boeschung ab y=620 durch Buesche von oben ersetzen
q=p.copy(); src=p[40:560,335:527]; dst=np.concatenate([src,src[::-1]],0)[:640]
m=np.zeros((640,192),np.float32); m[60:,:]=1; m[:60]=np.linspace(0,1,60)[:,None]; m[:,:22]*=np.linspace(0,1,22)[None]; m[:,-10:]*=np.linspace(1,0,10)[None]
q[620:1260,335:527]=q[620:1260,335:527]*(1-m[...,None])+dst*m[...,None]
# Schlieren (Schattenreste) auf der Fahrbahn: saubere Stelle weiter unten uebernehmen, Striche liegen 283 px auseinander
for x0,x1 in ((569,645),(657,731),(745,806)):
    h=430; mm=np.ones((h,x1-x0),np.float32); mm[-70:]=np.linspace(1,0,70)[:,None]; r=8; mm[:,:r]*=np.linspace(0,1,r)[None]; mm[:,-r:]*=np.linspace(1,0,r)[None]
    q[0:h,x0:x1]=q[0:h,x0:x1]*(1-mm[...,None])+q[440:440+h,x0:x1]*mm[...,None]
Y0,LG,BL=60,854,166; t=q[Y0:Y0+LG].copy(); a=np.linspace(0,1,BL)[:,None,None]; a=a*a*(3-2*a); t[:BL]=q[Y0:Y0+BL]*a+q[Y0+LG:Y0+LG+BL]*(1-a)
t=schaerfe(farbe(t),1.1,.55); cv2.imwrite('roh/kachel.png',cv2.cvtColor(t.astype(np.uint8),cv2.COLOR_RGB2BGR))
cv2.imwrite('kachel.jpg',cv2.cvtColor(np.concatenate([t,t],0).astype(np.uint8),cv2.COLOR_RGB2BGR),[1,88])

