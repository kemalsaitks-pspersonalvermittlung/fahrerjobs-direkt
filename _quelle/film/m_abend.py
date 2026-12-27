import numpy as np,cv2,subprocess,sys
from m_lib import *
from abendprobe import stimmung
B='/home/claude/fahrerjobs-direkt/_quelle/src/bild/'
A,E,X=590,764,10          # Quellbilder ohne lesbare Firmennamen, Naht bei fast leerer Autobahn; X Bilder Ueberblendung
def lies16(vf,w,h):
    p=subprocess.Popen(['ffmpeg','-v','error','-i','gross/230577.mp4','-vf',f"select='between(n,{A},{E-1})',{vf}scale={w}:{h}:in_color_matrix=bt709:flags=area+accurate_rnd+full_chroma_int,format=rgb48le",'-vsync','0','-frames:v',str(E-A),'-f','rawvideo','-'],stdout=subprocess.PIPE)
    while True:
        b=p.stdout.read(w*h*6)
        if len(b)<w*h*6: break
        yield np.frombuffer(b,np.uint16).reshape(h,w,3)
rng=np.random.default_rng(7)
def bau(vf,w,h,ziel):
    # Zwischenfassung: festes Rauschen von +-0,6 Stufen gegen Treppen im Himmel
    d=((rng.random((h,w,1),np.float32)+rng.random((h,w,1),np.float32))-1)*.9
    p=schreib(ziel,w,h,8,preset='veryfast'); kopf=[]; n=0
    def aus(f):
        p.stdin.write(np.clip(f*255+d+.5,0,255).astype(np.uint8).tobytes())
    hinten=[]
    for i,f in enumerate(lies16(vf,w,h)):
        c=stimmung_f(f)
        if i<X: kopf.append(c); continue
        if i>=(E-A)-X: j=i-((E-A)-X); a=(j+1)/(X+1.); c=c*(1-a)+kopf[j]*a
        aus(c); n+=1
    p.stdin.close(); p.wait(); print(ziel,n)
def stimmung_f(f):
    # wie abendprobe.stimmung(), nur mit 16-Bit-Eingang (weniger Stufen)
    W=np.array([.2126,.7152,.0722],np.float32)
    a=np.power(f.astype(np.float32)/65535,.80); l=a@W; hell=np.clip((l-.35)/.5,0,1)[...,None]
    a=a*(1-hell)*np.array([.95,.99,1.10],np.float32)+a*hell*np.array([1.05,.985,.90],np.float32)
    l=(a@W)[...,None]; a=np.clip(l+(a-l)*1.28,0,1); return a*.45+a*a*(3-2*a)*.55
# Kontrolle gegen das Original der Funktion
t=np.random.randint(0,256,(20,20,3),np.uint8); assert np.abs(stimmung(t)-stimmung_f(t.astype(np.uint16)*257)).max()<1e-3
bau('',1920,1080,'roh/ab2.mp4'); bau('crop=1215:2160:1330:0,',1080,1920,'roh/ab2_m.mp4')
X264=('-x264-params','aq-mode=3:aq-strength=1.1:deblock=-1,-1')
passend('roh/ab2.mp4','roh/abend.mp4',1500000,crf=22,extra=X264); passend('roh/ab2_m.mp4','roh/abend-m.mp4',1250000,crf=23,extra=X264)
webp('roh/abend.mp4','roh/abend.webp'); webp('roh/abend-m.mp4','roh/abend-m.webp')

