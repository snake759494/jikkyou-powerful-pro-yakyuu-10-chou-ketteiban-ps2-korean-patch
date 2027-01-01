"""dz.py 10|9 모듈|elf 시작 끝"""
import sys,struct;sys.path.insert(0,'tools');from r5 import one
g,m,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3],16),int(sys.argv[4],16)
R='ext/' if g=='10' else 'D:/ps2/실황파워풀프로야구9결정판/work/ext/'
if m=='elf':d=open(R+('SLPM_654.45' if g=='10' else 'SLPM_622.74'),'rb').read();B=0xfd000 if g=='10' else 0xfe000
else:d=open(R+'BIN/%s.BIN'%m,'rb').read();B,=struct.unpack_from('<I',d,8)
for x in range(a,b,4):print('%x %s'%(x,one(d[x-B:x-B+4],x)))
