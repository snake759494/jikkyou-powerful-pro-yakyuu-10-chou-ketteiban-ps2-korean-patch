"""명령별 인자 수: 처리기에서 스크립트 포인터(0x148(s4))가 2씩 전진하는 횟수를 경로별로 셈"""
import struct,re,sys
from capstone import *
d=open('ext/BIN/SCS_MAIN.BIN','rb').read();B=0x948000;E=0x959448
t=struct.unpack_from('<174I',d,0xaf75e0-B)
C=Cs(CS_ARCH_MIPS,CS_MODE_MIPS64|CS_MODE_LITTLE_ENDIAN);C.skipdata=True
I={i.address:(i.mnemonic,i.op_str.replace('$','').split(', ')) for i in C.disasm(d[0x954a00-B:0x959800-B],0x954a00)}
def step(a,adv,reg):
    m,o=I[a]
    if m=='sw' and o[-1]=='0x148(s4)':return adv+1
    return adv
BR=('beq','bne','beqz','bnez','blez','bgtz','bltz','bgez','b','j','beql','bnel','beqzl','bnezl')
def walk(p):
    S=[(p,0)];seen=set();R=set();ex=set()
    while S:
        a,n=S.pop()
        if (a,n) in seen or n>12:continue
        seen.add((a,n))
        if E<=a<E+0x10:R.add(n);continue
        if a not in I:ex.add(hex(a));continue
        m,o=I[a];k=step(a,n,0)
        if m in BR:
            k2=step(a+4,n,0);T=int(o[-1],16);S.append((T,k2))
            if m not in('b','j'):S.append((a+8,n if m.endswith('l') else k2))
        elif m=='jr':R.add(('jr',n))
        else:S.append((a+4,k))
    return R,ex
if __name__=='__main__':
    for i in range(174):
        R,ex=walk(t[i]);print('%x:%s%s'%(i,','.join(map(str,sorted(R,key=str))),'!' if ex else ''),end='  ')
