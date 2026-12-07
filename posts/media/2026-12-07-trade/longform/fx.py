import numpy as np,sys
def feats(a):
    reg=a[:,10:194,:86]
    r,g,b=reg[...,0],reg[...,1],reg[...,2]
    neu=(abs(r-g)<7)&(abs(g-b)<7)
    gray=(neu&(r>24)&(r<80)).mean((1,2))
    light=((r>170)&(g>170)&(b>170)).mean((1,2))
    sat=((reg.max(3)-reg.min(3))>100).mean((1,2))
    top=a[:,0:10].mean((1,2,3))
    return gray,light,sat,top
if __name__=='__main__':
    a=np.load(sys.argv[1]); g,l,s,t=feats(a)
    for q in [50,90,99,99.9]: print(q, np.percentile(g,q).round(3), np.percentile(l,q).round(4), np.percentile(s,q).round(3), np.percentile(t,q).round(1))
    np.save(sys.argv[2],np.stack([g,l,s,t],1))
