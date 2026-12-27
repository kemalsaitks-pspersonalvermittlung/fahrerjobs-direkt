import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
def stimmung(a):      # warmer Himmel, offene Schatten, kuehle Fahrbahn
    a=a.astype(np.float32)/255; l=a@np.array([.2126,.7152,.0722],np.float32)
    a=np.power(np.clip(a,0,1),.80); l=a@np.array([.2126,.7152,.0722],np.float32); hell=np.clip((l-.35)/.5,0,1)[...,None]
    a=a*(1-hell)*np.array([.95,.99,1.10],np.float32)+a*hell*np.array([1.05,.985,.90],np.float32)
    l=(a@np.array([.2126,.7152,.0722],np.float32))[...,None]; a=l+(a-l)*1.28; a=np.clip(a,0,1); return a*.45+a*a*(3-2*a)*.55
if __name__=='__main__':
    cap=cv2.VideoCapture('gross/230577.mp4'); cap.set(1,520); ok,f=cap.read(); f=cv2.cvtColor(f,cv2.COLOR_BGR2RGB)
    F=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../fonts_ttf/DINish-700.ttf'; out=[]
    for x0 in (1330,1520):
        c=stimmung(cv2.resize(f[:,x0:x0+1215],(1080,1920),interpolation=cv2.INTER_AREA)); im=Image.fromarray((c*255).astype(np.uint8))
        s=Image.open('roh/schild_hoch.png'); im.paste(s,(24,300),s); d=ImageDraw.Draw(im); d.text((110,350),'Heilbronn',font=ImageFont.truetype(F,150),fill=(232,238,240)); d.text((110,540),'nächster Job',font=ImageFont.truetype(F,92),fill=(232,238,240)); d.text((710,540),'12 km',font=ImageFont.truetype(F,92),fill=(232,238,240)); out.append(im)
    c=stimmung(cv2.resize(f,(1920,1080),interpolation=cv2.INTER_AREA)); q=Image.fromarray((c*255).astype(np.uint8)); s=Image.open('roh/schild_quer.png'); q.paste(s,(960,170),s)
    o=Image.new('RGB',(1500,1230)); o.paste(out[0].resize((450,800)),(0,0)); o.paste(out[1].resize((450,800)),(460,0)); o.paste(q.resize((760,428)),(0,802)); o.paste(out[1].crop((0,250,1080,1100)).resize((580,456)),(920,0)); o.save('abendprobe.jpg',quality=90)

