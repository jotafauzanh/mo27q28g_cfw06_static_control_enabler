"""Print whole functions from listing/. Usage: func.py 12_fbb5 [...]"""
import paths
import sys,re
for a in sys.argv[1:]:
    b,ad=a.split('_'); on=0; out=[]
    for l in open(paths.LISTING+f'/b{b}.txt'):
        if l.startswith('=== '):
            if on: break
            if l.startswith(f'=== F{b}_{ad}'): on=1; print(l.strip()); continue
        if on and l.strip():
            m=re.match(r'\d\d:(\w{4})  (.*)',l.strip())
            out.append((m[1]+' '+m[2].replace('   ; ',' ')) if m else l.strip())
    for i in range(0,len(out),5): print(' | '.join(out[i:i+5]))
