"""Dump .NET IL. Usage: dotnet_il.py UpdFW_RTK.exe [Method ...]"""
import sys,dnfile
from dncil.cil.body import CilMethodBody
from dncil.cil.body.reader import CilMethodBodyReaderBase
from dncil.clr.token import Token,StringToken,InvalidToken
pe=dnfile.dnPE(sys.argv[1]); want=sys.argv[2:]
class R(CilMethodBodyReaderBase):
    def __init__(s,row): s.o=pe.get_offset_from_rva(row.Rva)
    def read(s,n): d=pe.get_data(pe.get_rva_from_offset(s.o),n); s.o+=n; return d
    def tell(s): return s.o
    def seek(s,o): s.o=o; return o
T=pe.net.mdtables
def res(t):
    try:
        if isinstance(t,StringToken): return repr(pe.net.user_strings.get(t.rid).value)
        if isinstance(t,Token):
            tb={0x06:T.MethodDef,0x0a:T.MemberRef,0x04:T.Field,0x01:T.TypeRef,0x02:T.TypeDef}.get(t.table)
            r=tb.rows[t.rid-1]; return str(getattr(r,'Name',None) or r.TypeName)
    except Exception as e: return str(t)
    return str(t)
for row in T.MethodDef.rows:
    n=str(row.Name)
    if not row.Rva: continue
    if want and n not in want: 
        continue
    print('==',n)
    if not want: continue
    for i in CilMethodBody(R(row)).instructions: print('  %04x %s %s'%(i.offset,i.opcode.name,res(i.operand) if i.operand is not None else ''))
