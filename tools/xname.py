"""칸이 모자란 이름·짧은 말: 실행 파일 빈 자리(0x2a5100~0x2a8380)로 옮기고 포인터를 모두 바꿈.
마이라이프 성씨 표(PENA_SUB 0x5ecc0, 1000개×3칸)는 6칸짜리 새 표(0x2a2220)로. build.py 가 맨 끝에 부름"""
import sys,struct,os;sys.path.insert(0,'tools')
from kc import code
import mods,sur,names10
from stub import asm
S0,S1=0x2a5100,0x2a7000;T6=0x2a2220;ELF=0xfd000
BASE={'SCS_MAIN':0x948000,'NEWS_DIS':0xde0000,'PENNANT':0x9e9000,'OREPENA':0xb92000,'PENA_SUB':0xb92000,'PENA_INI':0x833000,'ARRANGE':0xdb4800,'MAIN_PRG':0x699800,'DRAFT':0xdfa000}
GRP={'SCS_MAIN':['SCS_MAIN'],'NEWS_DIS':['NEWS_DIS'],'PENNANT':['PENNANT','PENA_SUB','OREPENA']}
# (모듈, 원래 자리, 글)
PT=[('NEWS_DIS',0x27580,'요미우리'),('NEWS_DIS',0x27590,'요코하마'),('NEWS_DIS',0x275a8,'히로시마'),
 ('PENNANT',0x664c8,'홋카이도'),('PENNANT',0x664d0,'토호쿠 지방'),('PENNANT',0x664e0,'간토 지방'),('PENNANT',0x66500,'긴키 지방'),('PENNANT',0x66530,'규슈 지방'),('PENNANT',0x66540,'오키나와')]
PT+=[('PENNANT',o,t) for o,t in mods.RELOC['PENNANT.BIN'].items()]
PT+=[('SCS_MAIN',o,t) for o,t in ((0x6e510,'야베 아키오'),(0x6e530,'이카리 마모루'),(0x6e540,'이카리 스스무'),(0x6e550,'하야카와아오이'),(0x6e560,'아바타 야스시'),(0x6e570,'타치바나미즈키'),(0x6e580,'토모자와 료'),(0x6e590,'타테니시츠토무'),(0x6e5a0,'후쿠야 하나오'),(0x6e500,'사쿠코시핫타로'),
 (0x6e620,'하시모리시게야'),(0x6e630,'카미시타레이토'),(0x6e640,'세와타리요시오'),(0x6e650,'야기 유'),(0x6e660,'류진 코고로'),(0x6e670,'마나카 유키오'),(0x6e680,'사이조 신타로'),(0x6e690,'요코토비 키치'),(0x6e6a0,'에라 레이'),(0x6e6b0,'히로오 켄타'),(0x6e6c0,'반지 카이초'),(0x6e6d0,'카케니시아키라'))]
SRC=lambda m:open('ext/BIN/%s.BIN'%m,'rb').read()
def apply(R):
    e=R['SLPM_654.45'];G=lambda m:R.setdefault('BIN/%s.BIN'%m,bytearray(SRC(m)));p=[S0];Z={m:SRC(m) for m in set(BASE)}
    assert not any(e[T6-ELF:0x2a8380-ELF])
    memo={}
    def put(t,w=0,end=0xffff):
        q=mods.enc(mods.wrap(t,w).replace(' ','_') if w else t.replace(' ','_'))+[end];b=struct.pack('<%dH'%len(q),*q)
        if b not in memo:
            a=p[0];assert a+len(b)<=S1;e[a-ELF:a-ELF+len(b)]=b;p[0]=(a+len(b)+7)&~7;memo[b]=a
        return memo[b]
    n=0
    for m,o,t in PT:
        z=Z[m];i=o
        while struct.unpack_from('<H',z,i)[0]&0x1fff!=0x1fff:i+=2
        a=put(t,0,struct.unpack_from('<H',z,i)[0]);q=struct.pack('<I',BASE[m]+o);k=0
        for f in GRP[m]:
            y=Z[f]
            for j in range(0,len(y)-3,4):
                if y[j:j+4]==q:struct.pack_into('<I',G(f),j,a);k+=1
        assert k,(m,hex(o),t);n+=k
    # 석세스 상대 선수(6칸짜리 9명 + 기계 4대)
    d=G('SCS_MAIN')
    for i,t in enumerate('사쿠코시 류진 마나카 사이조 요코토비 에라 히로오 반지 카케니시 DJB1호 DJB2호 DJB3호 DJB4호'.split()):
        c=[code(x) for x in t]
        if len(c)==2:c=[c[0],0,c[1]]
        assert len(c)<6;struct.pack_into('<6H',d,0x610a0+12*i,*(c+[0x1fff]+[0]*(5-len(c))))
    # 부적 설명문: 감독 이름을 글자로 써 넣던 것을 이름별 문장으로
    L=[put('%s 감독님이 웃는 얼굴로 찍혀 있다. 탐낼 사람은... 적겠지.'%x,17) for x in('카미시타','세와타리','야기','하시모리')]
    PTR=0x948000+0x69514
    def lo(a):return ((a&0xffff)^0x8000)-0x8000
    W=lambda r,a:[0x3c000000|r<<16|((a+0x8000)>>16)&0xffff,0x24000000|r<<21|r<<16|a&0xffff]
    c={}
    for at,a in((0x97339c,L[0]),(0x9733bc,L[1]),(0x9733dc,L[2])):h,l=W(2,a);c[at]=[h,0x10000000|(0x973410-at-8)//4,l]+[0]*5
    c[0x9733fc]=W(2,L[3])+[0]*3+[0x3c010000|(PTR+0x8000)>>16,0xac220000|PTR&0xffff,0]
    for at,w in c.items():struct.pack_into('<8I',d,at-0x948000,*w)
    # 투수(이름 모양 '〈원문〉 〈원문〉')
    a=G('ARRANGE');z=Z['ARRANGE'];k=0
    for o in(0x45eb0,0x462b0,0x466e0,0x48a18,0x48e18):
        assert struct.unpack_from('<3H',z,o)==(0xac1,0,0x773);struct.pack_into('<3H',a,o,code('투'),0,code('수'))
    # 마이라이프 성씨
    y=Z['PENA_SUB'];A={n_:k_ for n_,r,k_ in sur.names()};x=open('mk/sur_add.txt',encoding='utf8').read().split();A.update(zip(x[::2],x[1::2]));o=T6-ELF
    from kc import C2U
    for i in range(1000):
        s=''.join(C2U[v] for v in struct.unpack_from('<3H',y,0x5ecc0+6*i) if v);t=A.get(s) or names10.K[s]
        c=[code(ch)|(0x1000 if len(t)>4 else 0) for ch in t];assert len(c)<=6
        if len(c)==1:c=[0]+c
        if len(c)==2:c=[c[0],0,c[1]]
        struct.pack_into('<6H',e,o+12*i,*(c+[0]*(6-len(c))))
    g=G('PENA_SUB');B=BASE['PENA_SUB']
    # 같은 표를 읽는 페넌트 보고문(입단 발표)과 드래프트 획득 선수 목록
    def pat(k,at,old,s_):
        d_=G(k);B_=BASE[k];o_=at-B_;assert struct.unpack_from('<I',Z[k],o_)[0]==old,(k,hex(at));b_=asm(s_,at);d_[o_:o_+4]=b_[:4]
    for at,old,s_ in((0xa44ce4,0x3c0200bf,'lui $v0,0x2a'),(0xa44cf4,0x24420cc0,'addiu $v0,$v0,0x2220'),(0xa44cf8,0x00031840,'sll $v1,$v1,2'),(0xa44d34,0x30430fff,'andi $v1,$v0,0x1fff'),(0xa44d4c,0x29220003,'slti $v0,$t1,6'),
      (0xa1ed8c,0x3c0800bf,'lui $t0,0x2a'),(0xa1ed9c,0x25080cc0,'addiu $t0,$t0,0x2220'),(0xa1edb8,0x00093840,'sll $a3,$t1,2')):pat('PENNANT',at,old,s_)
    for at in(0xbd3064,0xbd3284):pat('PENA_SUB',at,0x28ea0003,'slti $t2,$a3,6')
    # 드래프트 후보 1000명(72바이트 간격, 이름 3칸): 이름이 위 성씨 1000개와 차례까지 같으므로 같은 6칸 표를 읽게 함
    r=G('DRAFT');y=Z['DRAFT'];K9={}
    assert all(y[0xc370+72*i:0xc376+72*i]==Z['PENA_SUB'][0x5ecc0+6*i:0x5ecc6+6*i] for i in range(1000))
    for i in range(1000):
        s=''.join(C2U[v] for v in struct.unpack_from('<3H',y,0xc370+72*i) if v);t=A.get(s) or names10.K.get(s)
        K9[s]=t
    global DR;DR=K9
    for at,s in((0xe043f4,'lui $a1,0x2a\naddiu $a1,$a1,0x2220\n'),(0xe0440c,'slti $v0,$t0,6\nsll $a0,$a2,1\naddu $a0,$a0,$a2\nsll $a0,$a0,2\n'),
      (0xe048c4,'sll $v1,$s1,1\naddu $v1,$v1,$s1\nsll $v1,$v1,2\nlui $v0,0x2a\naddiu $v0,$v0,0x2220\naddu $v0,$v0,$v1\nmove $a1,$zero\nl:\nlhu $a0,0($v0)\nsll $v1,$a1,1\naddu $v1,$s0,$v1\nsh $a0,0($v1)\naddiu $a1,$a1,1\nslti $v1,$a1,6\nbnez $v1,l\naddiu $v0,$v0,2\nnop\nnop\n')):
        b=asm(s,at);r[at-0xdfa000:at-0xdfa000+len(b)]=b
    for at,s in((0xbc6ed0,'lui $a1,0x2a\naddiu $a1,$a1,0x2220\n'),(0xbc6ee8,'slti $v0,$t0,6\n'),(0xbc6ef4,'sll $a0,$a0,2\n')):b=asm(s,at);g[at-B:at-B+len(b)]=b
    # 그림 주소가 0이면 그 조각은 그리지 않고 돌아감(원래는 0번지를 읽어 화면이 깨짐)
    o=0x12a008-ELF;assert struct.unpack_from('<3I',e,o)==(0x3c01005e,0x0c0423e0,0xac32a8e8),[hex(v) for v in struct.unpack_from('<3I',e,o)]
    b=asm('j 0x2a7000\nlui $at,0x5e\nnop\n',0x12a008);e[o:o+12]=b[:12]
    b=asm('beqz $s2,z\nnop\njal 0x108f80\nsw $s2,-0x5718($at)\nj 0x12a014\nnop\nz:\nj 0x129f54\nnop\n',0x2a7000);e[0x2a7000-ELF:0x2a7000-ELF+len(b)]=b
    import ime
    Q,U,end=ime.more(e,0x2a7800,0x2a8380);ime.pena(R,Q);ime.arrange(R,U);print('자판 코드 끝',hex(end))
    return n,hex(p[0])
