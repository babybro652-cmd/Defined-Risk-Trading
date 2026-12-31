# 12/31 EVAL trade reel (new eval, day 1) from 1 TradingView screenshot (1080x2340), built from 2026-12-30-eval-trade/make.py.
# Crop status bar (clock, app icons) and everything from the time axis down (time axis, order buttons,
# qty, toolbar, Android nav). Blur the top volume-map panel, the bottom DRT One panel (its own sim P&L,
# not Tim's) and the "PW-Low" indicator label.
import os, subprocess
from PIL import Image, ImageFilter, ImageDraw, ImageFont
D=os.path.dirname(os.path.abspath(__file__)); S=D+'/src'
FONT=ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf",50)
TOP,BOT=96,1812
def blur(im,box): im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(28)),box[:2])
src=Image.open(f"{S}/Screenshot_20261231_095939_TradingView.jpg").convert("RGB")
for b in [(502,1556,890,1798),(760,1318,912,1362)]: blur(src,b)
# top: title row + volume-map panel covered by a plain dark band (clean area for the text)
ImageDraw.Draw(src).rectangle((0,96,912,500),fill=(15,15,15))
src=src.crop((0,TOP,1080,BOT))
base=Image.new("RGB",(1080,1920),(15,15,15)); base.paste(src,(0,(1920-src.height)//2))
def text(im,lines,y):
    d=ImageDraw.Draw(im); sp=14; hs=[d.textbbox((0,0),l,font=FONT) for l in lines]
    w=max(b[2]-b[0] for b in hs); lh=max(b[3]-b[1] for b in hs)+sp; h=lh*len(lines)-sp; pad=24
    x0=(1080-w)//2
    ov=Image.new("RGBA",im.size,(0,0,0,0)); od=ImageDraw.Draw(ov)
    od.rounded_rectangle((x0-pad,y-pad,x0+w+pad,y+h+pad+8),12,fill=(0,0,0,210))
    im=Image.alpha_composite(im.convert("RGBA"),ov).convert("RGB"); d=ImageDraw.Draw(im)
    for i,l in enumerate(lines):
        bw=d.textbbox((0,0),l,font=FONT); d.text(((1080-(bw[2]-bw[0]))//2-bw[0],y+i*lh-bw[1]),l,font=FONT,fill=(255,255,255))
    return im
Y=215
slides=[
 (text(base,["NEW EVAL, DAY 1","Trade 1 was a loser","Day still ended +$1,551"],Y),4.0),
 (text(base,["Trade 2: EVAL ACCOUNT","Long 4 ES @ 7,350.25"],Y),3.5),
 (text(base,["Sold all 4 @ 7,360.25","+10 pts x 4 ES x $50","= +$2,000 before fees"],Y),4.5),
 (text(base,["Trade 2: +$2,000","Trade 1 loss + fees: -$449","Day 1 net: +$1,551"],Y),4.5),
 (text(base,["My other eval hit its","daily loss limit today","Got greedy and overtraded"],Y),4.5),
 (text(base,["Lesson: don't get greedy,","don't overtrade.","The limit ended my day there."],Y),5.0),
]
lst=[]
for i,(im,dur) in enumerate(slides):
    p=f"{D}/slide{i+1}.png"; im.save(p); lst.append(f"file '{p}'\nduration {dur}")
lst.append(f"file '{D}/slide{len(slides)}.png'")
open(f"{D}/list.txt","w").write("\n".join(lst)+"\n")
subprocess.run(["ffmpeg","-loglevel","error","-y","-f","concat","-safe","0","-i",f"{D}/list.txt","-vf","fps=30,format=yuv420p",
 "-r","30","-fps_mode","cfr","-c:v","libx264","-preset","medium","-crf","18","-movflags","+faststart","-an",f"{D}/eval1231.mp4"],check=True)
print(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration:stream=r_frame_rate,width,height","-of","csv=p=0",f"{D}/eval1231.mp4"],capture_output=True,text=True).stdout)
