import sys, subprocess, numpy as np, json
f=sys.argv[1]; w,h=108,234
# get exact frame timestamps
ts=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','frame=pts_time','-of','csv=p=0',f],capture_output=True,text=True).stdout.split()
ts=[float(x.strip(',')) for x in ts if x.strip(',').strip()]
p=subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-vf',f'scale={w}:{h}','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
n=len(p)//(w*h); a=np.frombuffer(p,np.uint8)[:n*w*h].reshape(n,h,w).astype(float)
# light pixel fraction in regions (chart bg is dark)
def lf(r): return (r>170).mean(axis=(1,2))
full=lf(a[:,10:205,:])
pip=lf(a[:,168:200,55:96])     # bottom-left/center PiP region
bub=lf(a[:,20:40,0:50])          # top-left notification bubble
mid=lf(a[:,40:160,0:85])
json.dump({'ts':ts[:n],'full':full.tolist(),'pip':pip.tolist(),'bub':bub.tolist(),'mid':mid.tolist()},open(sys.argv[2],'w'))
print(n,len(ts))
