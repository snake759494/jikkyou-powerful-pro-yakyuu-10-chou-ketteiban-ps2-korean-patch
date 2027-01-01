"""한글 그림을 ARC에 써넣기: 겹치는 조각은 빈자리로 옮기고, 다시 압축해 자리를 다시 짠다.  build(이름) → 새 ARC 바이트"""
import sys,struct,os;sys.path.insert(0,'tools');import arc,pic,pack,numpy as np
ALIGN=256;WANTC={};VERB='-v' in sys.argv;SL=[.7]
def rect(p):t,c,y,x,v0,u0,v1,u1=p;return t&63,v0,u0,v1,u1
bank=arc.bankof
def canon(A):
    """같은 그림 장을 가리키는 여러 참조값을 하나로"""
    if getattr(A,'can',0):return A
    A.can=1;M={}
    for o in A.G:
        L=A.G[o][0][2]
        for i,x in enumerate(L):
            if A.kind(x)=='t':L[i]=M.setdefault((arc.ref_no(x),A.off(x)),x)
    return A
def build(n,log=print):
    """묶음(그림목록)마다 자리 배치 방법을 바꿔 가며 가장 잘 들어가는 것을 고른다"""
    cfg={};best={};todo=None;same=0;last=0
    for k,(sl,pn) in enumerate([(0,0),(.7,0),(1.01,0),(.7,1),(1.01,1),(.85,0),(.85,1),(.5,0),(.7,2),(1.01,2)]):
        if todo is not None:
            for g in todo:cfg[g]=(sl,frozenset(best[g][2]) if pn==1 else frozenset(best[g][3]) if pn==2 else frozenset())
        build1(n,lambda m:0,cfg,True);f=build1.fail
        for g in set(f)|set(best):
            w=build1.area.get(g,0);c=cfg.get(g,(0,frozenset()))
            if g not in best:best[g]=(w,c,set(f.get(g,())),set(f.get(g,())))
            else:
                al=best[g][3]|set(f.get(g,()))
                best[g]=(w,c,set(f.get(g,())),al) if w<best[g][0] else best[g][:3]+(al,)
        todo=[g for g in best if best[g][0]>0]
        if VERB:print('  회차',k,'남은 넓이',{hex(g):best[g][0] for g in todo},flush=True)
        W=sum(best[g][0] for g in todo);same=same+1 if k and W>=last else 0;last=W
        if not todo or same>=4:break
    if todo:                                 # 남으면 넣는 순서를 섞어 가며 더 해 봄
        import random,time;R=random.Random(7);t0=time.time()
        for k in range(60):
            if not todo or time.time()-t0>240:break
            for g in todo:
                al=sorted(best[g][3]);pn=frozenset(a for a in al if R.random()<R.choice((.2,.5,.8)));cfg[g]=(R.choice((0,.5,.7,.85,1.01,best[g][1][0])),pn,R.randrange(1,1<<30))
            build1(n,lambda m:0,cfg,True);f=build1.fail
            for g in todo:
                w=build1.area.get(g,0);al=best[g][3]|set(f.get(g,()))
                best[g]=(w,cfg[g],set(f.get(g,())),al) if w<best[g][0] else best[g][:3]+(al,)
                cfg[g]=best[g][1]
            todo=[g for g in best if best[g][0]>0]
    M=[];b=build1(n,M.append,{g:v[1] for g,v in best.items()})
    for m in M:log(m)
    return b
def build1(n,log,cfg,dry=False):
    A=canon(arc.get(n));d=bytearray(A.d);S={r[1]:r for r in A.R if r[0]=='S'};sp=dict();new={}
    for o,J in pic.jobs(n):sp[o]=J
    AL=dict(pic.alias(n))
    use={}                                   # 그림 위치 → [(스프라이트, 조각번호)]
    for o,r in S.items():
        if o not in A.G or o in AL:continue
        L=A.G[o][0][2]
        for i,p in enumerate(r[3]):
            if (p[0]&63)<len(L) and p[6]>p[4] and p[7]>p[5]:use.setdefault(L[p[0]&63],[]).append((o,i))
    # 1) 새 그림 → 조각마다 새 색번호
    want={}                                  # (스프라이트,조각) → 색번호
    if n in WANTC:want,ml=WANTC[n]
    else:
        ml=[];log0=log;log=ml.append
        pic.prepare(n,A)
        for o,J in sp.items():
            if o not in A.G:log('그림 없음 %x'%o);continue
            r=S[o];_,_,m,out=pic.make(A,r,J)
            if m:log('%s %x %s'%(n,o,m))
            L=A.G[o][0][2]
            for i,(O,N) in out.items():
                p=r[3][i];t,v0,u0,v1,u1=rect(p);z=A.rtex(L[t])[0][v0:v1,u0:u1]
                if p[0]&0x80:z=z[:,::-1]
                if p[0]&0x40:z=z[::-1]
                c=(O!=N).any(2)
                if not c.any():want[o,i]=z.copy();continue
                C=bank(A,r,p).astype(int);k=np.arange(len(C));us=np.bincount(z.ravel(),minlength=256)[:len(C)]
                px=N[c].astype(int);op=px[:,3]>0;v=np.zeros(len(px),int)
                tr=[a for a in k if C[a,3]==0]
                if (~op).any():
                    if not tr:log('%x 투명색 없음'%o);v[~op]=0
                    else:v[~op]=max(tr,key=lambda a:us[a])
                ok=[a for a in k if C[a,3]>0]
                if op.any() and ok:
                    u,iv=np.unique(px[op][:,:3],axis=0,return_inverse=True);D=np.abs(u[:,None]-C[ok][None,:,:3]).sum(2)+np.where(us[ok]>0,0,24);v[op]=np.array(ok)[D.argmin(1)][iv.ravel()]
                z=z.copy();z[c]=v;want[o,i]=z
        log=log0;WANTC[n]=(want,ml);pic.save()
    for m in ml:log(m)
    # 2) 같은 조각을 쓰는 다른 그림(강조판 등)은 가장 비슷한 것과 함께 움직임
    sig={o:{(A.G[o][0][2][p[0]&63] if (p[0]&63)<len(A.G[o][0][2]) else 0,)+rect(p)[1:] for p in S[o][3] if p[6]>p[4] and p[7]>p[5]} for o in A.G}
    mate={};prot=[]
    byrect={};solo={o for o,J in sp.items() if any('m=0' in t for _,t in J)}   # m=0: 다른 그림을 함께 바꾸지 않음
    for o in sp:
        if o in sig:
            for q in sig[o]:byrect.setdefault(q,[]).append(o)
    chg={}                                   # 원래 조각 중 내용이 실제로 바뀌는 것
    for (o,i),z in want.items():
        p=S[o][3][i];L=A.G[o][0][2];t,v0,u0,v1,u1=rect(p);y=z
        if p[0]&0x80:y=y[:,::-1]
        if p[0]&0x40:y=y[::-1]
        if (A.rtex(L[t])[0][v0:v1,u0:u1]!=y).any():chg[o,i]=y
    for o in {k[0] for k in chg}:            # 한 그림 안에서 큰 조각의 일부를 그 자리에 다시 덧그린 조각: 두 조각을 똑같이
        P=[(i,p,(A.G[o][0][2][p[0]&63],)+rect(p)[1:]) for i,p in enumerate(S[o][3]) if (p[0]&63)<len(A.G[o][0][2]) and not p[0]&0xc0 and p[6]>p[4] and p[7]>p[5]]
        for i,p,a in P:
            for j,q,b in P:
                if i==j or a[0]!=b[0] or not(a[1]<=b[1] and a[2]<=b[2] and a[3]>=b[3] and a[4]>=b[4]) or a==b or q[3]-p[3]!=b[2]-a[2] or q[2]-p[2]!=b[1]-a[1]:continue
                if (o,i) not in chg:continue
                T0=A.rtex(a[0])[0];O=T0[a[1]:a[3],a[2]:a[4]];X=chg.get((o,i),O).copy();Y=chg.get((o,j),T0[b[1]:b[3],b[2]:b[4]]).copy();sl=(slice(b[1]-a[1],b[3]-a[1]),slice(b[2]-a[2],b[4]-a[2]));o2=O[sl];z=np.where(Y!=o2,Y,X[sl]);X[sl]=z;chg[o,i]=X
                if j>i:chg[o,j]=z.copy()
                else:chg[o,j]=z.copy()
    for (o,i),y in list(chg.items()):        # 아래층을 고친 그림: 같은 조각을 쓰는 그림자 조각도 함께
        if i in (pic.LOWS.get((n,o)) or ()):
            q=rect(S[o][3][i])
            for j,p in enumerate(S[o][3]):
                if (o,j) not in chg and rect(p)==q:chg[o,j]=y
    BR={}                                    # 같은 조각을 쓰는데 몇 점만 다른 것은 하나로
    for (o,i),y in chg.items():
        q=(A.G[o][0][2][S[o][3][i][0]&63],)+rect(S[o][3][i])[1:]
        for z in BR.setdefault(q,[]):
            if (z!=y).sum()<min(.06*y.size,24):chg[o,i]=z;break
            if z.shape==y.shape:             # 색표만 다른 그림: 이 색표로 봐도 거의 같으면 함께 씀
                C_=bank(A,S[o],S[o][3][i]).astype(int)
                if max(z.max(),y.max())<len(C_) and ((C_[z][...,3]>0)==(C_[y][...,3]>0)).mean()>.985 and np.abs(C_[z][...,:3]-C_[y][...,:3]).sum(2)[C_[y][...,3]>0].mean()<16:chg[o,i]=z;break
        else:BR[q].append(y)
    chr_={(A.G[o][0][2][S[o][3][i][0]&63],)+rect(S[o][3][i])[1:] for o,i in chg}
    texch={}
    for (o,i),y in chg.items():
        ref=A.G[o][0][2][S[o][3][i][0]&63];t,v0,u0,v1,u1=rect(S[o][3][i]);m=texch.setdefault(ref,np.zeros(A.rtex(ref)[0].shape,bool));m[v0:v1,u0:u1]|=A.rtex(ref)[0][v0:v1,u0:u1]!=y
    for o in A.G:
        if o in sp or o in AL:continue
        hit=False
        for q in sig[o]:
            if q[0] in texch and texch[q[0]][q[1]:q[3],q[2]:q[4]].any():hit=True;break
        if not hit:continue
        C={}
        for q in sig[o]:
            for a in byrect.get(q,()):C[a]=C.get(a,0)+(q[3]-q[1])*(q[4]-q[2])
        ar=sum((q[3]-q[1])*(q[4]-q[2]) for q in sig[o] if q in chr_ or q[0] in texch and texch[q[0]][q[1]:q[3],q[2]:q[4]].any())
        C={a:v for a,v in C.items() if a not in solo}
        if C and max(C.values())>=ar*.6:
            b=max(C,key=C.get);mate.setdefault(b,[]).append(o)
        else:prot.append(o)
    rp={g for g,c in cfg.items() if c[0]};pin=set().union(*[c[1] for c in cfg.values()]) if cfg else set()
    # 3) 지킬 자리
    KP={}                                    # 다른 ARC 가 빌려 쓰는 자리는 지킴
    if os.path.exists('tr3/keep_%s.npz'%n):
        for k in np.load('tr3/keep_%s.npz'%n)['k'].tolist():KP.setdefault(k[0],[]).append(k[1:])
    T={};claim={};stay=set();MB={m:b for b,v in mate.items() for m in v}
    def tx(ref):
        if ref not in T:
            z=A.rtex(ref)[0].copy();T[ref]=z;claim[ref]=np.zeros(z.shape,np.uint8)   # 1=지킴 2=차지함
            for a,b,c,e in KP.get(A.off(ref),()):claim[ref][a:c,b:e]|=1
        return T[ref]
    for ref,U in use.items():
        if ref not in texch:continue
        z=tx(ref)
        for o,i in U:
            if (o,i) not in chg:
                if o not in sp and (ref,)+rect(S[o][3][i])[1:] in chr_:continue
                if o in MB:                  # 짝 그림의 조각 안쪽만 쓰는 조각: 제자리에서 함께 바뀜
                    a=rect(S[o][3][i])[1:];w=[(m,j) for m,j in chg if m==MB[o] and A.G[m][0][2][S[m][3][j][0]&63]==ref and (lambda b:b[0]<=a[0] and b[1]<=a[1] and b[2]>=a[2] and b[3]>=a[3])(rect(S[m][3][j])[1:])]
                    if w:stay.update(w);continue
                t,v0,u0,v1,u1=rect(S[o][3][i]);cv=np.ones((v1-v0,u1-u0),np.uint8);p=S[o][3][i]
                if not p[0]&0xc0:            # 같은 그림의 앞 조각이 완전히 가리는 곳은 지키지 않아도 됨
                    for j,q in enumerate(S[o][3][i+1:],i+1):
                        if (q[0]&63)>=len(A.G[o][0][2]) or q[0]&0xc0 or (o,j) in chg and o not in sp:continue
                        a=q[2]-p[2];b=q[3]-p[3];h,w=q[6]-q[4],q[7]-q[5]
                        if h<=0 or w<=0 or a>=v1-v0 or b>=u1-u0 or a+h<=0 or b+w<=0:continue
                        al=bank(A,S[o],q)[chg.get((o,j),A.rtex(A.G[o][0][2][q[0]&63])[0][q[4]:q[6],q[5]:q[7]])][...,3]>=255
                        y0,x0=max(a,0),max(b,0);c=cv[y0:min(a+h,v1-v0),x0:min(b+w,u1-u0)];c[al[y0-a:y0-a+c.shape[0],x0-b:x0-b+c.shape[1]]]=0
                claim[ref][v0:v1,u0:u1]|=cv
    move=[];DUP={};vote={}
    for (o,i),y in chg.items():
        q=(A.G[o][0][2][S[o][3][i][0]&63],)+rect(S[o][3][i])[1:]+(y.tobytes(),);vote[q]=vote.get(q,0)+1
    def slim(o,i,y):                         # 투명한 가장자리를 잘라 자리를 많이 아낄 수 있는 조각만
        z=bank(A,S[o],S[o][3][i])[y][...,3]>0
        if not z.any():return True
        a=np.where(z.any(1))[0];b=np.where(z.any(0))[0];return (a[-1]-a[0]+1)*(b[-1]-b[0]+1)<cfg[A.G[o][0][1]][0]*y.size
    def lone(o,i):
        ref=A.G[o][0][2][S[o][3][i][0]&63];a=rect(S[o][3][i])[1:]
        for o2,i2 in use[ref]:
            if o2 in sp:continue
            b=rect(S[o2][3][i2])[1:]
            if a[0]<b[2] and b[0]<a[2] and a[1]<b[3] and b[1]<a[3]:return False
        return True
    for (o,i),y in sorted(chg.items(),key=lambda a:(a[0] not in stay,a[0][0] not in pin,-a[1].size,-vote[(A.G[a[0][0]][0][2][S[a[0][0]][3][a[0][1]][0]&63],)+rect(S[a[0][0]][3][a[0][1]])[1:]+(a[1].tobytes(),)])):
        ref=A.G[o][0][2][S[o][3][i][0]&63]
        if A.G[o][0][1] in rp and (o,i) not in stay and o not in pin and not S[o][3][i][0]&0xc0 and slim(o,i,y) and lone(o,i):tx(ref);move.append((o,i,y));continue
        t,v0,u0,v1,u1=rect(S[o][3][i]);z=tx(ref);c=claim[ref][v0:v1,u0:u1];cur=z[v0:v1,u0:u1]
        if (c>0).any() and (cur[c>0]!=y[c>0]).any():move.append((o,i,y));continue
        cur[:]=y;c|=2;DUP.setdefault((ref,y.shape,y.tobytes()),(v0,u0))
    # 4) 옮기기
    fail=0;moved=0;dup=0
    def setp(o,i,k,v0,u0,h,w,old,dy=0,dx=0):
        """o 와 그 짝들의 조각 자리를 바꿈"""
        for s in [o]+mate.get(o,[]):
            for j,p in enumerate(S[s][3]):
                if (s==o and j==i) or (s!=o and A.G[s][0][1]==A.G[o][0][1] and rect(p)==old):
                    a=s+10+10*j;d[a]=(d[a]&0xc0)|k;d[a+6:a+10]=bytes([v0,u0,v0+h,u0+w]);y1,x1=struct.unpack_from('<2h',A.d,a+2);struct.pack_into('<2h',d,a+2,y1+dy,x1+dx)
    refd={}
    def freemask(ref):
        if ref not in refd:
            m=np.zeros(A.rtex(ref)[0].shape,bool)
            for o,i in use.get(ref,()):t,v0,u0,v1,u1=rect(S[o][3][i]);m[v0:v1,u0:u1]=True
            for a,b,c,e in KP.get(A.off(ref),()):m[a:c,b:e]=True
            refd[ref]=m
        tx(ref)
        if ref not in texch and ref not in opened:
            claim[ref][refd[ref]]|=1;opened.add(ref)
        z=A.rtex(ref)[0];blank=~refd[ref]
        return (claim[ref]==0)&(refd[ref]|blank)
    opened=set()
    FL={};AR={}
    if os.environ.get('MVLOG') and not dry:
        for g in {A.G[o][0][1] for o,_,_ in move}:print(hex(g),sorted([(y.size,'%x.%d'%(o,i),y.shape) for o,i,y in move if A.G[o][0][1]==g],reverse=True)[:45])
    if any(len(c)>2 and c[2] for c in cfg.values()):
        import random
        def ky(a):
            c=cfg.get(A.G[a[0]][0][1],())
            if len(c)<3 or not c[2]:return (a[0] not in pin,-a[2].size)
            r=random.Random(c[2]*1000003+a[0]*31+a[1]).random();m=c[2]%3
            return (a[0] not in pin,-(a[2].size if m==0 else a[2].shape[1]*20+a[2].shape[0] if m==1 else a[2].shape[0]*20+a[2].shape[1])*(1+.6*r))
        move.sort(key=ky)
    for o,i,y in move:
        L=A.G[o][0][2];old=rect(S[o][3][i]);done=False;p=S[o][3][i];dy=dx=0;C=bank(A,S[o],p)
        z=C[y][...,3]>0                      # 투명한 가장자리는 잘라 자리를 줄임(뒤집힌 조각은 그대로)
        if not p[0]&0xc0 and z.any():
            a=np.where(z.any(1))[0];b=np.where(z.any(0))[0];dy,dx=int(a[0]),int(b[0]);y=y[dy:a[-1]+1,dx:b[-1]+1]
        elif not p[0]&0xc0:y=y[:2,:2]         # 빈 조각
        h,w=y.shape
        for k in range(min(64,len(L))):
            q=DUP.get((L[k],y.shape,y.tobytes()))
            if q:setp(o,i,k,q[0],q[1],h,w,old,dy,dx);done=True;dup+=1;break
        if done:continue
        order=sorted(range(min(64,len(L))),key=lambda k:(k!=old[0],L[k] not in texch))
        for k in order:
            if A.kind(L[k])!='t' or A.rtex(L[k])[1][-1]!=A.rtex(L[old[0]])[1][-1]:continue
            f=freemask(L[k])
            if h>f.shape[0] or w>f.shape[1]:continue
            I=np.pad(np.cumsum(np.cumsum(f,0,dtype=np.int32),1),((1,0),(1,0)));s=I[h:,w:]-I[:-h,w:]-I[h:,:-w]+I[:-h,:-w]
            v,u=np.where(s==h*w)
            if not len(v):continue
            j=np.argmin((v%8>0)*2+(u%8>0)+v/999);v,u=int(v[j]),int(u[j])
            T[L[k]][v:v+h,u:u+w]=y;DUP[L[k],y.shape,y.tobytes()]=(v,u);claim[L[k]][v:v+h,u:u+w]|=2;setp(o,i,k,v,u,h,w,old,dy,dx);done=True;moved+=1;break
        if not done:fail+=1;AR[A.G[o][0][1]]=AR.get(A.G[o][0][1],0)+y.size;FL.setdefault(A.G[o][0][1],[]).append(o);log('%s %x 조각%d 자리 없음 %dx%d'%(n,o,i,w,h))
    for o in sp:                             # 빈틈을 없앤 글자: 조각 위치 이동
        for i,g in pic.SHIFT.get((n,o),{}).items():
            g,gy=g if isinstance(g,tuple) else (g,0)
            for q in [o]+mate.get(o,[]):
                for j,p in enumerate(S[q][3]):
                    if (g or gy) and ((q==o and j==i) or (q!=o and rect(p)==rect(S[o][3][i]))):a=q+14+10*j;v,=struct.unpack_from('<h',d,a);struct.pack_into('<h',d,a,v+g);v,=struct.unpack_from('<h',d,a-2);struct.pack_into('<h',d,a-2,v+gy)
    for a,b in AL.items():
        k=10+10*len(S[a][3]);assert len(S[a][3])==len(S[b][3]);d[a:a+k]=d[b:b+k]
        La,Lb=A.G[a][0][2],A.G[b][0][2]
        if La is not Lb:
            for i in range(len(S[a][3])):q=a+10+10*i;d[q]=d[q]&0xc0|La.index(Lb[d[q]&63])
    if dry:build1.fail=FL;build1.area=AR;return
    # 5) 압축하고 ARC 다시 짜기
    ch={};rf='tr3/raw_%s.npz'%n           # 통째로 새로 그린 그림 장(그림 정보 없이 게임이 직접 쓰는 것)
    if os.path.exists(rf):
        by={A.off(x):x for r in A.R if r[0]=='L' for x in r[2] if arc.names().get(arc.ref_no(x))==n}
        for k,z in np.load(rf).items():
            x=by[int(k,16)]
            if x in T:o0=A.tex(A.off(x))[0];z=np.where(z!=o0,z,T[x])   # 통째 그림에서 바뀐 점만 겹쳐 넣음
            T[x]=z
    for ref,z in T.items():
        o=A.off(ref);old,ty,e=A.tex(o)
        if (old==z).all():continue
        if ty.startswith('raw'):
            b=(z[:,::2]|z[:,1::2]<<4).astype('u1').tobytes() if ty[-1]=='4' else z.astype('u1').tobytes();ch[o]=bytes(A.d[o:o+0x30])+b
        elif ty.startswith('rle'):
            h=arc.rle(A.d,o)[0][:0x30];b=h+((z[:,::2]|z[:,1::2]<<4).astype('u1') if ty[-1]=='4' else z.astype('u1')).tobytes();ch[o]=rlenc(b)
        else:ch[o]=pack.enc((z[:,::2]|z[:,1::2]<<4).astype('u1') if ty[-1]=='4' else z.astype('u1'),ty[-1]=='4')
    d=layout(A,d,ch,log)
    log('%s: 글 %d장, 바뀐 그림 %d장, 옮긴 조각 %d(+같은 것 %d), 함께 %d, 지킨 그림 %d%s'%(n,len(sp),len(ch),moved,dup,sum(map(len,mate.values())),len(prot),' ★자리 없음 %d'%fail if fail else ''))
    build.prot=prot;build1.fail=FL;build1.area=AR;return bytes(d)
def rlenc(b):
    best=None
    for t in(1,2):
        o=bytearray(struct.pack('>I',len(b))+bytes([t]));i=0
        if t==2 and len(b)&1:continue
        while i<len(b):
            q=b[i:i+t];k=1
            while k<255 and b[i+k*t:i+k*t+t]==q:k+=1
            o+=q+bytes([k]);i+=k*t
        if best is None or len(o)<len(best):best=bytes(o)
    r=struct.pack('>I',len(b))+b'\0'+b;return best if len(best)<len(r) else r
def layout(A,d,ch,log):
    if not ch:return d
    n=A.n;own={}
    for r in A.R:
        if r[0]=='L':
            for i,x in enumerate(r[2]):
                if arc.names().get(arc.ref_no(x))==n:own.setdefault(A.off(x),[]).append(r[1]+16*i)
    end=0x40+struct.unpack_from('<I',A.d,12)[0]
    O=sorted(o for o in own if o<end)+[end]
    if all(len(b)<=O[O.index(o)+1]-o for o,b in ch.items()):
        for o,b in ch.items():
            e=O[O.index(o)+1];d[o:e]=b+bytes(e-o-len(b))
        return d
    # 자리 다시 짜기(그림 순서는 그대로, 바뀌지 않은 덩어리는 뒤의 0 을 줄임)
    p=O[0];out=[];mv={}
    for a,b in zip(O,O[1:]):
        t=ch.get(a)
        if t is None:                        # 실제 자료 길이까지만 남김(끝의 0 도 자료일 수 있음)
            e=b
            try:
                e=min(b,A.tex(a)[2])
            except Exception:
                w,h,_,_,m=struct.unpack_from('<HHHBB',A.d,a)
                if m in(0,2) and 0<w<=1024 and 0<h<=1024:e=min(b,a+0x30+w*h*(4 if m==0 else 2))
            if any(A.d[e:b]):e=b
            t=bytes(d[a:e])
        mv[a]=p;out.append((p,t));p+=(len(t)+ALIGN-1)//ALIGN*ALIGN
    last=out[-1][0]+len(out[-1][1])
    if 0 and last>end:                             # 넘치면 256 대신 64바이트 정렬
        p=O[0];o2=[];inv={v:k for k,v in mv.items()};m2={}
        for q,t in out:m2[inv[q]]=p;o2.append((p,t));p+=(len(t)+63)//64*64
        last=o2[-1][0]+len(o2[-1][1]);out,mv=o2,m2;print('  %s 64바이트 정렬: 남은 자리 %d'%(n,end-last))
    if last>end:log('★%s 용량 넘침 %d'%(n,last-end));layout.over[n]=last-end;return d
    d[O[0]:end]=bytes(end-O[0])
    for q,t in out:d[q:q+len(t)]=t
    for a,L in own.items():
        if a in mv:
            for z in L:x,=struct.unpack_from('<I',d,z);struct.pack_into('<I',d,z,(x&~0x7fff00)|mv[a])
    return d
layout.over={}
def check(n,b):
    """새 ARC 를 다시 읽어 모음판"""
    B=arc.Arc.__new__(arc.Arc);keep=arc._A.get(n);arc._A.pop(n,None);B.__init__(n,b);arc._A.pop(n,None)
    if keep:arc._A[n]=keep
    return B
def affected(n,B):
    """직접 번역하지 않았는데 모습이 바뀐 그림(같은 모습은 한 번만)"""
    A=arc.get(n);sp={o for o,_ in pic.jobs(n)};S={r[1]:r for r in A.R if r[0]=='S'};S2={r[1]:r for r in B.R if r[0]=='S'};seen=set();R=[]
    done={B.img(S2[o])[0].tobytes() for o in sp if o in B.G}
    for o in A.G:
        if o in sp or o not in B.G:continue
        try:x=A.img(S[o]);y=B.img(S2[o])
        except Exception:continue
        if x is None:continue
        k=y[0].tobytes()
        if x[0].shape!=y[0].shape or (x[0]!=y[0]).any():
            if k not in seen and k not in done:R.append(o)
            seen.add(k)
    return R
if __name__=='__main__':
    from PIL import Image
    import sheet
    n=sys.argv[1];pic.CF='txt2/rd_%s.pkl'%n;b=build(n);A=arc.get(n);B=check(n,b);af=affected(n,B);print('딸려 바뀐 것',len(af));arc._A[n]=B
    ids=[o for o,_ in pic.jobs(n)]
    for tag,I in (('k',ids),('a',af)):
        P=sheet.pages(B,W=1400,H=1300,rs=[r for r in B.R if r[0]=='S' and r[1] in I])
        for i,p in enumerate(P):p.save('shots/%s_%s_%d.png'%(tag,n,i))
        print(tag,'쪽',len(P))
