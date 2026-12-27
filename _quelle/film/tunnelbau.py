"""Tunnelfahrt (Pixabay 8829, DorianKrauss): Schleife suchen, einfärben, entrauschen"""
import cv2,numpy as np,subprocess
c=cv2.VideoCapture('tunnel/8829-215588878.mp4'); F=[]; i=0
while True:
    ok,f=c.read()
    if not ok: break
    if i>=498: F.append(f)
    i+=1
F=np.stack(F); n=len(F); print(F.shape)
G=F   # Kamera sitzt fest im Auto, das leichte Zittern bleibt
kl=np.stack([cv2.GaussianBlur(cv2.resize(x,(135,240),interpolation=cv2.INTER_AREA),(0,0),1.2) for x in G]).astype(np.float32)[:,:200]
best=[]
for a in range(0,40):
    for e in range(a+70,n-8): best.append((np.abs(kl[a:a+6]-kl[e:e+6]).mean(),a,e))
best.sort(); print([(round(float(d),2),a,e) for d,a,e in best[:10]])
best=[x for x in best if x[2]-x[1]>=95]; d,a,e=best[0]; print('Schleife',a+498,e+498)
X=6; N=e-a; ziel='roh/tunnel.mp4'
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-vf','hqdn3d=3:2:5:4,scale=864:1536:flags=lanczos,unsharp=5:5:.35,eq=contrast=1.10:saturation=1.12:gamma=.97,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','10','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',ziel],stdin=subprocess.PIPE)
for k in range(N):
    f=G[a+X+k] if k<N-X else None
    if f is None: j=k-(N-X); m=(j+1)/(X+1.); f=cv2.addWeighted(G[e+j],1-m,G[a+j],m,0)
    ff.stdin.write(f.tobytes())
ff.stdin.close(); ff.wait(); print(N,'Bilder')

