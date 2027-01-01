"""번역(tr/s_*.txt) → 석세스 스크립트 재조립"""
import sys,os,re,json,struct,glob;sys.path.insert(0,'tools');import scr,kc,stub
from lines import blocks,group,INS
TOK=re.compile(r'(\{[^}]*\}|<(?:은|이|을|과|으|이다|아)>)')
NW={'27':3,'31':3,'32':5,'41':4,'6d':2,'70':4,'71':4,'74':4,'75':4,'89':4,'8a':4}
def norm(s):
    s=re.sub(r'\.{3,}',lambda m:'…'*max(1,round(len(m[0])/3)),s);s=s.replace('·'*3,'…')
    return s
CW={};CF={};TAIL=set()                      # 불러오는 토막 글: 첫 낱말 폭 · 전체 폭 · 조사가 이어 붙는 블록
def calls(d,T):
    t=scr.table(d);B={a:I for a,b,I in blocks(d)}
    def reach(x,dep,seen):
        a=t[x]
        if a not in B or x in seen or dep>4:return []
        seen.add(x);o=[]
        for g in group(B[a]):
            if g[0]=='ln':
                v=T.get((g[1]==6,g[2]),'')
                if v.strip() and '/' not in v and '{' not in v and len(v)<=17:o.append((a,v.strip()))
            elif g[1][1] in(2,3,7,9,0x63,0x69) and g[1][3] and 0<g[1][3][-1]<len(t):o+=reach(g[1][3][-1],dep+1,seen)
        return o
    N={int(x) for v in T.values() for x in re.findall(r'\{c[^:}]*:(\d+)',v)}|{g[1][3][-1] for I in B.values() for g in group(I) if g[0]=='op' and g[1][1]==0x6a and g[1][3] and g[1][3][-1]<len(t)}
    for n in N:
        R=reach(n,0,set())
        if R:CW[n]=min(9,max(len(v.split(' ')[0]) for _,v in R));CF[n]=max(len(v) for _,v in R);TAIL.update(a for a,_ in R)
def width(x,full=0):
    if x[0]=='{':
        k=x[1:-1].split(':')[0].split('.')[0]
        if k=='c':return (CF if full else CW).get(int(x[1:-1].split(':')[1]),3)
        return 3 if k=='c' else NW.get(k,3)
    if x[0]=='<' and len(x)>2:return 1
    return 1
def cells(s):
    """문장 → 원소 목록(글자·토큰·조사)"""
    o=[]
    for p in TOK.split(s):
        if not p:continue
        if p[0]=='{' or (p[0]=='<' and p[1:-1] in stub.JO and p[-1]=='>'):o.append(p)
        else:o+=list(p)
    return o
def enc(o,n,follow=0):
    """원소 목록 → [코드 | 토큰]. n: 원소 다음 낱말 길이 계산"""
    r=[]
    for i,x in enumerate(o):
        if x[0]=='{':r.append(x)
        elif x[0]=='<' and len(x)>1:r.append(stub.JOS+stub.JO[x[1:-1]])
        elif x=='/' :r.append(0xffe)
        elif x==' ':
            w=0;j=i+1
            while j<len(o) and o[j] not in(' ','/'):w+=width(o[j]);j+=1
            if j==len(o):w+=follow
            r.append(stub.SP+min(w,15))
        elif x in stub.HALF:r.append(stub.HW+stub.HALF.index(x))
        else:r.append(kc.code(x))
    return r
def pack12(c):
    c=list(c)+[0xfff];b=''.join('%03x'%x for x in c)
    b+='f'*(-len(b)%4)
    return b''.join(struct.pack('<H',int(b[i:i+4],16)) for i in range(0,len(b),4))
def op(x):
    _,o,hi,a,t=x
    if o==0:return struct.pack('<H',hi<<8)+pack12(t)
    if o is None:return struct.pack('<H',hi)
    return struct.pack('<%dH'%(1+len(a)),o|hi<<8,*a)
def loadtr():
    U=json.load(open('src_index.json',encoding='utf8'));T={}
    for f in sorted(glob.glob('tr/s_*.txt')):
        for l in open(f,encoding='utf8'):
            p=l.rstrip('\n').split('\t',1)
            if len(p)==2 and p[0].isdigit():T[int(p[0])]=p[1]
    P={int(k):v for k,v in json.load(open('pre.json',encoding='utf8')).items()};P.update(T);T=P
    return {(bool(U[k][0]),U[k][1]):v for k,v in T.items() if k<len(U)},len(U)
def line(g,s,follow=0):
    """번역문 s를 줄 g의 자리에 넣을 명령 바이트로"""
    from lines import tok
    ops={}
    for x in g[3]:
        if x[1]!=0:ops.setdefault(tok(x),[]).append(x)
    c=enc(cells(norm(s)),0,follow)
    if s[:1]==' ' and g[2][:1]=='　':c[0]=0        # 선택지·들여쓰기의 앞 빈칸: 커서가 놓일 한 칸을 그대로 둠
    out=b'';cur=[];hi=g[1];first=True
    for x in c+[None]:
        if isinstance(x,int):cur.append(x);continue
        if cur or first:
            out+=struct.pack('<H',(hi if first else 6)<<8)+pack12(cur);first=False;cur=[]
        if x is not None:out+=op(ops[x].pop(0))
    assert not any(ops.values()),(g[2],s)
    return out
OA={};NLOG=[];LEAD=[];FLOG=[];W1=17
COL=(0x4b,)                                  # 글 흐름을 끊지 않는 명령(색)
SUF=re.compile('<이다>잖아|임다|이었슴까|잖아|라고 말해|를 줬지만|하는구나')   # 앞말에 붙여 써야 하는 줄 머리
SUFN=[]
GAPU=('이거야말로','그래서','아무래도 {27}<은>','그 이름도','아무래도','오늘은','무슨 일일까','선수 같은','아직','그 근력','근력','민첩','기술','변화구 기술','정신력','(자신이 없다면 이','그것보다 이제부터','제휴 중인','하시모리 감독','같다는 이유로','요미우리에서','오릭스에서','미국에서','그건','의 야구는','아, 나는','(이시루)','(붕어 초밥)','양키즈에','잡는 연습','그때를 위해','완벽할 테니','엄청난')
JOSA=re.compile(r'(이|가|을|를|은|는|의|에|에게|와|과|도|로|으로|만|까지|부터|라고|라는|이라고|이라는)([ /.,!?]|$)')
GAP1F=('오, 지금의','요즘','이제 슬슬,','그 친구는','아무래도 {27}<은>','멋지게')   # 뒤에 변수 이름(0x1f)이 오는 곳
GAPN=[]
def gap(GG,VV,sk):
    """색만 바뀌거나(0x4b) 토막 글을 부르며(0x6a) 바로 이어지는 문구 사이의 빠진 빈칸을 넣음"""
    for i in range(len(GG)):
        u=VV.get(i)
        if GG[i][0]!='ln' or not u or i in sk or u[-1] in ' /　':continue
        j=i+1
        while j<len(GG) and (j in sk or GG[j][0]=='op' and GG[j][1][1] in COL):j+=1
        if j==len(GG):continue
        if GG[j][0]=='op':
            if GG[j][1][1]==0x1f and u.endswith(GAP1F):VV[i]=u+' ';GAPN.append((u[-12:],'<변수>'));continue
            if GG[j][1][1]!=0x6a:continue
            v='가나'
        else:v=VV.get(j)
        if not v or v[0] in ' /　' or not re.match('[가-힣A-Z「(]',v) or JOSA.match(v):continue
        if u=='<이>' and v.startswith(('퍼시픽','센트럴')) or u[-1] in ',.!?~' and v[0]!='(' or u.endswith(GAPU) or u.endswith('그래,'):VV[i]=u+' ';GAPN.append((u[-12:],v[:10]))
NLADD=[]
def nlfix(GG,VV,sk):
    """원문은 줄이 바뀌는데 번역에서 줄바꿈이 빠져 뒷글과 달라붙는 곳에 줄바꿈을 되살림"""
    for i in range(len(GG)):
        u=VV.get(i)
        if GG[i][0]!='ln' or not u or i in sk or not GG[i][2].rstrip('　').endswith('/') or u[-1] in ' /　' or u.endswith(GAPU):continue
        for j in range(i+1,len(GG)):
            if j in sk:continue
            if GG[j][0]=='ln':
                v=VV.get(j)
                if v and v[0] not in ' /　,.!?~…)」』' and v[0]!='<' and not JOSA.match(v) and not re.match('다[.!]|데이|임다|입니다',v):VV[i]=u+'/';NLADD.append((u[-14:],v[:12]))
                break
            o=GG[j][1][1]
            if o in(0x22,0x24,0x25,0x26,1,2,3,6,7,8,9,0x69):break
            if o in(0x6a,0x1f,0x6d,0x89,0x74,0x27):VV[i]=u+'/';NLADD.append((u[-14:],'%x'%o));break
def last_(GG,gi):
    """토막 글의 마지막 줄인가(뒤에 줄바꿈·창 넘김·다른 문구가 없음)"""
    return not any(g[0]=='ln' or g[1][1] in(0x22,0x24,0x25,0x26) for g in GG[gi+1:])
def flow(GG,VV,sk,a):
    """색이 바뀌는 자리의 낱말 길이(FO)와, 폭을 넘쳐 어색하게 남은 줄 뒤의 줄바꿈을 빈칸으로 바꿀 곳(SPC). VV 의 '/' 도 고침"""
    FO={};SPC={}
    Q=[gi for gi in range(len(GG)) if gi not in sk]
    for gi in Q:                              # 낱말이 끊기는 줄바꿈은 없앰
        if GG[gi][0]=='op' and GG[gi][1][1]==0x22:
            i=gi-1;j=gi+1
            while i>=0 and GG[i][0]=='op' and GG[i][1][1] in COL:i-=1
            while j<len(GG) and GG[j][0]=='op' and GG[j][1][1] in COL:j+=1
            if i>=0 and j<len(GG) and GG[i][0]==GG[j][0]=='ln' and VV.get(i) and VV.get(j) and SUF.match(VV[j]) and VV[i][-1] not in '.!?~,… /':SPC[gi]=None;SUFN.append((VV[i],VV[j]))
    Q=[gi for gi in Q if gi not in SPC]
    # 이어진 낱말 길이: 다음 문구의 첫 낱말
    def first(i):
        w=0
        for gi in Q[i+1:]:
            g=GG[gi]
            if g[0]=='op':
                if g[1][1] in COL or g[1][1] in(0x1f,0x17):continue
                if g[1][1]==0x6d:w+=2;continue
                return w+CW.get(g[1][3][-1],3) if g[1][1]==0x6a and g[1][3] else w
            v=VV.get(gi)
            if v is None:return w
            for x in cells(norm(v)):
                if x in(' ','/','　'):return w
                w+=width(x)
        return w
    for i,gi in enumerate(Q):
        if GG[gi][0]=='ln' and VV.get(gi):FO[gi]=first(i)
    # 화면 흉내: 줄마다 (gi, 원소 자리)
    col=0;ov=False;last='';E=[]
    for i,gi in enumerate(Q):
        g=GG[gi]
        if g[0]=='op':
            if g[1][1]==0x22:E.append(('n',gi,None))
            elif g[1][1] in(0x24,0x25,0x26,1,0x69,0x1f):E.append(('p',gi,None))
            elif g[1][1] not in COL:E.append(('o',gi,None))
            continue
        v=VV.get(gi)
        if v is None:E.append(('p',gi,None));continue
        C=cells(norm(v))
        for j,x in enumerate(C):
            if x=='/':E.append(('n',gi,j))
            elif x==' ':
                w=0;k=j+1
                while k<len(C) and C[k] not in(' ','/'):w+=width(C[k]);k+=1
                if k==len(C):w+=FO[gi]
                E.append(('s',gi,j,w))
            else:E.append(('c',gi,j,x))
    cut={}
    for i,e in enumerate(E):
        if e[0]=='p':col=0;ov=False;last='';continue
        if e[0]=='o':continue
        if e[0]=='c':
            col+=width(e[3],1);last=e[3]
            if col>W1:col-=W1;ov=True
            continue
        if e[0]=='s':
            if col==0 or col+1+e[3]>W1:
                if col:col=0;ov=True;continue
            col+=1;last=' ' if last=='' else last
            continue
        # 줄바꿈
        nx=E[i+1] if i+1<len(E) else None;w=0
        for q in E[i+1:]:
            if q[0]=='c':w+=width(q[3])
            elif q[0]!='o':break
        sent=last[:1] in '.!?~…' and last[:1] or last in(')','」','』',']')
        if ov and col and nx and nx[0]=='c' and not sent and nx[3] not in('「','『','(','·','[','○','×','→') and w:
            FLOG.append((hex(a),e[1],col,w));last=' '
            if e[2] is None:SPC[e[1]]=w
            else:cut.setdefault(e[1],[]).append(e[2])
            if col+1+w>W1:col=0;ov=True
            else:col+=1
            continue
        col=0;ov=False;last=''
    for gi,J in cut.items():
        C=cells(norm(VV[gi]))
        for j in J:C[j]=' '
        VV[gi]=''.join(C)
    return FO,SPC
def runs(d):
    """이어지는 문구 묶음 [(블록,순번,원문)…]"""
    R=[]
    for a,b,I in blocks(d):
        n=-1;cur=[]
        for g in group(I):
            if g[0]!='ln':
                if g[1][1] in(0x22,0x24,0x25,0x26,1,0x69,0x1f) and cur:R.append(cur);cur=[]
                continue
            n+=1;cur.append((a,n,(g[1]==6,g[2])))
        if cur:R.append(cur)
    return R
def over(d):
    O={};M={};ONLY={}
    for l in open('tr/over.txt',encoding='utf8'):
        l=l.rstrip('\n')
        if l and l[0]!='#':
            k,*v=l.split('|');a,n=k.lstrip('!').split(':');O[int(a,16),int(n)]=v
            if k[0]=='!':ONLY[int(a,16),int(n)]=v
    R=runs(d);K={};X={}
    for r in R:
        for i,x in enumerate(r):
            if (x[0],x[1]) in ONLY:
                for y,z in zip(r[i:],ONLY[x[0],x[1]]):X[y[0],y[1]]=z
                O.pop((x[0],x[1]));continue
            if (x[0],x[1]) in O:v=O.pop((x[0],x[1]));K.setdefault(r[i][2],[]).append(([y[2] for y in r[i:i+len(v)]],v));assert i+len(v)<=len(r),(x,v,[y[2][1] for y in r[i:]])
    assert not O,O
    for r in R:
        for i,x in enumerate(r):
            for s,v in K.get(x[2],()):
                if [y[2] for y in r[i:i+len(s)]]==s:
                    for y,z in zip(r[i:],v):M[y[0],y[1]]=z
    M.update(X);M['R']=R;return M
def refs(name,r):
    """스크립트 주소를 직접 쓰는 코드 고치기"""
    import xref
    global _X
    try:_X
    except NameError:_X=xref.find()
    v,=struct.unpack_from('<I',r,8);n=0
    for t,l,a,x in _X[name]:
        if t!='c' or x in(0x9c0060,0x9c0110):continue
        y=OA[x];w,=struct.unpack_from('<I',r,l);z,=struct.unpack_from('<I',r,a)
        struct.pack_into('<I',r,l,w&0xffff0000|((y+0x8000)>>16));struct.pack_into('<I',r,a,z&0xffff0000|(y&0xffff));n+=1
    return n
def build(d,verbose=1):
    T,n=loadtr();calls(d,T);t=scr.table(d);M={};bad=[];OV=over(d);R=OV.pop('R')
    # 이름 뒤 읽는 법 괄호가 이름과 똑같으면 뺀다
    ql=lambda s:re.sub(r'[ /]','',s);nd=0;nl=0
    for r in R:
        for x,y in zip(r,r[1:]):
            u=OV.get((x[0],x[1])) or T.get(x[2]) or '';v=OV.get((y[0],y[1])) or T.get(y[2]) or ''
            m=re.match(r'\s*\(([^()]+)\)',v)
            if m and ql(u).endswith(ql(m[1])) and '（' in y[2][1]:OV[y[0],y[1]]=v[m.end():];nd+=1
    if verbose:print('겹친 읽기 뺌',nd)
    base=scr.START;st,H,L=stub.build(base);out=bytearray(st);miss=0
    while len(out)%4:out+=b'\0'
    A={};HZ=re.compile(r'[^{}/　・ー。、！？…]')
    for a,b,I in blocks(d):
        A[a]=base+len(out)
        ln=-1;GG=group(I);sk1=set();LN=[q for q in range(len(GG)) if GG[q][0]=='ln']
        def tr(n):
            q=LN[n];o=GG[q][2];v=OV.get((a,n))
            if v is None:v=M.get((a,o))
            if v is None:v=T.get((GG[q][1]==6,o))
            return punct(o) if v is None else v
        for n in range(1,len(LN)):           # 읽기 괄호를 뺀 이름 뒤의 줄바꿈은 없앰(한 줄에 들어갈 때)
            o=GG[LN[n]][2]
            if o.lstrip('　')[:1]!='（' or '）' not in o or re.search('（.*?[〈원문〉-龥？！].*?）',o):continue
            u=tr(n-1);v=tr(n)
            if not re.match(r'[ 가-힣ー　＝・]+/?$',u) or '/' in u:continue
            def br(p,q):                     # 두 줄 사이: 줄바꿈 하나와 색뿐이면 그 자리
                Z=range(LN[p]+1,LN[q]);w=[z for z in Z if GG[z][1][1]==0x22]
                return None if any(GG[z][1][1] not in(0x22,0x4b) for z in Z) or len(w)>1 else w
            w1=br(n-1,n)
            if w1 is None:continue
            m=re.match(r'\s*\(([^()]+)\)',v)
            if m and ql(u).endswith(ql(m[1])):v=v[m.end():]
            elif v.lstrip()[:1]=='(':continue
            w=0;p=n-2;q=LN[n-1]-1
            while q>=0 and (GG[q][0]=='ln' or GG[q][1][1]==0x4b):
                if GG[q][0]=='ln':w+=sum(map(width,cells(tr(p).split('/')[-1])));p-=1
                q-=1
            w+=sum(map(width,cells(u)));cw=lambda t:sum(map(width,cells(t.split('/')[0])))
            if w1:
                if w+cw(v)>17:continue
                OV[a,n]=v;sk1.add(w1[0]);nl+=1;NLOG.append((u,v,w))
            if not v.strip() and n+1<len(LN):
                w2=br(n,n+1);x=tr(n+1)
                if w2 and w+cw(x)<=17 and x[:1]!='(':sk1.add(w2[0]);nl+=1;NLOG.append((u,'→',x,w))
        ln=-1
        fr=False                              # 줄머리(줄바꿈·창 넘김 바로 뒤)
        VV={}
        for gi,g in enumerate(GG):
            ln+=g[0]=='ln'
            if gi in sk1:continue
            if g[0]=='op':
                if g[1][1] in(0x22,0x25,0x26,0x24):fr=True
                elif g[1][1] not in(0x4b,0x4f,0x51,0x58,0x50,0x52,0x49,0x4a):fr=False
                continue
            f0,fr=fr,False
            s=g[2];k=(g[1]==6,s)
            if (a,ln) in OV:v=OV[a,ln]
            elif (a,s) in M:v=M[a,s]
            elif k in T:v=T[k]
            elif not HZ.search(re.sub(r'\{[^}]*\}','',s)):v=punct(s)
            else:v=None
            if v is not None and f0 and v[:1]==' ' and v.strip() and s[:1]!='　':v=v.lstrip(' ');LEAD.append(v)
            VV[gi]=v
        nlfix(GG,VV,sk1);gap(GG,VV,sk1)
        FO,SPC=flow(GG,VV,sk1,a)
        for gi,g in enumerate(GG):
            OA[(g[1] if g[0]=='op' else g[3][0])[0]+scr.B]=base+len(out)
            if gi in sk1:continue
            if g[0]=='op':
                if gi in SPC and SPC[gi] is None:continue
                if gi in SPC:out+=struct.pack('<H',0x600)+pack12([stub.SP+min(SPC[gi],15)])
                else:out+=op(g[1])
                continue
            v=VV[gi];s=g[2]
            if v is None:
                miss+=1
                for x in g[3]:out+=op(x)
                continue
            try:out+=line(g,v,(FO.get(gi,0) or 4*(v[-1:]==' ' and gi+1<len(GG) and GG[gi+1][0]=='op' and GG[gi+1][1][1]==0x69))+(a in TAIL and ' ' in v.strip() and '/' not in v and last_(GG,gi)))
            except Exception as e:
                bad.append((s,v,repr(e)))
                for x in g[3]:out+=op(x)
    global AMAP;AMAP=A
    room=scr.TAB-base
    if verbose:print('줄바꿈 되살림',len(NLADD),sorted(set(NLADD)))
    if verbose:print('이음매 빈칸',len(GAPN),sorted(set(GAPN)))
    if verbose:print('어미 앞 줄바꿈 뺌',len(SUFN),SUFN);print('이름 뒤 줄바꿈 뺌',nl);print('스크립트',len(out),'한도',room,'미번역 줄',miss)
    assert len(out)<=room
    if bad:print('적용 실패',len(bad),bad[:3])
    r=bytearray(d);p=base-scr.B;r[p:p+room]=out+bytes(room-len(out))
    nt=[A[x] if x in A else x for x in t]
    assert all(x in A or x==scr.TAB or not scr.START<=x<scr.TAB for x in t)
    struct.pack_into('<%dI'%len(nt),r,scr.TAB-scr.B,*nt)
    n=refs('BIN/SCS_MAIN.BIN',r);assert n==25,n
    for a,x in H:r[a-scr.B:a-scr.B+len(x)]=x
    return bytes(r)
def punct(s):
    s=re.sub('・+',lambda m:'·' if len(m[0])==1 else '…'*max(1,round(len(m[0])/3)),s)
    return s.translate(str.maketrans('　。、！？ー',' .,!?~')).replace('…·','…') if s!='　' else '　'
if __name__=='__main__':
    d=scr.load();r=build(d);t=scr.table(r)
    # 원문 그대로 재조립 검사
    for a,b,I in blocks(d):
        o=b''.join(op(x) for x in I);z=d[a-scr.B:b-scr.B]
        if not z.startswith(o) and not any(x[1] in(1,0x69) for x in I[:-1]):print('재조립 다름',hex(a));break
    else:print('명령 재조립 일치')
