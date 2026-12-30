import sys, subprocess, json, os
# 12/30 paper trades (2 recordings, 1080x2340). Copied from 2026-12-28 cut.py; bottom panel box widened.
# Privacy/brand: keep rows 96..1812 (drops status bar = clock/app icons, and everything from the
# time axis down: crosshair date label, order buttons, qty, toolbar, Android nav). Blur the top
# volume-map panel (name + levels) and the bottom indicator panel (name, window, day P&L).
# Segments skip the quick-settings shade (rec1 0-2 s, shows date/clock) and the alert sheet (rec1 ~17-21 s).
# usage: cut.py OUT '<segments json: [src,a,b,speed,hold,textfile|null,texty]>'
out,segs=sys.argv[1],json.loads(sys.argv[2])
FONT="/usr/share/fonts/opentype/inter/Inter-Bold.otf"
pre=("split=3[a][b][c];[b]crop=475:390:422:104,boxblur=40:6[tb];[c]crop=450:260:450:1548,boxblur=40:6[bb];"
     "[a][tb]overlay=422:104[t1];[t1][bb]overlay=450:1548,"
     "crop=1080:1716:0:96,pad=1080:1920:0:102:color=0x0f0f0f")
tmp=out+'.parts'; os.makedirs(tmp,exist_ok=True); lst=[]
for i,s in enumerate(segs):
    src,a,b,sp,hold,txt=s[:6]; ty=s[6] if len(s)>6 else 170
    p=f"{tmp}/p{i}.mp4"
    vf=f"setpts=(PTS-STARTPTS)/{sp},fps=30,{pre}"
    if hold: vf+=f",tpad=stop_mode=clone:stop_duration={hold}"
    if txt: vf+=f",drawtext=fontfile={FONT}:textfile={txt}:fontsize=50:fontcolor=white:line_spacing=14:box=1:boxcolor=0x000000@0.8:boxborderw=24:x=(w-text_w)/2:y={ty}"
    vf+=",format=yuv420p"
    subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',str(a),'-to',str(b),'-i',src,'-an','-filter_complex',vf,'-r','30','-fps_mode','cfr','-c:v','libx264','-preset','medium','-crf','18','-threads','4',p],check=True)
    lst.append(f"file '{os.path.abspath(p)}'")
open(f"{tmp}/l.txt",'w').write("\n".join(lst))
subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i',f"{tmp}/l.txt",'-c','copy','-movflags','+faststart',out],check=True)
print(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration:stream=r_frame_rate,width,height','-of','csv=p=0',out],capture_output=True,text=True).stdout)
