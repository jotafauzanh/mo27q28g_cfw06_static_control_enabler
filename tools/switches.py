"""List every switch table found in the listing."""
import pickle,bisect,paths
from mcu8051 import *
c,f,ca,x=pickle.load(open(paths.LISTING+'/a.pkl','rb')); fl=sorted(f)
def fn(k): 
    i=bisect.bisect_right(fl,k)-1; return 'F%02d_%04x'%fl[i]
W={0x3a6f:1,0x3a95:2,0x3ac2:4}
for k in sorted(c):
    n,t,fl_,tg=c[k]
    if fl_=='call' and tg in W:
        b=B[0 if k[0]==99 else k[0]]; q=k[1]+n; w=W[tg]; L=[]
        while True:
            ad=b[q]<<8|b[q+1]
            if ad==0: df=b[q+2]<<8|b[q+3]; break
            L.append('%s>%04x'%(b[q+2:q+2+w].hex(),ad)); q+=2+w
        print('%02d:%04x'%k,fn(k),'w%d'%w,len(L),'def %04x'%df,' '.join(L[:200]))
