"""8051 disassembler and bank model for the F06 image (Realtek scaler, 24 x 64 KiB banks)."""
import sys,collections,pickle
import paths
d=open(paths.F06,'rb').read()
B=[d[i:i+0x10000] for i in range(0,0x180000,0x10000)]
CE=0x5fcd
SW={0x11f+0x13*k:k for k in range(24)}
TH={}
for p in range(0x300,CE):
    b=B[0]
    if b[p]==0x90 and b[p+3]==2:
        t=b[p+4]<<8|b[p+5]
        if t in SW: TH[p]=(SW[t],b[p+1]<<8|b[p+2])
R=['@r0','@r1']+['r%d'%i for i in range(8)]
def opn(lo,b,p):
    if lo==5: return '%s'%sfr(b[p+1]),2
    return R[lo-6],1
SF={0xe0:'acc',0xf0:'b',0x82:'dpl',0x83:'dph',0x81:'sp',0xd0:'psw',0x96:'bank96',0x93:'bk93',0x94:'bk94'}
def sfr(x): return SF.get(x,'0x%02x'%x)
def bit(x): return '%s.%d'%(sfr(x&0xf8 if x>=0x80 else 0x20+(x>>3)),x&7)
def ins(b,p):
    """returns len,text,flow,target ; flow: None,'call','jmp','cj','ret','ijmp'"""
    o=b[p];a=b[p+1] if p+1<65536 else 0;c=b[p+2] if p+2<65536 else 0
    lo=o&15;hi=o>>4
    rel=lambda x,n:(p+n+(x-256 if x>127 else x))&0xffff
    if lo==1:
        t=((p+2)&0xf800)|((o>>5)<<8)|a
        return (2,'acall 0x%04x'%t,'call',t) if hi&1 else (2,'ajmp 0x%04x'%t,'jmp',t)
    if o==2: return 3,'ljmp 0x%04x'%(a<<8|c),'jmp',a<<8|c
    if o==0x12: return 3,'lcall 0x%04x'%(a<<8|c),'call',a<<8|c
    if o==0x22: return 1,'ret','ret',None
    if o==0x32: return 1,'reti','ret',None
    if o==0x73: return 1,'jmp @a+dptr','ijmp',None
    if o==0x80: return 2,'sjmp 0x%04x'%rel(a,2),'jmp',rel(a,2)
    if o in(0x40,0x50,0x60,0x70): return 2,{4:'jc',5:'jnc',6:'jz',7:'jnz'}[hi]+' 0x%04x'%rel(a,2),'cj',rel(a,2)
    if o in(0x10,0x20,0x30): return 3,{1:'jbc',2:'jb',3:'jnb'}[hi]+' %s, 0x%04x'%(bit(a),rel(c,3)),'cj',rel(c,3)
    S={0:(1,'nop'),3:(1,'rr a'),0x13:(1,'rrc a'),0x23:(1,'rl a'),0x33:(1,'rlc a'),0xc4:(1,'swap a'),0xd4:(1,'da a'),0xe4:(1,'clr a'),0xf4:(1,'cpl a'),0x84:(1,'div ab'),0xa4:(1,'mul ab'),0xa3:(1,'inc dptr'),0xe0:(1,'movx a,@dptr'),0xf0:(1,'movx @dptr,a'),0x93:(1,'movc a,@a+dptr'),0x83:(1,'movc a,@a+pc'),0xe2:(1,'movx a,@r0'),0xe3:(1,'movx a,@r1'),0xf2:(1,'movx @r0,a'),0xf3:(1,'movx @r1,a'),0xc3:(1,'clr c'),0xd3:(1,'setb c'),0xb3:(1,'cpl c'),0xa5:(1,'db a5')}
    if o in S: return S[o]+(None,None)
    if o==0x90: return 3,'mov dptr,#0x%04x'%(a<<8|c),None,None
    if o==0xc0: return 2,'push '+sfr(a),None,None
    if o==0xd0: return 2,'pop '+sfr(a),None,None
    bt={0xc2:'clr ',0xd2:'setb ',0xb2:'cpl ',0x72:'orl c,',0x82:'anl c,',0xa0:'orl c,/',0xb0:'anl c,/',0xa2:'mov c,'}
    if o in bt: return 2,bt[o]+bit(a),None,None
    if o==0x92: return 2,'mov %s,c'%bit(a),None,None
    if lo==2 and hi in(4,5,6): return 2,{4:'orl',5:'anl',6:'xrl'}[hi]+' %s,a'%sfr(a),None,None
    if lo==3 and hi in(4,5,6): return 3,{4:'orl',5:'anl',6:'xrl'}[hi]+' %s,#0x%02x'%(sfr(a),c),None,None
    AL={0:'inc',1:'dec',2:'add a,',3:'addc a,',4:'orl a,',5:'anl a,',6:'xrl a,',9:'subb a,',0xe:'mov a,'}
    if lo==4:
        if hi==0:return 1,'inc a',None,None
        if hi==1:return 1,'dec a',None,None
        if hi==7:return 2,'mov a,#0x%02x'%a,None,None
        if hi==0xb:return 3,'cjne a,#0x%02x,0x%04x'%(a,rel(c,3)),'cj',rel(c,3)
        return 2,AL[hi]+'#0x%02x'%a,None,None
    if hi in AL:
        s,n=opn(lo,b,p); return n,(AL[hi]+(' ' if hi<2 else '')+s),None,None
    s,n=opn(lo,b,p)
    if hi==7: return (3,'mov %s,#0x%02x'%(s,c),None,None) if lo==5 else (2,'mov %s,#0x%02x'%(s,a),None,None)
    if hi==8: return (3,'mov %s,%s'%(sfr(c),sfr(a)),None,None) if lo==5 else (2,'mov %s,%s'%(sfr(a),s),None,None)
    if hi==0xa: return 2,'mov %s,%s'%(s,sfr(a)),None,None
    if hi==0xb: return (3,'cjne a,%s,0x%04x'%(s,rel(c,3)),'cj',rel(c,3)) if lo==5 else (3,'cjne %s,#0x%02x,0x%04x'%(s,a,rel(c,3)),'cj',rel(c,3))
    if hi==0xc: return n,'xch a,'+s,None,None
    if hi==0xd:
        if lo in(6,7): return 1,'xchd a,'+s,None,None
        return (3,'djnz %s,0x%04x'%(s,rel(c,3)),'cj',rel(c,3)) if lo==5 else (2,'djnz %s,0x%04x'%(s,rel(a,2)),'cj',rel(a,2))
    if hi==0xf: return n,'mov %s,a'%s,None,None
    return 1,'db 0x%02x'%o,None,None
def key(bk,a): return (99 if a<CE else bk,a)
def analyse():
    code={}; funcs=set(); xr=collections.defaultdict(set); ct=collections.Counter()
    # runtime helpers with inline tables: detect ccase = pop dph; pop dpl ; scan
    wl=[(99,0)]+[(99,3+8*i) for i in range(6)]+[(99,0)]
    for p,(k,a) in TH.items(): wl.append((k,a)); funcs.add(key(k,a))
    wl+= [(99,p) for p in SW]
    inline={}
    b=B[0]
    for p in range(CE):
        if b[p:p+4]==bytes([0xd0,0x83,0xd0,0x82]): inline[p]=1; inline[0x396b]=1
    def run(wl):
      while wl:
        k,p=wl.pop()
        while True:
            kk=key(k,p)
            if kk in code: break
            bb=B[0 if k==99 else k]
            if k==99 and p>=CE: break
            n,t,f,tg=ins(bb,p)
            code[kk]=(n,t,f,tg)
            if tg is not None:
                tk=key(k,tg) if not(k==99 and tg>=CE) else None
                if tk:
                    if f=='call' : 
                        if tk[1] not in TH or tk[0]!=99: funcs.add(tk)
                    if tk[0]!=99 or tk[1] not in TH: wl.append(tk if tk[0]!=99 else (99,tg))
            if f=='call' and tg in inline:
                ct[tg]+=1
                # parse switch table: (addr,val)* 0000 default  (ccase 1 byte) ; other: icase
                q=p+n; w=inline_kind.get(tg)
                if w:
                    while q<0xfff0:
                        ad=bb[q]<<8|bb[q+1]
                        if ad==0: 
                            wl.append(key(k,bb[q+2]<<8|bb[q+3])); break
                        wl.append(key(k,ad)); q+=2+w
                    break
                # unknown helper: skip
                if tg in skip: p=q+skip[tg]; continue
                break
            if f in('jmp','ret','ijmp'): break
            p=(p+n)
            if p>0xffff: break
    return code,funcs,run,wl,inline,ct
if __name__=='__main__':
    b=B[0]
    for p in range(CE):
        if b[p:p+4]==bytes([0xd0,0x83,0xd0,0x82]):
            print('---',hex(p)); q=p
            for _ in range(26):
                n,t,f,tg=ins(b,q); print(hex(q),t); q+=n
                if f in('ret','ijmp'):break
    q=0x11f
    for _ in range(12):
        n,t,f,tg=ins(b,q); print(hex(q),t); q+=n
    for a in (0x4e22,0x5bdf,0x52bc):
        print(); q=a
        for _ in range(25):
            n,t,f,tg=ins(b,q); print(hex(q),t); q+=n
            if f=='ret':break
    print(len(TH))
