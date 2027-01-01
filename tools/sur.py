"""석세스 무작위 선수 성씨 표(SCS_MAIN 0x61200, 1854개×10바이트): 6글자까지. 다섯·여섯째 글자는 ELF 0x2a0520 표"""
import sys,struct,json;sys.path.insert(0,'tools');sys.path.insert(0,'mk')
from kc import code
from stub import asm
import sur2,names10,kana
F='BIN/SCS_MAIN.BIN';T=0x61200;N=1854;X5=0x2a0520;V=0x948000
def names():
    a=open('mk/sur_add.txt',encoding='utf8').read().split();A=dict(zip(a[::2],a[1::2]));O=[]
    for n,x in sur2.S:
        r=sur2.ix.get(x)
        k=A.get(n) or (kana.kana(r) if r and len(r)<7 and n not in('〈원문〉',) else None) or names10.K.get(n);O.append((n,r,k))
    return O
def apply(R):
    z=open('ext/'+F,'rb').read();d=R.setdefault(F,bytearray(z));e=R.setdefault('SLPM_654.45',bytearray(open('ext/SLPM_654.45','rb').read()));x5=[]
    for i,(n,r,k) in enumerate(names()):
        c=[code(ch)|(0x1000 if len(k)>4 else 0) for ch in k];assert 1<=len(c)<=6,(n,k)
        if len(c)==1:c=[0]+c
        if len(c)==2:c=[c[0],0,c[1]]
        c+=[0]*(6-len(c));struct.pack_into('<4H',d,T+10*i,*c[:4]);x5+=c[4:6]
    o=X5-0xfd000;b=struct.pack('<%dH'%(2*N),*x5);assert not any(e[o:o+len(b)]);e[o:o+len(b)]=b
    a=0x96c1bc-V
    L=['move a2,v0','lui v0,0x9b','sll a1,v1,1','addiu v0,v0,-0x6e00','addu a3,v0,a1']
    for q in range(4):L+=['lhu a0,%d(a3)'%(2*q),'sh a0,%d(s2)'%(2*q)]
    L+=['sll a2,a2,2','lui v0,0x2a','addu v0,v0,a2','lhu a0,0x520(v0)','sh a0,8(s2)','lhu a0,0x522(v0)','sh a0,10(s2)']
    import re
    c=asm('\n'.join(re.sub(r'\b(v0|v1|a0|a1|a2|a3|s2)\b',r'$\1',l).replace('zero','$zero') for l in L),V+a);n=(0x96c224-0x96c1bc);assert len(c)<=n,(len(c),n)
    d[a:a+n]=c+bytes(n-len(c));return len(c)
