"""동영상 자막. python tools/mvsub.py MOVIE/M01 …  → work/mv/MOVIE_M01.PSS (원본과 같은 크기)
자막이 걸린 GOP 만 다시 부호화해 같은 바이트 수로 끼운다. 음성·PTS·꾸러미는 원본 그대로."""
import sys,os,subprocess,struct,numpy as np;sys.path.insert(0,'tools')
from PIL import Image,ImageDraw,ImageFont
import imageio_ffmpeg
FF=imageio_ffmpeg.get_ffmpeg_exe()
rd=lambda p:open('ext/MOVIE'+p,'rb').read()
src=lambda p:'ext/MOVIE'+p
FPS=30; OUT='mv/'; K=4; FT='../NanumSquareNeo-dEb.ttf'
def vmap(d):
    r=[];i=0
    while True:
        i=d.find(b'\0\0\1',i)
        if i<0 or i>len(d)-9: break
        c=d[i+3]
        if c==0xb9: break
        if c==0xba: i+=14+(d[i+13]&7); continue
        if c<0xbb: i+=4; continue
        L=struct.unpack_from('>H',d,i+4)[0]
        if 0xe0<=c<0xf0: h=9+d[i+8]; r.append((i+h,6+L-h))
        i+=6+L
    return r
def pics(v):
    """[(머리 시작, 그림 시작, 종류, temporal_ref, GOP머리 여부)] 복호 순서"""
    r=[];i=0;st=None;g=False
    while True:
        i=v.find(b'\0\0\1',i)
        if i<0 or i>len(v)-8: break
        c=v[i+3]
        if c in(0xb3,0xb8):
            if st is None: st=i
            g=True; i+=8; continue
        if c==0:
            r.append((i if st is None else st,i,(v[i+5]>>3)&7,(v[i+4]<<2)|(v[i+5]>>6),g)); st=None; g=False
        i+=4
    return r
def disp(P):
    o=[0]*len(P);b=0;i=0
    while i<len(P):
        j=i+1
        while j<len(P) and not P[j][4]: j+=1
        for k in range(i,j): o[k]=b+P[k][3]
        b+=j-i;i=j
    return o
def cues(n):
    r=[]
    for l in open('mv_ko.txt',encoding='utf8'):
        p=l.rstrip('\n').split('\t')
        if len(p)>=4 and p[0]==n: r.append((float(p[1]),float(p[2]),(p[3].split('/'),tuple(map(int,p[4].split(','))) if len(p)>4 else None)))   # 다섯째 칸: 가운데 x,마지막 줄 y,크기
    return r
def layer(w,h,T,mv):
    T,ps=T
    """(글자 알파, 테두리 알파)"""
    sx=w/640; sz=23.5 if mv else 24; base=(h-46) if mv else h-52; lh=28;cx=320
    if ps:cx,base,sz=ps;lh=int(sz*1.2)
    F=ImageFont.truetype(FT,int(sz*K)); A=Image.new('L',(640*K,h*K));B=A.copy()
    for i,t in enumerate(T):
        y=base-(len(T)-1-i)*lh; X=cx*K; 
        ImageDraw.Draw(B).text((X,y*K),t,255,F,anchor='mm',stroke_width=int(2.2*K)); ImageDraw.Draw(A).text((X,y*K),t,255,F,anchor='mm')
        assert F.getlength(t)/K<590,(t,F.getlength(t)/K)
    f=lambda m:np.asarray(m.resize((w,h),Image.BOX),np.float32)/255
    return f(A),f(B)
def blend(L,k,y,u,v):
    a,b=L; ys=np.where(b.max(1)>.004)[0]; p,q=ys[0]//2*2,ys[-1]//2*2+2
    a=a[p:q]*k;b=b[p:q]*k*.96
    y[p:q]=np.clip((y[p:q]*(1-b)+18*b)*(1-a)+230*a+.5,16,235)
    c=np.maximum(a,b); c=c.reshape(c.shape[0]//2,2,-1,2).mean((1,3))
    for z in(u,v): z[p//2:q//2]=np.clip(z[p//2:q//2]*(1-c)+128*c+.5,16,240)
class Short(Exception): pass
def do(n):
    ext={}
    while True:
        try: return do1(n,ext)
        except Short as x:
            g,i,z=x.args; ext[g]=ext.get(g,0)+3; print(n,'구간',g,'넓힘',ext[g],(i,z),flush=True)
            assert ext[g]<40,(n,'못 맞춤')
def do1(n,ext):
    C=cues(n); path='/'+n+'.PSS'; d=bytearray(rd(path)); M=vmap(d); v=b''.join(bytes(d[a:a+c]) for a,c in M)
    p=v.find(b'\0\0\1\xb3'); w=v[p+4]<<4|v[p+5]>>4; h=(v[p+5]&15)<<8|v[p+6]; P=pics(v); D=disp(P); N=len(P); mv=w==640
    assert sorted(D)==list(range(N)),(n,'표시 순서')
    G=[i for i in range(N) if P[i][4]]; S=[]
    cu=[(round(a*FPS),round(b*FPS),layer(w,h,t,mv)) for a,b,t in C]
    for a,b,_ in cu:
        s=max([i for i in G if D[i]<=a] or [0])
        # 앞 GOP 뒤 B 그림이 자막에 걸리지 않게
        e=min([i for i in G if D[i]>=b+3]+[N])
        if S and s<=S[-1][1]: S[-1][1]=max(e,S[-1][1])
        else: S.append([s,e])
    # 자리가 모자란 구간은 뒤 GOP 까지 넓힘(시작 GOP 로 구분)
    G2=G+[N]
    for x in S: x[1]=G2[min(len(G2)-1,G2.index(x[1])+ext.get(x[0],0))]
    m=[]
    for x in S:
        if m and x[0]<=m[-1][1]: m[-1][1]=max(x[1],m[-1][1])
        else: m.append(x)
    S=m; GE={}
    for x in S:
        for g in G:
            if x[0]<=g<x[1]: GE[g]=x
    # 닫힌 GOP(장면 전환)에서 나눠 따로 부호화 → 원본과 같은 배열
    S=[[a,b] for s,e in S for c in [[s]+[g for g in G if mv and s<g<e and P[g][3]==0]+[e]] for a,b in zip(c,c[1:])]
    for s,e in S: x=sorted(D[s:e]); assert x==list(range(x[0],x[0]+e-s)),(n,s,e)
    # 원본 복호 (한 번에, 구간별 부호화기에 흘려보냄)
    il=[] if mv else ['-flags','+ildct+ilme+cgop','-vf','setfield=tff','-dc','9','-alternate_scan','1']
    fr=w*h*3//2; dec=subprocess.Popen([FF,'-v','error','-i',src(path),'-map','0:v','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','yuv420p','-'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
    def warm(s):
        if P[s][3]==0: return s,min(D[s:s+20])
        q=G[G.index(s)-1]; return q,D[q]
    jobs=[(s,e,)+warm(s) for s,e in S]; new={}; k=0; f=b''
    HD=lambda i:P[i][0] if i<N else len(v)
    stat=[]; qs=[]
    for s,e,ws,f0 in jobs:
        end=max(D[s:e])+1
        if k>f0: raw=[x for q,x in keep if q>=f0]; assert len(raw)==k-f0,(n,'앞 GOP 모자람')
        else:
            raw=[]
            while k<f0: dec.stdout.read(fr); k+=1
        for j in range(k,end):
            b=dec.stdout.read(fr); k+=1
            if len(b)<fr: b=raw[-1]
            x=np.frombuffer(bytearray(b),np.uint8); y=x[:w*h].reshape(h,w); u=x[w*h:w*h*5//4].reshape(h//2,w//2); z=x[w*h*5//4:].reshape(h//2,w//2)
            for a,bb,L in cu:
                if a<=j<bb: blend(L,min(1,(j-a+1)/4,(bb-j)/4),y,u,z)
            raw.append(x.tobytes())
        keep=[(end-len(raw)+q,x) for q,x in enumerate(raw)][-60:]; skip=len(raw)-(e-s)
        KF=','.join('%.6f'%max(0,(D[g]-f0-.5)/FPS) for g in G if ws<=g<e)
        osz=HD(e)-HD(s); dur=(e-s)/FPS; gs=[g for g in G if s<=g<e]; gz=[HD(y)-HD(x) for x,y in zip(gs,gs[1:]+[e])]; W=sum(ws<=g<s for g in G); buf=b''.join(raw); V={}
        def enc(qq):
            """양자화 값을 고정한 판 → GOP 조각들"""
            if qq not in V:
                args=[FF,'-v','error','-f','rawvideo','-pix_fmt','yuv420p','-s',f'{w}x{h}','-r','30','-i','-','-c:v','mpeg2video','-threads','1','-q:v',str(qq),'-qmax','28','-intra_vlc','1','-non_linear_quant','1','-sc_threshold','1000000000','-g','600','-force_key_frames',KF,'-bf','2','-b_strategy','0','-mbd','2']+il+['-f','mpeg2video','-']
                r0=subprocess.run(args,input=buf,capture_output=True); x=r0.stdout
                if r0.returncode or r0.stderr: print('부호화 경고',n,qq,r0.returncode,r0.stderr[-300:],len(buf)//fr,flush=True)
                if x.endswith(b'\0\0\1\xb7'): x=x[:-4]
                q=pics(x); g2=[p[0] for p in q if p[4]]; assert len(q)==len(raw) and len(g2)==W+len(gs),(n,len(q),len(raw),len(g2),W+len(gs))
                V[qq]=[x[c:c2] for c,c2 in zip(g2,g2[1:]+[len(x)])][W:]
            return V[qq]
        QS=[2,2.5,3,3.5,4,5,6,7,8,10,12,15,19,24,28]; use=[]; m=0; gr=GE[s]
        if s==gr[0]: go=b''; lag=0
        for i,z in enumerate(gz):
            left=sum(gs[i]<=g<gr[1] for g in G); room=z-lag+(16384 if left>3 else 0); m=max(0,m-2)
            while m<len(QS) and len(enc(QS[m])[i])>room: m+=1
            if m==len(QS):
                # 어두운 장면: 잠깐만 더 늦음을 허용, 끝이면 구간을 넓힘
                m=0; room=z-lag+49152
                if left<=3: raise Short(gr[0],i,z)
                while m<len(QS)-1 and len(enc(QS[m])[i])>room: m+=1
                if len(enc(QS[m])[i])>room: raise Short(gr[0],i,z)
            x=enc(QS[m])[i]; go+=x; lag=max(0,lag+len(x)-z); use.append(QS[m])
        qs.append((round(sum(use)/len(use),1),max(use)))
        if e<gr[1]: continue
        s=gr[0]; o=go; osz=HD(e)-HD(s); dur=(e-s)/FPS
        if lag or len(o)>osz: raise Short(s,-1,lag)
        Q=pics(o); assert len(Q)==e-s,(n,len(Q),e-s)
        if '-d' in sys.argv: [print(''.join(('|' if x[4] else '')+'?IPB'[x[2]]+str(x[3])+' ' for x in X[:50])) for X in (P[s:e],Q)]
        dif=sum((Q[j][2],Q[j][3],Q[j][4])!=(P[s+j][2],P[s+j][3],P[s+j][4]) for j in range(e-s))
        if '-d' in sys.argv:
            for j in range(e-s):
                if (Q[j][2],Q[j][3],Q[j][4])!=(P[s+j][2],P[s+j][3],P[s+j][4]): print('첫 차이',j,[''.join(('|' if x[4] else '')+'?IPB'[x[2]]+str(x[3])+' ' for x in X[max(0,j-4):j+20]) for X in (P[s:e],Q)]); break
        # 그림마다 원본 시작 위치에 맞춰 0 채움
        out=bytearray(); base=HD(s); late=0
        for j in range(e-s):
            a=o[Q[j][0]:(Q[j+1][0] if j+1<len(Q) else len(o))]; tg=HD(s+j)-base; rest=len(o)-Q[j][0]
            if len(out)<tg: out+=bytes(min(tg,osz-rest)-len(out)) if min(tg,osz-rest)>len(out) else b''
            late=max(late,len(out)-tg); out+=a
        out+=bytes(osz-len(out)); assert len(out)==osz
        new[s]=(HD(s),bytes(out)); stat.append((e-s,round(osz*8/dur/1000),round(len(o)*8/dur/1000),late,dif))
    dec.kill(); dec.stdout.close()
    V=bytearray(v)
    for a,b in new.values(): V[a:a+len(b)]=b
    assert len(V)==len(v); i=0
    for a,c in M: d[a:a+c]=V[i:i+c]; i+=c
    os.makedirs(OUT,exist_ok=True); open(OUT+n.replace('/','_')+'.PSS','wb').write(d); print(n,f'{w}x{h}','자막',len(cu),'구간(장,원본kbps,새kbps,늦음바이트,구조차이)',stat,'양자화',qs,flush=True)
if __name__=='__main__':
    for n in sys.argv[1:]:
        if n!='-d': do(n)
