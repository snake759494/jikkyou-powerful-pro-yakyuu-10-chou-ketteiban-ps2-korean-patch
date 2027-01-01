"""ELF 안의 압축 글꼴. 표: u16 0, u16 개수, u32 오프셋*개수, 데이터"""
import struct,sys,numpy as np
BASES={'main':0xf3670,'sub':0x1ab380}
def table(d,b):
    n=struct.unpack_from('<H',d,b+2)[0];return n,struct.unpack_from('<%dI'%n,d,b+4),b+4+4*n
def dec(d,p):
    """→ (28,11) 바이트 배열, 쓴 길이"""
    n=d[p];bits=d[p+1:p+1+n];q=p+1+n;bp=0
    def bit():
        nonlocal bp
        v=bits[bp>>3]>>(7-(bp&7))&1;bp+=1;return v
    def num():
        v=bit()*2+bit()
        if v==0:v=4+bit()*8+bit()*4+bit()*2+bit()
        return v
    c=[0]*11;v=[0]*11;o=np.zeros((28,11),np.uint8)
    for y in range(28):
        for x in range(11):
            if c[x]==0:
                if bit():
                    w=num();h=num();b=d[q];q+=1
                    for i in range(x,min(11,x+w)):c[i]=h;v[i]=b
                else:o[y,x]=d[q];q+=1;continue
            c[x]-=1;o[y,x]=v[x]
    return o,q-p
def enc(a):
    """탐욕법 압축"""
    a=[[int(v) for v in r] for r in a];cov=[[0]*11 for _ in range(28)];B=[];D=[]
    def num(n):
        if n<4:B.extend((n>>1,n&1))
        else:
            n-=4;B.extend((0,0,n>>3&1,n>>2&1,n>>1&1,n&1))
    for y in range(28):
        for x in range(11):
            if cov[y][x]:continue
            v=a[y][x];best=(1,1,1,0)
            # 이미 덮인 열에 걸치면 그 열의 남은 값이 덮어써지므로 덮이지 않은 열만 쓴다
            mh=19
            for w in range(1,12-x):
                if cov[y][x+w-1] or a[y][x+w-1]!=v:break
                h=0
                while h<mh and y+h<28 and a[y+h][x+w-1]==v:h+=1
                mh=h;hh=min(h,19)
                g=w*hh*9-(1+(2 if w<4 else 6)+(2 if hh<4 else 6)+8)
                if g>best[3]:best=(w,hh,w*hh,g)
            w,h,ar,g=best
            if ar==1:B.append(0);D.append(v);continue
            B.append(1);num(w);num(h);D.append(v)
            for j in range(h):
                for i in range(w):cov[y+j][x+i]=1
    while len(B)%8:B.append(0)
    bb=bytes(int(''.join(map(str,B[i:i+8])),2) for i in range(0,len(B),8));assert len(bb)<256
    return bytes([len(bb)])+bb+bytes(D)
def pix(o):return np.stack([o&15,o>>4],2).reshape(28,22)
def pack(p):return (p[:,0::2]|p[:,1::2]<<4).astype(np.uint8)
def sheet(G,cols,out,gap=1):
    from PIL import Image
    r=-(-len(G)//cols);im=np.zeros((r*(28+gap),cols*(22+gap)),np.uint8)
    for i,g in enumerate(G):y,x=i//cols*(28+gap),i%cols*(22+gap);im[y:y+28,x:x+22]=g*17
    Image.fromarray(im).save(out)
if __name__=='__main__':
    import disc;W=disc.W
    d=open(W+'/ext/SLPM_622.74','rb').read()
    for k,b in BASES.items():
        n,t,p=table(d,b);G=[];e=0;o0=0
        for i in range(n):
            o,l=dec(d,p+t[i]);G.append(pix(o))
            if i%40==0:
                z=enc(o);e+=len(z);o0+=l;assert (dec(z,0)[0]==o).all()
        print(k,n,'원본',o0,'재압축',e,'끝',hex(p+t[-1]+l));np.save(W+'/font_%s.npy'%k,np.array(G))
        for s in range(0,n,1504):sheet(G[s:s+1504],47,W+'/shots/f_%s%d.png'%(k,s))
