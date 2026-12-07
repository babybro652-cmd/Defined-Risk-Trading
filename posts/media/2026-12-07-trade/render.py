import os, sys, subprocess, numpy as np, json
from PIL import Image
# args: src scanfile fps crop(w:h:x:y) segs_json out [cover.jpg covercrop cover_secs]
src, scan, fps, crop, segs, out = sys.argv[1:7]
fps=float(fps); cw,ch,cx,cy=map(int,crop.split(':')); segs=json.loads(segs)
cover = sys.argv[7:10] if len(sys.argv)>7 else None
lines=open(scan).read().split('\n')
flag=[]
for ln in lines:
    if not ln.strip(): continue
    p=ln.split(); t=float(p[0]); g=float(p[1][5:]); l=float(p[2][6:]); s=float(p[3][4:]); k=int(p[4][6:])
    bad = g>0.08 or l>0.01 or k==1 or ('v054900' in src and s>0.045 and (t<2.5 or t>8.5))
    flag.append(bad)
n=len(flag); PAD=3
badp=[any(flag[max(0,i-PAD):i+PAD+1]) for i in range(n)]
keep=[]
for a,b,step in segs:
    i0,i1=int(round(a*fps)),int(round(b*fps))
    idx=[i for i in range(i0,min(i1,n)) if not badp[i]]
    keep+=idx[::step]
keepset=set(keep)
W,H=1080,1920
enc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',os.environ.get('OUTFPS',str(fps)),'-i','-',
 '-f','lavfi','-i','anullsrc=r=44100:cl=stereo','-shortest','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart',out],stdin=subprocess.PIPE)
if cover:
    im=Image.open(cover[0]).convert('RGB'); x,y,w,h=None,None,None,None
    w,h,x,y=map(int,cover[1].split(':')); im=im.crop((x,y,x+w,y+h)).resize((W,H),Image.LANCZOS)
    b=im.tobytes()
    for _ in range(int(float(cover[2])*fps)): enc.stdin.write(b)
dec=subprocess.Popen(['ffmpeg','-loglevel','error','-i',src,'-vf',f'crop={cw}:{ch}:{cx}:{cy},scale={W}:{H}:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
order={}  # keep is increasing order since segs ordered
i=0; fs=W*H*3
while True:
    buf=dec.stdout.read(fs)
    if len(buf)<fs: break
    if i in keepset:
        enc.stdin.write(buf)
    i+=1
enc.stdin.close(); enc.wait()
print('frames kept',len(keep),'dur',len(keep)/fps + (float(cover[2]) if cover else 0))
