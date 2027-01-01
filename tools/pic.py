"""ARC 그림 글자 한글화.  tr3/ARC이름.txt 한 줄: 위치|글  또는  위치|x,y,w,h=글|x,y,w,h=글
 글 앞 표시: < 왼쪽맞춤  > 오른쪽맞춤  #rrggbb: 채움색 지정  ^n: 글꼴 굵기 0~3  %n: 크기 비율  ~n: 글자 높이  &n: 바탕으로 볼 세로줄  / 줄바꿈  ／ 빗금"""
import sys,re;sys.path.insert(0,'tools');import arc,letter,numpy as np
class JL(list):pass
def parse(n):
    R=[]
    for l in open('tr3/%s.txt'%n,encoding='utf8'):
        l=l.rstrip('\n')
        if not l or l[0] in ';=':continue
        p=l.split('|');J=[]
        for q in p[1:]:
            m=re.match(r'(-?\d+),(-?\d+),(\d+),(\d+)=(.*)',q)
            J.append((tuple(int(v) for v in m.groups()[:4]),m[5]) if m else (None,q))
        J=JL(J);J.src=n
        for o in p[0].split(','):R.append((int(o,16),J))
    return R
def alias(n):
    import os
    if not os.path.exists('tr3/%s.txt'%n):return []
    """'=위치=본' 줄: 그 그림을 본 그림과 똑같이"""
    return [tuple(int(x,16) for x in l.strip()[1:].split('=')) for l in open('tr3/%s.txt'%n,encoding='utf8') if l[0]=='=']
def opts(t):
    k={}
    while t and t[0] in '<>#^%~&!=@$*+_?`{(-' and not re.match(r'-\d|-$',t):
        if t[0]=='(' and not re.match(r'\(\d+,\d+\)',t) or t[0] in '^%~&' and not re.match(r'.\d',t):break
        if t[0]=='<':k['align']='l';t=t[1:]
        elif t[0]=='>':k['align']='r';t=t[1:]
        elif t[0]=='#':
            m=re.match(r'#([0-9a-f]{6}(?:-[0-9a-f]{6})*):?',t,re.I);k['fillrgb']=tuple(tuple(int(c[i:i+2],16) for i in(0,2,4)) for c in m[1].split('-'));t=t[m.end():]
        elif t[0]=='$':m=re.match(r'\$(\d+),(\d+):',t);k['src']=(int(m[1]),int(m[2]));t=t[m.end():]
        elif t[0]=='+':m=re.match(r'\+(\w+):',t);k['like']=int(m[1],16);t=t[m.end():]
        elif t[0]=='*':k['fillrgb']='dark';t=t[1:]
        elif t[0]=='!':k['thr']=10;t=t[1:]
        elif t[0]=='-':k['low']=True;t=t[1:]                                  # 아래층(바탕 조각)만 고침
        elif t[:2]=='??':k['all']=k['strict']=True;t=t[2:]                     # 칸 안에 온전히 든 조각만
        elif t[0]=='?':k['all']=True;t=t[1:]
        elif t[0]=='(':m=re.match(r'\((\d+),(\d+)\):?',t);k['oval']=(int(m[1]),int(m[2]));t=t[m.end():]
        elif t[0]=='{':e=t.index('}');k['style']=t[1:e];t=t[e+1:].lstrip(':')
        elif t[:2]=='``':k['lerp']=2;t=t[2:]                                   # 왼쪽 끝 색만으로
        elif t[0]=='`':k['lerp']=True;t=t[1:]
        elif t[0]=='_':k['zero']=True;t=t[1:]
        elif t[0]=='=':k['keep']=True;t=t[1:]
        elif t[0]=='@':m=re.match(r'@(\w+):',t);k['fam']=m[1];t=t[m.end():]
        else:
            m=re.match(r'.(\d+)[: ]?',t);v=int(m[1]);t=t[m.end():] if 1 else t
            k[{'^':'weight','%':'scale','~':'hh','&':'ref'}[m[0][0]]]=v/100 if m[0][0]=='%' else v
    return k,t
CF='txt2/rd.pkl';CACHE=None
def _key(C,t,ref,zb,k):
    import hashlib
    return hashlib.md5(C.tobytes()+repr((C.shape,t,ref,zb,sorted((a,b.tobytes() if a in('cov','F') else b) for a,b in k.items()),VER)).encode()).hexdigest()
import hashlib,os,pickle
VER=hashlib.md5(open('tools/letter.py','rb').read()).hexdigest()
def _do(a):
    C,t,ref,zb,k=a
    k=dict(k);fam=k.pop('fam',None);thr=k.pop('thr',None);F=k.pop('F',None);st=k.pop('style',None)
    m=re.search(r';z=(\d+)',st) if st else None
    if m:                                                                    # z=n: 왼쪽 n점이 다른 그림과 함께 쓰는 조각일 때, 그만큼 왼쪽에서 시작한 글의 나머지만 그림
        n=int(m[1]);pad=lambda Z:np.concatenate([np.zeros((Z.shape[0],n,Z.shape[2]),Z.dtype),Z],1)
        r=letter.styled(pad(C),t,pad(F if F is not None else np.zeros_like(C) if zb else letter.bgof(C,ref,thr)),st.replace(m[0],''));return r[0][:,n:],r[1]
    if st:
        try:return letter.styled(C,t,F if F is not None else np.zeros_like(C) if zb else letter.bgof(C,ref,thr) if 'b=' not in st else C,st)
        except Exception as e:return C,'오류 %r'%e
    if t=='' and F is not None:return F,''
    if F is not None:
        try:return letter.redraw(C,t,B=F,**k)
        except Exception as e:return C,'오류 %r'%e
    if thr:
        B=np.zeros_like(C) if zb else letter.bgof(C,ref,thr)
        return (B,'') if t=='' else letter.redraw(C,t,B=B,**k)
    if t=='':return (np.zeros_like(C) if zb else letter.bgof(C,ref)),''
    try:return letter.redraw(C,t,B=np.zeros_like(C) if zb else letter.bgof(C,ref) if ref is not None else None,**k)
    except Exception as e:return C,'오류 %r'%e
def load():
    global CACHE
    if CACHE is None:
        CACHE=pickle.load(open(CF,'rb')) if os.path.exists(CF) else {}
        if CACHE.get('ver')!=VER:CACHE={'ver':VER}
    return CACHE
def save():
    if CACHE is not None and CACHE.get('dirty'):CACHE.pop('dirty');pickle.dump(CACHE,open(CF+'.%d'%os.getpid(),'wb'),4);os.replace(CF+'.%d'%os.getpid(),CF)
WANT=None                                  # 목록이면 계산하지 않고 모으기만
def draw(C,t,ref=None,zb=False,**k):
    n=t.count('/')+1                         # 여러 줄: 줄 사이가 비어 있으면 줄마다 따로(같은 줄을 여러 그림이 함께 쓰게)
    if n>1 and 'F' not in k and 'style' not in k and 'thr' not in k and (zb or ref is None and (C[...,3]==0).mean()>.2 and not letter.bgof(C).any()):
        a=(C[...,3]>0).any(1).astype(int);g=[(z[0],z[-1]+1) for z in np.split(np.arange(len(a)),np.where(np.diff(a))[0]+1) if a[z[0]]]
        while len(g)>n and min(y-x for x,y in g)<8:
            i=min(range(len(g)),key=lambda i:g[i][1]-g[i][0]);j=i-1 if i and (i==len(g)-1 or g[i][0]-g[i-1][1]<=g[i+1][0]-g[i][1]) else i;g[j:j+2]=[(g[j][0],g[j+1][1])]
        if len(g)==n:
            N=np.zeros_like(C);m='';H=len(a);c=k.get('cov')
            for (y0,y1),u in zip(g,t.split('/')):
                y0=max(0,y0-1);y1=min(H,y1+1);q=dict(k)
                if c is not None:q['cov']=c[y0:y1]
                z,e=draw(C[y0:y1],u,ref,zb,**q);w=z[...,3]>0;N[y0:y1][w]=z[w];m=m or e
            return N,m
    return draw1(C,t,ref,zb,**k)
def draw1(C,t,ref=None,zb=False,**k):
    D=load();h=_key(C,t,ref,zb,k)
    if h not in D:
        if WANT is not None:WANT[h]=(C.copy(),t,ref,zb,k);return C,''
        D[h]=_do((C,t,ref,zb,k));D['dirty']=1
    return D[h]
def prepare(n,A=None):
    """필요한 글자 그림을 여러 프로세스로 미리"""
    global WANT
    from concurrent.futures import ProcessPoolExecutor
    A=A or arc.get(n);S={r[1]:r for r in A.R if r[0]=='S'};WANT={}
    for o,J in jobs(n):
        if o in A.G:make(A,S[o],J)
    W=WANT;WANT=None;D=load()
    if len(W)>12:
        with ProcessPoolExecutor(3) as ex:
            for h,q in zip(W,ex.map(_do,W.values(),chunksize=4)):D[h]=q
    else:
        for h,q in W.items():D[h]=_do(q)
    if W:D['dirty']=1;save()
def pieces(A,r):
    """→ 조각마다 (번호,x,y,RGBA) (원점 기준), 전체 크기"""
    L,l=A.G[r[1]];P=[(i,q) for i,q in enumerate(r[3]) if q[6]>q[4] and q[7]>q[5]];x0=min(q[3] for _,q in P);y0=min(q[2] for _,q in P);R=[]
    for i,q in P:
        t,c,y,x,v0,u0,v1,u1=q;k=t&63
        if k>=len(L[2]) or A.kind(L[2][k])!='t':continue
        T,ty,_=A.rtex(L[2][k]);z=T[v0:v1,u0:u1]
        if z.shape!=(v1-v0,u1-u0):continue
        if t&0x80:z=z[:,::-1]
        if t&0x40:z=z[::-1]
        C=arc.bankof(A,r,q)[z];C[C[...,3]==0]=0;R.append((i,x-x0,y-y0,C))
    return R,(max(q[2]+q[6]-q[4] for _,q in P)-y0,max(q[3]+q[7]-q[5] for _,q in P)-x0)
def comp(R,sz):
    a=np.zeros(sz+(4,),'u1')
    for i,x,y,C in R:
        if x<0:C=C[:,-x:];x=0
        b=a[y:y+C.shape[0],x:x+C.shape[1]];m=C[...,3]>0;b[m]=C[m]
    return a
def jobs(n):
    """이 ARC 의 번역 줄 + 다른 ARC 에서 이미 번역한 똑같은 그림"""
    import nx,os
    R=parse(n) if os.path.exists('tr3/%s.txt'%n) else [];me={o for o,_ in R}|({a for a,_ in alias(n)} if R else set());T=nx.table(skip=n);H=nx.hashes(n)
    return R+[(o,T[h]) for o,h in H.items() if o not in me and h in T]
def gaps(V,sz):
    """조각들 사이가 비어 있으면 가운데로 모을 때의 조각별 이동량"""
    c=np.zeros(sz[1],int)
    for q in V:c[q[1]:q[1]+q[3].shape[1]]=1
    g=[z for z in np.split(np.arange(sz[1]),np.where(np.diff(c))[0]+1) if c[z[0]]]
    if len(g)<2 or max(b[0]-a[-1]-1 for a,b in zip(g,g[1:]))<2:return {}
    w=sum(map(len,g));x=int(g[0][0])+(int(g[-1][-1])+1-int(g[0][0])-w)//2;R={}
    for z in g:
        for q in V:
            if z[0]<=q[1]<=z[-1]:R[q[0]]=x-int(z[0])
        x+=len(z)
    return R
SHIFT={};LOWS={}                          # LOWS: 아래층을 고친 그림 → 고친 조각들
def words(n,o,V,t,st,new):
    if WANT is not None:return
    for q in V:new[q[0]]=np.zeros_like(q[3])
    V=[q for q in V if q[3].shape[1]>=20 or 'p=2' in st and q[3].shape[0]>=12] or V;W=list(t) if 'p=2' in st else [w for w in t.split(' ') if w];m=len(V)
    while len(W)>m:                          # 조각보다 낱말이 많으면 짧은 것끼리 붙임
        i=min(range(len(W)-1),key=lambda i:len(W[i])+len(W[i+1]));W[i:i+2]=[W[i]+('' if 'p=2' in st else ' ')+W[i+1]]
    h=max(q[3].shape[0] for q in V);D=[]
    for w in W:
        z,e=_do((np.zeros((h,40+26*len(w),4),'u1'),w,None,True,dict(style=st+';a=l')));x=np.where(z[...,3].any(0))[0];D.append((x[-1]-x[0]+1,x[0]) )
    P=sorted(V,key=lambda q:q[1]);best=None
    import itertools
    for c in (itertools.permutations(range(m),len(W)) if 'p=2' not in st else [tuple(range(len(W)))]):   # 폭이 모자라지 않게 조각 고르기
        v=sum(max(0,d[0]-P[j][3].shape[1]) for d,j in zip(D,c)),sum(a>b for a,b in zip(c,c[1:]))
        if best is None or v<best[0]:best=(v,c)
    x=P[0][1];G={};gap=int(re.search(r'\bq=(\d+)',st)[1]) if 'q=' in st else 5
    for w,j,d in zip(W,best[1],D):
        q=P[j];C=np.zeros_like(q[3]);z,e=_do((C,w,None,True,dict(style=st+';a=l')));c=np.where(z[...,3].any(0))[0];new[q[0]]=z;G[q[0]]=x-q[1]-int(c[0]);x+=int(c[-1]-c[0])+1+gap
    SHIFT[n,o]=G
def strip(n,o,V,t,st,new,b):
    """p=4: 한 줄 전체를 그려 온전한 높이의 조각들에 왼쪽부터 이어서 나눔(작은 조각이 많은 이름용)"""
    if WANT is not None:return
    for q in V:new[q[0]]=np.zeros_like(q[3])
    H=max(q[3].shape[0] for q in V);mu=re.search(r'\bu=(\d+)',st);H=int(mu[1]) if mu else H;P=sorted([q for q in V if (q[3].shape[0]>=H if mu else q[3].shape[0]==H)],key=lambda q:q[1]);W=sum(q[3].shape[1] for q in P)
    z,e=_do((np.zeros((H,W,4),'u1'),t,None,True,dict(style=st+';a=l')));m=np.where(z[...,3].any(0))[0];w=int(m[-1])+1
    x=(min(q[1] for q in V) if 'a=r' not in st else max(q[1]+q[3].shape[1] for q in V)-w);u=0;G={}
    if 'a=c' in st:x=(min(q[1] for q in V)+max(q[1]+q[3].shape[1] for q in V)-w)//2
    top=min(q[2] for q in V)+(max(q[2]+q[3].shape[0] for q in V)-min(q[2] for q in V)-H)//2 if mu else P[0][2]
    for q in P:
        k=q[3].shape[1];C=np.zeros_like(q[3]);C[:H]=z[:,u:u+k];new[q[0]]=C;G[q[0]]=(x+u-q[1],top-q[2]);u+=k
    SHIFT.setdefault((n,o),{}).update(G)
def vert(n,o,V,t,st,new,b):
    """세로 글: 글자마다(모자라면 몇 자씩) 온전한 조각 하나에 그리고 조각을 위아래로 옮김"""
    if WANT is not None:return
    for q in V:new[q[0]]=np.zeros_like(q[3])
    y0,y1=(b[1],b[1]+b[3]) if b else (min(q[2] for q in V),max(q[2]+q[3].shape[0] for q in V));xc=b[0]+b[2]/2 if b else (min(q[1] for q in V)+max(q[1]+q[3].shape[1] for q in V))/2
    h=int(re.search(r'\bh=(\d+)',st)[1]);g=int(re.search(r'\bg=(\d+)',st)[1]);mw=max(q[3].shape[1] for q in V);N=len(t)
    B=sorted([q for q in V if q[3].shape[1]>=.7*mw and q[3].shape[0]>=h],key=lambda q:-q[3].shape[0]*q[3].shape[1])
    if len(B)>=N:
        B=sorted(B[:N],key=lambda q:q[2]);W=list(t);pc=[y0+h/2+4+(y1-y0-h-8)*i/max(1,N-1) for i in range(N)]
    else:
        cap=[(q[3].shape[0]-4+g)//(h+g) for q in B]
        if sum(cap)<N:print('세로 자리 부족 %x'%o,cap,N);return
        while sum(cap)>N:
            i=max(range(len(cap)),key=lambda i:cap[i]);cap[i]-=1
        I=sorted(range(len(B)),key=lambda i:B[i][2]);B=[B[i] for i in I];cap=[cap[i] for i in I];W=[];k=0;pc=[];y=(y0+y1)/2-(N*(h+g)-g)/2
        for c in cap:W.append('/'.join(t[k:k+c]));k+=c;pc.append(y+(c*(h+g)-g)/2);y+=c*(h+g)
    G={}
    for q,w,c in zip(B,W,pc):
        if not w:continue
        z,e=_do((np.zeros_like(q[3]),w,None,True,dict(style=st)));m=np.where(z[...,3].any(1))[0];u=np.where(z[...,3].any(0))[0];new[q[0]]=z;G[q[0]]=(int(round(xc-(u[0]+u[-1]+1)/2))-q[1],int(round(c-(m[0]+m[-1]+1)/2))-q[2])
    SHIFT.setdefault((n,o),{}).update(G)
def make(A,r,J):
    """→ 원본 RGBA, 새 RGBA, 알림, {조각: (원본, 새 RGBA)}"""
    SHIFT.pop((A.n,r[1]),None);R,sz=pieces(A,r);msg=[];lv=np.zeros(sz,int);LV={}
    for q in R:
        i,x,y,C=q;c=lv[y:y+C.shape[0],x:x+C.shape[1]];z=c[c>0]
        LV[i]=int(np.median(z))+1 if z.size>c.size*.6 and (C[...,3]==0).mean()>.05 else 1
        np.maximum(c,LV[i],out=c)
    up=[]
    for q in R:                              # 위층(글자)이 얹힌 가운데 층은 바탕으로
        i,x,y,C=q
        if LV[i]>1 and (lv[y:y+C.shape[0],x:x+C.shape[1]]>LV[i]).mean()<.3:up.append(q)
    J2=JL()                                  # 끝의 ○◎× 는 원래 그림을 그대로 둠
    for b,t in J:
        if b is None and len(J)==1 and len(t)>1 and t[-1] in '○◎×' and sz[0]<=40:
            c=(comp(R,sz)[...,3]>0).any(0);g=[z for z in np.split(np.arange(sz[1]),np.where(np.diff(c.astype(int)))[0]+1) if c[z[0]]];z=g[-1];x=int(z[0]) if len(z)<=24 else int(z[-1])-17;b=(0,0,x,sz[0]);t=t[:-1]
        J2.append((b,t))
    J2.src=getattr(J,'src',None);J=J2
    isl=lambda t:'l=1' in t or '??' in t[:4]
    for b,t in J:                            # '?': 글자층이 없을 때 칸 안의 조각은 모두 글자층으로
        if 'all' in opts(t)[0] and 'low' not in opts(t)[0]:
            iv=lambda q:b is None or min(b[0]+b[2],q[1]+q[3].shape[1])>max(b[0],q[1]) and min(b[1]+b[3],q[2]+q[3].shape[0])>max(b[1],q[2])
            if any(iv(q) for q in up) or isl(t):
                for q in R:                  # 칸 안에 온전히 든 투명 바탕 조각도 글자층
                    H_,W_=q[3].shape[:2]
                    if b and all(q[0]!=e[0] for e in up) and q[1]>=b[0]-2 and q[2]>=b[1]-2 and q[1]+W_<=b[0]+b[2]+2 and q[2]+H_<=b[1]+b[3]+2 and (isl(t) or (q[3][...,3]==0).mean()>.1) and (isl(t) or not any(e[0]>q[0] and max(0,min(q[1]+W_,e[1]+e[3].shape[1])-max(q[1],e[1]))*max(0,min(q[2]+H_,e[2]+e[3].shape[0])-max(q[2],e[2]))>.2*H_*W_ for e in up)):up.append(q);LV[q[0]]=2
                continue
            for q in R:
                if all(q[0]!=e[0] for e in up) and q[3].shape[0]*q[3].shape[1]<sz[0]*sz[1]*.5 and iv(q):up.append(q);LV[q[0]]=2
    if not up and len(J)==1 and J[0][0] is None and '/' not in J[0][1] and len(R)>1 and gaps(R,sz):up=list(R)
    if any('{' in t and re.search(r'\bz=1',t) for b,t in J):up=[]           # z=1: 층을 나누지 않고 보이는 점을 바꿈
    for b,t in J:                            # U=1: z=1 이 섞인 그림에서도 이 칸에 든 조각은 글자층
        if b and 'U=1' in t:
            for q in R:
                if q[1]>=b[0]-3 and q[2]>=b[1]-3 and q[1]+q[3].shape[1]<=b[0]+b[2]+3 and q[2]+q[3].shape[0]<=b[1]+b[3]+3:up.append(q);LV[q[0]]=2
    if any(b is None and '{' in t and re.search(r'\bp=[12]',t) or '{' in t and re.search(r'\bp=[34]',t) for b,t in J):up=list(R)
    for b,t in J:                            # '-??': 칸 안의 조각은 바탕으로
        if b and t[:3]=='-??':up=[q for q in up if not(q[1]>=b[0]-2 and q[2]>=b[1]-2 and q[1]+q[3].shape[1]<=b[0]+b[2]+2 and q[2]+q[3].shape[0]<=b[1]+b[3]+2 and not any(e and e!=b and 'low' not in opts(u)[0] and q[1]>=e[0]-2 and q[2]>=e[1]-2 and q[1]+q[3].shape[1]<=e[0]+e[2]+2 and q[2]+q[3].shape[0]<=e[1]+e[3]+2 for e,u in J))]
    U={q[0]:q for q in up};lo=[q for q in R if q[0] not in U];OL=comp(lo,sz);NL=OL.copy();new={};LOW=None
    for b,t in J:
        k,t=opts(t);ref=k.pop('ref',None);low=k.pop('low',False);strict=k.pop('strict',False)
        if 'p=4' in k.get('style',''):strip(A.n,r[1],[q for q in R if b is None or b[0]<=q[1]+q[3].shape[1]/2<=b[0]+b[2] and b[1]<=q[2]+q[3].shape[0]/2<=b[1]+b[3]],t,k['style'],new,b);continue
        if 'p=3' in k.get('style',''):vert(A.n,r[1],[q for q in R if b is None or b[0]<=q[1]+q[3].shape[1]/2<=b[0]+b[2] and b[1]<=q[2]+q[3].shape[0]/2<=b[1]+b[3]],t,k['style'],new,b);continue
        if low:
            V=[]
            if strict:x,y,w,h=b;LOW=(LOW or set())|{q[0] for q in lo if q[1]>=x-2 and q[2]>=y-2 and q[1]+q[3].shape[1]<=x+w+2 and q[2]+q[3].shape[0]<=y+h+2}
        elif b is None:V=up
        elif strict:x,y,w,h=b;V=[q for q in up if q[1]>=x-2 and q[2]>=y-2 and q[1]+q[3].shape[1]<=x+w+2 and q[2]+q[3].shape[0]<=y+h+2]
        elif 'all' in k:x,y,w,h=b;V=[q for q in up if (min(x+w,q[1]+q[3].shape[1])-max(x,q[1]))>4 and min(y+h,q[2]+q[3].shape[0])-max(y,q[2])>4]
        else:x,y,w,h=b;V=[q for q in up if x-4<=q[1]+q[3].shape[1]/2<=x+w+4 and y-4<=q[2]+q[3].shape[0]/2<=y+h+4]
        V=[q for q in V if q[3].any()] or V
        if len(V)>1 and 'all' not in k:
            hv=np.zeros(sz,int)
            for q in V:c=hv[q[2]:q[2]+q[3].shape[0],q[1]:q[1]+q[3].shape[1]];np.maximum(c,LV[q[0]],out=c)
            V=[q for q in V if (q[3][...,3]==0).mean()>=.5 or (hv[q[2]:q[2]+q[3].shape[0],q[1]:q[1]+q[3].shape[1]]>LV[q[0]]).mean()<.02]
        if k.pop('all',None):pass
        elif any((q[3][...,3]==0).mean()>=.5 for q in V):G={(q[2],q[3].shape[0]) for q in V if (q[3][...,3]==0).mean()>=.35};V=[q for q in V if (q[3][...,3]==0).mean()>=.35 or (q[3][...,3]==0).mean()>=.2 and (q[2],q[3].shape[0]) in G]
        like=k.pop('like',None)
        if V and b is None and re.search(r'\bp=[12]',k.get('style','')):       # 낱말마다 조각 하나: 여러 그림이 낱말을 함께 쓰게
            words(A.n,r[1],list(R),t,k['style'],new);continue
        if V:
            k.pop('zero',None);k.pop('lerp',None);k.pop('oval',None);ch=t.replace(' ','');W=sorted(V,key=lambda q:q[1])
            if len(V)>1 and like is None and 'j=1' not in k.get('style','') and '/' not in t and len(ch)==len(V) and min(q[3].shape[1] for q in V)>=.6*max(q[3].shape[1] for q in V) and all(b[1]-a[1]>=10 for a,b in zip(W,W[1:])):
                for q,c in zip(W,ch):
                    z,m=draw(new.get(q[0],q[3]),c,None,True,**k);new[q[0]]=z
                    if m:msg.append(t+': '+m)
                continue
            if b is None:x=min(q[1] for q in V);y=min(q[2] for q in V);w=max(q[1]+q[3].shape[1] for q in V)-x;h=max(q[2]+q[3].shape[0] for q in V)-y
            x=max(x,0);y=max(y,0);OV=comp([(q[0],q[1],q[2],new.get(q[0],q[3])) for q in V],sz);cv=comp([(q[0],q[1],q[2],q[3]*0+255) for q in V],sz)[...,3]>0;NV=OV.copy();C=OV[y:y+h,x:x+w]
            G=gaps(V,sz) if b is None and '/' not in t and len(V)>1 and like is None else {}
            if G:                            # 빈틈을 없애고 한 줄로
                cv=comp([(q[0],q[1]+G[q[0]],q[2],q[3]*0+255) for q in V],sz)[...,3]>0;SHIFT[A.n,r[1]]=G
            c=cv[y:y+h,x:x+w]
            if not c.all():k['cov']=c
            z,m=draw(C,t,None,True,**k);NV[y:y+h,x:x+w]=z
            if (NV[...,3]>0)[~cv].sum()>2:msg.append(t+': 조각 밖으로 %d점'%(NV[...,3]>0)[~cv].sum())
            for q in V:g=G.get(q[0],0);new[q[0]]=NV[q[2]:q[2]+q[3].shape[0],q[1]+g:q[1]+g+q[3].shape[1]].copy()
            md=re.search(r'\bdx=(-?\d+)',k.get('style',''))          # dx=: 조각째 옆으로 옮김
            if md:SHIFT.setdefault((A.n,r[1]),{}).update({q[0]:int(md[1]) for q in V})
        else:
            if b is None:b=letter.autobox(OL)
            x,y,w,h=b;x=max(x,0);y=max(y,0);C=NL[y:y+h,x:x+w]
            if like:
                LA=arc.get(J.src) if getattr(J,'src',None) else A;Q=LA.img(next(q for q in LA.R if q[1]==like))[0]
                if Q.shape==C.shape:C=Q.copy();C[C[...,3]==0]=0
                else:C=np.zeros_like(C);C[:min(h,Q.shape[0]),:min(w,Q.shape[1])]=Q[:h,:w]
            c=comp([(q[0],q[1],q[2],q[3]*0+255) for q in lo],sz)[y:y+h,x:x+w,3]>0
            if not c.all():k['cov']=c
            
            if k.pop('zero',None):k['F']=np.zeros_like(C)
            ov=k.pop('oval',None)
            if ov:k['F']=letter.oval(OL,*ov)[y:y+h,x:x+w]
            lp=k.pop('lerp',None)
            if lp:              # 줄마다 칸 왼쪽 끝 ~ 오른쪽 끝 색을 이음
                a=C[:,:1].astype(float);z=(a if lp==2 else C[:,-1:].astype(float));u=np.linspace(0,1,C.shape[1])[None,:,None];k['F']=np.round(a+(z-a)*u).astype('u1');k['F'][...,3]=np.where((C[:,0,3]>0)&(C[:,-1,3]>0),255,0)[:,None];k['F'][k['F'][...,3]==0]=0
            if 'fam' in k:k['F']=np.load('tr3/fam_%s.npy'%k['fam'])[y:y+h,x:x+w]
            src=k.pop('src',None)
            if src:
                sx,sy=src;Q=OL[sy:sy+h,sx:sx+w];QB=np.load('tr3/fam_%s.npy'%k['fam'])[sy:sy+h,sx:sx+w];C=k['F'].copy();mm=np.abs(Q.astype(int)-QB).sum(2)>24;C[mm]=Q[mm]
            z,m=draw(C,t,ref,False,**k);NL[y:y+h,x:x+w]=z
            md=re.search(r'\bdx=(-?\d+)',k.get('style',''))
            if md:SHIFT.setdefault((A.n,r[1]),{}).update({q[0]:int(md[1]) for q in lo if q[1]>=x-2 and q[1]+q[3].shape[1]<=x+w+2 and q[2]>=y-2 and q[2]+q[3].shape[0]<=y+h+2})
        if m:msg.append(t+': '+m)
    LOWS[A.n,r[1]]=LOW;ch=(NL!=OL).any(2);out={}
    if ch.any():
        cv=comp([(q[0],q[1],q[2],q[3]*0+255) for q in lo],sz)[...,3]>0;n=(ch&~cv&(NL[...,3]>0)).sum()
        if n>2:msg.append('조각 밖으로 %d점'%n)
        ow=np.full(sz,-1);oq=np.zeros(sz,bool)                    # 점마다 실제로 보이는(맨 위) 조각만 바꿈
        for i,x,y,C in lo:q=ow[y:y+C.shape[0],x:x+C.shape[1]];e=oq[y:y+C.shape[0],x:x+C.shape[1]];m=C[...,3]>0;q[m|~e]=i;e|=m
        for i,x,y,C in lo:
            if LOW is not None and i not in LOW:continue
            H,W=C.shape[:2];c=ch[y:y+H,x:x+W]&(ow[y:y+H,x:x+W]==i)
            e=ch[y:y+H,x:x+W]&(NL[y:y+H,x:x+W,3]==0)&(C[...,3]>0)          # 지울 점은 아래에 겹친 조각에서도 지움
            if c.any() or e.any():z=C.copy();z[c]=NL[y:y+H,x:x+W][c];z[e]=0;out[i]=(C,z)
    for i,z in new.items():out[i]=(U[i][3],z)
    g=SHIFT.get((A.n,r[1]),{});g={i:v if isinstance(v,tuple) else (v,0) for i,v in g.items()};gx=lambda i:g.get(i,(0,0))[0];gy=lambda i:max(0,g[i][1]+next(q[2] for q in R if q[0]==i))-next(q[2] for q in R if q[0]==i) if i in g else 0
    sz=(max(sz[0],max(y+gy(i)+C.shape[0] for i,x,y,C in R)),max(sz[1],max(x+gx(i)+C.shape[1] for i,x,y,C in R)));N=comp([(i,x+gx(i),y+gy(i),out[i][1] if i in out else C) for i,x,y,C in R],sz)
    return comp(R,sz),N,msg,out
def view(n,only=None,f='shots/t.png',W=1000,z=1.5):
    from PIL import Image,ImageDraw
    A=arc.get(n);prepare(n);im=Image.new('RGB',(W,2600),(90,110,90));dr=ImageDraw.Draw(im);x=y=rh=0;S={r[1]:r for r in A.R if r[0]=='S'}
    for o,J in parse(n):
        if only and o not in only:continue
        try:O,N,m,_=make(A,S[o],J)
        except Exception as e:print('오류 %x %r'%(o,e));continue
        if m:print('%x'%o,m)
        h,w=O.shape[:2]
        if x+max(w,38)>W:x=0;y+=rh+4;rh=0
        dr.text((x,y),'%x'%o,fill=(255,255,0))
        for k,q in enumerate((O,N)):
            i=Image.fromarray(q);im.paste(i,(x,y+10+k*(h+1)),i)
        x+=max(w,38)+6;rh=max(rh,2*h+12)
    im=im.crop((0,0,W,min(2600,y+rh+4)));im.resize((int(W*z),int(im.height*z)),0).save(f);print(im.size)
if __name__=='__main__':view(sys.argv[1],[int(x,16) for x in sys.argv[2:]] or None)
