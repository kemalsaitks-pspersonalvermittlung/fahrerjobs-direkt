import numpy as np,cv2,subprocess,sys,os
from scipy.ndimage import gaussian_filter1d
from m_lib import *
B='/home/claude/fahrerjobs-direkt/_quelle/src/bild/'
A,N,X,REF=420,240,20,540          # Quellbilder A..A+N, X Bilder Ueberblendung
O=np.array([1400,600],np.float32)  # Versatz des Ausschnitts, in dem die Punkte abgelesen wurden (4K, Bild 540)
# Fenster (x,y), Lampen am Haus, Strassenlicht (x,y,Radius,Staerke)
FEN=[(786,207),(803,209),(822,210),(846,209),(866,203),(806,190),(543,497),(560,500),(592,497),(1718,372),(1741,371),(1568,337),(1592,339),(1523,348),(872,297),(903,299),(1263,391),(1301,396),(1340,399),(1072,231),(1124,235),(1266,158),(1312,161),(143,204),(424,178),(571,188),(722,137),(2297,318),(2171,323),(2268,384),(1340,228),(1381,243),(1420,288),(1967,480),(1150,286),(1318,292)]
LAMP=[(864,472),(1207,476),(1776,478),(1590,462),(2420,560)]
STR=[(737,232,55,1.0),(776,236,50,.9),(964,232,55,1.0),(1003,246,45,.8),(866,262,60,.8),(535,362,80,1.3),(452,428,60,.8),(300,545,55,.7),(1300,478,75,.8),(864,535,50,.55),(1207,530,55,.6),(1776,532,70,1.0),(1590,500,65,.7),(1452,335,45,.7),(1560,297,45,.8),(1800,310,45,.8),(1995,325,45,.7),(1140,390,50,.7),(930,370,50,.6),(1900,100,55,.7),(2200,130,50,.6)]
P=np.float32([p[:2] for p in FEN+LAMP+STR])+O
def spuren():
    fr=[]
    for i,f in enumerate(lies('gross/174746.mp4',f"select='between(n,{A},{A+N-1})'",1920,1080,n=N)): fr.append(cv2.cvtColor(f,cv2.COLOR_RGB2GRAY))
    r=REF-A; p0=(P/2).reshape(-1,1,2); T=np.zeros((N,len(P),2),np.float32); T[r]=p0[:,0]
    kw=dict(winSize=(31,31),maxLevel=3,criteria=(3,40,.003))
    for rng in (range(r+1,N),range(r-1,-1,-1)):
        prev=fr[r]; p=p0.copy()
        for k in rng:
            q,st,_=cv2.calcOpticalFlowPyrLK(prev,fr[k],p,None,**kw); b,st2,_=cv2.calcOpticalFlowPyrLK(fr[k],prev,q,None,**kw)
            gut=(st[:,0]==1)&(st2[:,0]==1)&(np.linalg.norm(b-p,axis=2)[:,0]<.4)
            d=q[:,0]-p[:,0]
            # Ausreisser und Verlorene: mittlere Bewegung der guten Nachbarn
            med=np.array([np.median(d[gut][np.argsort(np.linalg.norm(p[gut,0]-p[i,0],axis=1))[:8]],axis=0) for i in range(len(p))])
            gut&=np.linalg.norm(d-med,axis=1)<.8
            q[~gut,0]=p[~gut,0]+med[~gut]; T[k]=q[:,0]; prev=fr[k]; p=q.astype(np.float32)
    np.save('roh/m_spur.npy',gaussian_filter1d(T*2,1.5,axis=0,mode='nearest'))
lin=lambda a:np.power(a,2.2)
W3=np.array([.2126,.7152,.0722],np.float32)
def daemmer(a):
    """a: RGB float 0..1. Blaue Stunde; Himmel getrennt nach Helligkeit im oberen Rand"""
    h,w=a.shape[:2]; l=a@W3
    # Land: Sonnenlicht zuruecknehmen, entsaettigen, kuehl abdunkeln
    s=lin(a); Y=(s@W3)[...,None]; s=Y+(s-Y)*.62; k=Y/(1+2.2*Y)/np.maximum(Y,1e-4)*1.12; s=s*(.30+.70*k)
    s=s*np.array([.37,.50,.76],np.float32)+np.array([.0022,.0045,.0115],np.float32)
    # Dunst zum Horizont
    yy=np.arange(h,dtype=np.float32)[:,None]
    return s,l,yy
def horizont(a,s,l,yy,hz):
    h,w=a.shape[:2]
    mx=a.max(2); sat=(mx-a.min(2))/np.maximum(mx,1e-3)
    himmel=np.clip((l-.66)/.10,0,1)*np.clip((.30-sat)/.10,0,1)*np.clip((hz*1.12-yy)/(hz*.08),0,1)
    himmel=np.maximum(himmel,np.clip((hz*.80-yy)/(hz*.10),0,1)); himmel=cv2.GaussianBlur(himmel.astype(np.float32),(0,0),.7)[...,None]
    t=np.clip(yy/hz,0,1)[...,None]
    oben=lin(np.array([66,92,138],np.float32)/255); mitte=lin(np.array([136,135,165],np.float32)/255); unten=lin(np.array([222,150,112],np.float32)/255)
    g=np.where(t<.55,oben+(mitte-oben)*(t/.55),mitte+(unten-mitte)*np.clip((t-.55)/.45,0,1))
    g=g*(.75+.25*np.clip((l-.5)/.4,0,1)[...,None]*1.3)
    dunst=np.exp(-((yy-hz*1.12)/(hz*.55))**2)[...,None]*np.clip((yy-hz*.8)/(hz*.2),0,1)[...,None]*.55
    s=s*(1-dunst)+lin(np.array([84,86,112],np.float32)/255)*dunst
    return s*(1-himmel)+g*himmel
FARBE=lin(np.array([[255,178,92],[255,196,124],[255,166,78],[255,210,150]],np.float32)/255)
def licht(s,a,pos,m):
    """pos: Punktlagen im Ausgabebild, m: Ausgabepixel je 4K-Pixel"""
    h,w=s.shape[:2]; E=np.zeros((h,w,3),np.float32); Gp=np.zeros((h,w,3),np.float32)
    def fleck(ziel,x,y,sx,sy,farbe,st):
        rx,ry=int(3*sx)+2,int(3*sy)+2; x0,x1=max(0,int(x)-rx),min(w,int(x)+rx+1); y0,y1=max(0,int(y)-ry),min(h,int(y)+ry+1)
        if x1<=x0 or y1<=y0: return
        g=np.exp(-.5*((np.arange(x0,x1)-x)/sx)**2)[None,:]*np.exp(-.5*((np.arange(y0,y1)-y)/sy)**2)[:,None]
        ziel[y0:y1,x0:x1]+=(g[...,None]*farbe*st).astype(np.float32)
    nf,nl=len(FEN),len(LAMP)
    for i,(x,y) in enumerate(pos):
        c=FARBE[(i*7)%4]
        if i<nf: fleck(E,x,y,1.9*m,2.4*m,c,.75+.25*((i*13)%5)/4); fleck(E,x,y,8*m,8*m,c,.05); fleck(Gp,x,y+9*m,16*m,9*m,c,.6)
        elif i<nf+nl: fleck(E,x,y,2.2*m,2.2*m,FARBE[3],1.1); fleck(E,x,y,10*m,10*m,c,.07); fleck(Gp,x,y+30*m,30*m,20*m,c,1.0)
        else:
            r,st=STR[i-nf-nl][2:]; fleck(Gp,x,y,r*.62*m,r*.36*m,c,st*1.5); fleck(E,x,y-22*m,1.9*m,1.9*m,FARBE[1],.55*min(st,1)); fleck(E,x,y,r*.5*m,r*.3*m,c,.010*st)
    # Licht auf echten Oberflaechen: Originalfarbe neu beleuchten
    alb=lin(a); alb=alb/(1+1.5*(alb@W3)[...,None])
    s=s+alb*Gp*1.25
    return 1-(1-np.clip(s,0,1))*(1-np.clip(E,0,1))
rausch=None
def fertig(s):
    global rausch
    if rausch is None or rausch.shape[:2]!=s.shape[:2]:
        r=np.random.default_rng(3); rausch=(r.random(s.shape[:2]+(1,),np.float32)+r.random(s.shape[:2]+(1,),np.float32)-1)*.8
    return np.clip(np.power(np.clip(s,0,1),1/2.2)*255+rausch+.5,0,255).astype(np.uint8)
# Ausschnitte im 4K-Bild: x0,y0,Breite,Hoehe,Ausgabe
FORM={'quer':(0,0,3840,1920,1280,640),'hoch':(1709,0,1571,2160,640,880)}
def bild(f,T,k,form):
    x0,y0,bw,bh,w,h=FORM[form]; a=cv2.resize(f[y0:y0+bh,x0:x0+bw],(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    s,l,yy=daemmer(a)
    # Horizonthoehe: unterste helle Zeile des Himmels
    zeile=np.median(l[:h//4],axis=1); hell=np.nonzero(zeile>.70)[0]; hz=float(hell.max()+2) if len(hell) else h*.08
    s=horizont(a,s,l,yy,hz); m=w/bw; return fertig(licht(s,a,(T[k]-[x0,y0])*m,m))
if __name__=='__main__':
    if not os.path.exists('roh/m_spur.npy') or 'spur' in sys.argv: spuren()
    T=np.load('roh/m_spur.npy')
    if 'probe' in sys.argv:
        f=next(lies('gross/174746.mp4',f"select='eq(n,{REF})'",n=1))
        for form in FORM: cv2.imwrite(f'm_{form}.png',bild(f,T,REF-A,form)[:,:,::-1])
        sys.exit()
    Z={k:schreib(f'roh/m_heim_{k}.mp4',v[4],v[5],8,preset='veryfast') for k,v in FORM.items()}
    kopf={k:[] for k in FORM}
    for i,f in enumerate(lies('gross/174746.mp4',f"select='between(n,{A},{A+N-1})'",n=N)):
        for form in FORM:
            c=bild(f,T,i,form)
            if i<X: kopf[form].append(c); continue
            if i>=N-X:
                j=i-(N-X); al=(j+1)/(X+1.); al=al*al*(3-2*al); c=cv2.addWeighted(c,1-al,kopf[form][j],al,0)
            Z[form].stdin.write(c.tobytes())
    for z in Z.values(): z.stdin.close(); z.wait()
    for form,name,mx in (('quer','heim',900000),('hoch','heim-m',600000)):
        passend(f'roh/m_heim_{form}.mp4',B+name+'.mp4',mx,crf=24); webp(B+name+'.mp4',B+name+'.webp')

