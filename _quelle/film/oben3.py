import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
exec(open('oben2.py').read().split("# linke Boeschung")[0])
Z=6; X0,Y0,X1,Y1=596,288,772,744      # Ausschnitt um den Lkw
def gross(a,z): return cv2.resize(a,None,fx=z,fy=z,interpolation=cv2.INTER_LANCZOS4)
def poly(pts,w,h,z,ox,oy,b=.8):
    m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[np.int32(np.round((np.array(pts,float)-[ox,oy]+.0)*z*16))],255,lineType=cv2.LINE_AA,shift=4); return cv2.GaussianBlur(m,(0,0),b).astype(np.float32)/255
W,H=(X1-X0)*Z,(Y1-Y0)*Z
g=schaerfe(gross(farbe(f[Y0:Y1,X0:X1]),Z),5,.9)
DACH=[(631,307),(695,307),(695,639.5),(631,637.5)]; SEITE=[(695,307),(710.5,323),(712.5,638),(695,639.5)]
HAUS=[(632,642),(634,650),(637,672),(633,688),(636,697),(640,706),(650,713.5),(665,717.5),(700,718.5),(711.5,713),(714,690),(714,648),(712,640),(695,640),(632,638)]
RAD=[[(710,372),(715,374),(715,389),(711,390)],[(710,425),(715,427),(715,442),(711,443)],[(711,585),(717,587),(717,603),(711,604)]]
P=lambda q,b=.8: poly(q,W,H,Z,X0,Y0,b)
al=np.clip(P(DACH)+P(SEITE)+P(HAUS)+sum(P(r,3) for r in RAD),0,1)
# Lack: Dach und Seite neu, Fuehrerhaus im selben Gelb
gelb=np.array([252,190,30],np.float32)
yy=np.linspace(0,1,H)[:,None]; xx=np.linspace(0,1,W)[None]
rng=np.random.default_rng(5); n=cv2.resize(rng.normal(0,1,(H//30,W//30)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); n2=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),1.6)*3
dach=np.ones((H,W),np.float32)*.985+n*.006+n2*.006
# Gebrauchsspuren: Wolken aus Staub, Laufspuren laengs, dunkler zum Heck und an den Kanten, ein paar eingetrocknete Pfuetzen
def rau(a,b,s): return cv2.resize(rng.normal(0,1,(a,b)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*s
UX=X0+(np.arange(W)+.5)/Z; UY=Y0+(np.arange(H)+.5)/Z; GX_,GY_=np.meshgrid(UX,UY)
staub=np.clip(.10+rau(22,5,.045)+rau(70,16,.030)+rau(9,44,.040)+.17*np.exp(-(GY_-307).clip(0)/26)+.09*np.exp(-(638-GY_).clip(0)/9)+.16*np.exp(-(GX_-631).clip(0)/2.2)+.16*np.exp(-(695-GX_).clip(0)/2.2),0,.55)
for (px,py,ra,rb) in ((652,398,9,15),(676,471,7,19),(648,566,8,11),(671,600,10,8)):
    r_=np.hypot((GX_-px)/ra,(GY_-py)/rb)+rau(40,12,.05); staub+=.055*np.exp(-((r_-1)/.07)**2)+.028*(r_<1)
staub=cv2.GaussianBlur(np.clip(staub,0,.6).astype(np.float32),(0,0),1.2)
def pt(x,y): return ((x-X0)*Z,(y-Y0)*Z)
for i in range(1,13):   # Dachspriegel zeichnen sich leicht ab
    y=pt(0,307+331*i/13)[1]; dach-= .055*np.exp(-((np.arange(H)-y)/5.)**2)[:,None]; dach+=.035*np.exp(-((np.arange(H)-y-11)/6.)**2)[:,None]
x0,x1=pt(631,0)[0],pt(695,0)[0]; dx=(np.arange(W)-x0)/(x1-x0); dach*= (1-.10*np.exp(-dx.clip(0)/.018)-.10*np.exp(-(1-dx).clip(0)/.018))[None]
seite=np.ones((H,W),np.float32)*.70+n*.006
o=g.copy(); md,ms,mh=P(DACH),P(SEITE),P(HAUS)
hs=o@np.array([.35,.5,.15],np.float32)/255; hy=np.clip((o[...,0]-o[...,2])/90,0,1)[...,None]          # nur wirklich Gelbes am Fuehrerhaus umfaerben
o=o*(1-hy*mh[...,None])+np.clip(gelb*np.clip(.16+.86*hs/np.percentile(hs[(mh>.9)&(hy[...,0]>.8)],82),0,1.04)[...,None],0,255)*hy*mh[...,None]
SCH=np.array([128,112,84],np.float32); ob=gelb*dach[...,None]*(1-staub[...,None]*.40)+SCH*staub[...,None]*.40*.95
ob=ob*(1.045-.10*((GX_-631)/64).clip(0,1))[...,None]          # Himmel spiegelt sich links staerker
alu=np.clip((1.55-np.minimum(GX_-631,695-GX_))*Z*.5+.5,0,1); alu=np.maximum(alu,np.clip((1.9-(GY_-307))*Z*.5+.5,0,1)); alu=np.maximum(alu,np.clip((1.9-(637.8-GY_))*Z*.5+.5,0,1))
niet=np.exp(-(((GY_%5.2)-2.6)/.28)**2)*np.exp(-((np.minimum(GX_-631,695-GX_)-.8)/.28)**2)
ALU=np.array([158,161,164],np.float32)*(.93+rau(60,3,.05)-.28*niet+.10*np.exp(-((np.minimum(GX_-631,695-GX_)-.35)/.25)**2))[...,None]; ob=ob*(1-alu[...,None])+ALU*alu[...,None]
o=o*(1-md[...,None])+ob*md[...,None]; o=o*(1-ms[...,None])+gelb*seite[...,None]*ms[...,None]
# Schrift laengs, vom Heck zum Fuehrerhaus lesbar
def zeile(txt,L,Hq):
    ft=ImageFont.truetype(F,700); b=ft.getbbox(txt); im=Image.new('L',(b[2]-b[0],b[3]-b[1]),0); ImageDraw.Draw(im).text((-b[0],-b[1]),txt,font=ft,fill=255); return np.array(im.resize((L,Hq),Image.LANCZOS))
def drauf(quad,txt,r0,r1,h0,h1):
    L,Hq=1900,300; t=zeile(txt,int(L*(r1-r0)),int(Hq*(h1-h0))); fl=np.zeros((Hq,L),np.uint8); a,b=int(L*r0),int(Hq*h0); fl[b:b+t.shape[0],a:a+t.shape[1]]=t
    A=np.float32([[0,Hq],[L,Hq],[L,0],[0,0]]); Q=np.float32([pt(*quad[0]),pt(*quad[1]),pt(*quad[2]),pt(*quad[3])])
    return cv2.warpPerspective(fl,cv2.getPerspectiveTransform(A,Q),(W,H),flags=cv2.INTER_AREA).astype(np.float32)/255
# Reihenfolge: unten-links des Textes = hinten links ... Text laeuft nach unten, Oberkante zeigt nach rechts
t=0*drauf([(631,307),(631,637.5),(695,639.5),(695,307)],'FAHRERJOBS DIREKT',.055,.945,.17,.83)*md
s=drauf([(712.5,638),(710.5,323),(695,307),(695,639.5)],'FAHRERJOBS DIREKT',.09,.92,.20,.80)*ms
ti=np.array([28,29,33],np.float32); o=o*(1-t[...,None])+ti*dach[...,None]*t[...,None]; pass
o=np.clip(o,0,255)
# Staubschleier, der im Film ueber die gestochene Schrift gelegt wird
sv=np.clip(.05+staub*.62+rau(300,60,.035)+rau(30,120,.025),0,.42)*md
Image.fromarray(np.dstack([np.zeros((H,W,3),np.uint8)+np.array([134,120,94],np.uint8),(sv*255).astype(np.uint8)]),'RGBA').resize((W//3,H//3),Image.LANCZOS).save('roh/staub.png')
sil=cv2.resize(al,(X1-X0,Y1-Y0),interpolation=cv2.INTER_AREA)
sp=np.dstack([o,al*255]).astype(np.uint8); Image.fromarray(sp,'RGBA').save('roh/lkw_oben.png'); print('Lkw',sp.shape,'Anker',X0,Y0)
# Schatten: weich nach rechts und nach vorn
R=60; big=np.zeros((Y1-Y0+2*R,X1-X0+2*R),np.float32); big[R:-R,R:-R]=sil
sh=.62*cv2.GaussianBlur(np.roll(big,(3,9),(0,1)),(0,0),7)+.40*cv2.GaussianBlur(np.roll(big,(6,20),(0,1)),(0,0),20); sh=np.clip(sh,0,.78)
Image.fromarray(np.dstack([np.zeros(sh.shape+(3,),np.uint8)+np.array([8,10,16],np.uint8),(sh*255).astype(np.uint8)]),'RGBA').save('roh/lkw_oben_schatten.png')
# uebrige Fahrzeuge aus der Aufnahme loesen
pg,fg=farbe(p),farbe(f)
def fz(name,x0,y0,x1,y1,z=2,form=None):
    a=np.abs(f[y0:y1,x0:x1]-p[y0:y1,x0:x1]).max(2); m=(a>26).astype(np.uint8)
    if form: m[:]=0; cv2.fillPoly(m,[np.int32(np.array(form)-[x0,y0])],1)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); mm=np.zeros_like(m)
    for k in c:
        if cv2.contourArea(k)>90: cv2.drawContours(mm,[k],-1,255,-1)
    mm=cv2.GaussianBlur(gross(mm,z),(0,0),1.5).astype(np.float32); mm=np.clip((mm-110)*2.2,0,255); q=schaerfe(gross(fg[y0:y1,x0:x1],z),2,.7)
    Image.fromarray(np.dstack([q,mm]).astype(np.uint8),'RGBA').save(f'roh/{name}.png'); print(name,q.shape)
fz('auto',748,552,804,664,form=[(756,563),(770,559),(784,560),(792,569),(796,590),(796,636),(790,653),(772,658),(758,652),(753,636),(753,588)]); fz('camper',720,838,812,1142)
# Probe
B=Image.open('roh/kachel.png').convert('RGB'); W2=B.width; c=Image.new('RGB',(W2,1708)); c.paste(B,(0,0)); c.paste(B,(0,854))
l=Image.open('roh/lkw_oben.png'); l=l.resize((l.width//Z,l.height//Z),Image.LANCZOS); ss=Image.open('roh/lkw_oben_schatten.png'); c.paste(ss,(X0-R,500-R),ss); c.paste(l,(X0,500),l)
au=Image.open('roh/auto.png').resize((56,112),Image.LANCZOS); c.paste(au,(748,760),au); ca=Image.open('roh/camper.png').resize((92,304),Image.LANCZOS); c.paste(ca,(720,1100),ca)
c.crop((180,300,1080,1500)).save('oben_probe.jpg',quality=90)
Image.open('roh/lkw_oben.png').convert('RGBA').resize((528,1368),Image.LANCZOS).save('lkw_oben_v.png')

