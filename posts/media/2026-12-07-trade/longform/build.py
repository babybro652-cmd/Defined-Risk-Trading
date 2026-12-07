import numpy as np,sys,json,subprocess
src,bfile,manual,end,bg,out=sys.argv[1:7]; cover=sys.argv[7] if len(sys.argv)>7 else None
manual=json.loads(manual); end=float(end)
b=np.load(bfile).copy()
for s,e in manual: b[int(s*10):int(np.ceil(e*10))+1]=True
segs=[];i=0;n=len(b)
while i<n:
    if b[i]:
        j=i
        while j<n and b[j]: j+=1
        segs.append([max(0,i/10-0.2),j/10+0.2]); i=j
    else: i+=1
# merge close
m=[]
for s,e in segs:
    if m and s-m[-1][1]<1.0: m[-1][1]=e
    else: m.append([s,e])
segs=[x for x in m if x[0]<end]
pieces=[];t=0.0;FREEZE=4.0
for s,e in segs:
    if s>t: pieces.append(('keep',t,s))
    if e-s<=FREEZE and s>0.1: pieces.append(('freeze',s-0.1,e-s))
    t=e
if t<end: pieces.append(('keep',t,end))
fc=[]; labels=[]
fc.append(f"[0:v]fps=30,crop=1080:1832:0:96,scale=638:1080:flags=lanczos,setsar=1,split={len(pieces)}"+''.join(f'[s{k}]' for k in range(len(pieces))))
dur=0
for k,(typ,a,bb) in enumerate(pieces):
    if typ=='keep':
        fc.append(f"[s{k}]trim=start={a:.3f}:end={bb:.3f},setpts=PTS-STARTPTS[p{k}]"); dur+=bb-a
    else:
        fc.append(f"[s{k}]trim=start={a:.3f}:end={a+0.034:.3f},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={bb:.3f},trim=duration={bb:.3f}[p{k}]"); dur+=bb
    labels.append(f'[p{k}]')
inputs=['-i',src]
if cover:
    inputs+=['-loop','1','-framerate','30','-t','5','-i',cover]
    fc.append("[2:v]crop=1080:1832:0:96,scale=638:1080:flags=lanczos,setsar=1,fps=30,trim=duration=5,setpts=PTS-STARTPTS[cv]")
    labels=['[cv]']+labels; dur+=5
fc.append(''.join(labels)+f"concat=n={len(labels)}:v=1:a=0[cat]")
fc.append("[1:v][cat]overlay=641:0:shortest=1,format=yuv420p[v]")
inputs=['-i',src,'-loop','1','-framerate','30','-i',bg]+(inputs[2:] if cover else [])
open(out+'.fc','w').write(';\n'.join(fc))
print(json.dumps(pieces)); print('dur',round(dur,1))
cmd=['ffmpeg','-loglevel','error','-y']+inputs+['-filter_complex_script',out+'.fc','-map','[v]','-r','30','-c:v','libx264','-preset','veryfast','-crf','20','-t',f'{dur:.3f}','-movflags','+faststart',out]
subprocess.run(cmd,check=True)
