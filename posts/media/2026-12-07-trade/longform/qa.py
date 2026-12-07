import numpy as np,sys,subprocess
from PIL import Image,ImageDraw
f,pre=sys.argv[1],sys.argv[2]
w,h=108,183
p=subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-vf',f'fps=10,crop=638:1080:641:0,scale={w}:{h}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
n=len(p)//(w*h*3); a=np.frombuffer(p,np.uint8)[:n*w*h*3].reshape(n,h,w,3).astype(np.int16)
reg=a[:,:,:86]; r,g,b=reg[...,0],reg[...,1],reg[...,2]
gray=((abs(r-g)<7)&(abs(g-b)<7)&(r>24)&(r<80)).mean((1,2))
light=((r>170)&(g>170)&(b>170)).mean((1,2))
flag=np.where((gray>0.07)|(light>0.004))[0]
print('frames',n,'flagged',[round(i/10,1) for i in flag][:80])
cols=20; per=200; idx=list(range(5,n,10))
for s in range(0,len(idx),per):
    ch=idx[s:s+per]; rows=(len(ch)+cols-1)//cols
    sh=Image.new('RGB',(cols*w,rows*(h+11)),'white'); d=ImageDraw.Draw(sh)
    for k,i in enumerate(ch):
        x=(k%cols)*w; y=(k//cols)*(h+11)
        sh.paste(Image.fromarray(a[i].astype(np.uint8)),(x,y+11)); d.text((x+1,y),str(i//10),fill='black')
    sh.save(f'{pre}_{s//per}.png')
