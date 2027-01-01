"""이름 입력: 한글 조합 자판 + 초성별 완성 글자표"""
import struct,sys;sys.path.insert(0,'tools')
import kc
from stub import asm
CHO='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
JUNG='ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'
JONG=' ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ'
JAMO=CHO+JUNG  # 40자
from cs import U2C
J0=564  # 키릴 글자 자리(564~603)를 낱자 40개로 씀
assert U2C['А']==J0
def jc(c):return J0+JAMO.index(c)
ELF0=0xfd000
BASE=0x290000          # 실행 파일 안 빈 자리
GRID=['ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊ','ㅋㅌㅍㅎㄲㄸㅃㅆㅉ ','ㅏㅑㅓㅕㅗㅛㅜㅠㅡㅣ','ㅐㅒㅔㅖㅘㅙㅚㅝㅞㅟ','ㅢ         ']
GRIDH=['ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ   ','ㄲㄸㅃㅆㅉ            ','ㅏㅑㅓㅕㅗㅛㅜㅠㅡㅣ       ','ㅐㅒㅔㅖㅘㅙㅚㅝㅞㅟㅢ      ','0123456789       ']
def pk(ch):
    x=ord(ch)-0xac00;return (x//588)<<10|(x//28%21)<<5|x%28
def tables():
    dec=b''.join(struct.pack('<H',pk(c) if '가'<=c<='힣' else 0x7fff) for c in kc.H)
    c2j=bytes(JONG.index(c) if c in JONG else 0 for c in CHO)+b'\0'
    # 받침 → (남는 받침, 다음 초성)
    sp=bytearray()
    CMP={'ㄳ':'ㄱㅅ','ㄵ':'ㄴㅈ','ㄶ':'ㄴㅎ','ㄺ':'ㄹㄱ','ㄻ':'ㄹㅁ','ㄼ':'ㄹㅂ','ㄽ':'ㄹㅅ','ㄾ':'ㄹㅌ','ㄿ':'ㄹㅍ','ㅀ':'ㄹㅎ','ㅄ':'ㅂㅅ'}
    for c in JONG:
        if c==' ':sp+=b'\0\0'
        elif c in CMP:sp+=bytes([JONG.index(CMP[c][0]),CHO.index(CMP[c][1])])
        else:sp+=bytes([0,CHO.index(c)])
    cj=b''.join(bytes([JONG.index(v[0]),CHO.index(v[1]),JONG.index(k),0]) for k,v in CMP.items())+b'\xff\xff\xff\xff'
    VV={'ㅘ':'ㅗㅏ','ㅙ':'ㅗㅐ','ㅚ':'ㅗㅣ','ㅝ':'ㅜㅓ','ㅞ':'ㅜㅔ','ㅟ':'ㅜㅣ','ㅢ':'ㅡㅣ'}
    cv=b''.join(bytes([JUNG.index(v[0]),JUNG.index(v[1]),JUNG.index(k),0]) for k,v in VV.items())+b'\xff\xff\xff\xff'
    return dec,c2j,bytes(sp),cj,cv
TX={}
def blob():
    """(바이트, {이름:주소})"""
    dec,c2j,sp,cj,cv=tables();o=bytearray();A={}
    for n,b in(('DEC',dec),('C2J',c2j),('SP',sp),('CJ',cj),('CV',cv),('ST',bytes(16)),('ST2',bytes(16))):
        while len(o)%8:o+=b'\0'
        A[n]=BASE+len(o);o+=b
    while len(o)%16:o+=b'\0'
    A['CORE']=BASE+len(o)
    hi=lambda a:(a+0x8000)>>16
    lo=lambda a:((a&0xffff)^0x8000)-0x8000
    la=lambda r,a:f'lui {r},{hi(a)}\naddiu {r},{r},{lo(a)}\n'
    # CORE(a0=앞 글자, a1=자모 번호 0~39) → v0=바뀐 앞 글자(0=그대로 새로 넣기), v1=새로 넣을 글자(0=없음). 잎 함수, a·t·v만 씀
    S=f'''
 andi $t9,$a0,0x1000
 andi $a0,$a0,0xfff
 addiu $t0,$a0,-{J0}
 sltiu $t1,$t0,19
 beqz $t1,syl
 slti $t2,$a1,19
 bnez $t2,none
 addiu $t3,$a1,-19
 sll $t0,$t0,10
 sll $t3,$t3,5
 or $t0,$t0,$t3
 b find1
 nop
syl:
 addiu $t0,$a0,-{kc.LO}
 sltiu $t1,$t0,{kc.HI-kc.LO}
 beqz $t1,none
 sll $t0,$t0,1
 {la('$t1',A['DEC'])}
 addu $t1,$t1,$t0
 lhu $t0,0($t1)
 andi $t4,$t0,31
 bnez $t2,cons
 slti $t2,$a1,19
 bnez $t2,cons
 addiu $t3,$a1,-19
 bnez $t4,split
 srl $t5,$t0,5
 andi $t5,$t5,31
 {la('$t6',A['CV'])}
cvl:
 lbu $t7,0($t6)
 addiu $t8,$zero,255
 beq $t7,$t8,none
 lbu $t8,1($t6)
 bne $t7,$t5,cvn
 nop
 beq $t8,$t3,cvok
 lbu $t8,2($t6)
cvn:
 b cvl
 addiu $t6,$t6,4
cvok:
 andi $t0,$t0,0x7c00
 sll $t8,$t8,5
 or $t0,$t0,$t8
 b find1
 nop
split:
 sll $t5,$t4,1
 {la('$t6',A['SP'])}
 addu $t6,$t6,$t5
 lbu $t7,0($t6)
 lbu $t8,1($t6)
 andi $t0,$t0,0x7fe0
 or $t0,$t0,$t7
 sll $t8,$t8,10
 sll $t3,$t3,5
 or $a2,$t8,$t3
 b find2
 nop
cons:
 bnez $t4,comp
 nop
 {la('$t6',A['C2J'])}
 addu $t6,$t6,$a1
 lbu $t7,0($t6)
 beqz $t7,none
 or $t0,$t0,$t7
 b find1
 nop
comp:
 {la('$t6',A['CJ'])}
cjl:
 lbu $t7,0($t6)
 addiu $t8,$zero,255
 beq $t7,$t8,none
 lbu $t8,1($t6)
 bne $t7,$t4,cjn
 nop
 beq $t8,$a1,cjok
 lbu $t8,2($t6)
cjn:
 b cjl
 addiu $t6,$t6,4
cjok:
 andi $t0,$t0,0x7fe0
 or $t0,$t0,$t8
find1:
 move $a2,$zero
find2:
 {la('$t1',A['DEC'])}
 move $t2,$zero
 move $v0,$zero
 move $v1,$zero
 addiu $t5,$zero,{kc.HI-kc.LO}
fl:
 lhu $t3,0($t1)
 bne $t3,$t0,f2
 addiu $t4,$t2,{kc.LO}
 or $v0,$t4,$t9
f2:
 beqz $a2,f3
 nop
 bne $t3,$a2,f3
 nop
 or $v1,$t4,$t9
f3:
 addiu $t2,$t2,1
 bne $t2,$t5,fl
 addiu $t1,$t1,2
 beqz $a2,fend
 nop
 bnez $v1,fend
 nop
 move $v0,$zero
fend:
 jr $ra
 nop
none:
 move $v0,$zero
 jr $ra
 move $v1,$zero
'''
    S=S.replace(" bnez $t2,cons\n slti $t2,$a1,19\n","")
    c=asm(S,A['CORE']);o+=c
    while len(o)%16:o+=b'\0'
    A['NAME']=BASE+len(o)
    # 이름 입력 화면용: a0=화면, a1=상태. 상태 ST: +0 유효 +2 앞글자 칸 +4 커서 +6 글자 +8 대신 넣을 글자
    S=f'''
 addiu $a1,$a0,0x30
 lw $t0,0x1c($a1)
 bnez $t0,0x1398850
 nop
 addiu $sp,$sp,-0x50
 sd $ra,0x40($sp)
 sd $s0,0($sp)
 sd $s1,8($sp)
 sd $s2,16($sp)
 sd $s3,24($sp)
 sd $s4,32($sp)
 move $s0,$a0
 move $s1,$a1
 jal 0x1398d10
 nop
 {la('$s4',A['ST'])}
 andi $s2,$v0,0xffff
 andi $t0,$s2,0xfff
 addiu $t0,$t0,-{J0}
 sltiu $t1,$t0,40
 beqz $t1,plain
 lhu $t2,0($s4)
 beqz $t2,ins
 lw $t3,0x18($s1)
 lhu $t4,4($s4)
 bne $t3,$t4,ins
 lhu $t5,2($s4)
 sll $t5,$t5,1
 addu $t5,$t5,$s1
 lhu $a0,0x30($t5)
 lhu $t6,6($s4)
 bne $a0,$t6,ins
 move $a1,$t0
 jal {A['CORE']}
 nop
 lhu $t4,4($s4)
 lhu $t5,2($s4)
 sll $t6,$t5,1
 bnez $v0,got
 addu $t6,$t6,$s1
 beq $t4,$t5,done
 nop
 b ins
 nop
got:
 beqz $v1,put
 nop
 beq $t4,$t5,done
 nop
 sh $v0,0x30($t6)
 b ins
 move $s2,$v1
put:
 sh $v0,0x30($t6)
 b done
 sh $v0,6($s4)
ins:
 sh $s2,8($s4)
 lw $s3,0x18($s1)
 move $a0,$s0
 jal 0x1398850
 move $a1,$s1
 sh $zero,8($s4)
 sll $t0,$s3,1
 addu $t0,$t0,$s1
 lhu $t1,0x30($t0)
 xor $t2,$t1,$s2
 sltiu $t2,$t2,1
 sh $t2,0($s4)
 sh $s3,2($s4)
 lw $t3,0x18($s1)
 sh $t3,4($s4)
 sh $s2,6($s4)
done:
 b ret
 move $v0,$zero
plain:
 sh $zero,0($s4)
 move $a0,$s0
 jal 0x1398850
 move $a1,$s1
ret:
 ld $ra,0x40($sp)
 ld $s0,0($sp)
 ld $s1,8($sp)
 ld $s2,16($sp)
 ld $s3,24($sp)
 ld $s4,32($sp)
 jr $ra
 addiu $sp,$sp,0x50
'''.replace(' bnez $t0,0x1398850\n nop\n',' beqz $t0,page0\n nop\n j 0x1398850\n nop\npage0:\n')
    TX['NAME']=S;c=asm(S,A['NAME']);o+=c
    while len(o)%16:o+=b'\0'
    A['GET']=BASE+len(o)
    TX['GET']=S=f'''
 {la('$t0',A['ST'])}
 lhu $v0,8($t0)
 bnez $v0,g1
 nop
 j 0x1398d10
 nop
g1:
 jr $ra
 nop
'''
    c=asm(S,A['GET']);o+=c
    while len(o)%16:o+=b'\0'
    A['BALL']=BASE+len(o)
    # 변화구 이름: s2=화면, v0=칸, v1=고른 글자. ST2: +0 유효 +2 앞글자 칸 +4 커서 +6 글자
    c=asm(f'''
 lb $v0,0x76($s0)
 {la('$t0',A['ST2'])}
 andi $a1,$v1,0xfff
 addiu $a1,$a1,-{J0}
 sltiu $t1,$a1,40
 beqz $t1,ins
 lhu $t2,0($t0)
 beqz $t2,ins
 lhu $t3,4($t0)
 bne $t3,$v0,ins
 lhu $t4,2($t0)
 sll $t4,$t4,1
 addu $t4,$t4,$s0
 lhu $a0,0x60($t4)
 lhu $t5,6($t0)
 bne $a0,$t5,ins
 nop
 addiu $sp,$sp,-0x20
 sd $v0,0($sp)
 sd $v1,8($sp)
 jal {A['CORE']}
 nop
 {la('$t0',A['ST2'])}
 move $a2,$v0
 move $a3,$v1
 ld $v0,0($sp)
 ld $v1,8($sp)
 addiu $sp,$sp,0x20
 lhu $t4,2($t0)
 lhu $t3,4($t0)
 sll $t5,$t4,1
 addu $t5,$t5,$s0
 beqz $a2,new
 nop
 beqz $a3,one
 nop
 beq $t3,$t4,draw
 nop
 sh $a2,0x60($t5)
 b ins
 move $v1,$a3
one:
 sh $a2,0x60($t5)
 b draw
 sh $a2,6($t0)
new:
 beq $t3,$t4,draw
 nop
ins:
 sll $t5,$v0,1
 addu $t5,$t5,$s0
 sh $v1,0x60($t5)
 addiu $t1,$zero,1
 sh $t1,0($t0)
 sh $v0,2($t0)
 sh $v1,6($t0)
 addiu $v0,$v0,1
 slti $t1,$v0,9
 bnez $t1,sv
 nop
 addiu $v0,$zero,8
 sh $v0,4($t0)
 addiu $v0,$zero,9
 b draw
 sb $v0,0x76($s0)
sv:
 sh $v0,4($t0)
 sb $v0,0x76($s0)
draw:
 lw $a0,0x5c($s0)
 jal 0x13a5e0
 addiu $a1,$s0,0x60
 j 0x982f54
 nop
''',A['BALL']);o+=c
    return bytes(o),A
def pena(R,A2):
    """마이라이프(PENA_INI)에 든 같은 자판"""
    namein(R,'BIN/PENA_INI.BIN',0x833000,0x31b20,0x2ef50,A2,(0x850128,0x8511e4))
def namein(R,k='BIN/NAMEIN.BIN',V=0x1396000,T=0,D=0,A=None,J=(0x13976f0,0x1398874)):
    r=R.setdefault(k,bytearray(open('ext/'+k,'rb').read()));A=A or blob()[1]
    def jal(a,t):
        w=struct.unpack_from('<I',r,a-V)[0];assert w>>26==3
        struct.pack_into('<I',r,a-V,3<<26|t>>2)
    jal(J[0],A['NAME']);jal(J[1],A['GET'])
    r[T+0x3970]=2;r[T+0x3980:T+0x3988]=bytes([10,17,0,0,0,0,0,0])
    g=[jc(c) if c!=' ' else 0 for l in GRID for c in l]
    for l in GRIDH:
        assert len(l)==17
        g+=[0x1000|(jc(c) if c in JAMO else kc.code(c)) if c!=' ' else 0x1ffd for c in l]
    struct.pack_into('<%dH'%len(g),r,D+0x3cb0,*g);assert len(g)==135
    # 둘째 탭: 이름에 자주 쓰는 글자(전각 10칸×5줄, 8칸×5줄, 반각 18칸×5줄)
    F1='김이박최정강조윤장임오한신서권황안송류전홍고문양손배백허유남심노하곽성차주우구민진나지엄채원천방공현'
    F2='준영수호석재동상민훈철경태승용규범환희찬선은혁빈건도연아시원기일봉섭균욱열국식필웅'
    F3='가고구기나다도동두라로루리마만모무미민바보사산상서석선성세소수순스시신아야양에연영오요용우운원유은이인일자재전정조종주준지진찬철최카쿠키타태토하한해현호홍화환황훈희'
    assert len(set(F1))==50,len(set(F1));F2=''.join(dict.fromkeys(c for c in F2 if c not in F1))
    F2=(F2+'라마바사카타파')[:40];F3=(F3+' '*90)[:90];print(len(F2),len(F3.strip()))
    g=[kc.code(c) if c!=' ' else 0 for c in (F2 and F1+F2.ljust(40))]+[0x1000|kc.code(c) if c!=' ' else 0x1ffd for c in F3]
    a=struct.unpack_from('<I',r,T+0x39c4)[0]-V;assert len(g)==180;struct.pack_into('<180H',r,a,*g)
    a=struct.unpack_from('<I',r,T+0x39c8)[0]-V
    for i in range(300):
        c,=struct.unpack_from('<H',r,a+2*i)
        if 564<=c&0xfff<658:struct.pack_into('<H',r,a+2*i,0)
    # 초성별 글자표
    HD='가나다라마바사아자차카타파하까따빠싸짜';assert struct.unpack_from('<I',r,T+0x39cc)[0]==V+D+0x4300
    p=D+0x4370;lim=D+0x6330;q=D+0x4300
    struct.pack_into('<50H',r,q,*([kc.code(c) for c in HD]+[0]*31))
    struct.pack_into('<50I',r,T+0x39e0,*([0]*50))
    r[p:lim]=bytes(lim-p)
    for i,h in enumerate(HD):
        x=(ord(h)-0xac00)//588;L=[kc.H2C[c] for c in sorted(kc.H2C) if (ord(c)-0xac00)//588==x]+[0xffff]
        while p%4:p+=2
        assert p+2*len(L)<=lim;struct.pack_into('<I',r,T+0x39e0+4*i,p+V);struct.pack_into('<%dH'%len(L),r,p,*L);p+=2*len(L)
    print('글자표 끝 %x / %x'%(p,lim))
def more(e,at,end):
    """마이라이프·어레인지 팀 이름용 코드 → 이름별 주소"""
    blob();Z=[]
    for ins,get,arr in((0x8511c0,0x851680,0),(0xdef230,0xdef4d0,1)):
        A={}
        for n in('NAME','GET'):
            S=TX[n].replace('0x1398850',hex(ins)).replace('0x1398d10',hex(get))
            if arr and n=='NAME':
                S=S.replace('addiu $a1,$a0,0x30','addiu $a1,$a0,0x38').replace('lw $t0,0x1c($a1)','move $t0,$zero').replace('0x30($t','0x32($t')
            at=(at+15)&~15;c=asm(S,at);A[n]=at;assert at+len(c)<=end;e[at-ELF0:at-ELF0+len(c)]=c;at+=len(c)
        Z.append(A)
    return Z+[at]
def arrange(R,A):
    """어레인지 구단 기업명·팀명 자판: 첫·둘째 탭 = 낱자 조합 + 자주 쓰는 글자, 넷째 탭 = 초성별 글자표"""
    k='BIN/ARRANGE.BIN';V=0xdb4800;r=R.setdefault(k,bytearray(open('ext/'+k,'rb').read()))
    n=open('ext/BIN/NAMEIN.BIN','rb').read();assert r[0x4ba50:0x4da80]==n[0x4300:0x6330],'글자표'
    for a,t,o in((0xded6c0,A['NAME'],0xdef230),(0xdef23c,A['GET'],0xdef4d0)):
        assert struct.unpack_from('<I',r,a-V)[0]==3<<26|o>>2;struct.pack_into('<I',r,a-V,3<<26|t>>2)
    g=[jc(c) if c!=' ' else 0 for l in GRID for c in l]
    X0='은는이가의와한대신성우리하늘바다별빛달강산푸른힘찬용호범곰독수';X1='타이거즈라온베어스트윈로얄드래곤블루레디언파워풀콘버팔맥카저킹갤럭시천마'
    X0=(X0+' '*35)[:35];X1=(''.join(dict.fromkeys(X1))+' '*40)[:40]
    for o,x in((0x4b770,X0),(0x4b820,X1)):
        q=g+[kc.code(c) if c!=' ' else 0 for c in x];struct.pack_into('<%dH'%len(q),r,o,*q)
    m={};namein(m);y=m['BIN/NAMEIN.BIN'];r[0x4ba50:0x4da80]=y[0x4300:0x6330]
    for i in range(50):
        p,=struct.unpack_from('<I',y,0x39e0+4*i);struct.pack_into('<I',r,0x4b470+4*i,p-0x1396000-0x4300+0x4ba50+V if p else 0)
    # 처음 나오는 이름: 간바 파워풀즈 / 파워풀즈
    L=lambda a,c:struct.pack_into('<H',r,a-V,kc.code(c))
    for a in range(0xdec49c,0xdec4f0,4):assert struct.unpack_from('<I',r,a-V)[0]>>26 in(9,41)
    at=0xdec49c;W=[]
    for c,T in(('간',[0xa6]),('바',[0xa8]),('파',[0xb0,0xc4]),('워',[0xb2,0xc6]),('풀',[0xb4,0xc8]),('즈',[0xb6,0xca])):
        W.append(0x24030000|kc.code(c));W+=[0xa4830000|t for t in T]
    W+=[0xa4800000|t for t in(0xaa,0xb8)];assert len(W)<=21
    W+=[0]*(21-len(W));struct.pack_into('<21I',r,at-V,*W)
BALL=['ㄱㄴㄷㄹㅁㅏㅑㅓㅕㅗ슬라이더커ABCDE01234','ㅂㅅㅇㅈㅊㅛㅜㅠㅡㅣ브포크싱체FGHIJ56789','ㅋㅌㅍㅎ ㅐㅒㅔㅖㅘ인지업너클KLMNO     ',
 'ㄲㄸㅃㅆㅉㅙㅚㅝㅞㅟ드롭스크류PQRST마구개진초','     ㅢ    파이어볼신UVWXY   −호','          대강속변화Z         ']
def ball(R):
    """오리지널 변화구 이름 자판(25칸×6줄, 이름 9자) → 한글 조합"""
    r=R['BIN/SCS_MAIN.BIN'];V=0x948000
    for y,l in enumerate(BALL):
        assert len(l)==25
        struct.pack_into('<26H',r,0x6ca40+52*y,*[0x1ffd if c==' ' else 0x1000|(jc(c) if c in JAMO else kc.code(c)) for c in l],0xffff)
    A=blob()[1]['BALL'];a=0x982f38-V
    assert r[a:a+8].hex()=='600043a45c00048e',r[a:a+8].hex()
    r[a:a+8]=asm(f'j {A}\nnop',0x982f38)[:8]
def elf(e,end):
    b,A=blob();assert end<=BASE-ELF0,(hex(end+ELF0));o=BASE-ELF0;assert BASE+len(b)<=0x294000 and not any(e[o:o+len(b)])
    e[o:o+len(b)]=b
if __name__=='__main__':
    b,A=blob();print(len(b),{k:hex(v) for k,v in A.items()},hex(J0))
