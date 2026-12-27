import cv2,numpy as np,subprocess
cap=cv2.VideoCapture('roh/nebel_roh.mp4'); R=[]
while True:
    ok,f=cap.read()
    if not ok: break
    R.append(cv2.resize(f,(1080,1888),interpolation=cv2.INTER_AREA))
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1888','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','11','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','roh/nebel_hoch.mp4'],stdin=subprocess.PIPE)
for i in range(12,300):
    f=R[i]
    if i>=288: a=(i-287)/13.; f=cv2.addWeighted(f,1-a,R[i-288],a,0)
    ff.stdin.write(f.tobytes())
ff.stdin.close(); ff.wait()

