"""9편 함수 주소 → 10편 대응 주소 (명령 골격 비교)"""
import struct,sys,numpy as np
P9='D:/ps2/실황파워풀프로야구9결정판/work/ext/'
def code(p,elf=None):
    d=open(p,'rb').read()
    if elf:o,v=elf;n=0x1b0000;return v,np.frombuffer(d[o:o+n],'<u4')
    v,=struct.unpack_from('<I',d,8);t,=struct.unpack_from('<I',d,12);return v,np.frombuffer(d[:t+0x80],'<u4')
def key(w):
    op=w>>26;k=np.where(op==0,w&0xfc00003f|w&0x7c0,w&0xffff0000);k=np.where((op==2)|(op==3),w&0xfc000000,k)
    mem=(op>=0x20);k=np.where(mem,w&0xffff0000,k)
    return np.where(op==0,w,k)
def find(a9,k9,b,k,v9,v,n=24,pre=8):
    i=(a9-v9)//4;s=k9[i-pre:i+n];best=[]
    L=len(s);z=np.zeros(len(k)-L,np.int32)
    for q in range(L):z+=k[q:len(k)-L+q]==s[q]
    o=np.argsort(-z)[:3];return [(hex(v+4*int(x)+4*pre),int(z[x]),L) for x in o]
if __name__=='__main__':
    m=sys.argv[1]
    if m=='elf':v9,w9=code(P9+'SLPM_622.74',(0x2000,0x100000));v,w=code('ext/SLPM_654.45',(0x3000,0x100000))
    else:v9,w9=code(P9+'BIN/%s.BIN'%m);v,w=code('ext/BIN/%s.BIN'%m)
    k9,k=key(w9),key(w)
    for a in sys.argv[2:]:print(a,find(int(a,16),k9,None,k,v9,v))
