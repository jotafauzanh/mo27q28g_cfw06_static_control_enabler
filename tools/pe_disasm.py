"""Disassemble functions of an x64 DLL. Usage: pe_disasm.py RFlash.dll 0x37b0"""
import pefile,sys,capstone
pe=pefile.PE(sys.argv[1]); img=pe.get_memory_mapped_image(); base=pe.OPTIONAL_HEADER.ImageBase
imp={i.address-base:(i.name or b'?').decode() for d in pe.DIRECTORY_ENTRY_IMPORT for i in d.imports}
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_64); md.detail=True
# function ranges from pdata
import struct
pd=[s for s in pe.sections if s.Name.startswith(b'.pdata')][0]; F={}
d=pd.get_data()
for i in range(0,len(d)-11,12):
    a,b,c=struct.unpack('<III',d[i:i+12])
    if a: F[a]=b
for s in sys.argv[2:]:
    a=int(s,16); e=F.get(a,a+0x400); print('==',hex(a),hex(e))
    for i in md.disasm(img[a:e],a):
        x=''
        for o in i.operands:
            if o.type==3 and o.mem.base==capstone.x86.X86_REG_RIP:
                t=i.address+i.size+o.mem.disp; x=imp.get(t,'') 
                if not x:
                    raw=img[t:t+40].split(b'\0')[0]; x=hex(t)+' '+(raw.decode('latin1') if raw.isascii() and len(raw)>3 else '')
        print('%x %s %s ; %s'%(i.address,i.mnemonic,i.op_str,x))
