"""Raw disassembly of a range. Usage: show.py 13:d4fe-d5c8 [...]"""
import sys
from mcu8051 import *
def show(bk,q,e):
    b=B[bk]; o=[]
    while q<e:
        n,t,f,tg=ins(b,q); o.append('%04x %s%s'%(q,t,' -> F%02d_%04x'%TH[tg] if tg in TH else '')); q+=n
    print('--- bank',bk)
    for i in range(0,len(o),6): print(' | '.join(o[i:i+6]))
for a in sys.argv[1:]:
    k,r=a.split(':'); s,e=r.split('-'); show(int(k),int(s,16),int(e,16))
