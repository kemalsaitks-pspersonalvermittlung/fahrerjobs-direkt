import numpy as np,cv2,os
from m_lib import *
B=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../src/bild/'
# quer: zwei_quer ist bereits eine geschlossene Schleife (288 Bilder)
p=schreib('roh/m_vorbei.mp4',1280,640,10,preset='veryfast')
for f in lies('roh/zwei_quer.mp4'): p.stdin.write(cv2.resize(f,(1280,640),interpolation=cv2.INTER_AREA).tobytes())
p.stdin.close(); p.wait()
# hoch: gleiche Schleife wie quer (Bilder 12..299, letzte 12 blenden in die ersten)
Y=320; R=[cv2.resize(f[Y:Y+1485],(640,880),interpolation=cv2.INTER_AREA) for f in lies('roh/zwei_roh.mp4',n=300)]
N=288; p=schreib('roh/m_vorbei_m.mp4',640,880,10,preset='veryfast')
for t in range(N):
    f=R[12+t]
    if t>=N-12: a=(t-(N-12)+1)/13.; f=cv2.addWeighted(R[12+t],1-a,R[t-(N-12)],a,0)
    p.stdin.write(f.tobytes())
p.stdin.close(); p.wait()
passend('roh/m_vorbei.mp4',B+'vorbei.mp4',900000); passend('roh/m_vorbei_m.mp4',B+'vorbei-m.mp4',700000)
webp(B+'vorbei.mp4',B+'vorbei.webp'); webp(B+'vorbei-m.mp4',B+'vorbei-m.webp')

