import sys, subprocess, json, os
# usage: cut.py SRC OUT '<segments json: [a,b,speed,hold?,textfile?]>'
src,out,segs=sys.argv[1],sys.argv[2],json.loads(sys.argv[3])
FONT="/usr/share/fonts/opentype/inter/Inter-Bold.otf"
# blur the two indicator panels (top volume-map panel, bottom filter panel), cut status bar + toolbars
pre=("split=3[a][b][c];[b]crop=480:380:420:110,boxblur=40:6[tb];[c]crop=295:215:605:1500,boxblur=40:6[bb];"
     "[a][tb]overlay=420:110[t1];[t1][bb]overlay=605:1500,crop=1080:1824:0:96,pad=1080:1920:0:48:color=0x0f0f0f")
tmp=out+'.parts'; os.makedirs(tmp,exist_ok=True); lst=[]
for i,seg in enumerate(segs):
    a,b,sp=seg[:3]; hold=seg[3] if len(seg)>3 else 0; txt=seg[4] if len(seg)>4 else None
    p=f"{tmp}/p{i}.mp4"
    vf=f"setpts=(PTS-STARTPTS)/{sp},fps=30,{pre}"
    if hold: vf+=f",tpad=stop_mode=clone:stop_duration={hold}"
    if txt: vf+=f",drawtext=fontfile={FONT}:textfile={txt}:fontsize=50:fontcolor=white:line_spacing=14:box=1:boxcolor=0x000000@0.8:boxborderw=24:x=(w-text_w)/2:y=170"
    vf+=",format=yuv420p"
    subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',str(a),'-to',str(b),'-i',src,'-an','-filter_complex',vf,'-r','30','-fps_mode','cfr','-c:v','libx264','-preset','medium','-crf','18','-threads','2',p],check=True)
    lst.append(f"file '{os.path.abspath(p)}'")
open(f"{tmp}/l.txt",'w').write("\n".join(lst))
subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i',f"{tmp}/l.txt",'-c','copy','-movflags','+faststart',out],check=True)
print(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration:stream=r_frame_rate,avg_frame_rate,width,height','-of','csv=p=0',out],capture_output=True,text=True).stdout)
