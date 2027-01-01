"""원본 글자 그림의 색·테두리·그림자·크기를 배워 한글로 다시 그리기 (RGBA 배열 단위)"""
import numpy as np,cv2,os
from scipy import ndimage as nd
from PIL import Image,ImageDraw,ImageFont
F='D:/ps2/실황파워풀프로야구10초결정판2003메모리얼/'
FONTS=[F+'NanumSquareNeo-%s.ttf'%x for x in('bRg','cBd','dEb','eHv')]
_f={}
def font(i,s):
    if (i,s) not in _f:_f[i,s]=ImageFont.truetype(FONTS[i],s)
    return _f[i,s]
SS=8
def glyphs(text,i,h):
    """한 줄을 높이 h(한글 글자 높이)로 SS배 크게 그린 농도"""
    f=font(i,int(round(h*SS*1.07)));l=f.getlength(text)
    im=Image.new('L',(int(l)+40,int(h*SS*2)+40));ImageDraw.Draw(im).text((20,20),text,font=f,fill=255);a=np.asarray(im)
    r=np.asarray(ref(i,int(round(h*SS*1.07))));y0,y1=r
    x=np.where(a.any(0))[0]
    if not len(x):return np.zeros((int(h*SS),SS*2),'u1')
    top=min(20+y0,np.where(a.any(1))[0][0]);bot=max(20+y1,np.where(a.any(1))[0][-1]+1)
    return a[20+y0:20+y1,x[0]:x[-1]+1] if bot<=20+y1+h*SS*.04 else a[20+y0:min(bot,20+y1+int(h*SS*.12)),x[0]:x[-1]+1]
_r={}
def ref(i,s):
    if (i,s) not in _r:
        im=Image.new('L',(s*3,s*2+40));ImageDraw.Draw(im).text((0,0),'한홈글',font=font(i,s),fill=255);y=np.where(np.asarray(im).any(1))[0];_r[i,s]=(y[0],y[-1]+1)
    return _r[i,s]
_g={}
def pixel(text,h,w):
    """아주 작은 글자는 갈무리체를 제 크기 그대로"""
    for n,z in((11,12),(9,10),(7,8)):
        if n>h+1:continue
        if n not in _g:_g[n]=ImageFont.truetype(F+'Galmuri%d.ttf'%n,z)
        im=Image.new('1',(z*len(text)+8,24));ImageDraw.Draw(im).text((2,4),text,font=_g[n],fill=1);a=np.asarray(im)
        x=np.where(a.any(0))[0];y=np.where(a.any(1))[0]
        if x[-1]-x[0]+1<=max(w,n-1):
            b=a[y[0]:y[-1]+1,x[0]:x[-1]+1].astype(float);t=(h-b.shape[0])//2
            return np.pad(b,((max(t,0),0),(0,0)))
def line(text,i,h,w):
    """높이 h, 너비 최대 w 로 맞춘 농도(0~1) 배열"""
    if h<=12 and len(text)<=2 and all('가'<=c<='힣' for c in text):
        b=pixel(text,h,w)
        if b is not None:return b
    g=glyphs(text,i,h);W=g.shape[1]/SS
    nw=int(min(W,w)*SS);nw=max(SS,nw//SS*SS)
    H=int(np.ceil(g.shape[0]/SS))*SS;b=np.zeros((H,g.shape[1]),'u1');b[:g.shape[0]]=g
    g=cv2.resize(b,(nw,H),interpolation=cv2.INTER_AREA)
    return g.reshape(H//SS,SS,nw//SS,SS).mean((1,3))/255
def thick(m):
    m=m.astype(bool)
    if not m.any():return 0
    p=(m&~nd.binary_erosion(m)).sum();return 2*m.sum()/max(p,1)
def keyof(O):
    v=O.astype(np.int64);return np.where(v[...,3]>0,v[...,0]<<16|v[...,1]<<8|v[...,2],-1)
def colmode(O):
    """똑같은 세로줄이 가장 많은 것 → (그 줄들의 x 목록)"""
    k=keyof(O);d={}
    for x in range(k.shape[1]):d.setdefault(k[:,x].tobytes(),[]).append(x)
    return max(d.values(),key=len)
def panel(O,ins=(0,1,2,3,4,5,7,9,12,16,20,26)):
    """줄마다 거의 한 색인 바탕 → (바탕 세로줄 목록, 줄마다 색)"""
    h,w=O.shape[:2];V=O.astype(int);V[...,3]=(V[...,3]>0)*255;best=None
    cm=colmode(O)
    P=[np.median(np.concatenate([V[:,i:i+2],V[:,w-i-2:w-i]],1),axis=1) for i in ins if i<w//3]+[V[:,i] for i in ins if i<w//3]+[V[:,w-1-i] for i in ins if i<w//3]
    if len(cm)>=2:P.append(V[:,cm[0]])
    mid=slice(h//6,h-h//6)
    for p in P:
        if (p[mid,3]<200).any():continue
        d=np.abs(V-p[:,None]).sum(2);ok=(d<40)[mid].mean(0)>=.97;n=ok.sum()
        if best is None or n>best[0]:best=(n,ok,p)
    if best is None or best[0]<max(3,w*.05):     # 세로로 가장 매끈한 줄을 바탕으로
        tv=np.abs(np.diff(V[mid],axis=0)).sum((0,2))+(V[mid][...,3]<200).any(0)*99999;p=V[:,tv.argmin()]
        if tv.min()<99999:
            d=np.abs(V-p[:,None]).sum(2);ok=(d<40)[mid].mean(0)>=.97
            if best is None or ok.sum()>=best[0]*.5:best=(ok.sum(),ok,p)
    if best is None:return None
    c=np.where(best[1])[0]
    if len(c)<2:return c,best[2].astype('u1')
    return c,np.median(V[:,c],axis=1).astype('u1')
def bgof(O,ref=None,thr=None):
    """칸 안의 바탕(투명 또는 줄마다 한 색) 짐작 → 같은 크기 RGBA"""
    h,w=O.shape[:2];t=O[...,3]==0
    ring=np.concatenate([t[0],t[-1],t[:,0],t[:,-1]]).mean()
    if t.mean()>.03 and ring>.62:return np.zeros_like(O)
    c=colmode(O);q=O[:,c[0],3]>0
    if len(c)>=2 and not q.any() or t.mean()>.10 and t[[0,-1]].mean()>.3:return np.zeros_like(O)
    p=panel(O) if ref is None else (np.array([ref]),O[:,ref])
    if p is None:return np.zeros_like(O)
    c,P=p;d=np.abs(O.astype(int)-P[:,None])[...,:3].sum(2)
    v,_=cv2.threshold(np.minimum(d,255).astype('u1'),0,255,cv2.THRESH_OTSU);
    if thr is None and len(c)>=max(4,w*.08):thr=max(14,min(110,float(np.percentile(d[:,c],98))*1.4))
    M=d>(thr or min(max(v,14),110))
    e=np.pad(M,1);e=nd.binary_fill_holes(e)[1:-1,1:-1]
    if e.mean()<.85:M=e
    if len(c):M[:,c[(~M[:,c]).mean(0)>=.97]]=False
    M=nd.binary_dilation(M,np.ones((3,3)));B=O.copy()
    for y in range(h):
        g=np.where(~M[y])[0];z=np.where(M[y])[0]
        if not len(z):continue
        if len(g)<2:B[y]=P[y];continue
        for k in range(3):B[y,z,k]=np.interp(z,g,O[y,g,k])
        B[y,z,3]=O[y,g[0],3]
    return B
def label(P):
    """색을 2~4무리로 → 무리 번호"""
    X=P[:,:3].astype(np.float32);u=np.unique(X,axis=0);best=None
    n=min(4,len(u))
    if n<2:return np.zeros(len(X),int),X[:1]
    cv2.setRNGSeed(1);_,l,c=cv2.kmeans(X,n,None,(3,30,.5),3,cv2.KMEANS_PP_CENTERS);return l[:,0],c
def learn(O,B,fillrgb=None):
    """글자 채움 모양과 '채움에서 떨어진 만큼 → 색' 표"""
    M=(np.abs(O.astype(int)-B).sum(2)>12)&((O[...,3]>0)|(B[...,3]>0))
    if not M.any():return None
    if fillrgb=='dark':
        lu=O[...,:3].astype(int)@np.array([3,6,1]);v=lu[M&(O[...,3]>0)];lo=np.percentile(v,3);hi=np.percentile(v,97);f=M&(O[...,3]>0)&(lu<lo+(hi-lo)*.38);l,n=nd.label(f,np.ones((3,3)));z=nd.sum(f,l,range(1,n+1)) if n else []
        for i,q in enumerate(z):
            if q<5:f[l==i+1]=False
        return M,f
    if fillrgb is not None and len(fillrgb)>1:
        P=O[...,:3].astype(float);bd=np.full(M.shape,1e9)
        for a,b in zip(fillrgb,fillrgb[1:]):
            a=np.array(a,float);b=np.array(b,float);v=b-a;t=np.clip(((P-a)@v)/max(v@v,1),0,1);bd=np.minimum(bd,np.sqrt(((P-a-t[...,None]*v)**2).sum(2)))
        f=M&(bd<46)&(O[...,3]>0);l,n=nd.label(f);z=nd.sum(f,l,range(1,n+1)) if n else []
        for i,q in enumerate(z):
            if q<4:f[l==i+1]=False
        return M,f
    if fillrgb is not None:fillrgb=fillrgb[0]
    if fillrgb is None:      # 테두리 없이 줄마다 색만 바뀌는 글자
        n=t=0
        for y in np.where(M.any(1))[0]:
            q=O[y][M[y]][:,:3].astype(int);m=np.median(q,axis=0);n+=(np.abs(q-m).sum(1)<75).sum();t+=len(q)
        if n>=t*.80:return M,M.copy()
    ys,xs=np.where(M);l,c=label(O[ys,xs]);L=-np.ones(M.shape,int);L[ys,xs]=l
    out=nd.binary_dilation(~M,np.ones((3,3)),border_value=1);sc=[]
    for k in range(len(c)):
        m=L==k;n=m.sum()
        if fillrgb is not None:sc.append(-np.abs(c[k]-np.array(fillrgb)).sum());continue
        sc.append(-9 if n<M.sum()*.07 else -(m&out).sum()/n)
    if fillrgb is None:
        dp=nd.distance_transform_edt(np.pad(M,1))[1:-1,1:-1];dm=max(dp[M].mean(),.1)
        sc=[-9 if q<=-9 else q*2+dp[L==j].mean()/dm for j,q in enumerate(sc)];sadj=[(( L==j)&out).sum()/max((L==j).sum(),1) for j in range(len(c))]
    k=int(np.argmax(sc));fill=L==k
    # 같은 채움의 다른 명암(세로 번짐)도 채움으로: 테두리에 닿지 않는 무리
    if fillrgb is None:
        for j in range(len(c)):
            if j!=k and sadj[j]<.10 and sc[j]>-9 and np.abs(c[j]-c[k]).sum()<330 and sadj[k]<.10:
                # 바깥 무리와의 거리보다 채움과 가까울 때만
                o=int(np.argmax(sadj))
                if np.abs(c[j]-c[k]).sum()<np.abs(c[j]-c[o]).sum()*.8:fill|=L==j
    return M,fill
def rows(fill,n=None):
    """줄 나누기 → [(y0,y1,x0,x1)]"""
    p=fill.any(1);R=[];y=0
    while y<len(p):
        if p[y]:
            s=y
            while y<len(p) and p[y]:y+=1
            R.append([s,y])
        else:y+=1
    big=max(b-a for a,b in R)
    while len(R)>1:                       # 떨어진 획 붙이기
        g=[(R[i+1][0]-R[i][1],i) for i in range(len(R)-1) if min(R[i][1]-R[i][0],R[i+1][1]-R[i+1][0])<big*.55 or (n and len(R)>n)]
        if not g or n and len(R)<=n:break
        d,i=min(g)
        if not n and d>4:break
        R[i][1]=R[i+1][1];del R[i+1];big=max(b-a for a,b in R)
    o=[]
    for a,b in R:
        x=np.where(fill[a:b].any(0))[0];o.append((a,b,x[0],x[-1]+1))
    return o
def redraw(O,text,B=None,align='c',fillrgb=None,weight=None,scale=1.0,hh=None,sp=None,cov=None,keep=False):
    """O(RGBA 칸)의 글자를 text 로 바꾼 새 칸"""
    if B is None:B=bgof(O)
    t=learn(O,B,fillrgb)
    if t is None:return O,'글자 못 찾음'
    M,fill=t;H,W=O.shape[:2]
    if not fill.any():return O,'채움 못 찾음'
    if keep:                                 # 테두리는 그대로 두고 채움만 지우고 새로 씀
        z=nd.binary_dilation(fill,np.ones((3,3)))&(O[...,3]>0);e=z&~fill;u,c=np.unique(O[e],axis=0,return_counts=True);oc=u[c.argmax()];B=O.copy();B[z]=oc;M=z
    lines=[x.replace('／','/') for x in text.split('/')];R=rows(fill,len(lines))
    N=B.copy()
    # 색 표: 채움에서의 상대 위치
    iy,ix=nd.distance_transform_edt(~fill,return_distances=False,return_indices=True)
    Y,X=np.mgrid[:H,:W];dy=Y-iy;dx=X-ix;tab={}
    r=7;sel=~fill&(abs(dy)<=r)&(abs(dx)<=r)
    acc={}
    for a,b,y,x in zip(dy[sel],dx[sel],Y[sel],X[sel]):
        acc.setdefault((a,b),[]).append((y,x))
    for k,v in acc.items():
        v=np.array(v);mm=M[v[:,0],v[:,1]]
        if mm.mean()>=.5:
            q=O[v[mm][:,0],v[mm][:,1]];u,c=np.unique(q,axis=0,return_counts=True);tab[k]=u[c.argmax()]
        else:tab[k]=None
    # 외딴 점(옆 글자의 그림자 따위)은 빼고 구멍은 메움
    has=lambda k:k==(0,0) or tab.get(k) is not None
    nb={k:[(k[0]+i,k[1]+j) for i in(-1,0,1) for j in(-1,0,1) if i or j] for k in tab};cn={k:sum(has(q) for q in v) for k,v in nb.items()}
    for k in list(tab):
        if tab[k] is not None and cn[k]<=2:tab[k]=None
    # 채움 색(줄 안의 높이마다)
    nF=np.zeros((H,W));msg=''
    h0=max(b-a for a,b,_,_ in R)
    if len(R)!=len(lines):
        a=min(q[0] for q in R);b=max(q[1] for q in R);x0=min(q[2] for q in R);x1=max(q[3] for q in R);n=len(lines)
        hh=hh or min(h0,max(6,int((b-a-(n-1)*2)/n)));gap=(b-a-n*hh)/(n-1) if n>1 else 0
        R2=[(int(a+i*(hh+gap)),int(a+i*(hh+gap))+hh,x0,x1) for i in range(n)]
        if n==1:R2=[((a+b-hh)//2,(a+b-hh)//2+hh,x0,x1)]
        gR=[(a,b,x0,x1)]*n if len(R)==1 else [R[0]]*n
    else:R2=R;gR=R
    ml=max(0,-min([k[1] for k,v in tab.items() if v is not None] or [0]));mr=max(0,max([k[1] for k,v in tab.items() if v is not None] or [0]))
    mt=max(0,-min([k[0] for k,v in tab.items() if v is not None] or [0]));mb=max(0,max([k[0] for k,v in tab.items() if v is not None] or [0]))
    T=thick(fill);col=np.zeros((H,W,4),'u1');X0=min(q[2] for q in R2);X1=max(q[3] for q in R2)
    for (a,b,x0,x1),(ga,gb,_,_),s in zip(R2,gR,lines):
        if not s.strip():continue
        hx=hh or max(b-a,min(h0,b-a+3)) if len(R)>1 or 1 else b-a
        hx=int(round(hx*scale));a=(a+b-hx)//2;a=max(mt if hx+mt+mb<=H else 0,min(a,H-hx-min(mb,1)));a=max(0,a)
        c0,c1=0,W
        if cov is not None:
            z=cov[a:a+hx].mean(0)>.75;z=nd.binary_closing(np.pad(z,4),np.ones(5))[4:-4];z=np.where(z)[0]
            if len(z):
                g=np.split(z,np.where(np.diff(z)>1)[0]+1);z=max(g,key=len);c0,c1=int(z[0]),int(z[-1])+1
        WW=c1-c0;cw=max(x1-x0,min(WW-ml-mr,(x1-x0)+4));cw=min(cw,WW-ml-mr)
        if weight is None:
            best=None
            for i in range(4):
                g=line(s,i,hx,cw);q=abs(thick(g>.5)-T)
                if best is None or q<best[0]:best=(q,i)
            wi=best[1]
        else:wi=weight
        g=line(s,wi,hx,max(cw,WW-ml-mr));w=g.shape[1]
        if sp:pass
        if align=='l':px=x0
        elif align=='r':px=x1-w
        elif align=='L':px=X0
        else:px=int(round((x0+x1-w)/2))
        px=max(min(px,c1-w-mr),c0+(ml if w+ml+mr<=WW else 0));px=max(0,px);w=min(w,W-px);gh=min(g.shape[0],H-a)
        nF[a:a+gh,px:px+w]=np.maximum(nF[a:a+gh,px:px+w],g[:gh,:w])
        for y in range(a,a+gh):
            yy=int(ga+(y-a+.5)*(gb-ga)/hx);yy=min(max(yy,ga),gb-1)
            for d in (0,1,-1,2,-2,3,-3,4,-4,5,-5,6,-6,8,-8,10,-10,14,-14):
                if 0<=yy+d<H and fill[yy+d].any():
                    q=O[yy+d][fill[yy+d]];u,c=np.unique(q,axis=0,return_counts=True);col[y,:]=np.where((col[y]==0)|(nF[y]>0)[:,None],u[c.argmax()],col[y]);break
    f=nF>.5
    if not f.any():return N,'빈 글자'
    iy,ix=nd.distance_transform_edt(~f,return_distances=False,return_indices=True);dy=Y-iy;dx=X-ix
    for y in range(H):
        for x in range(W):
            if f[y,x]:
                N[y,x]=col[y,x]
                if nF[y,x]<.8:
                    # 가장자리 중간색
                    n=None
                    for k in((0,1),(0,-1),(1,0),(-1,0)):
                        yy,xx=y+k[0],x+k[1]
                        if 0<=yy<H and 0<=xx<W and not f[yy,xx]:n=tab.get(k);n=n if n is not None else B[yy,xx];break
                    if n is not None and n[3]:N[y,x,:3]=(N[y,x,:3]*nF[y,x]+n[:3]*(1-nF[y,x])).astype('u1')
            else:
                k=(dy[y,x],dx[y,x])
                if max(abs(k[0]),abs(k[1]))<=r:
                    q=tab.get(k)
                    if q is None and k not in tab:
                        q=tab.get((int(np.sign(k[0])*min(abs(k[0]),2)),int(np.sign(k[1])*min(abs(k[1]),2)))) if max(abs(k[0]),abs(k[1]))<=3 else None
                    if q is not None:
                        N[y,x]=q
                        if nF[y,x]>.2 and q[3]:N[y,x,:3]=(col[y,x,:3]*nF[y,x]+q[:3]*(1-nF[y,x])).astype('u1') if col[y,x,3] else q[:3]
    return N,msg
def autobox(O):
    """글자가 든 안쪽 칸 찾기 (x,y,w,h)"""
    h,w=O.shape[:2];a=O[...,3]>0
    if np.concatenate([a[0],a[-1],a[:,0],a[:,-1]]).mean()<.35:return 0,0,w,h
    m=a[h//4:h-h//4,w//12:w-w//12]
    if (~m).mean()>.03 or a[:3].any(0).mean()<.6:return 0,0,w,h
    p=panel(O)
    if p is None or len(p[0])<2:return 3,3,w-6,h-6
    c=p[0];x0,x1=c[0],c[-1]+1
    if x1-x0<w*.4:return (0,0,w,h) if w<=h*1.4 else (3,3,w-6,h-6)
    d=np.abs(O.astype(int)-p[1][:,None])[:,x0:x1].sum(2)>40
    # 테두리 줄: 가운데에서 위아래로 가며 바탕과 다른 점이 없는 첫 줄
    r=~d.any(1);y0=0;y1=h
    for y in range(h//2,-1,-1):
        if r[y]:y0=y;break
    for y in range(h//2,h):
        if r[y]:y1=y+1;break
    if y1-y0<h*.4:y0,y1=2,h-2
    return x0,y0,x1-x0,y1-y0

def family(L):
    """같은 모양 단추들(RGBA 목록) → 공통 바탕 (없으면 None)"""
    if len(L)<3:return None
    K=np.stack([keyof(x) for x in L]);h,w=K.shape[1:];B=np.zeros((h,w,4),'u1');ok=np.zeros((h,w),bool);n=len(L)
    for y in range(h):
        for x in range(w):
            u,c=np.unique(K[:,y,x],return_counts=True);i=c.argmax();j=int(np.where(K[:,y,x]==u[i])[0][0]);B[y,x]=L[j][y,x];ok[y,x]=c[i]>=max(3 if n>3 else 2,n*.55)
    for y in range(h):
        g=np.where(ok[y])[0]
        if len(g)<w*.15:continue
        for x in np.where(~ok[y])[0]:B[y,x]=B[y,g[abs(g-x).argmin()]]
    return B

def styled(C,text,B,st):
    """색과 테두리를 직접 정해 그리기. st: f=채움(위-아래 색), o=색+굵기(안쪽부터 여러 번), s=그림자색x,y  h=글자 높이 w=굵기 0~3 g=줄 간격 y=위치 옮김 b=바탕 한 색 a=l/r"""
    H,W=C.shape[:2];X=0;o=[];f=[(255,255,255)];sh=None;h=None;w=1;g=None;yy=0;al='c';tx=0;XX=0
    rgb=lambda s:tuple(int(s[i:i+2],16) for i in(0,2,4))
    for q in st.split(';'):
        k,v=q.split('=')
        if k=='f':f=[rgb(x) for x in v.split('-')]
        elif k=='o':o.append((rgb(v[:6]),float(v[6:] or 1)))
        elif k=='s':x,y=v[6:].split(',');sh=(rgb(v[:6]),int(x),int(y))
        elif k=='h':h=int(v)
        elif k=='w':w=int(v)
        elif k=='g':g=int(v)
        elif k=='y':yy=int(v)
        elif k=='a':al=v
        elif k=='t':tx=int(v)                # 글자만 옆으로 옮김
        elif k=='x':X=int(v)
        elif k=='X':XX=int(v)               # 글 너비를 이만큼까지 늘림(1.4배 한도, 한 줄일 때)
        elif k=='e':
            v,q=v.split(':');x,y_,ew,eh=map(int,q.split(','));Y_,X_=np.mgrid[:H,:W];e=((X_+.5-x-ew/2)/(ew/2))**2+((Y_+.5-y_-eh/2)/(eh/2))**2<=1;B=B.copy();B[e&(C[...,3]>0)]=rgb(v)+(255,)
        elif k=='E':                         # 타원을 새로 그림 E=색:x,y,w,h
            v,q=v.split(':');x,y_,ew,eh=map(float,q.split(','));Y_,X_=np.mgrid[:H,:W];B=B.copy();B[((X_+.5-x-ew/2)/(ew/2))**2+((Y_+.5-y_-eh/2)/(eh/2))**2<=1]=rgb(v)+(255,)
        elif k=='b' and v=='-':B=np.zeros_like(C)
        elif k=='b':B=C.copy();B[B[...,3]>0]=rgb(v)+(255,)
        elif k=='I':                         # I=색-색-…,허용차[,넓힘]: 이 색들(원래 글자·테두리)을 지우고 둘레 그림으로 자연스럽게 메움
            q=v.split(',');mk=np.zeros((H,W),bool)
            for z in q[0].split('-'):mk|=np.abs(C[...,:3].astype(int)-rgb(z)).sum(2)<int(q[1])
            mk&=C[...,3]>0;l_,n_=nd.label(mk,np.ones((3,3)));z_=nd.sum(mk,l_,range(1,n_+1)) if n_ else []
            for i_,a_ in enumerate(z_):
                if a_<6:mk[l_==i_+1]=False
            mk=nd.binary_fill_holes(nd.binary_closing(np.pad(mk,3),np.ones((3,3))))[3:-3,3:-3];mk=nd.binary_dilation(mk,np.ones((3,3)),iterations=int(q[2]) if len(q)>2 else 1)
            B=C.copy();op=C[...,3]>0;z=C[...,:3].copy();ix=nd.distance_transform_edt(~op,return_distances=False,return_indices=True) if op.any() else None
            if ix is not None:z=z[ix[0],ix[1]]
            B[...,:3]=cv2.inpaint(z.copy(),(mk*255).astype('u1'),5,cv2.INPAINT_TELEA);B[~op]=0
        elif k=='K':                         # K=바깥 테두리 색,허용차,그림자 넓힘: 테두리로 둘러싸인 글자 덩어리만 지우고 메움(투명한 곳은 투명하게)
            q=v.split(',');op=C[...,3]>0;mk=(np.abs(C[...,:3].astype(int)-rgb(q[0])).sum(2)<int(q[1]))&op
            l_,n_=nd.label(mk,np.ones((3,3)));z_=nd.sum(mk,l_,range(1,n_+1)) if n_ else []
            for i_,a_ in enumerate(z_):
                if a_<40:mk[l_==i_+1]=False
            mk=nd.binary_fill_holes(mk);mk=nd.binary_dilation(mk,np.ones((3,3)))
            for i_ in range(int(q[2])):mk[1:,1:]|=mk[:-1,:-1]
            ok=op&~mk;z=C[...,:3].copy();ix=nd.distance_transform_edt(~op,return_distances=False,return_indices=True);z=z[ix[0],ix[1]]
            ix=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True);j=~op&~mk;z[j]=C[...,:3][ix[0],ix[1]][j]
            m8=(mk*255).astype('u1');B=C.copy();B[...,:3]=cv2.inpaint(z.copy(),m8,4,cv2.INPAINT_TELEA)
            al_=cv2.inpaint(((op)*255).astype('u1'),m8,4,cv2.INPAINT_TELEA)>127;B[...,3]=np.where(mk,al_*255,C[...,3]);B[B[...,3]==0]=0
    R=0;rr=0
    for q in st.split(';'):
        if q[:2]=='r=':R=float(q[2:])
        elif q[:2]=='n=':rr=int(q[2:])
        elif q[:2]=='i=':                    # 이 색에 가까운 점(원래 글자)을 지우고 가까운 바탕색으로 메움
            v,t_=q[2:].split(',');mk=nd.binary_dilation(np.abs(C[...,:3].astype(int)-rgb(v)).sum(2)<int(t_),iterations=1);ix=nd.distance_transform_edt(mk,return_distances=False,return_indices=True);B=C[ix[0],ix[1]].copy()
    if rr:
        Y_,X_=np.mgrid[:H,:W];dx=np.maximum(0,np.maximum(rr-X_-.5,X_+.5-W+rr));dy=np.maximum(0,np.maximum(rr-Y_-.5,Y_+.5-H+rr));o_=dx*dx+dy*dy>rr*rr;B=B.copy();B[o_]=C[o_]
    L=[x.replace('／','/') for x in text.split('/')];n=len(L);ow=int(np.ceil(sum(x[1] for x in o)));m=ow+1;h=h or (H-2*m)//n-(2 if n>1 else 0);g=g if g is not None else max(1,ow)
    N=B.copy();T=n*h+(n-1)*g;y=(H-T)//2+yy;c=np.zeros((H,W));gr=np.zeros(H)
    for s in L:
        z=line(s,w,h,min(X,max(8,W-2*ow)) if X and W>16 and not tx else X or W-2*m)
        if XX and n==1 and z.shape[1]<XX:z=np.clip(cv2.resize(z.astype('f4'),(min(XX,int(z.shape[1]*1.4)),z.shape[0]),interpolation=cv2.INTER_LINEAR),0,1)
        z=z[:,:W];x=m if al=='l' else W-m-z.shape[1] if al=='r' else (W-z.shape[1])//2;x=max(0,min(W-z.shape[1],x+tx));x=max(ow,min(W-ow-z.shape[1],x)) if not tx and W-2*ow>=z.shape[1] else x;a=max(0,y);e=min(H,y+z.shape[0]);c[a:e,x:x+z.shape[1]]=np.maximum(c[a:e,x:x+z.shape[1]],z[a-y:e-y])
        for r in range(a,min(H,y+h+2)):gr[r]=min(1,max(0,(r-y)/max(1,h-1)))
        y+=h+g
    if R:c=np.clip(nd.rotate(c,R,reshape=False,order=1),0,1)
    F=np.array(f,float);t=gr*(len(f)-1);i=np.minimum(t.astype(int),max(0,len(f)-2));u=(t-i)[:,None];col=F[i]*(1-u)+F[np.minimum(i+1,len(f)-1)]*u
    core=c>.5;d=nd.distance_transform_edt(~core);tot=d<=sum(x[1] for x in o)+.01
    if sh:
        q=np.zeros_like(tot);dx,dy=sh[1:];q[max(0,dy):,max(0,dx):]=tot[:H-max(0,dy),:W-max(0,dx)];N[q]=sh[0]+(255,)
    r=sum(x[1] for x in o)
    for k,wd in reversed(o):N[d<=r+.01]=k+(255,);r-=wd
    for yy in range(H):
        for x in np.where(c[yy]>(.12 if o else .5))[0]:
            v=c[yy,x] if o else 1;q=N[yy,x,:3].astype(float) if N[yy,x,3] else col[yy];N[yy,x,:3]=np.round(col[yy]*v+q*(1-v));N[yy,x,3]=255
    return N,''

def oval(O,x0,x1):
    """타원 단추에서 글자(x0~x1)를 지운 바탕: 테두리는 가장자리 거리별, 안쪽은 세로줄 색을 이어서"""
    a=O[...,3]>0;H,W=a.shape;xs=np.where(a.any(0))[0];cl=np.ones(W,bool);cl[max(0,x0):x1]=False
    # 깨끗한 쪽 가장자리로 타원 맞추기
    X0,X1=xs[0],xs[-1]+1;P=[]
    for x in np.where(a.any(0)&cl)[0]:
        y=np.where(a[:,x])[0]
        if X0+1<x<X1-2:P+=[(x+.5,y[0]),(x+.5,y[-1]+1)]
    P=np.array(P,float);cx=(X0+X1)/2;rx=(X1-X0)/2;cy=np.median(P[:,1].reshape(-1,2).mean(1));k=1-((P[:,0]-cx)/rx)**2;ry=np.median(np.abs(P[:,1]-cy)/np.sqrt(np.maximum(k,.02)))
    Y,X=np.mgrid[:H,:W];m=((X+.5-cx)/rx)**2+((Y+.5-cy)/ry)**2<=1.0;D=nd.distance_transform_edt(np.pad(m,1))[1:-1,1:-1];B=np.zeros_like(O);C=np.zeros((W,3));ok=[]
    c2=cl[None]&m&a
    for x in np.where(cl)[0]:
        z=O[(D[:,x]>8),x,:3]
        if len(z)>=2:C[x]=np.median(z,axis=0);ok.append(x)
    if len(ok)<2:return None
    for i in range(3):C[:,i]=np.interp(np.arange(W),ok,C[ok,i])
    B[m,:3]=np.round(C[X[m]]).astype('u1');B[m,3]=255
    for d in range(1,9):
        r=(D>d-.5)&(D<=d+.5);z=O[r&c2]
        if len(z)>=4:B[r]=np.median(z,axis=0).astype('u1')
    keep=cl[None]&a;B[keep]=O[keep];B[(~a)&cl[None]]=0;return B
