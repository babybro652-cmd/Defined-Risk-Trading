import sys, subprocess, numpy as np
f,fps=sys.argv[1],float(sys.argv[2]); w,h=108,192
p=subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-vf',f'scale={w}:{h}','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
a=np.frombuffer(p,np.uint8).reshape(-1,h,w).astype(float)
for i in range(1,len(a)-1):
    d1=abs(a[i]-a[i-1]).mean(); d2=abs(a[i]-a[i+1]).mean(); d0=abs(a[i-1]-a[i+1]).mean()
    if min(d1,d2)>6 and d0<min(d1,d2)*0.6: print(f"{i/fps:.3f} d1={d1:.1f} d2={d2:.1f} d0={d0:.1f}")
