"""일반 모듈 문구·이름표·자판 넣기"""
import sys,json,struct,os,re,glob;sys.path.insert(0,'tools')
from kc import code
from cs import C2U
DW={'ARE_SUB':16,'AREKORE':16,'ARRANGE':17,'CAMP':18,'PENA_INI':19,'PENA_SUB':22,'PENNANT':20,'REC_ROOM':20,'SCENARIO':18,'TIME':18,'SCS_MAIN':16,'NEWS_DIS':21,'MAIN_PRG':18,'DRAFT':24,'OREPENA':20,'SCS_PSEL':14,'SCS_MANA':17,'SCS_GOKU':17,'SCS_CATH':17}
ERR=[]
HW=14   # 페넌트 도움말 창 폭
def cells(s):return sum(1 if c in ' _' or ord(c)<0x80 or c in '·「」『』…' else 2 for c in re.sub(r'\{\d\}','',s))
def wrap(s,W,k=1):
    """낱말 단위 줄바꿈(빈칸을 / 로). k=1: 줄을 W칸 미만으로(꽉 차면 게임이 스스로 줄을 바꿔 빈 줄이 생김), 0: W칸까지, 2: 꽉 찬 줄 뒤에는 줄바꿈을 넣지 않음"""
    if not W:return s
    O=[]
    for L in s.split('/'):
        w=L.split(' ');cur=w[0]
        for x in w[1:]:
            if cells(cur+' '+x)>2*W-(k==1):O.append(cur);cur=x
            else:cur+=' '+x
        O.append(cur)
    return ''.join(x+('' if i==len(O)-1 or k==2 and cells(x)==2*W else '/') for i,x in enumerate(O)) if k==2 else '/'.join(O)
def enc(s,half=0):
    o=[];col=0;i=0
    while i<len(s):
        c=s[i];i+=1
        if c=='{':
            j=s.index('}',i);col=int(s[i:j])<<13;i=j+1;continue
        if c=='/':o.append(0x1ffe);continue
        if c in ' _':o.append(0x1ffd);continue
        if c=='＿':o.append(0);continue
        k=code('−' if c=='—' else c)
        o.append(col|k|(0x1000 if half or ord(c)<0x80 or c in '·「」『』…' else 0))
    return o
def table():
    """{(모듈파일,번호):글}"""
    IX=json.load(open('msrc_index.json'));T={}
    for f,D in json.load(open('mpre.json')).items():
        for n,v in D.items():T[f,int(n)]=(v,1)
    M={}
    for p in sorted(glob.glob('mt/t_*.txt')):
        for l in open(p,encoding='utf8'):
            l=l.rstrip('\n')
            if '\t' in l:
                k,v=l.split('\t',1)
                if v.strip()!='-':M[k]=v
    if os.path.exists('mt/fix.txt'):
        for l in open('mt/fix.txt',encoding='utf8'):
            l=l.rstrip('\n')
            if '\t' in l:
                k,v=l.split('\t',1);M[k]=v
    J=json.load(open('mdup.json'));g=lambda k:(k.split(':')[0]+('' if k.startswith('SLPM') else '.BIN'),int(k.split(':')[1]))
    if os.path.exists('mt/x_dup.json'):
        for a,b in json.load(open('mt/x_dup.json')).items():
            if a not in M and b in M:M[a]=M[b]
    for a,b in J['dup'].items():
        if b in M and a not in M:T[g(a)]=(M[b],0)
    for k,v in M.items():T[g(k)]=(v,0)
    import names10
    HK={}
    for a,b in names10.K.items():
        if re.fullmatch('[ァ-ヶー−]+',a):HK[''.join(chr(ord(c)-0x60) if '〈원문〉'<=c<='〈원문〉' else 'ー' if c=='−' else c for c in a)]=b
    for n,v in J['kana'].items():
        s=IX['AREKORE.BIN'][int(n)][5].replace('　','').replace('−','ー');T['AREKORE.BIN',int(n)]=(HK.get(s,v),2)
    return IX,T
XFIX=[('DRAFT.BIN',0xbf80+14*i,7,t) for i,t in enumerate('요미우리 주니치 히로시마 야쿠르트 요코하마 한신 오릭스 닛폰햄 세이부 긴테쓰 롯데 다이에'.split())]
XFIX+=[('DRAFT.BIN',0xc030+10*i,5,t) for i,t in enumerate(('1순위','2순위','3순위'))]
XFIX+=[('MAIN_PRG.BIN',0x9e350+24*i,7,t) for i,t in ((0,'요미우리'),(2,'히로시마'),(4,'요코하마'),(5,'한신'),(8,'세이부'),(9,'긴테쓰'),(12,'쇼난'))]
XFIX+=[('MAIN_PRG.BIN',0x9eba0+22*i,7,t) for i,t in ((0,'요미우리'),(2,'히로시마'),(4,'요코하마'),(5,'한신'),(8,'세이부'),(9,'긴테쓰'),(12,'쇼난'))]
# (파일, 위치, 끝표시까지 칸 수, 글): 원래 칸 뒤의 빈자리까지 쓰는 짧은 이름
def xfix(R):
    for f,o,n,t in XFIX:
        k=f if f[:4]=='SLPM' else 'BIN/'+f;d=R.setdefault(k,bytearray(open_(k)));z=open_(k)
        w=struct.unpack_from('<%dH'%n,z,o);i=next(i for i,x in enumerate(w) if x&0x1fff==0x1fff);E=w[i];assert i>=2 and all(x in(0,E) for x in w[i:]),(f,hex(o),w)
        e=enc(t);assert len(e)<n,(f,t);e+=[E]*(n-len(e));struct.pack_into('<%dH'%n,d,o,*e)
# 앞에 다른 자료가 붙어 있어 표에서 빠진 문구: (파일, 위치, 칸 수, 글, 폭)
XTRA=[('SCS_MAIN.BIN',0x1b1950,16,'이전 화면으로 돌아갑니다.',0),('SCS_MAIN.BIN',0x1b1994,16,'컨트롤러 설정을 바꿉니다.',0),('SCS_MAIN.BIN',0x1b19d8,16,'이벤트 진동을 설정합니다.',0),
 ('SCS_MAIN.BIN',0x1b19fa,16,'경기 설정과는 별개입니다.',0),('SCS_MAIN.BIN',0x1b1a1c,16,'긴 이벤트를 짧게 줄입니다.',0),('SCS_MAIN.BIN',0x1b1a60,16,'선수에게 음성을 배정합니다.',0),
 ('SCS_MAIN.BIN',0x1b1aa4,16,'저장 후 종료합니다. 앞서',0),('SCS_MAIN.BIN',0x1b1ac6,16,'저장한 데이터는 덮어씁니다.',0),('SCS_MAIN.BIN',0x1b1ae8,16,'석세스를 포기하고 끝냅니다.',0),('SCS_MAIN.BIN',0x1b1b0a,16,'도중 데이터는 삭제됩니다.',0),
 ('SCS_MAIN.BIN',0x1ae9a8,5,'투심',0),('SCS_MAIN.BIN',0x1ae9b8,5,'투심',0)]
XTRA+=[('SCS_MAIN.BIN',0x1af090+16*i,t[1],t[0],0) for i,t in enumerate((('투수',2),('포수',2),('내야수',3),('외야수',3),('투수',2),('포수',2),('1루수',3),('2루수',3),('3루수',3),('유격수',3),('외야수',3)))]
XTRA+=[('SCS_MAIN.BIN',0x6e440+32*i,n,t,0) for i,(t,n) in enumerate((('갓 브라이언',9),('도니 브라운',8),('토니 브라운',8),('올리버 드리튼',9),('보먼 뱅가드',10),('테리 마일맨',9)))]
XTRA+=[('AREKORE.BIN',0x20460,7,'번트를 잘한다',0),('ARRANGE.BIN',0x4a640,29,'컴퓨터가 사용할 때의/팀 방침을 정해 주십시오',17),('DRAFT.BIN',0x1e050,7,'확인합니다.',0),('SCS_GOKU.BIN',0x37c0,19,'자이언츠에 빌리러 갑니다.',0),
 ('OREPENA.BIN',0x7bdfe,15,'[3번 홀, 쇼트홀]',0),
 ('SCENARIO.BIN',0xd4a0,108,'작년 압도적인 힘으로 일본제일에 오른 하라 자이언츠지만, 올해는 부상자의 영향도 있어 한신에 독주를 허용했다. 남은 경기에서 마지막 오기를 보이고픈 하라 감독에게 타츠노리 콜은 울릴까...',18)]
XFIX+=[(f,b+(20 if f[0]=='S' else 16)*i,8,t) for f,b in (('SLPM_654.45',0x1ad750),('GAMEPLAY.BIN',0x15adf0)) for i,t in enumerate('랜드퀴스트 화이트사이드 카즈야마 이가라시료 이가라시타 T.우즈 페르난데스 뽀글이카리 야구마스크'.split())]
def xtra(R):
    for f,o,n,t,W in XTRA:
        k=f if f[0:4]=='SLPM' else 'BIN/'+f;z=open_(k);n=0
        while struct.unpack_from('<H',z,o+2*n)[0]&0x1fff!=0x1fff:n+=1
        assert n<150 and not (n<4 and len(t)>4),(f,hex(o),n)
        if n<10 and t[-1]!='.' and n<len(enc(t)):print('칸',f,hex(o),n,t)
        d=R.setdefault(k,bytearray(open_(k)));z=open_(k);w=struct.unpack_from('<%dH'%(n+1),z,o)
        assert w[n]&0x1fff==0x1fff and all(x&0x1fff!=0x1fff for x in w[:n]),(f,hex(o),[C2U.get(x&0xfff,hex(x)) for x in w])
        e=enc(wrap(t,W));assert len(e)<=n,(f,t,len(e),n);struct.pack_into('<%dH'%n,d,o,*(e+[0]*(n-len(e))))
BASE={'PENNANT.BIN':0x9e9000,'OREPENA.BIN':0xb92000}
RELOC={'PENNANT.BIN':{0x65ff8:'요미우리',0x66000:'주니치',0x66008:'요코하마',0x66020:'히로시마',0x66028:'한신',0x66040:'세이부',0x66070:'긴테쓰'},
 'OREPENA.BIN':{0x63e30:'히로시마',0x63e40:'요코하마',0x63e50:'니시노미야',0x63e68:'토코로자와',0x63e70:'후쿠오카',0x66da0:'요미우리',0x66da8:'주니치',0x66db0:'히로시마',0x66dc8:'요코하마',0x66dd0:'한신',0x66de8:'세이부',0x66df8:'긴테쓰',0x65ab8:'사와무라상'}}
def reloc(R,IX,SL):
    """칸이 모자란 짧은 이름을 긴 설명문 뒤의 남는 자리로 옮기고 포인터를 바꿈"""
    for f,D in RELOC.items():
        if f=='PENNANT.BIN':continue   # xname.py 가 처리
        k='BIN/'+f;d=R[k];z=open_(k);P=[]
        for o,cap,n in sorted(SL.get(f,[]),key=lambda a:a[2]-a[1])[:16]:
            a=(o+2*n+2+7)&~7;b=o+2*cap
            if b-a>=12:struct.pack_into('<H',d,o+2*n,0xffff);P.append([a,b])
        for o,t in D.items():
            e=enc(t)+[0xffff];q=BASE[f]+o;L=[i for i in range(0,len(z)-3,4) if z[i:i+4]==struct.pack('<I',q)];assert L,(f,hex(o))
            i=0
            while z[o+2*i:o+2*i+2]!=b'\xff\xff':i+=1
            c=((o+2*i+2+7)&~7)-o
            if 2*len(e)<=c and not any(z[o+2*i+2:o+c]):struct.pack_into('<%dH'%(c//2),d,o,*(e+[0xffff]*(c//2-len(e))));continue
            p=next(p for p in P if p[1]-p[0]>=2*len(e));struct.pack_into('<%dH'%len(e),d,p[0],*e)
            for i in L:struct.pack_into('<I',d,i,BASE[f]+p[0])
            p[0]=(p[0]+2*len(e)+7)&~7
SKIP=json.load(open('mskip.json'))
PTR=[]
NO={'CAMP.BIN','OB_VS_R.BIN'}
CUT={'OREPENA':{*range(30,209),*range(325,340),*range(3510,3570)},'PENNANT':{*range(17,36),*range(129,194)},'MAIN_PRG':{*range(85,100)},'NEWS_DIS':{*range(61,65),*range(334,338)}}
def apply(R,quiet=0):
    IX,T=table();n=0;SL={}
    for (f,k),(s,src) in T.items():
        if s.strip()=='-' or not s.strip() or '#' in s:continue
        o,cap,kind,W,lead,jp=IX[f][k];j=SKIP.get(f,{}).get(str(k),0)
        if j and (f in NO or f=='PENA_INI.BIN'):continue
        o+=2*j;cap-=j;key='BIN/'+f if f.endswith('.BIN') else f
        if o%4==2 and key[:4]=='BIN/':      # 자기 모듈 주소값의 위쪽 절반을 글자로 잘못 읽은 항목은 건드리지 않음(SCS_MANA 0~3, CAMP 0·16)
            z=open_(key);v,=struct.unpack_from('<I',z,o-2);b,=struct.unpack_from('<I',z,8)
            if v%4==0 and b+0x80<=v<b+len(z)+0x40000 and v&0xffff:PTR.append('%s:%d'%(f[:-4],k));continue
        d=R.setdefault(key,None)
        if d is None:R[key]=d=bytearray(open('ext/'+key,'rb').read())
        org=struct.unpack_from('<%dH'%cap,open_(key),o);h=sum(0x1000<=x&0x1fff<0x1ffd for x in org);fu=sum(0<x&0x1fff<0x1000 for x in org)
        half=h>fu;m=f[:-4]
        if m=='PENNANT' and 248<=k<=326:s=wrap(s,HW,1);W=HW
        if kind=='A':
            w=W or (max(map(len,re.sub(r'\{\d\}','',jp).split('/'))) if '/' in jp else 0) or (DW.get(m,20) if cap>DW.get(m,20) else 0)
            w={('MAIN_PRG',3):18}.get((m,k),18 if m=='SCENARIO' and cap==108 else 7 if m=='SCS_PSEL' and cap>=28 else w)   # 앞 찌꺼기 때문에 폭이 잘못 잡힌 것
            if m=='SCS_PSEL' and cap>=28 and src==1:s=s.replace('/',' ')
            if src!=1 or '/' not in s:s=wrap(s,w,2 if m=='SCS_PSEL' else 1)
        if src==2 and len(s)>cap:half=1
        e=enc(s,half)
        if len(e)>cap and kind=='A':   # 끝표시 뒤 8바이트 정렬 여유
            q=o+2*cap;z=((q+2+7)&~7)
            if not any(open_(key)[q+2:z]) and struct.unpack_from('<H',open_(key),q)[0]&0x1fff==0x1fff:
                x=(z-2-o)//2
                if len(e)<=x:end=open_(key)[q:q+2];e+=[0]*(x-len(e));struct.pack_into('<%dH'%x,d,o,*e);d[z-2:z]=end;n+=1;continue
        if len(e)>cap and s[0] in ' _':s=s[1:];e=enc(s,half)
        if len(e)>cap and s and s[-1] in ' _':e=e[:-1]
        if len(e)>cap:
            # 끝표시 뒤 8바이트 정렬 여유
            ERR.append('%s:%d 길이 %d>%d %s | %s'%(m,k,len(e),cap,s,jp));continue
        if kind=="A" and cap>=12:SL.setdefault(f,[]).append((o,cap,len(e)))
        if len(e)<cap and k in CUT.get(m,()) and o%8==0:   # 다른 글 사이에 끼워 넣는 이름: 빈칸으로 채우지 않고 바로 끝냄
            q=o+2*cap;z=(q+2+7)&~7;y=open_(key)
            if y[q:q+2]==b'\xff\xff' and not any(y[q+2:z]):e.append(0xffff)
        e+=[0]*(cap-len(e));struct.pack_into('<%dH'%cap,d,o,*e);n+=1
    xtra(R);xfix(R);reloc(R,IX,SL)
    d=R['BIN/OREPENA.BIN'];assert struct.unpack_from('<3H',d,0x68c42)==(0x30,2,0)      # 입소 첫 장면: "타이거스숙소"가 붙어서 구단 이름 대신 "숙소 앞"
    struct.pack_into('<6H',d,0x68c42,0,*enc('숙소 앞'),0xffff)
    struct.pack_into('<3H',d,0x63e90,*enc('의_'),0xffff)      # "타이거스의 기숙사"
    for p,w in((0x7da48,'오렌지 검정 다음'),(0x7dae8,'코르크 파랑 다음'),(0x7db88,'갈색 빨강 다음'),(0x7dc78,'나무 검정 다음'),(0x7dd18,'나무&검정 검정&나무 다음'),(0x7ddb8,'노랑 빨강 다음')):      # 글러브·배트 색: 줄바꿈 글자로 묶어 두 글자씩
        n=0
        while struct.unpack_from('<2H',d,p+2*n)!=(0xffff,0xe):n+=1
        v=[]
        for i,x in enumerate(w.split()):v+=([0x1ffe,0] if i else [])+[0x1054 if c=='&' else enc(c)[0] for c in x]
        assert len(v)<=n<20,(w,len(v),n);struct.pack_into('<%dH'%n,d,p,*v,*[0]*(n-len(v)))
    for p in(0x8da14,0x8da54,0x8daea,0x8db44,0x8db80,0x8dbe8):      # 전화 장면의 (〈원문〉) → 어머니
        w=struct.unpack_from('<3H',d,p);assert (w[0],w[2])==(0x2d,0x2e),(hex(p),w);struct.pack_into('<3H',d,p,*enc('어머니'))
    assert struct.unpack_from('<H',open_('BIN/OREPENA.BIN'),0x66f7a)[0]==0xffff;struct.pack_into('<H',d,0x66f78,*enc('홈'))      # 은퇴 엔딩 성적 줄: 〈원문〉(홈런)·타점·도·율
    assert struct.unpack_from('<I',d,0x13744)[0]==0x24a55e90;struct.pack_into('<I',d,0x13744,0x24a55e92)      # "아나운서 시호"(직업과 이름 사이는 '의' 없이 빈칸만)
    import names10,ime,elfmsg
    print('ELF 안내문',elfmsg.apply(R,ERR)) if 'SLPM_654.45' in R else 0
    nm=dict()
    for f,k in names10.apply(R):nm[f]=nm.get(f,0)+k
    ime.namein(R);ime.ball(R)
    if not quiet:print('일반 문구',n,'주소라 건너뜀',PTR,'오류',ERR,'이름',nm)
    return n
_O={}
def open_(k):
    if k not in _O:_O[k]=open('ext/'+k,'rb').read()
    return _O[k]
if __name__=='__main__':
    R={'BIN/SCS_MAIN.BIN':bytearray(open('ext/BIN/SCS_MAIN.BIN','rb').read())};apply(R);print('\n'.join(ERR[:60]))
