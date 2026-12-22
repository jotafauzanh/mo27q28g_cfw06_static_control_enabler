"""Small 8051 emulator with Realtek bank switching. hooks[(bank,addr)] replaces a function."""
class Trap(Exception): pass
class M:
    def __init__(s,img):
        s.img=img; s.i=bytearray(256); s.sfr=bytearray(256); s.x=bytearray(65536); s.bank=0; s.hooks={}; s.log=[]
    # registers
    def rb(s): return s.sfr[0xd0]&0x18
    def r(s,n): return s.i[s.rb()+n]
    def wr(s,n,v): s.i[s.rb()+n]=v&255
    def A(s): return s.sfr[0xe0]
    def wa(s,v): s.sfr[0xe0]=v&255
    def c(s): return s.sfr[0xd0]>>7
    def wc(s,v): s.sfr[0xd0]=(s.sfr[0xd0]&0x7f)|(0x80 if v else 0)
    def d(s,a): return s.i[a] if a<128 else s.sfr[a]
    def wd(s,a,v):
        if a<128: s.i[a]=v&255
        else: s.sfr[a]=v&255
    def bit(s,b): a=(0x20+(b>>3)) if b<128 else b&0xf8; return s.d(a)>>(b&7)&1
    def wbit(s,b,v):
        a=(0x20+(b>>3)) if b<128 else b&0xf8; s.wd(a,(s.d(a)&~(1<<(b&7)))|((1 if v else 0)<<(b&7)))
    def dp(s): return s.sfr[0x83]<<8|s.sfr[0x82]
    def wdp(s,v): s.sfr[0x83]=v>>8&255; s.sfr[0x82]=v&255
    def push(s,v): s.sfr[0x81]=(s.sfr[0x81]+1)&255; s.i[s.sfr[0x81]]=v&255
    def pop(s): v=s.i[s.sfr[0x81]]; s.sfr[0x81]=(s.sfr[0x81]-1)&255; return v
    def code(s,a): return s.img[((s.bank if a>=0x5fcd else 0)<<16)+(a&0xffff)]
    def xr(s,a): return s.bank if a==0xffff else s.x[a]
    def xw(s,a,v):
        if a==0xffff: s.bank=v&31
        else: s.x[a]=v
    def add(s,v,cy=0):
        a=s.A(); t=a+v+cy; ov=(~(a^v)&(a^t))>>7&1; ac=((a&15)+(v&15)+cy)>15
        s.wc(t>255); s.sfr[0xd0]=(s.sfr[0xd0]&~0x44)|(ov<<2)|(0x40 if ac else 0); s.wa(t)
    def sub(s,v):
        a=s.A(); t=a-v-s.c(); s.wc(t<0); s.wa(t)
    def call(s,bk,a,limit=200000,**regs):
        s.bank=bk; s.i[0x4f]=bk; s.i[0x2f]=bk; s.sfr[0x81]=0x56; s.push(0xfe); s.push(0xff); s.pc=a; s.n=0   # sentinel 0xfffe
        for k,v in regs.items(): s.wr(int(k[1]),v)
        while s.pc!=0xfffe:
            h=s.hooks.get((s.bank if s.pc>=0x5fcd else 99,s.pc))
            if h:
                h(s); hi=s.pop(); lo=s.pop(); s.pc=hi<<8|lo; continue
            s.step(); s.n+=1
            if s.n>limit: raise Trap('limit at %02d:%04x'%(s.bank,s.pc))
        return s.r(7)
    def step(s):
        p=s.pc; o=s.code(p); a=s.code(p+1&0xffff); b=s.code(p+2&0xffff); lo=o&15; hi=o>>4
        rel=lambda x,n:(p+n+(x-256 if x>127 else x))&0xffff
        s.pc=(p+1)&0xffff
        def J(c,x,n): s.pc=rel(x,n) if c else (p+n)&0xffff
        def ret(): h=s.pop(); l=s.pop(); s.pc=h<<8|l
        def callto(t,n): q=p+n; s.push(q&255); s.push(q>>8); s.pc=t
        if o==0: return
        if lo==1:
            t=((p+2)&0xf800)|((o>>5)<<8)|a
            if hi&1: callto(t,2)
            else: s.pc=t
            return
        if o==2: s.pc=a<<8|b; return
        if o==0x12: callto(a<<8|b,3); return
        if o in(0x22,0x32): ret(); return
        if o==0x73: s.pc=(s.A()+s.dp())&0xffff; return
        if o==0x80: s.pc=rel(a,2); return
        if o==0x40: J(s.c(),a,2);return
        if o==0x50: J(not s.c(),a,2);return
        if o==0x60: J(s.A()==0,a,2);return
        if o==0x70: J(s.A()!=0,a,2);return
        if o==0x10:
            v=s.bit(a)
            if v: s.wbit(a,0)
            J(v,b,3);return
        if o==0x20: J(s.bit(a),b,3);return
        if o==0x30: J(not s.bit(a),b,3);return
        A=s.A()
        if o==3: s.wa(A>>1|(A&1)<<7);return
        if o==0x13: c=s.c(); s.wc(A&1); s.wa(A>>1|c<<7);return
        if o==0x23: s.wa(A<<1|A>>7);return
        if o==0x33: c=s.c(); s.wc(A>>7); s.wa(A<<1|c);return
        if o==0xc4: s.wa(A<<4|A>>4);return
        if o==0xe4: s.wa(0);return
        if o==0xf4: s.wa(~A);return
        if o==0xa4: t=A*s.sfr[0xf0]; s.wa(t); s.sfr[0xf0]=t>>8; s.wc(0); return
        if o==0x84:
            B=s.sfr[0xf0]; s.wc(0)
            if B: s.wa(A//B); s.sfr[0xf0]=A%B
            return
        if o==0xa3: s.wdp(s.dp()+1);return
        if o==0xe0: s.wa(s.xr(s.dp()));return
        if o==0xf0: s.xw(s.dp(),A);return
        if o==0x93: s.wa(s.code((A+s.dp())&0xffff));return
        if o==0x83: s.wa(s.code((A+p+1)&0xffff));return
        if o in(0xe2,0xe3): s.wa(s.xr(s.sfr[0xa0]<<8|s.r(o&1)));return
        if o in(0xf2,0xf3): s.xw(s.sfr[0xa0]<<8|s.r(o&1),A);return
        if o==0xc3: s.wc(0);return
        if o==0xd3: s.wc(1);return
        if o==0xb3: s.wc(not s.c());return
        if o==0x90: s.wdp(a<<8|b); s.pc=p+3;return
        if o==0xc0: s.push(s.d(a)); s.pc=p+2;return
        if o==0xd0: s.pc=p+2; s.wd(a,s.pop());return
        if o==0xc2: s.wbit(a,0); s.pc=p+2;return
        if o==0xd2: s.wbit(a,1); s.pc=p+2;return
        if o==0xb2: s.wbit(a,not s.bit(a)); s.pc=p+2;return
        if o==0x92: s.wbit(a,s.c()); s.pc=p+2;return
        if o==0xa2: s.wc(s.bit(a)); s.pc=p+2;return
        if o==0x72: s.wc(s.c()|s.bit(a)); s.pc=p+2;return
        if o==0x82: s.wc(s.c()&s.bit(a)); s.pc=p+2;return
        if o==0xa0: s.wc(s.c()|(1-s.bit(a))); s.pc=p+2;return
        if o==0xb0: s.wc(s.c()&(1-s.bit(a))); s.pc=p+2;return
        F={4:lambda x,y:x|y,5:lambda x,y:x&y,6:lambda x,y:x^y}
        if lo==2 and hi in F: s.wd(a,F[hi](s.d(a),A)); s.pc=p+2;return
        if lo==3 and hi in F: s.wd(a,F[hi](s.d(a),b)); s.pc=p+3;return
        # operand forms
        if lo==4:
            if hi==0: s.wa(A+1);return
            if hi==1: s.wa(A-1);return
            if hi==0xb: s.wc(A<a); J(A!=a,b,3);return
            v=a; s.pc=p+2; g=None
            if hi==7: s.wa(a);return
        else:
            if lo==5: g=lambda:s.d(a); w=lambda v:s.wd(a,v); n=2
            elif lo in(6,7): g=lambda:s.i[s.r(lo-6)]; w=lambda v:s.i.__setitem__(s.r(lo-6),v&255); n=1
            elif lo>=8: g=lambda:s.r(lo-8); w=lambda v:s.wr(lo-8,v); n=1
            else: raise Trap('op %02x at %02d:%04x'%(o,s.bank,p))
            s.pc=p+n
            if hi==0: w(g()+1);return
            if hi==1: w(g()-1);return
            if hi==7: 
                if lo==5: s.wd(a,b); s.pc=p+3
                else: w(a); s.pc=p+2
                return
            if hi==8:
                if lo==5: s.wd(b,s.d(a)); s.pc=p+3
                else: s.wd(a,g()); s.pc=p+2
                return
            if hi==0xa: w(s.d(a)); s.pc=p+2;return
            if hi==0xb:
                if lo==5: v=s.d(a); s.wc(A<v); J(A!=v,b,3)
                else: v=g(); s.wc(v<a); J(v!=a,b,3)
                return
            if hi==0xc: v=g(); w(A); s.wa(v);return
            if hi==0xd:
                if lo==5: v=(g()-1)&255; w(v); J(v!=0,b,3)
                elif lo>=8: v=(g()-1)&255; w(v); J(v!=0,a,2)
                else: raise Trap('xchd')
                return
            if hi==0xe: s.wa(g());return
            if hi==0xf: w(A);return
            v=g()
        if hi==2: s.add(v)
        elif hi==3: s.add(v,s.c())
        elif hi in F: s.wa(F[hi](A,v))
        elif hi==9: s.sub(v)
        else: raise Trap('op %02x'%o)
