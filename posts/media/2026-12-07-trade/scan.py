import sys, subprocess, numpy as np
f, W, H = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
w, h = 148, int(148*H/W)//2*2
p = subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-vf',f'scale={w}:{h}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
n = len(p)//(w*h*3); a = np.frombuffer(p,np.uint8)[:n*w*h*3].reshape(n,h,w,3).astype(int)
fps = float(sys.argv[4])
prev=None
for i in range(n):
    fr=a[i]; reg=fr[int(h*0.35):int(h*0.80), :int(w*0.80)]
    r,g,b=reg[...,0],reg[...,1],reg[...,2]
    neutral=(abs(r-g)<6)&(abs(g-b)<6)
    gray=(neutral&(r>22)&(r<60)).mean()
    light=((r>150)&(g>150)&(b>150)).mean()
    sat=((np.max(reg,2)-np.min(reg,2))>90).mean()
    dark=(fr.mean()<15)
    print(f"{i/fps:7.3f} gray={gray:.2f} light={light:.2f} sat={sat:.2f} black={int(dark)}")
