"""홈런 때 나오는 입체 글자(MDL_SUB.ARC의 모델 23개)를 한글로 새로 만듦 → arcout/MDL_SUB.ARC
필요: shapely, mapbox_earcut (PYTHONPATH로 넣어도 됨)"""
import sys,os,struct,math,numpy as np
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from shapely.geometry import Polygon,MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
import mapbox_earcut as ec
SRC='ext/BIN/MDL_SUB.ARC';OUT='arcout/MDL_SUB.ARC';END=0x165ec0
# 표 위치 → (글자, 너비, 높이, 옆으로 옮김, 기울기)   글자 없음=빈 모델.  원래 글자는 뒤에 적음
T=[(0x3244,''),(0x32bc,'홈',7.6,7.4,.3,3),(0x3334,''),(0x33ac,'런',7.6,7.4,-.2,-3),(0x3424,''),        # 〈원문〉
 (0x349c,'끝',6.3,6.8,.9,3),(0x3514,'내',6.2,6.8,2.3,-3),(0x358c,'기',6.0,6.8,3.8,3),(0x3604,''),       # 〈원문〉
 (0x367c,'2',5.2,6.9,2.4,3),(0x36f4,'3',5.2,6.9,2.4,3),(0x376c,'점',6.4,6.9,3.0,-3),(0x37e4,''),         # 2・3 〈원문〉
 (0x385c,'만',6.7,6.7,0,3),(0x38d4,'루',6.7,6.7,0,-3),(0x394c,'역',6.7,6.7,0,3),(0x39c4,'전',6.7,6.7,0,-3),
 (0x3a3c,'타',6.7,6.7,0,3),(0x3ab4,'대',6.7,6.7,0,3),(0x3b2c,'타',6.7,6.7,0,-3),                          # 〈원문〉 〈원문〉 〈원문〉
 (0x3ba4,'선',6.7,6.7,0,3),(0x3c1c,'자',6.7,6.7,0,-3),(0x3c94,'두',6.7,6.7,0,-3)]                        # 〈원문〉 〈원문〉 〈원문〉
F=TTFont('../NanumSquareNeo-eHv.ttf');GS=F.getGlyphSet();CM=F.getBestCmap()
if 'fvar' in F:raise SystemExit('가변 글꼴')
def glyph(c):
    p=DecomposingRecordingPen(GS);GS[CM[ord(c)]].draw(p);R=[];cur=[]
    for op,a in p.value:
        if op=='moveTo':cur=[a[0]]
        elif op=='lineTo':cur.append(a[0])
        elif op=='qCurveTo':
            P=list(a);s=cur[-1];Q=[]
            for i in range(len(P)-1):
                e=P[i+1] if i==len(P)-2 else ((P[i][0]+P[i+1][0])/2,(P[i][1]+P[i+1][1])/2);Q.append((P[i],e))
            for c1,e in Q:
                for t in(.5,1):cur.append(tuple((1-t)**2*s[k]+2*t*(1-t)*c1[k]+t*t*e[k] for k in(0,1)))
                s=e
        elif op=='curveTo':
            s=cur[-1]
            for t in(.25,.5,.75,1):cur.append(tuple((1-t)**3*s[k]+3*t*(1-t)**2*a[0][k]+3*t*t*(1-t)*a[1][k]+t**3*a[2][k] for k in(0,1)))
        elif op in('closePath','endPath'):
            if len(cur)>2:R.append(cur)
    g=Polygon()
    for r in sorted((Polygon(r).buffer(0) for r in R),key=lambda q:-q.area):g=g.symmetric_difference(r)
    return g
cr=lambda a,b:float(a[0]*b[1]-a[1]*b[0])
def polys(g):return [q for q in (g.geoms if hasattr(g,'geoms') else [g]) if q.area>.02]
def earcut(q):
    rs=[np.array(q.exterior.coords[:-1])]+[np.array(i.coords[:-1]) for i in q.interiors];v=np.concatenate(rs).astype('f4');e=np.cumsum([len(r) for r in rs]).astype('u4')
    t=ec.triangulate_float32(v,e).reshape(-1,3);return v,t
def face(q,z,nz,uv):
    """평면 → 띠들(두 삼각형씩 묶음)"""
    v,t=earcut(q);T=[]
    for a,b,c in t:
        s=cr(v[b]-v[a],v[c]-v[a])
        if abs(s)<1e-6:continue
        T.append((a,b,c) if s>0 else (a,c,b))                 # 반시계
    S=[];used=[0]*len(T);ed={}
    for i,x in enumerate(T):
        for k in range(3):ed[x[k],x[(k+1)%3]]=(i,x[(k+2)%3])
    for i,x in enumerate(T):
        if used[i]:continue
        used[i]=1;st=list(x)
        # 뒤로 이어 붙이기: 띠 v0 v1 v2 v3… , k번째 삼각형 (k,k+1,k+2)
        for k in range(1,14):
            a,b=st[-2],st[-1];h=ed.get((b,a) if k%2 else (a,b))
            if k%2:h=ed.get((b,a)) or None;h=h if h else None
            cand=[ed.get((a,b)),ed.get((b,a))];n=None
            for h in cand:
                if h and not used[h[0]]:n=h;break
            if not n:break
            used[n[0]]=1;st.append(n[1])
        S.append(st)
    R=[]
    for st in S:
        p=v[st];s=cr(p[1]-p[0],p[2]-p[0])*nz            # 첫 삼각형: 앞에서 볼 때 시계 방향이어야 함(깃발 +1)
        if s>0:
            if len(st)==3:p=p[[1,0,2]]
            else:p=np.concatenate([p[:1],p])                 # 겹친 점 하나로 순서를 바꿈
        R.append(rec([(x,y,z) for x,y in p],[(0,0,nz)]*len(p),uv))
    return R
def rec(P,N,uv):
    a=np.zeros((len(P),3,4),'<f4')
    for i,(p,n) in enumerate(zip(P,N)):a[i,0,:3]=n;a[i,0,3]=0 if i<2 else (1 if i%2==0 else -1);a[i,1,:3]=p;a[i,2,:2]=uv(p)
    return a
def side(q,z0,z1,uv):
    R=[]
    for r in [q.exterior]+list(q.interiors):
        c=np.array(r.coords)
        if not r.is_ccw:c=c[::-1]
        if r is not q.exterior:c=c[::-1]                      # 구멍은 시계 방향 → 바깥 법선이 구멍 안쪽을 향함
        P=[];N=[];last=None
        def end():
            if P:R.append(rec(P[:],N[:],uv));P.clear();N.clear()
        for a,b in zip(c,c[1:]):                              # 부드럽게 꺾이는 옆면은 한 띠로 이음
            d=b-a;l=math.hypot(*d)
            if l<1e-4:continue
            n=np.array([d[1]/l,-d[0]/l,0])
            if last is None or n@last<.8 or len(P)>20:end();P+=[(*a,z0),(*a,z1)];N+=[n,n]
            P+=[(*b,z0),(*b,z1)];N+=[n,n];last=n
        end()
    return R
RED=lambda p:(.7,.115);DARK=lambda p:(.96,.1);SIDE=lambda p:(.915,.1)
def build(c,w,h,dx,rot,OW=.36):
    g=glyph(c);x0,y0,x1,y1=g.bounds;W,H=w-2*OW,h-2*OW
    g=affinity.translate(g,-(x0+x1)/2,-(y0+y1)/2);g=affinity.scale(g,W/(x1-x0),H/(y1-y0),origin=(0,0));g=affinity.rotate(g,rot,origin=(0,0)).simplify(.05)
    o=unary_union(g.buffer(OW,join_style=2,mitre_limit=1.6)).simplify(.06)
    o=unary_union([Polygon(q.exterior,[i for i in q.interiors if Polygon(i).area>.25]) for q in polys(o)])
    g=affinity.translate(g,dx,0);o=affinity.translate(o,dx,0);x0,y0,x1,y1=g.bounds
    grad=lambda p:(.03+.4*(p[0]-x0)/(x1-x0),.08+.92*(y1-p[1])/(y1-y0))
    R=[]
    for q in polys(o):R+=face(q,0,1,RED)+face(q,-.5,-1,DARK)+side(q,-.5,0,DARK)
    for q in polys(g):R+=face(q,.5,1,grad)+side(q,0,.5,SIDE)
    return R
def pack(R,head):
    """띠들 → DMA 자료(원본과 같은 VIF 모양)"""
    B=[];cur=[];n=2
    for r in R:
        k=1+3*len(r)
        if n+k>78:B.append(cur);cur=[];n=0
        cur.append(r);n+=k
    B.append(cur);o=b''
    for i,L in enumerate(B):
        q=(head if i==0 else b'')
        for j,r in enumerate(L):q+=struct.pack('<4I',len(r)|(0x8000 if j==len(L)-1 else 0),3,1,0x5c)+r.astype('<f4').tobytes()
        o+=struct.pack('<I',0x6c008000|len(q)//16<<16)+q+struct.pack('<I',0x17000000)
    o+=struct.pack('<I',0x10000000);o=b'\0'*8+o;o+=b'\0'*(-len(o)%16)
    return struct.pack('<I',0x10000000|len(o)//16-(0))[:0]+o
def main():
    d=bytearray(open(SRC,'rb').read());P=[struct.unpack_from('<I',d,t[0]) [0]&0x7fffffff for t in T]
    assert P==sorted(P);tail=None;p=P[0];head=bytes(d[P[0]+12:P[0]+44]);q=struct.unpack_from('<I',d,P[0])[0]&0xffff;e=P[0]+16+q*16;tail=bytes(d[e:e+16]);assert tail[:4]==b'\0\0\0\x60',tail.hex()
    L=[]
    for t in T:
        R=build(*t[1:]) if t[1] else [rec([(0,0,0)]*3,[(0,0,1)]*3,RED)]
        b=pack(R,head)                                        # 앞 8바이트는 DMA 머리 자리, 그 뒤가 VIF
        b=struct.pack('<IIII',0x10000000|(len(b)//16-1),0,struct.unpack_from('<I',b,8)[0],struct.unpack_from('<I',b,12)[0])+b[16:]
        L.append((t,b+tail+b'\0'*48,sum(len(r)-2 for r in R)))
    d[P[0]:END-0x100]=b'\0'*(END-0x100-P[0])
    for (t,b,n),o in zip(L,P):
        struct.pack_into('<I',d,t[0],p|0x80000000);d[p:p+len(b)]=b;print('%s %x %d바이트 삼각형 %d'%(t[1] or '(빈칸)',p,len(b),n));p=((p+len(b)+255-0x40)&~255)+0x40
    assert p<END-0x100,hex(p);assert len(d)==os.path.getsize(SRC);open(OUT,'wb').write(d);print('끝 %x'%p)
if __name__=='__main__':main()
