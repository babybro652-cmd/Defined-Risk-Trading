from PIL import Image,ImageDraw,ImageFont
import sys
W,H=1920,1080; CW=638; X0=(W-CW)//2
F='/usr/share/fonts/opentype/inter/'
def f(n,s): return ImageFont.truetype(F+n,s)
def make(out,lines_left,lines_right):
    im=Image.new('RGB',(W,H),(14,17,24)); d=ImageDraw.Draw(im)
    d.rectangle([X0-3,0,X0+CW+2,H],fill=(40,46,58))
    y=380
    for txt,font,col in lines_left:
        w=d.textlength(txt,font=font); d.text(((X0-w)//2 if False else X0-60-w,y),txt,font=font,fill=col); y+=font.size+22
    y=440
    for txt,font,col in lines_right:
        d.text((X0+CW+60,y),txt,font=font,fill=col); y+=font.size+18
    im.save(out)
gold=(212,175,55); wh=(235,238,244); gr=(150,158,172)
make('bg1.png',[('ES PAPER TRADE',f('Inter-Bold.otf',30),gold),('Asia Range Entry',f('Inter-Bold.otf',46),wh),('Set the Night Before',f('Inter-Bold.otf',46),wh),('Full replay at real speed',f('Inter-Medium.otf',28),gr)],
     [('Paper trade',f('Inter-Medium.otf',28),gr),('Education only.',f('Inter-Medium.otf',28),gr),('Not financial advice.',f('Inter-Medium.otf',28),gr),('Define your risk.',f('Inter-Bold.otf',30),gold)])
make('bg2.png',[('ES PAPER TRADE',f('Inter-Bold.otf',30),gold),('Retest of My Entry',f('Inter-Bold.otf',46),wh),('Held',f('Inter-Bold.otf',46),wh),('Full replay at real speed',f('Inter-Medium.otf',28),gr)],
     [('Paper trade',f('Inter-Medium.otf',28),gr),('Education only.',f('Inter-Medium.otf',28),gr),('Not financial advice.',f('Inter-Medium.otf',28),gr),('Define your risk.',f('Inter-Bold.otf',30),gold)])
