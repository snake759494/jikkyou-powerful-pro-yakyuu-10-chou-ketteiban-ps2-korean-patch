"""ARC 그림 파일: 구조 읽기, 압축 풀기/묶기, 그림 조립"""
import struct,sys,os,glob
import numpy as np
W='D:/ps2/실황파워풀프로야구10초결정판2003메모리얼/work'
def load(n):return open('%s/ext/BIN/%s.ARC'%(W,n),'rb').read()
from numba import njit
@njit(cache=True)
def _dec(d,s,p,w,wide):
    bp=s*8;out=np.zeros((128,w),np.uint8);cnt=np.zeros(w,np.int64);val=np.zeros(w,np.uint8);n=len(d)
    for y in range(128):
        for x in range(w):
            if cnt[x]>0:cnt[x]-=1;out[y,x]=val[x];continue
            if p>=n or (bp>>3)>=n:return out,-1,bp
            t=d[bp>>3]>>(7-(bp&7))&1;bp+=1
            if not t:out[y,x]=d[p];p+=1;continue
            if wide:
                R=[0,0]
                for q in range(2):
                    v=0
                    for _ in range(2):v=v*2+(d[bp>>3]>>(7-(bp&7))&1);bp+=1
                    if v==0:
                        for _ in range(4):v=v*2+(d[bp>>3]>>(7-(bp&7))&1);bp+=1
                        v+=4
                    R[q]=v
                a,b=R
            else:
                v=int(d[p]);p+=1;a=v>>4;b=v&15
                if a==0:a=16
                if b==0:b=16
            if p>=n:return out,-1,bp
            c=d[p];p+=1
            for k in range(x,min(x+a,w)):cnt[k]=b;val[k]=c
            cnt[x]-=1;out[y,x]=c
    return out,p,bp
def dec(d,o):
    """압축 그림 한 장 → (바이트배열 128×행바이트, 끝 위치, 깃발)"""
    h=d[o]|d[o+1]<<8;f=h>>8;w=64 if f&0x40 else 128
    if f&0x80:return np.frombuffer(d[o+2:o+2+128*w],'u1').reshape(128,w).copy(),o+2+128*w,f
    b=np.frombuffer(d[o:o+0x6000],'u1');out,p,bp=_dec(b,2,2+(h&0x1fff),w,bool(f&0x20))
    if p<0 or (bp+7)>>3>2+(h&0x1fff):raise ValueError('해제 오류 %x'%o)
    return out,o+p,f
def lists(d):
    """자료부: [('L',위치,[참조…]) | ('S',위치,깃발,[(그림번호,팔레트,x,y,u0,v0,u1,v1)…])]"""
    c,dt=struct.unpack_from('<2I',d,12);o=0x40+c;e=min(len(d),o+dt);R=[]
    while o<e-15:
        w=struct.unpack_from('<4I',d,o)
        if w==(0,0,0,0):o+=16;continue
        if w[0]&1 and w[1:]==(0,0,0) and w[0]>>16!=0x7fff:
            s=o;L=[]
            while o<e-15 and struct.unpack_from('<4I',d,o)[1:]==(0,0,0) and d[o]&1 and d[o+2:o+4]!=b'\xff\x7f':L.append(struct.unpack_from('<I',d,o)[0]);o+=16
            R.append(('L',s,L));continue
        n=d[o]
        P=[struct.unpack_from('<BBhhBBBB',d,o+10+10*i) for i in range(n)] if o+10+10*n<=len(d) else None
        if not n or P is None or any(q[6]<=q[4] or q[7]<=q[5] for q in P if q[6] and q[7]):R.append(('?',o));o+=16;continue
        R.append(('S',o,d[o+1],P,struct.unpack_from('<h',d,o+2)[0]));o+=(10+10*n+15)//16*16
    return R
def fileno(d):return struct.unpack_from('<I',d,4)[0]
B16=[[0,2,8,10],[1,3,9,11],[4,6,12,14],[5,7,13,15],[16,18,24,26],[17,19,25,27],[20,22,28,30],[21,23,29,31]]
B32=[[0,1,4,5,16,17,20,21],[2,3,6,7,18,19,22,23],[8,9,12,13,24,25,28,29],[10,11,14,15,26,27,30,31]]
def rle(d,o):
    n=int.from_bytes(d[o:o+4],'big');t=d[o+4];o+=5;r=bytearray()
    if t==0:return bytes(d[o:o+n]),o+n
    while len(r)<n:
        if t==1:r+=d[o:o+1]*(d[o+1] or 256);o+=2
        else:r+=d[o:o+2]*(d[o+2] or 256);o+=3
    return bytes(r[:n]),o
def ref_no(r):return r>>23
_NO=None
def names():
    '''참조 번호 → ARC 이름'''
    global _NO
    if _NO is None:
        import json;f=W+'/arcno.json'
        if os.path.exists(f):_NO={int(k):v for k,v in json.load(open(f)).items()}
        else:
            import collections;_NO={}
            for p in glob.glob(W+'/ext/BIN/*.ARC'):
                n=os.path.basename(p)[:-4]
                if n.startswith(('MDL','MOT')) or n.startswith('ST_') and n[-2:]!='_J':continue
                d=load(n);C=collections.Counter(ref_no(x) for r in lists(d) if r[0]=='L' for x in r[2])
                if C and not n.startswith('ST_'):_NO[C.most_common(1)[0][0]]=n
            json.dump(_NO,open(f,'w'))
    return _NO
_A={}
def get(n):
    if n not in _A:_A[n]=Arc(n)
    return _A[n]
# 다른 파일의 그림 장을 쓰는 그림(이 파일 목록과는 맞지 않음)
FIX={'MAIN_PRG':[(0xf2d30,0xf2d30,0xefa50)]}
# 이 파일의 그림 장을 빌려 쓰는 다른 파일의 배치: 주인 → [(빌린 파일, 처음, 끝, 주인 목록)]. 가상 위치 0x200000+원래 위치로 주인 쪽에 붙여 함께 다룸
BORROW={'PENNANT':[('PENA_SUB',0x1b80f0,0x1b8d80,0x124de0)]}
DROP={}
for _v in BORROW.values():
    for _f,_a,_b,_ in _v:DROP.setdefault(_f,[]).append((_a,_b))
def borfile(n):return W+'/arcout/%s.bor'%n
PAL={'REC_ROOM':[(0xf6910,0xf6910,0xf7c40),(0xf73e0,0xf74d0,0xf7c40),(0xf8750,0xf8aa0,0xfb9a0),(0xf8bb0,0xf9e30,0xfa540),(0xfbaa0,0xfbfa0,0xff430)]}
class Arc:
    def __init__(s,n,d=None):s.n=n;s.d=d if d is not None else load(n);s.R=lists(s.d);s.tc={};s.cc={};_A.setdefault(n,s);s.groups();s.base=len(s.d);s.borrow(d is not None)
    def borrow(s,packed):
        if s.n not in BORROW:return
        import pickle
        q={}
        if packed and os.path.exists(borfile(s.n)):q=pickle.load(open(borfile(s.n),'rb'))
        d=bytearray(s.d)
        for f,a,b,l in BORROW[s.n]:
            e=load(f);L=next(r for r in s.R if r[0]=='L' and r[1]==l);k=next(v[1] for v in s.G.values() if v[0][1]==l)
            for r in lists(e):
                if r[0]!='S' or not a<=r[1]<=b:continue
                o=0x200000+r[1];z=10+10*len(r[3]);t=q.get((f,r[1]),bytes(e[r[1]:r[1]+z]))
                if len(d)<o+z:d+=bytes(o+z-len(d))
                d[o:o+z]=t;s.R.append(('S',o,r[2],[struct.unpack_from('<BBhhBBBB',t,10+10*i) for i in range(len(r[3]))],r[4]));s.G[o]=(L,k)
        s.d=bytes(d)
    def unborrow(s,b):
        '''만든 자료에서 빌린 배치를 떼어 따로 저장'''
        if s.n in BORROW:
            import pickle
            pickle.dump({(f,r[1]-0x200000):bytes(b[r[1]:r[1]+10+10*len(r[3])]) for f,a,e,l in BORROW[s.n] for r in s.R if r[0]=='S' and 0x200000+a<=r[1]<=0x200000+e},open(borfile(s.n),'wb'))
        return bytes(b[:s.base])
    def off(s,ref):return ref&0x7fff00
    def own(s,ref):
        n=names().get(ref_no(ref));return s if n==s.n or n is None else get(n)
    def rtex(s,ref):return s.own(ref).tex(s.off(ref))
    def raw(s,o):
        w,h,_,_,psm=struct.unpack_from('<HHHBB',s.d,o);return w,h,psm
    def tex(s,o):
        """그림 한 장 → 색 번호 배열(값 0~15 또는 0~255), 종류"""
        if o in s.tc:return s.tc[o]
        d=s.d;w,h,psm=s.raw(o)
        if d[o+3]==0 and d[o+1]==0 and w in(16,32,64,128,256,512) and h in(8,16,32,64,128,256,512) and d[o+6]==1 and psm in(0x13,0x14) and d[o+31]==0x50:
            if psm==0x14:b=np.frombuffer(d[o+0x30:o+0x30+w*h//2],'u1').reshape(h,-1);r=np.stack([b&15,b>>4],2).reshape(h,w)
            else:r=np.frombuffer(d[o+0x30:o+0x30+w*h],'u1').reshape(h,w)
            r=(r.copy(),'raw%d'%(4 if psm==0x14 else 8),o+0x30+(w*h//2 if psm==0x14 else w*h))
        elif d[o]==0 and d[o+1]==0:
            z,e=rle(d,o);w,h,_,_,psm=struct.unpack_from('<HHHBB',z);n=w*h//2 if psm==0x14 else w*h
            b=np.frombuffer(z[0x30:0x30+n],'u1').reshape(h,-1)
            r=(np.stack([b&15,b>>4],2).reshape(h,w),'rle4',e) if psm==0x14 else (b.copy(),'rle8',e)
        else:
            b,e,f=dec(d,o)
            if f&0x40:r=(np.stack([b&15,b>>4],2).reshape(128,128),'c4',e)
            else:r=(b,'c8',e)
        s.tc[o]=r;return r
    def clut(s,o):
        """팔레트 그림 → 묶음 목록 [256×4 RGBA]"""
        key=o
        if o in s.cc:return s.cc[o]
        d=s.d
        if d[o]==0 and d[o+1]==0:d=rle(d,o)[0];o=0
        w,h,_,_,psm=struct.unpack_from('<HHHBB',d,o)
        if psm==2:
            v=np.frombuffer(d[o+0x30:o+0x30+w*h*2],'<u2').reshape(h,w).astype(int)
            px=np.stack([(v&31)*255//31,(v>>5&31)*255//31,(v>>10&31)*255//31,(1-(v>>15))*255],2);T=B16;bw,bh=16,8
        elif psm==0:
            px=np.frombuffer(d[o+0x30:o+0x30+w*h*4],'u1').reshape(h,w,4).astype(int);px=np.dstack([px[...,:3],np.minimum(px[...,3:]*2,255)]);T=B32;bw,bh=8,8
        else:raise ValueError('팔레트 아님 %x psm %x'%(o,psm))
        M=np.zeros((64*4096//(bw*bh)//8,bh,bw,4),int)
        for y in range(0,h,bh):
            for x in range(0,w,bw):
                pg=0;b=T[y//bh%len(T)][x//bw%len(T[0])]+32*(x//64+ (y//(len(T)*bh)))
                if b<len(M):M[b]=px[y:y+bh,x:x+bw]
        n=2 if psm==2 else 4;P=[]
        e=np.arange(256);ex=(e&7)+(e>>4&1)*8;ey=(e>>3&1)+(e>>5)*2
        for k in range(0,len(M),n):
            g=np.zeros((16,16,4),int)
            if psm==2:g[:8]=M[k];g[8:]=M[k+1]
            else:g[:8,:8]=M[k];g[:8,8:]=M[k+1];g[8:,:8]=M[k+2];g[8:,8:]=M[k+3]
            P.append(g[ey,ex])
        s.cc[key]=P;return P
    def groups(s):
        """그림마다 그림목록·팔레트목록 짝짓기"""
        s.G={};pend=[];lastl=None;R=s.R;own=s.d
        def istex(L):
            return any(s.kind(r)=='t' for r in L)
        for i,r in enumerate(R):
            if r[0]=='S':pend.append(r)
            elif r[0]=='L':
                if istex(r[2]):
                    for p in pend:s.G[p[1]]=(r,lastl)
                    if pend:pend=[]
                else:lastl=r
        if pend:                             # 목록이 그림보다 앞에 있는 묶음(10편): 그 그림들보다 앞의 그림 목록
            for p in pend:
                L=None;c=None
                for r in R:
                    if r[1]>=p[1]:break
                    if r[0]=='L':
                        if istex(r[2]):L=(r,c)
                        else:c=r
                if L and s.n in('PN_AUTOS','SCS_AUTO'):s.G[p[1]]=L
        s.regroup()
    def regroup(s):
        """그림번호가 목록을 벗어나는 그림은 이웃 목록(뒤의 다음 목록, 앞 목록)과 짝지음. 잘못 짝지은 구간의 그림도 함께"""
        Q=[];lastl=None;run=[]                # (목록, 팔레트, 바로 앞에 그림이 있는가)
        seq=[]
        for r in s.R:
            if r[0]=='S':
                if seq and seq[-1][0]=='S':seq[-1][1].append(r)
                else:seq.append(('S',[r]))
            elif r[0]=='L':
                if any(s.kind(x)=='t' for x in r[2]):seq.append(('T',r,lastl))
                else:lastl=r
        ok=lambda r,L:all((p[0]&63)<len(L[2]) and s.kind(L[2][p[0]&63])=='t' for p in r[3] if p[6]>p[4] and p[7]>p[5])
        for k,q in enumerate(seq):
            if q[0]!='S':continue
            bad=[r for r in q[1] if r[1] in s.G and not ok(r,s.G[r[1]][0])]
            if not bad:continue
            c=[]
            for j in range(k+1,len(seq)):
                if seq[j][0]=='S':break
                c.append(seq[j][1:])
            for j in range(k-1,-1,-1):
                if seq[j][0]=='S':
                    if j!=k-1:break
                    continue
                c.append(seq[j][1:])
            c=c[1:]
            for L,l in c:
                if all(ok(r,L) for r in bad):
                    i=[q[1].index(r) for r in bad]
                    for r in q[1][min(i) if min(i)>3 else 0:max(i)+1]:
                        if ok(r,L):s.G[r[1]]=(L,l)
                    break
        s.PO={}
        for a,b,c,*e in PAL.get(s.n,()):
            l=next(r for r in s.R if r[0]=='L' and r[1]==c) if c<1<<24 else ['L',-c,[c]]   # 큰 수는 다른 ARC 색표를 바로 가리킴
            for o in s.G:
                if a<=o<=b:
                    s.G[o]=(s.G[o][0],l)
                    if e:s.PO[o]=e[0]
        for a,b,c in FIX.get(s.n,()):
            l=next(r for r in s.R if r[0]=='L' and r[1]==c);k=next(v[1] for v in s.G.values() if v[0] is l)
            for r in s.R:
                if r[0]=='S' and a<=r[1]<=b:s.G[r[1]]=(l,k)
        for a,b in DROP.get(s.n,()):
            for o in [o for o in s.G if a<=o<=b]:del s.G[o]
    def kind(s,ref):
        s=s.own(ref);o=s.off(ref)
        if o+48>len(s.d):return 'x'
        d=s.d
        if d[o]==0 and d[o+1]==0:
            if d[o+4]>2 or not 0x400<=int.from_bytes(d[o:o+4],'big')<0x20040:return 'x'
            d=rle(d[:o+0x9000],o)[0] if 0 else rle(d,o)[0];o=0
        w,h,_,_,psm=struct.unpack_from('<HHHBB',d,o)
        return 'c' if psm in(0,2) and d[o+31]==0x50 and w<=128 and d[o+6]==1 else 't'
    def img(s,sp,clut=None):
        """그림 조립 → RGBA 배열, 원점"""
        L,l=s.G[sp[1]];P=[q for q in sp[3] if q[6]!=q[4] and q[7]!=q[5]]
        if not P:return None
        l=clut or l;pal=s.own(l[2][0]).clut(s.off(l[2][0])) if l else None
        x0=min(q[3] for q in P);y0=min(q[2] for q in P);x1=max(q[3]+q[7]-q[5] for q in P);y1=max(q[2]+q[6]-q[4] for q in P)
        a=np.zeros((y1-y0,x1-x0,4),'u1')
        for t,c,y,x,v0,u0,v1,u1 in P:
            k=t&63
            if k>=len(L[2]) or s.kind(L[2][k])!='t':continue
            T,ty,_=s.rtex(L[2][k]);z=T[v0:v1,u0:u1]
            if z.shape!=(v1-v0,u1-u0):continue
            if t&0x80:z=z[:,::-1]
            if t&0x40:z=z[::-1]
            hi=(c>>4)+s.PO.get(sp[1],0) if not sp[2]&0x80 else 0
            if pal is None or hi>=len(pal):C=np.dstack([z*16]*3+[np.where(z>0,255,0).astype('u1')])
            elif ty[-1]=='4':C=pal[hi][z.astype(int)+16*(c&15)]
            else:C=pal[hi][z]
            if not C[...,3].any() and z.any():C=np.dstack([z*(16 if ty[-1]=='4' else 1)]*3+[np.where(z>0,255,0).astype('u1')])   # 팔레트가 비어 있으면(실행 중 결정) 번호별 회색
            b=a[y-y0:y-y0+z.shape[0],x-x0:x-x0+z.shape[1]];m=C[...,3]>0;b[m]=C[m]
        return a,x0,y0

def bankof(A,r,p):
    """조각 하나의 색표. 이 팔레트로는 글자가 한 덩어리로만 보이면 번호별 가짜 색"""
    L,l=A.G[r[1]];t=p[0]&63
    if not l:                                # 팔레트를 실행 중에 정하는 그림: 번호별 회색, 0 은 투명
        T,ty,_=A.rtex(L[2][t]);n=16 if ty[-1]=='4' else 256;C=np.zeros((n,4),'u1');C[:,:3]=(np.arange(n)*(256//n))[:,None];C[1:,3]=255;return C
    P=A.own(l[2][0]).clut(A.off(l[2][0]));T,ty,_=A.rtex(L[2][t]);hi=(p[1]>>4)+A.PO.get(r[1],0) if not r[2]&0x80 else 0
    if hi>=len(P):hi=0
    C=P[hi][16*(p[1]&15):16*(p[1]&15)+16] if ty[-1]=='4' else P[hi];C=C.copy()
    if ty[-1]=='8' and not C[:,3].any():C=np.dstack([np.arange(256)]*3+[np.where(np.arange(256)>0,255,0)])[0].astype('u1');return C
    if ty[-1]=='4' and not C[np.unique(T[p[4]:p[6],p[5]:p[7]]),3].any():C=np.dstack([np.arange(16)*16]*3+[np.where(np.arange(16)>0,255,0)])[0].astype('u1');return C
    if ty[-1]=='4':
        u,c=np.unique(T[p[4]:p[6],p[5]:p[7]],return_counts=True);q=u[(C[u,3]>0)]
        if len(q)>=4 and len(np.unique(C[q,:3]//24,axis=0))<=1:
            for i in range(16):
                if C[i,3]:C[i,:3]=(i*16,i*16,255-i*8)
    return C
