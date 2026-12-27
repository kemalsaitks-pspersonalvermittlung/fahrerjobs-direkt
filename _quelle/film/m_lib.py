import cv2,numpy as np,subprocess
def lies(pfad,vf='',w=None,h=None,ss=None,n=None):
    """Bilder als RGB, mit BT.709 dekodiert (cv2 wuerde BT.601 nehmen)"""
    if w is None: w,h=map(int,subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',pfad]).decode().split()[0].split(',')[:2])
    f=(vf+',' if vf else '')+f'scale={w}:{h}:in_color_matrix=bt709:flags=area+accurate_rnd+full_chroma_int,format=rgb24'
    a=['ffmpeg','-v','error','-i',pfad,'-vf',f,'-vsync','0']+(['-frames:v',str(n)] if n else [])+['-f','rawvideo','-']
    p=subprocess.Popen(a,stdout=subprocess.PIPE)
    while True:
        b=p.stdout.read(w*h*3)
        if len(b)<w*h*3: break
        yield np.frombuffer(b,np.uint8).reshape(h,w,3)
    p.stdout.close(); p.wait()
def schreib(ziel,w,h,crf,extra=(),preset='slow',maxk=None):
    a=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p','-an','-c:v','libx264','-preset',preset,'-crf',str(crf),'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-movflags','+faststart','-threads','2']
    if maxk: a+=['-maxrate',f'{maxk}k','-bufsize',f'{2*maxk}k']
    return subprocess.Popen(a+list(extra)+[ziel],stdin=subprocess.PIPE)
def passend(roh,ziel,maxbytes,crf=20,extra=()):
    """aus verlustfreier Zwischenfassung mit steigendem CRF kodieren, bis die Groesse passt"""
    import os
    while True:
        subprocess.run(['ffmpeg','-v','error','-y','-i',roh,'-an','-c:v','libx264','-preset','slow','-crf',str(crf),'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-movflags','+faststart','-r','30','-threads','2',*extra,ziel],check=True)
        s=os.path.getsize(ziel)
        if s<=maxbytes: print(ziel,s,'crf',crf); return
        crf+=1
def webp(video,ziel,q=80):
    from PIL import Image
    Image.fromarray(next(lies(video,n=1))).save(ziel,quality=q,method=6)

