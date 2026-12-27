# 12/27 Sunday-open ES trade reel from 1 TradingView screenshot (1080x2340).
# Usage: python3 make.py LABEL   (LABEL = PAPER | EVAL | LIVE; default EVAL until Tim confirms)
# Privacy/brand: crop status bar (clock, app icons) and everything from the time axis down
# (date/time axis, order buttons, qty, toolbar, Android nav). Blur the top volume-map panel, the
# bottom indicator panel (indicator name, "Outside window", day P&L), and the bar-countdown
# timer under the last-price tag. Slide 1 hides the bars after the entry for a reveal.
import sys, os, subprocess
from PIL import Image, ImageFilter, ImageDraw, ImageFont
LABEL=(sys.argv[1] if len(sys.argv)>1 else "EVAL").upper()
D=os.path.dirname(os.path.abspath(__file__)); S=D+'/src'
FONT=ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf",50)
TOP,BOT=96,1812
SRC="Screenshot_20261227_181916_TradingView.jpg"
def blur(im,box): im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(28)),box[:2])
def prep(reveal_x=None):
    im=Image.open(f"{S}/{SRC}").convert("RGB")
    for b in [(495,112,892,486),(500,1556,892,1798),(912,1120,1070,1164)]: blur(im,b)
    if reveal_x:
        d=ImageDraw.Draw(im); d.rectangle((reveal_x,858,905,1250),fill=(16,20,34))
    im=im.crop((0,TOP,1080,BOT))
    out=Image.new("RGB",(1080,1920),(15,15,15)); out.paste(im,(0,(1920-im.height)//2)); return out
off=(1920-(BOT-TOP))//2-TOP   # source y -> output y
def text(im,lines,y):
    d=ImageDraw.Draw(im); sp=14; hs=[d.textbbox((0,0),l,font=FONT) for l in lines]
    w=max(b[2]-b[0] for b in hs); lh=max(b[3]-b[1] for b in hs)+sp; h=lh*len(lines)-sp; pad=24
    x0=(1080-w)//2
    ov=Image.new("RGBA",im.size,(0,0,0,0)); od=ImageDraw.Draw(ov)
    od.rounded_rectangle((x0-pad,y-pad,x0+w+pad,y+h+pad+8),12,fill=(0,0,0,205))
    im=Image.alpha_composite(im.convert("RGBA"),ov).convert("RGB"); d=ImageDraw.Draw(im)
    for i,l in enumerate(lines):
        bw=d.textbbox((0,0),l,font=FONT); d.text(((1080-(bw[2]-bw[0]))//2-bw[0],y+i*lh-bw[1]),l,font=FONT,fill=(255,255,255))
    return im
ACC=f"{LABEL} ACCOUNT"
y=1290+off
slides=[
 (text(prep(reveal_x=421),[f"{ACC}, 2 ES","Sunday open","Short 2 @ 7,482.50"],y),4.0),
 (text(prep(),[f"{ACC}","Covered 2 @ 7,477.25","+5.25 pts x 2 = +$525"],y),5.0),
 (text(prep(),["1 trade, 1 green","+$525 on ES before fees",f"{LABEL.capitalize()} account"],y),4.0),
]
tag=LABEL.lower(); lst=[]
for i,(im,dur) in enumerate(slides):
    p=f"{D}/slide{i+1}_{tag}.png"; im.save(p); lst.append(f"file '{p}'\nduration {dur}")
lst.append(f"file '{D}/slide{len(slides)}_{tag}.png'")
open(f"{D}/list_{tag}.txt","w").write("\n".join(lst)+"\n")
out=f"{D}/trade1227_{tag}.mp4"
subprocess.run(["ffmpeg","-loglevel","error","-y","-f","concat","-safe","0","-i",f"{D}/list_{tag}.txt","-vf","fps=30,format=yuv420p",
 "-r","30","-fps_mode","cfr","-c:v","libx264","-preset","medium","-crf","18","-movflags","+faststart","-an",out],check=True)
print(out, subprocess.run(["ffprobe","-v","error","-show_entries","format=duration:stream=r_frame_rate,width,height","-of","csv=p=0",out],capture_output=True,text=True).stdout)
