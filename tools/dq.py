"""dq.py [9] 모듈 VA 개수 : 역어셈블"""
import sys,struct
from capstone import *
W9='D:/ps2/실황파워풀프로야구9결정판/work'
a=sys.argv[1:];p='.'
if a[0]=='9':p=W9;a=a[1:]
b=open(p+'/ext/'+a[0],'rb').read();v=(0xfe000 if p!='.' else 0xfd000) if 'SLPM' in a[0] else struct.unpack_from('<I',b,8)[0]
md=Cs(CS_ARCH_MIPS,CS_MODE_MIPS64|CS_MODE_LITTLE_ENDIAN)
s=int(a[1],16);n=int(a[2])
for i in range(n):
    w=b[s-v+4*i:s-v+4*i+4];x=list(md.disasm(w,s+4*i));print('%x %s'%(s+4*i,'%s %s'%(x[0].mnemonic,x[0].op_str) if x else w[::-1].hex()))
