"""Decode the hidden factory-menu labels in F06 bank 10 (OSD font codes minus 5)."""
import osd_strings as strs
b=strs.D[0xa0000:0xb0000]
def decs(a,off=5):
    s=''
    while b[a]!=0xff and len(s)<40: s+=strs.T.get(b[a]+off,'{%02x}'%b[a]) if b[a]>=0x19 else '{%02x}'%b[a]; a+=1
    return s,a
if __name__=='__main__':
    a=0x8fb1
    while a<0x9517:
        s,e=decs(a)
        if s: print('%04x'%a,s)
        a=e+1
