"""python dis.py ref 주소... | d 파일 주소 [n]"""
import sys,struct,glob
from capstone import *
def load(f):
    d=open(f,'rb').read()
    if d[:4]==b'\x7fELF':return d,[(0x3000,0x100000,0x1d3100)]
    h=struct.unpack_from('<8I',d,0);return d,[(0,h[2],h[3]+h[4]+0x80)]
C=Cs(CS_ARCH_MIPS,CS_MODE_MIPS64|CS_MODE_LITTLE_ENDIAN);C.skipdata=True
RN='zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split()
def one(b,va):
    w,=struct.unpack('<I',b);op=w>>26;rs,rt,rd=(RN[w>>k&31] for k in(21,16,11));im=w&0xffff;im=im-65536 if im&32768 else im
    if op==0x1c:
        if w&0x7ff==0x628 or (w&0x3f==0x28 and rt=='zero'):return 'move %s, %s'%(rd,rs)
        if w&0x3f==0x28:return 'mmi28.%x %s, %s, %s'%(w>>6&31,rd,rs,rt)
        return 'mmi%x.%x %s, %s, %s'%(w&0x3f,w>>6&31,rd,rs,rt)
    if op in(0x1e,0x1f):return '%s %s, %#x(%s)'%('lq' if op==0x1e else 'sq',rt,im,rs)
    if op==0 and w&63==0x18 and rd!='zero':return 'mult %s, %s, %s'%(rd,rs,rt)
    x=next(C.disasm(b,va),None);return (x.mnemonic+' '+x.op_str.replace('$','')) if x and x.mnemonic!='.byte' else '.word %08x'%w
def dis(f,va,n=60):
    d,S=load(f)
    for o,v,s in S:
        if v<=va<v+s:
            p=o+va-v
            for i in range(n):
                print('%x %s'%(va+i*4,one(d[p+i*4:p+i*4+4],va+i*4)))
def refs(T,lo=0):
    for f in ['ext/SLPM_654.45']+sorted(glob.glob('ext/BIN/*.BIN')):
        if 'NFONT' in f:continue
        d,S=load(f);o,v,s=S[0];hi={}
        ws=struct.unpack_from('<%dI'%(min(s,len(d)-o)//4),d,o)
        for i,w in enumerate(ws):
            op=w>>26;rs=w>>21&31;rt=w>>16&31;im=w&0xffff
            if w in T:print(f,'ptr %x'%(v+i*4),'->%x'%w)
            if op==15:hi[rt]=(im<<16,i)
            elif rs in hi and i-hi[rs][1]<60 and(op in(9,13,0x23,0x20,0x24,0x21,0x25,0x37,0x28,0x29,0x2b,0x1e,0x31,0x39,0x3f,0x1f)):
                a=(hi[rs][0]+(im-65536 if im&0x8000 and op!=13 else im))&0xffffffff
                if a in T:print(f,'%x'%(v+i*4),'->%x'%a,'op%x'%op)
if __name__=='__main__':
    if sys.argv[1]=='ref':refs({int(x,16) for x in sys.argv[2:]})
    else:dis(sys.argv[2],int(sys.argv[3],16),int(sys.argv[4]) if len(sys.argv)>4 else 60)
