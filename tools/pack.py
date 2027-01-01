"""128줄 세로묶음 압축기(원본 해제 함수와 같은 형식)"""
import numpy as np,struct
from numba import njit
@njit(cache=True)
def _enc(a,wide,K):
    H,W=a.shape;mx=19 if wide else 16
    bits=np.zeros(H*W*14+64,np.uint8);nb=0;out=np.zeros(H*W*3,np.uint8);no=0
    cnt=np.zeros(W,np.int64)
    for y in range(H):
        for x in range(W):
            if cnt[x]>0:cnt[x]-=1;continue
            v=a[y,x];best=-1e9;bw=0;bh=0;hm=min(mx,H-y);w=0
            # 너비를 늘리면서 가능한 높이
            while w<mx and x+w<W:
                h=0
                while h<hm and a[y+h,x+w]==v:h+=1
                if h==0:break
                hm=h;w+=1
                new=0
                for k in range(w):
                    new+=hm-cnt[x+k]
                cost=1+8+((2 if w<4 else 6)+(2 if hm<4 else 6) if wide else 8)
                g=new*K-cost
                # 높이를 3으로 줄여 부호를 아끼는 경우
                if g>best:best=g;bw=w;bh=hm
                if wide and hm>3:
                    new=0
                    for k in range(w):
                        new+=3-cnt[x+k]
                    g=new*K-(1+8+(2 if w<4 else 6)+2)
                    if g>best:best=g;bw=w;bh=3
            if best>-K and bw*bh>1:
                bits[nb]=1;nb+=1
                if wide:
                    for n in (bw,bh):
                        if n<4:bits[nb]=n>>1;bits[nb+1]=n&1;nb+=2
                        else:
                            bits[nb]=0;bits[nb+1]=0;m=n-4
                            for s in range(4):bits[nb+2+s]=(m>>(3-s))&1
                            nb+=6
                else:out[no]=((bw&15)<<4)|(bh&15);no+=1
                out[no]=v;no+=1
                for k in range(bw):
                    cnt[x+k]=bh
                cnt[x]-=1
            else:
                bits[nb]=0;nb+=1;out[no]=v;no+=1
    return bits[:nb],out[:no]
def enc(a,flag4):
    """a: 128×64(4비트) 또는 128×128(8비트) 바이트배열"""
    a=np.ascontiguousarray(a);B=None
    for wide,K in ((1,9.0),(1,5.5)):   # 게임이 안 쓰는 짧은 형식(0x40)은 화면이 깨짐
        b,o=_enc(a,wide,K);p=np.packbits(b).tobytes()
        if len(p)>0x1fff:continue
        r=struct.pack('<H',len(p)|(0x4000 if flag4 else 0)|(0x2000 if wide else 0))+p+o.tobytes()
        if B is None or len(r)<len(B):B=r
    return B
