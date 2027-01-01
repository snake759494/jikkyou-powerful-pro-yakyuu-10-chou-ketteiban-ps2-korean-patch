"""DVD 이미지(ISO9660) 읽기·쓰기"""
import struct,os,sys,glob
W=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/..');R=os.path.dirname(W)
SRC=R+'/Jikkyou Powerful Pro Yakyuu 10 - Chou Ketteiban - 2003 Memorial (Japan).iso'
OUT=R+'/Jikkyou Powerful Pro Yakyuu 10 - Chou Ketteiban - 2003 Memorial (Korean).iso'
import os
OUT=os.environ.get("KOUT",OUT)
def ls(p=SRC):
    r=[]
    with open(p,'rb') as f:
        def rd(l,n):f.seek(l*2048);return f.read(n)
        v=rd(16,2048)
        def walk(l,s,pre):
            b=rd(l,s);i=0
            while i<len(b):
                n=b[i]
                if not n:i=(i//2048+1)*2048;continue
                a,=struct.unpack_from('<I',b,i+2);z,=struct.unpack_from('<I',b,i+10);nm=b[i+33:i+33+b[i+32]].decode('latin1')
                if nm not in '\0\1':
                    if b[i+25]&2:walk(a,z,pre+nm+'/')
                    else:r.append((pre+nm.split(';')[0],a,z,l,i))
                i+=n
        walk(struct.unpack_from('<I',v,158)[0],struct.unpack_from('<I',v,166)[0],'')
    return r
if __name__=='__main__':
    with open(SRC,'rb') as f:
        for nm,l,s,_,_ in ls():
            if any(nm.startswith(k) for k in sys.argv[1:]):
                p=W+'/ext/'+nm;os.makedirs(os.path.dirname(p),exist_ok=True)
                f.seek(l*2048);open(p,'wb').write(f.read(s))
