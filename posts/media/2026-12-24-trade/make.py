# 12/24 eval-account trade reel from 3 TradingView screenshots (1080x2340).
# Privacy/brand: crop status bar (clock, app icons) and everything from the time axis down
# (date/time axis, order buttons, toolbar, Android nav). Blur the top volume-map panel and the
# indicator legend (both show banned names) and the bottom filter panel ("CRT Filter").
import sys, os, subprocess
from PIL import Image, ImageFilter, ImageDraw, ImageFont
D=os.path.dirname(os.path.abspath(__file__)); S=D+'/src'
FONT=ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf",48)
TOP,BOT=96,1812   # keep source rows 96..1812 (time axis starts ~1822)
def blur(im,box): im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(28)),box[:2])
def prep(name,boxes):
    im=Image.open(f"{S}/{name}").convert("RGB")
    for b in boxes: blur(im,b)
    im=im.crop((0,TOP,1080,BOT))
    out=Image.new("RGB",(1080,1920),(15,15,15)); out.paste(im,(0,(1920-im.height)//2)); return out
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
panel=(440,110,895,490); filt=(610,1598,895,1800)
s1=prep("s1_0939.jpg",[panel,filt]); s2=prep("s2_0943.jpg",[(0,215,905,282),(0,282,560,570)]); s3=prep("s3_0946.jpg",[panel,filt])
off=(1920-(BOT-TOP))//2-TOP   # source y -> output y
slides=[
 (text(s1,["EVAL ACCOUNT, 2 ES","Scalps 1 and 2: +$100, -$200","Then long 7,467.25 > 7,472.50","+5.25 pts x 2 = +$525"],170),5.5),
 (text(s2,["EVAL ACCOUNT","Long 7,477.00 > 7,482.50","+5.50 pts x 2 = +$550"],1340+off),5.0),
 (text(s3,["EVAL ACCOUNT","Last one: 7,477.50 and 7,474.25","+3.25 pts x 2 = +$325"],170),5.0),
 (text(s3,["5 trades: 4 green, 1 red","Net +$1,265 on ES","Eval account"],1100+off),4.0),
]
lst=[]
for i,(im,dur) in enumerate(slides):
    p=f"{D}/slide{i+1}.png"; im.save(p); lst.append(f"file '{p}'\nduration {dur}")
lst.append(f"file '{D}/slide{len(slides)}.png'")
open(f"{D}/list.txt","w").write("\n".join(lst)+"\n")
subprocess.run(["ffmpeg","-loglevel","error","-y","-f","concat","-safe","0","-i",f"{D}/list.txt","-vf","fps=30,format=yuv420p",
 "-r","30","-fps_mode","cfr","-c:v","libx264","-preset","medium","-crf","18","-movflags","+faststart","-an",f"{D}/trades1224.mp4"],check=True)
print(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration:stream=r_frame_rate,width,height","-of","csv=p=0",f"{D}/trades1224.mp4"],capture_output=True,text=True).stdout)
