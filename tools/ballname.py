"""변화구 이름(9바이트): 1바이트 음절 + 2바이트(앞 바이트 25개×125) 저장, 경기·페넌트 화면의 낱글자 그림 연결"""
import struct,sys;sys.path.insert(0,'tools')
import kc,ime
from stub import asm
FIX={0:' ',2:'아',0x30:'바',0x1f:'타',0x3c:'볼',0x13:'코',0x44:'야',0x0d:'키',0x77:'호',0x52:None,0x4b:None,0x0b:'카',0x2d:'네'}
for i in range(10):FIX[0x53+i]='0123456789'[i]
for i in range(26):FIX[0x5d+i]=chr(65+i)
COM='슬라이더커브포크싱슈트로직구팜너클스루체인지업드롭'+'오리널−류마개진초파어신대강속변화면도날요에모시터서'+'플래매블레보우용폭풍번회전필살황금불꽃천무성미사일국광선왕'
CH=dict(FIX);_f=[b for b in range(1,0x7d) if b not in FIX]
LEAD=_f[-25:];_f=_f[:-25]
COM=''.join(dict.fromkeys(COM));assert len(COM)>=len(_f)+25,(len(COM),len(_f))
PIC={}                                     # 칸 → 그림으로 그릴 글자
for b,c in zip(_f+LEAD,COM):
    PIC[b]=c
    if b not in LEAD:CH[b]=c
for b,c in FIX.items():
    if c and c!=' ':PIC[b]=c
S2B={c:b for b,c in CH.items() if c}
P2B={c:b for b,c in PIC.items()}
def cc(c):return ime.jc(c) if c in ime.JAMO else kc.code(c)&0xfff
NH=kc.HI-kc.LO
def enc(s,n=9):
    o=bytearray()
    for c in s:
        if c in S2B:o.append(S2B[c])
        else:
            r=cc(c)-kc.LO;assert 0<=r<NH;o+=bytes([LEAD[r//125],r%125])
    assert len(o)<=n,(s,len(o),n)
    return bytes(o)
BASE=0x2a0000
def blob():
    o=bytearray();A={}
    t=[]
    for b in range(125):
        if b in LEAD:t.append(0x8000|LEAD.index(b)*125)
        elif b==0:t.append(0)
        elif CH.get(b) is None:t.append(0xffff)
        else:t.append(cc(CH[b]))
    p=[cc(PIC[b]) if b in PIC else 0xfffe for b in range(125)];p[0]=0
    for n,b in(('CH',struct.pack('<125H',*t)),('PC',struct.pack('<125H',*p)),('LD',bytes(LEAD)),('ORG',bytes(P2B[c] for c in '오리지널')+b'\x7d' if all(c in P2B for c in '오리지널') else b''),('BUF',bytes(16)),('CB',bytes(24))):
        while len(o)%8:o+=b'\0'
        A[n]=BASE+len(o);o+=b
    hi=lambda a:(a+0x8000)>>16
    lo=lambda a:((a&0xffff)^0x8000)-0x8000
    la=lambda r,a:f'lui {r},{hi(a)}\naddiu {r},{r},{lo(a)}\n'
    def put(n,s):
        while len(o)%16:o.append(0)
        A[n]=BASE+len(o);o.extend(asm(s,A[n]))
    # 저장: 0x63F7DC 의 글자(16비트) → 0x63BE6E 의 9바이트
    put('ENC',f'''
 {la('$a0',0x63F7DC)}
 {la('$a1',0x63BE6E)}
 addiu $a2,$a1,9
 move $a3,$a0
 addiu $a3,$a3,18
el:
 beq $a0,$a3,fill
 lhu $t0,0($a0)
 addiu $a0,$a0,2
 andi $t0,$t0,0x1fff
 addiu $t1,$zero,0x1ffd
 beq $t0,$t1,one
 move $t2,$zero
 sltu $t1,$t1,$t0
 bnez $t1,fill
 andi $t0,$t0,0xfff
 {la('$t3',A['CH'])}
 addiu $t4,$zero,125
fs:
 lhu $t5,0($t3)
 beq $t5,$t0,one
 nop
 addiu $t2,$t2,1
 bne $t2,$t4,fs
 addiu $t3,$t3,2
 addiu $t0,$t0,-{kc.LO}
 sltiu $t1,$t0,{NH}
 bnez $t1,two
 addiu $t0,$t0,{kc.LO-ime.J0}
 sltiu $t1,$t0,40
 beqz $t1,one
 move $t2,$zero
 b two2
 addiu $t0,$t0,{NH}
two:
 addiu $t0,$t0,-{kc.LO-ime.J0}
two2:
 {la('$t3',A['LD'])}
dv:
 sltiu $t1,$t0,125
 bnez $t1,dd
 nop
 addiu $t0,$t0,-125
 b dv
 addiu $t3,$t3,1
dd:
 addiu $t1,$a1,1
 beq $t1,$a2,fill
 lbu $t2,0($t3)
 sb $t2,0($a1)
 move $a1,$t1
 b ol
 sb $t0,0($a1)
one:
 sb $t2,0($a1)
ol:
 addiu $a1,$a1,1
 bne $a1,$a2,el
 nop
fill:
 addiu $t0,$zero,0x7d
fl:
 beq $a1,$a2,fe
 nop
 nop
 sb $t0,0($a1)
 b fl
 addiu $a1,$a1,1
fe:
 jr $ra
 nop
''')
    # 읽기: a1=9바이트, a0=글자 코드 받을 곳 → v0=글자 수(끝 0xffff)
    put('DEC',f'''
 addiu $a2,$a1,9
 move $v0,$zero
dl:
 beq $a1,$a2,de
 lbu $t0,0($a1)
 addiu $a1,$a1,1
 sltiu $t1,$t0,125
 beqz $t1,de
 sll $t0,$t0,1
 {la('$t3',A['CH'])}
 addu $t3,$t3,$t0
 lhu $t0,0($t3)
 ori $t1,$zero,0xffff
 beq $t0,$t1,dl
 andi $t1,$t0,0x8000
 beqz $t1,dp
 nop
 beq $a1,$a2,de
 lbu $t2,0($a1)
 addiu $a1,$a1,1
 sltiu $t1,$t2,125
 beqz $t1,de
 andi $t0,$t0,0x7fff
 addu $t0,$t0,$t2
 sltiu $t1,$t0,{NH}
 bnez $t1,dp
 addiu $t0,$t0,{kc.LO}
 addiu $t0,$t0,{ime.J0-NH-kc.LO}
dp:
 sh $t0,0($a0)
 addiu $a0,$a0,2
 b dl
 addiu $v0,$v0,1
de:
 ori $t0,$zero,0xffff
 jr $ra
 sh $t0,0($a0)
''')
    # 읽기: a1=9바이트 → BUF 에 그림 칸 번호(끝 0x7d), v0=글자 수. 그림에 없는 글자가 있으면 '오리지널'
    put('SLOT',f'''
 addiu $sp,$sp,-16
 sd $ra,0($sp)
 {la('$a0',A['CB'])}
 jal {A['DEC']}
 nop
 {la('$a0',A['CB'])}
 {la('$a1',A['BUF'])}
sl:
 lhu $t0,0($a0)
 ori $t1,$zero,0xffff
 beq $t0,$t1,se
 addiu $a0,$a0,2
 {la('$t3',A['PC'])}
 move $t2,$zero
 addiu $t4,$zero,125
sf:
 lhu $t5,0($t3)
 beq $t5,$t0,sg
 addiu $t3,$t3,2
 addiu $t2,$t2,1
 bne $t2,$t4,sf
 nop
 {la('$a0',A['ORG'])}
 {la('$a1',A['BUF'])}
 ld $t0,0($a0)
 sd $t0,0($a1)
 b sx
 addiu $v0,$zero,4
sg:
 sb $t2,0($a1)
 b sl
 addiu $a1,$a1,1
se:
 addiu $t0,$zero,0x7d
 sb $t0,0($a1)
sx:
 ld $ra,0($sp)
 jr $ra
 addiu $sp,$sp,16
''')
    # 경기 화면: s4=이름 → s4=칸 번호
    put('GAME',f'''
 addiu $sp,$sp,-16
 sd $ra,0($sp)
 jal {A['SLOT']}
 move $a1,$s3
 {la('$s3',A['BUF'])}
 move $a0,$zero
 move $s6,$zero
 move $s1,$zero
 ld $ra,0($sp)
 jr $ra
 addiu $sp,$sp,16
''')
    # 페넌트 그림 글자: a0=받을 곳, a1=이름 → 칸+1, v0=글자 수+1
    put('PSUB',f'''
 addiu $sp,$sp,-32
 sd $ra,0($sp)
 sd $s0,8($sp)
 jal {A['SLOT']}
 move $s0,$a0
 {la('$a1',A['BUF'])}
pl:
 lbu $t0,0($a1)
 addiu $t1,$zero,0x7d
 beq $t0,$t1,pe
 addiu $a1,$a1,1
 beqz $t0,pz
 nop
 addiu $t0,$t0,1
pz:
 sh $t0,0($s0)
 b pl
 addiu $s0,$s0,2
pe:
 ori $t0,$zero,0xffff
 sh $t0,0($s0)
 ld $ra,0($sp)
 ld $s0,8($sp)
 addiu $v0,$v0,1
 jr $ra
 addiu $sp,$sp,32
''')
    return bytes(o),A
JMP=lambda t:struct.pack('<2I',2<<26|t>>2,0)
JAL=lambda t:struct.pack('<I',3<<26|t>>2)
NAMES=['슬라이더','커브','포크','싱커','슈트','슬로볼','직구','팜볼','너클볼','V슬라이더','SFF','스크루볼','슬로커브','H슬라이더','체인지업','드롭','H싱커','S슬라이더']
MORE={0x992398:'아바타볼60호',0x9923a8:'아바타볼55호',0x9923b8:'아카네볼',0x9923c0:'커터',0x9923c8:'서클체인지',0x9923d8:'H슈트'}
OLD={'요네볼':'482d3c524b7d','면도날슈트':'0b3f1d4a174552287d','에모볼':'08423c524b7d','요시볼':'48173c524b7d'}
def apply(R):
    b,A=blob();E=R['SLPM_654.45'];o=BASE-0xfd000
    assert o+len(b)<=0x1ab380 and not any(E[o:o+len(b)]),hex(BASE+len(b));E[o:o+len(b)]=b
    def get(k):
        if k not in R:R[k]=bytearray(open('ext/'+k,'rb').read())
        return R[k]
    def pt(k,va,old,new):
        r=get(k);v=struct.unpack_from('<I',r,8)[0];i=va-v;assert r[i:i+len(old)//2].hex()==old,(k,hex(va),r[i:i+len(old)//2].hex());r[i:i+len(new)]=new
    pt('BIN/SCS_MAIN.BIN',0x953558,'6400023c',JAL(A['ENC'])+bytes(4)+struct.pack('<2I',0x10000000|(0x953590-0x953564)//4,0))
    pt('BIN/GAMEPLAY.BIN',0x88293c,'21000010',JAL(A['GAME']))
    pt('BIN/PENNANT.BIN',0xa0f740,'a500073c',JMP(A['PSUB']))
    # 이름표
    g=get('BIN/GAMEPLAY.BIN')
    for i,s in enumerate(NAMES):
        x=enc(s,7)+b'\x7d';q=0x15f308+8*i;assert 0x7d in g[q:q+8];g[q:q+8]=x.ljust(8,b'\0')
    for q,s in MORE.items():q-=0x833000;l=16 if s[:3] in('아바타','서클체') else 8;x=enc(s,l-1)+b'\x7d';g[q:q+l]=x.ljust(l,b'\0')
    n=0
    for k in('SLPM_654.45','BIN/MAIN_PRG.BIN'):
        r=get(k)
        for s,h in OLD.items():
            h=bytes.fromhex(h);j=0
            while (j:=r.find(h,j))>=0:
                x=enc(s,len(h)-1)+b'\x7d';r[j:j+len(h)]=x.ljust(len(h),b'\0');n+=1;j+=1
    assert n==9,n
    print('변화구 이름 %d곳, 코드 끝 %x'%(n,BASE+len(b)))
if __name__=='__main__':
    print(len(_f),len(COM),COM[len(_f)+25:],[hex(x) for x in LEAD]);b,A=blob();print(len(b),hex(BASE+len(b)),{k:hex(v) for k,v in A.items()})
