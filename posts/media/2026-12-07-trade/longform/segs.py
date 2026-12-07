import numpy as np,sys,json
x=np.load(sys.argv[1]); g,l,s,t=x.T
bad=(g>0.07)|(l>0.004)|(t>19)|(s>0.06)
n=len(bad); P=4
badp=np.array([bad[max(0,i-P):i+P+1].any() for i in range(n)])
segs=[];i=0
while i<n:
    if badp[i]:
        j=i
        while j<n and badp[j]: j+=1
        segs.append((i/10,j/10)); i=j
    else: i+=1
print(json.dumps(segs)); print('total bad s',badp.sum()/10)
np.save(sys.argv[2],badp)
