import cv2,numpy as np,os,shutil,subprocess
from PIL import Image
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/oben2.py').read().split("# linke Boeschung")[0])
Z=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../src/film/'
def sp(im,n,q=80,**k): im.save(Z+n,quality=q,method=6,**k); print(n,im.size,os.path.getsize(Z+n)//1024,'KB')
sp(Image.open('roh/kachel.png').convert('RGB'),'strasse.webp',78)
# Bruecke mit Kante
Y0=1140; g=schaerfe(farbe(p[Y0:]),1.1,.55); m=np.zeros((1920-Y0,1080),np.uint8)
P=[(-5,1643),(20,1634),(100,1597),(200,1549),(300,1503),(350,1486),(380,1474),(410,1461),(500,1420),(600,1370),(640,1352),(728,1312),(800,1285),(900,1242),(960,1214),(985,1206),(1012,1214),(1085,1150),(1085,1925),(-5,1925)]
cv2.fillPoly(m,[np.int32(np.round((np.array(P,float)-[0,Y0])*16))],255,lineType=cv2.LINE_AA,shift=4); m=cv2.GaussianBlur(m,(0,0),.8)
sp(Image.fromarray(np.dstack([g,m]).astype(np.uint8),'RGBA'),'bruecke.webp',74)
l=Image.open('roh/lkw_oben.png'); sp(l.resize((round(l.width*.75),round(l.height*.75)),Image.LANCZOS),'lkw-oben.webp',84)
sp(Image.open('roh/lkw_oben_schatten.png'),'schatten.webp',70); sp(Image.open('roh/auto.png'),'auto.webp',82); sp(Image.open('roh/camper.png'),'camper.webp',82)
# Schild, dunklere Pfosten im Gegenlicht
import schildbau
s=schildbau.schild(980,430,900,(.24,.76)); sp(Image.fromarray((s*255+.5).astype(np.uint8),'RGBA'),'schild.webp',86); print('Schild',s.shape)
# Nebel: Standbilder und Filme
V='-an -c:v libx264 -preset slow -profile:v high -pix_fmt yuv420p -movflags +faststart -colorspace bt709 -color_primaries bt709 -color_trc bt709 -g 60'.split()
for a,b,c in (('nebel_hoch','nebel-m',27),('nebel_quer','nebel',26)):
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'roh/{a}.mp4',*V,'-crf',str(c),Z+b+'.mp4'],stderr=subprocess.DEVNULL); print(b,os.path.getsize(Z+b+'.mp4')//1024,'KB')
    cap=cv2.VideoCapture(f'roh/{a}.mp4'); ok,f=cap.read(); im=Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB)); sp(im,b+'.webp',80)

