import sys, subprocess, numpy as np
f,out=sys.argv[1],sys.argv[2]
w,h=108,234; fps=10
p=subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-vf',f'fps={fps},scale={w}:{h}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
n=len(p)//(w*h*3); a=np.frombuffer(p,np.uint8)[:n*w*h*3].reshape(n,h,w,3).astype(np.int16)
np.save(out,a)
print(n)
