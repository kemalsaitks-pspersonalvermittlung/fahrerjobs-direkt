# Filmtrick: weisser Lkw -> unser Gelb, Beschriftung auf die Wand, alles in linearem Licht
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
B,Hh=2160,3778
F=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../fonts_ttf/DINish-800.ttf'
def lin(a): a=a.astype(np.float32)/255.; return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).astype(np.float32)
def srgb(a): a=np.clip(a,0,1); return np.where(a<=.0031308,a*12.92,1.055*np.power(a,1/2.4)-.055)
KABINE=[(1066,748),(1020,792),(990,832),(965,875),(940,930),(917,997),(880,1025),(840,1052),(800,1090),(760,1130),(720,1175),(690,1212),(665,1248),(645,1278),(628,1310),(612,1345),(601,1385),(594,1425),(590,1480),(585,1530),(570,1600),(555,1680),(540,1770),(524,1850),(512,1905),(500,1968),(499,2085),(478,2098),(474,2150),(474,2300),(482,2338),(500,2352),(522,2352),(522,2388),(500,2402),(487,2420),(484,2440),(484,2700),(492,2718),(505,2750),(598,2799),(600,2612),(590,2560),(595,2500),(603,2460),(612,2428),(640,2385),(690,2365),(730,2375),(765,2405),(785,2435),(835,2436),(1040,2428),(1062,2420),(1073,2400),(1075,2000),(1075,870),(1068,850)]
SCHUERZE=[(795,2485),(880,2485),(905,2515),(1000,2540),(1140,2565),(1290,2582),(1432,2600),(1415,2630),(1393,2700),(1380,2800),(1373,2920),(1373,3020),(1388,3062),(1300,3030),(1200,2992),(1100,2960),(1000,2925),(900,2890),(838,2866),(835,2810),(825,2710),(815,2610),(805,2530)]
FENSTER=[(612,1500),(640,1478),(760,1408),(872,1392),(890,1394),(893,1404),(870,1600),(856,1690),(838,1735),(800,1770),(735,1815),(600,1883),(548,1906),(538,1900),(560,1760),(590,1600),(604,1530)]
PFOSTEN=[(1152,728),(1184,704),(1184,2290),(1186,2378),(1154,2380)]
WAND=[(1184,704),(2160,63),(2160,2342),(1190,2279),(1184,2279)]
KASTEN=[(1240,1890),(1490,1890),(1490,2230),(1240,2230)]
def maske(poly,ss=2,weich=1.1):
    m=np.zeros((Hh*ss//2,B*ss//2),np.uint8); q=ss/2
    cv2.fillPoly(m,[np.int32(np.round(np.array(poly)*q*16))],255,lineType=cv2.LINE_AA,shift=4)
    if ss!=2: m=cv2.resize(m,(B,Hh),interpolation=cv2.INTER_AREA)
    return cv2.GaussianBlur(m,(0,0),weich).astype(np.float32)/255.
# Wand: Fluchtpunkt aus Ober- und Unterkante, Feldbreite aus den Naehten
VP=(-1004.4,2132.8)
def wandpunkt(u,v): # u: 0 vorn .. nach hinten (rechts) in Feldern, v: 0 oben .. 1 unten
    x=VP[0]+1/(4.574e-4-u*0.634e-4); o=702-.6544*(x-1182); n=2278+.0661*(x-1192); return (x,o+(n-o)*v)
def schrift(breite=2.2,hoehe=1.0,px=900):
    # Textur der sichtbaren Wand (Felder x Hoehe); Hoehe 2.6 m, Feld 1.22 m
    W=int(px*breite*1.22/2.6); H=px; t=Image.new('L',(W,H),0); d=ImageDraw.Draw(t)
    zeilen=['FAHRER','JOBS','DIREKT']; rand=int(W*.075); hz=H*.262; y=H*.085
    for z in zeilen:
        f=ImageFont.truetype(F,900); x0,y0,x1,y1=f.getbbox(z); g=Image.new('L',(x1-x0,y1-y0),0); ImageDraw.Draw(g).text((-x0,-y0),z,font=f,fill=255)
        zb=int((W-2*rand)*(1 if len(z)==6 else .665)); g=g.resize((zb,int(hz)),Image.LANCZOS); t.paste(g,(rand,int(y))); y+=hz*1.075
    f=ImageFont.truetype(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../fonts_ttf/DINish-700.ttf',int(H*.044)); d.text((rand,int(y+H*.012)),'fahrerjobs-direkt.de',font=f,fill=255)
    return np.array(t)
def wandschrift():
    t=schrift(); h,w=t.shape; b=2.2
    A=np.float32([[0,0],[w,0],[w,h],[0,h]]); Z=np.float32([wandpunkt(0,0),wandpunkt(b,0),wandpunkt(b,1),wandpunkt(0,1)])
    M=cv2.getPerspectiveTransform(A,Z); return cv2.warpPerspective(t,M,(B,Hh),flags=cv2.INTER_AREA).astype(np.float32)/255.
GELB=lin(np.array([[[255,194,26]]],np.uint8))[0,0]

