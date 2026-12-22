"""Disassemble all F06 banks into listing/ (text plus a.pkl cross references)."""
import os,paths; os.makedirs(paths.LISTING,exist_ok=True)
import mcu8051 as dis,collections,pickle
from mcu8051 import *
b=B[0]
dis.inline_kind={0x3a6f:1,0x3a95:2,0x3ac2:4}
dis.skip={0x3970:4,0x396b:4,0x3d40:4,0x3d59:4}
code,funcs,run,wl,inline,ct=analyse(); 
run(wl)
# second: sweep remaining undecoded bytes that follow ret, as potential unreached functions - skip
print(len(code),len(funcs),ct)
callers=collections.defaultdict(set); xref=collections.defaultdict(list)
fl=sorted(funcs)
import bisect
def fn(k):
    i=bisect.bisect_right(fl,k)-1
    return fl[i] if i>=0 and fl[i][0]==k[0] else (k[0],0)
calls=collections.defaultdict(list)
for k,(n,t,f,tg) in code.items():
    if f in('call','jmp') and tg is not None:
        tk=TH[tg] if (tg in TH) else key(k[0],tg)
        tk=key(*tk)
        if f=='call' or tk in funcs and fn(tk)==tk: calls[tk].append(k)
    if t.startswith('mov dptr,#'): xref[int(t[10:],16)].append(k)
cov=collections.Counter()
for k,v in code.items(): cov[k[0]]+=v[0]
print({k:round(cov[k]/(CE if k==99 else 0x10000-CE),2) for k in sorted(cov)})
pickle.dump((code,funcs,dict(calls),dict(xref)),open(paths.LISTING+'/a.pkl','wb'))
# text dumps
for bk in list(range(24))+[99]:
    ks=sorted(k for k in code if k[0]==bk)
    with open(paths.LISTING+f'/b{bk:02d}.txt','w') as fo:
        exp=None
        for k in ks:
            n,t,f,tg=code[k]
            if exp is not None and k[1]!=exp: fo.write(f'   ... data {exp:04x}-{k[1]:04x}\n')
            if k in funcs: fo.write(f'\n=== F{bk:02d}_{k[1]:04x}  callers: '+' '.join('%02d:%04x'%c for c in sorted(calls.get(k,[]))[:10])+'\n')
            if tg in TH and f in('call','jmp'): t+='   ; -> F%02d_%04x'%key(*TH[tg])
            elif f=='call' and tg is not None: t+='   ; F%02d_%04x'%key(bk,tg)
            fo.write(f'{bk:02d}:{k[1]:04x}  {t}\n'); exp=k[1]+n
