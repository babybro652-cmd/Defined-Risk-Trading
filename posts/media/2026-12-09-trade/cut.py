import sys, subprocess, json, os
src,out,segs=sys.argv[1],sys.argv[2],json.loads(sys.argv[3])
pre="drawbox=x=606:y=1651:w=290:h=197:color=0x0f0f0f:t=fill,crop=1080:1835:0:90,pad=1080:1920:0:42:color=0x0f0f0f"
tmp=out+'.parts'; os.makedirs(tmp,exist_ok=True); lst=[]
for i,seg in enumerate(segs):
    a,b,sp=seg[:3]; hold=seg[3] if len(seg)>3 else 0; txt=seg[4] if len(seg)>4 else None
    p=f"{tmp}/p{i}.mp4"
    subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',str(a),'-to',str(b),'-i',src,'-an','-vf',f"setpts=(PTS-STARTPTS)/{sp},fps=30,{pre}"+(f",tpad=stop_mode=clone:stop_duration={hold}" if hold else "")+(f",drawtext=fontfile=/usr/share/fonts/opentype/inter/Inter-Bold.otf:textfile={txt}:fontsize=46:fontcolor=white:line_spacing=14:box=1:boxcolor=0x000000@0.75:boxborderw=26:x=(w-text_w)/2:y=1480" if txt else "")+",format=yuv420p",'-r','30','-fps_mode','cfr','-c:v','libx264','-preset','medium','-crf','18','-threads','2',p],check=True)
    lst.append(f"file '{os.path.abspath(p)}'")
open(f"{tmp}/l.txt",'w').write("\n".join(lst))
subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i',f"{tmp}/l.txt",'-c','copy','-movflags','+faststart',out],check=True)
print(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration:stream=r_frame_rate,avg_frame_rate,width,height','-of','csv=p=0',out],capture_output=True,text=True).stdout)
