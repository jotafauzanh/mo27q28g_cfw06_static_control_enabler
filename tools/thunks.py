"""Find cross-bank thunks and raw callers. Usage: thunks.py 17_fa46 [...]"""
import sys
from mcu8051 import *
inv={}
for p,t in TH.items(): inv.setdefault(t,[]).append(p)
for a in sys.argv[1:]:
    b,ad=a.split('_'); t=(int(b),int(ad,16)); r=[]
    for p in inv.get(t,[]):
        for k in range(24):
            bb=B[k]
            for q in range(CE,0xfff0):
                if bb[q] in(0x12,0x02) and (bb[q+1]<<8|bb[q+2])==p: r.append('%02d:%04x'%(k,q))
    print(a,'thunk',[hex(p) for p in inv.get(t,[])],'raw refs',r)
