import subprocess, sys, os
src, out, speed = sys.argv[1], sys.argv[2], float(sys.argv[3])
segs = [(12,47.2),(49.4,102.5),(104.9,117),(122,156),(163,218.5),(221.1,302.3),(306.2,342)]
tot = sum(b-a for a,b in segs)/speed
hold = 3.0
T = tot + hold
d = os.path.dirname(out)
font = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
if not os.path.exists(font):
    font = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
f = lambda x: x*T
texts = [
 (0, f(0.06), "4 lines I mark every Sunday"),
 (f(0.06), f(0.18), "Last week's high and low,\nplus the week before"),
 (f(0.18), f(0.40), "Red dash = last week's high\nRed dotted = 2 weeks ago"),
 (f(0.40), f(0.62), "Green = the lows\nsame dash and dotted"),
 (f(0.62), f(0.80), "Then: which way did the\nmarket go the last 2 weeks?"),
 (f(0.80), T-hold, "Decision and entry points\nfor the week ahead"),
 (T-hold, T+1, "Define your risk."),
]
parts=[]; fc=[]
for i,(a,b) in enumerate(segs):
    fc.append(f"[0:v]trim={a}:{b},setpts=(PTS-STARTPTS)/{speed}[s{i}]")
fc.append("".join(f"[s{i}]" for i in range(len(segs)))+f"concat=n={len(segs)}:v=1:a=0,fps=30[c]")
fc.append(f"[c]tpad=stop_mode=clone:stop_duration={hold}[p]")
chain = "[p]crop=396:664:0:36,scale=640:1074:flags=lanczos,pad=720:1280:40:176:color=0x0b0e14"
for i,(a,b,t) in enumerate(texts):
    tf=os.path.join(d,f"t{i}.txt"); open(tf,"w").write(t)
    chain += (f",drawtext=fontfile={font}:textfile={tf}:fontsize=40:fontcolor=white:line_spacing=10"
              f":x=(w-text_w)/2:y=(176-text_h)/2:enable='between(t,{a:.2f},{b:.2f})'")
chain += ",format=yuv420p[v]"
fc.append(chain)
cmd=["ffmpeg","-v","error","-y","-i",src,"-filter_complex",";".join(fc),"-map","[v]","-c:v","libx264","-preset","medium","-crf","20","-r","30","-movflags","+faststart","-t",f"{T:.2f}",out]
subprocess.run(cmd,check=True); print(out, round(T,2))
