"""dis.py 모듈 시작 길이(16진) : 모듈 코드 역어셈블(파일 위치 기준)"""
import struct,sys
from capstone import *
n,a,l=sys.argv[1],int(sys.argv[2],16),int(sys.argv[3],16)
p='ext/SLPM_622.74' if n=='elf' else 'ext/BIN/%s.BIN'%n
d=open(p,'rb').read();B=0xfe000 if n=='elf' else struct.unpack_from('<I',d,8)[0]
md=Cs(CS_ARCH_MIPS,CS_MODE_MIPS64|CS_MODE_LITTLE_ENDIAN);md.skipdata=True
for i in md.disasm(d[a:a+l],a+B):print('%x %x %s %s'%(i.address-B,i.address,i.mnemonic,i.op_str))
