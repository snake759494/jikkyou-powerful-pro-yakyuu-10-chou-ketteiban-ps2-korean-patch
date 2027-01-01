"""이름표 읽기"""
import sys,struct,json;sys.path.insert(0,'tools')
from cs import C2U
def fld(d,p,n=6):return ''.join(' ' if x in(0,0x1ffd) else C2U.get(x&0x1fff,C2U.get(x&0xfff,'?')) for x in struct.unpack_from('<%dH'%n,d,p))
def rd(f):return open('ext/'+f,'rb').read()
if __name__=='__main__':
    f,a,st,n,m=sys.argv[1],int(sys.argv[2],16),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]);d=rd(f)
    print('|'.join(fld(d,a+st*i,m) for i in range(n)))
