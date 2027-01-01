"""페넌트 보고문 창: 줄 채우기를 글자 수가 아니라 너비(반각=반 칸)로 세게 함"""
import struct
from stub import asm
A=0x2a7c00;E=0x2a7e00;V=0xfd000
def apply(R):
    e=R['SLPM_654.45'];k='BIN/PENNANT.BIN';r=R[k];B=0x9e9000
    # s0+0x55 의 맨 아래 비트 = 반 칸이 남아 있음
    S=f'''
cnt:
 andi $t1,$t3,0x1fff
 sltiu $t1,$t1,0x1000
 bnez $t1,c1
 nop
 lbu $t1,0x55($s0)
 xori $t1,$t1,1
 sb $t1,0x55($s0)
 andi $t1,$t1,1
 bnez $t1,c2
 nop
c1:
 lhu $t1,0x5a($s0)
 addiu $t1,$t1,1
 sh $t1,0x5a($s0)
c2:
 j {0x5b0e4+B}
 nop
'''
    a=asm(S,A);P=A+len(a)
    b=asm(f'''
 lbu $v1,0x55($s0)
 sb $zero,0x55($s0)
 andi $v1,$v1,1
 beqz $v1,d1
 lw $a0,0x6c($s0)
 addiu $v1,$a0,2
 sw $v1,0x6c($s0)
 addiu $v1,$zero,0x1ffd
 sh $v1,0($a0)
 lhu $v1,0x5a($s0)
 addiu $v1,$v1,1
 sh $v1,0x5a($s0)
d1:
 lhu $a0,0x5a($s0)
 j {0x5b420+B}
 lhu $v1,0x56($s0)
''',P);Q=P+len(b)
    c=asm(f'''
 lbu $t1,0x55($s0)
 sb $zero,0x55($s0)
 andi $t1,$t1,1
 beqz $t1,e1
 lw $t2,0x6c($s0)
 addiu $t1,$t2,2
 sw $t1,0x6c($s0)
 addiu $t1,$zero,0x1ffd
 sh $t1,0($t2)
 lhu $t1,0x5a($s0)
 addiu $t1,$t1,1
 sh $t1,0x5a($s0)
 addiu $t3,$t3,1
 lhu $t2,0x56($s0)
 beq $t3,$t2,e2
 nop
e1:
 beqz $t3,e2
 nop
 j {0x5b060+B}
 nop
e2:
 j {0x5b09c+B}
 nop
''',Q);T=Q+len(c)
    d=asm(f'''
 sh $zero,0x5a($s0)
 j {0x5b6d0+B}
 sb $zero,0x55($s0)
''',T);z=a+b+c+d;assert A+len(z)<=E
    e[A-V:A-V+len(z)]=z
    def hook(o,old,s):
        assert r[o:o+len(old)//2].hex()==old,(hex(o),r[o:o+8].hex());x=asm(s,o+B);r[o:o+len(x)]=x[:len(x)]
    w=lambda *q:struct.pack('<%dI'%len(q),*q).hex()
    hook(0x5b0d8,w(0x9609005a,0x25290001,0xa609005a),f' j {A}\n nop\n nop')
    hook(0x5b418,w(0x9604005a,0x96030056),f' j {P}\n nop')
    hook(0x5b058,w(0x11600010,0),f' j {Q}\n nop')
    hook(0x5b6c8,w(0xa600005a,0x3406ffff),f' j {T}\n ori $a2,$zero,0xffff')
def pena(R):
    """PENA_SUB 의 같은 창(트레이드·드래프트 안내): 반 칸 표시는 ELF 빈 바이트 0x2a7ff8"""
    e=R['SLPM_654.45'];r=R['BIN/PENA_SUB.BIN'];B=0xb92000;A2=0x2a7e00;H,L=0x2a,0x7ff8
    z=b''
    def put(s):
        nonlocal z
        a=A2+len(z);c=asm(s,a);z+=c;return a
    c0=put(f'''
 andi $t2,$t4,0x1fff
 sltiu $t2,$t2,0x1000
 bnez $t2,c1
 lui $t3,{H}
 lbu $t2,{L}($t3)
 xori $t2,$t2,1
 bnez $t2,c2
 sb $t2,{L}($t3)
c1:
 lhu $t2,0x5c($s0)
 addiu $t2,$t2,1
 sh $t2,0x5c($s0)
c2:
 j {0xbd8c10}
 nop
''')
    p0=put(f'''
 lui $a1,{H}
 lbu $v1,{L}($a1)
 beqz $v1,d1
 sb $zero,{L}($a1)
 lw $a0,0x4e8($s0)
 addiu $v1,$a0,2
 sw $v1,0x4e8($s0)
 addiu $v1,$zero,0x1ffd
 sh $v1,0($a0)
 lhu $v1,0x5c($s0)
 addiu $v1,$v1,1
 sh $v1,0x5c($s0)
d1:
 lhu $a0,0x5c($s0)
 j {0xbd91f0}
 lhu $v1,0x58($s0)
''')
    q0=put(f'''
 lui $t3,{H}
 lbu $t2,{L}($t3)
 beqz $t2,e1
 sb $zero,{L}($t3)
 lw $t3,0x4e8($s0)
 addiu $t2,$t3,2
 sw $t2,0x4e8($s0)
 addiu $t2,$zero,0x1ffd
 sh $t2,0($t3)
 lhu $t2,0x5c($s0)
 addiu $t2,$t2,1
 sh $t2,0x5c($s0)
 addiu $t4,$t4,1
 lhu $t3,0x58($s0)
 beq $t4,$t3,e2
 nop
e1:
 beqz $t4,e2
 nop
 j {0xbd8b84}
 nop
e2:
 j {0xbd8bc0}
 nop
''')
    T={a:put(f'''
 lui $a3,{H}
 sb $zero,{L}($a3)
 j {a+8}
 sh $zero,0x5c($s0)
''') for a in(0xbd8a40,0xbd8ad0,0xbd94b8)}
    assert A2+len(z)<=0x2a7ff0;e[A2-V:A2-V+len(z)]=z;w=struct.pack
    def hook(a,old,s):
        o=a-B;assert r[o:o+len(old)]==old,(hex(a),r[o:o+8].hex());x=asm(s,a);r[o:o+len(x)]=x
    hook(0xbd8c04,w('<3I',0x960a005c,0x254a0001,0xa60a005c),f' j {c0}\n nop\n nop')
    hook(0xbd91e8,w('<2I',0x9604005c,0x96030058),f' j {p0}\n nop')
    hook(0xbd8b7c,w('<2I',0x11800010,0),f' j {q0}\n nop')
    for a,t in T.items():
        o=a-B;i=bytes(r[o+4:o+8]);hook(a,w('<I',0xa600005c)+i,f' j {t}\n nop');r[o+4:o+8]=i
def pins(R):
    """PENA_SUB 창: 이름·숫자(명령 0x60~0x7f)를 끼워 넣기 전 앞 글자가 한글(제 빼고)이면 반 칸을 넣음. 0x2a7640~"""
    from kc import code
    e=R['SLPM_654.45'];r=R['BIN/PENA_SUB.BIN'];A=0x2a7640;J=code('제')
    z=asm(f'''
 sh $v1,0x54($s0)
 addiu $t5,$v1,-0x60
 sltiu $t5,$t5,0x20
 beqz $t5,v9x
 nop
 lhu $t5,0x5c($s0)
 lhu $t6,0x58($s0)
 divu $zero,$t5,$t6
 mfhi $t5
 beqz $t5,v9x
 lw $t6,0x4e8($s0)
 lhu $t5,-2($t6)
 andi $t5,$t5,0x1fff
 sltiu $t7,$t5,706
 bnez $t7,v9x
 sltiu $t7,$t5,3715
 beqz $t7,v9x
 addiu $t7,$zero,{J}
 beq $t5,$t7,v9x
 addiu $t5,$zero,0x1ffd
 sh $t5,0($t6)
 addiu $t6,$t6,2
 sw $t6,0x4e8($s0)
 ori $t5,$zero,0xffff
 sh $t5,0($t6)
 lui $t6,0x2a
 lbu $t5,0x7ff8($t6)
 xori $t5,$t5,1
 bnez $t5,v9x
 sb $t5,0x7ff8($t6)
 lhu $t7,0x5c($s0)
 addiu $t7,$t7,1
 sh $t7,0x5c($s0)
v9x:
 j 0xbd8e3c
 nop
''',A)
    o=A-V;assert len(z)<=0x1c0 and not any(e[o:o+len(z)]);e[o:o+len(z)]=z
    o=0xbd8e34-0xb92000;assert bytes(r[o:o+8])==struct.pack('<2I',0xa6030054,0x96030054),r[o:o+8].hex();r[o:o+8]=asm(f' j {A}\n nop',0xbd8e34)[:8]
def gap(R):
    """두 창 공통(PENNANT 0xa44…, PENA_SUB 0xbd8…). 0x2a6000~0x2a6c00
    · 이름 바로 뒤에 '선수'가 붙으면 반 칸 · 줄 끝에 반 칸만 남았는데 전각 글자가 오면 다음 줄로 · 둘째 줄부터 줄 머리의 반각 빈칸은 버림
    · 줄 밀어올리기를 칸 너비로 · 기다림 화살표를 반 칸까지 맞춤"""
    from kc import code
    e=R['SLPM_654.45'];z=b'';S,U=code('선'),code('수');P0=0x2a6000
    def add(s):
        nonlocal z
        a=P0+len(z);z+=asm(s,a);return a
    def put(ch,src,out,mod,cnt,wid,flag,skip,raw,ins,t):      # ch=지금 글자 src/out=자료·출력 위치 mod=줄 안 칸 raw=원래 두 줄
        x,y=t
        return add(f'''
 bnez {mod},w1x
 andi {x},{ch},0x1fff
 xori {y},{x},0x1ffd
 bnez {y},n0x
 lhu {y},{cnt}($s0)
 beqz {y},n0x
 nop
 j {skip}
 move {x},$zero
w1x:
 sltiu {y},{x},0x1000
 beqz {y},n0x
 nop
{flag}
 beqz {y},w2x
 lhu $v0,{wid}($s0)
 addiu $v0,$v0,-1
 beq {mod},$v0,i0x
 nop
w2x:
 xori {x},{x},{S}
 bnez {x},n0x
 lw {y},{src}($s0)
 lhu {x},2({y})
 andi {x},{x},0x1fff
 xori {x},{x},{U}
 bnez {x},n0x
 lw {y},{out}($s0)
 lhu {x},-2({y})
 andi {x},{x},0x1fff
 beqz {x},n0x
 xori {x},{x},0x1ffd
 beqz {x},n0x
 nop
i0x:
{ins}
n0x:
{raw}
''')
    p=put('$t4','0x70','0x6c','$t3','0x5a','0x56',' lbu $t2,0x55($s0)\n andi $t2,$t2,1',0xa44138,''' lhu $t1,0x50($s0)
 j 0xa440b4
 lw $t2,0x70($s0)''',''' move $t3,$zero
 j 0xa440c4
 addiu $t1,$zero,0x1ffd''',('$t1','$t2'))
    q=put('$t5','0x4ec','0x4e8','$t4','0x5c','0x58',' lui $t3,0x2a\n lbu $t3,0x7ff8($t3)',0xbd8c64,''' lhu $t2,0x52($s0)
 j 0xbd8bd8
 lw $t3,0x4ec($s0)''',''' move $t4,$zero
 j 0xbd8be8
 addiu $t3,$zero,0x1ffd''',('$t2','$t3'))
    def scroll(base,wid,back):
        return add(f'''
 lw $a2,{base}($s0)
 lhu $t0,{wid}($s0)
 sll $t0,$t0,1
 move $t1,$a2
 move $t4,$zero
 ori $v0,$zero,0xffff
 move $a3,$zero
s1x:
 lhu $t2,0($t1)
 beq $t2,$v0,s3x
 addiu $t1,$t1,2
 andi $t3,$t2,0x1fff
 sltiu $t3,$t3,0x1000
 addiu $t3,$t3,1
 addu $t4,$t4,$t3
 slt $t3,$t4,$t0
 bnez $t3,s1x
 nop
s2x:
 lhu $t2,0($t1)
 beq $t2,$v0,s3x
 addiu $t1,$t1,2
 sh $t2,0($a2)
 addiu $a2,$a2,2
 b s2x
 addiu $a3,$a3,1
s3x:
 j {back}
 nop
''')
    s1=scroll('0x68','0x56',0xa43d78);s2=scroll('0x4e4','0x58',0xbd8898)
    def arrow(flag,back):
        return add(f'''
 addiu $t0,$zero,3
 beq $a3,$t0,a1x
 sll $a1,$a1,3
{flag}
 beqz $t1,a1x
 nop
 addiu $a1,$a1,12
a1x:
 j {back}
 sll $a0,$a0,5
''')
    a1=arrow(' lbu $t1,0x55($s0)\n andi $t1,$t1,1',0xa43b20);a2=arrow(' lui $t1,0x2a\n lbu $t1,0x7ff8($t1)',0xbd8620)
    o=P0-V;assert len(z)<=0xc00 and not any(e[o:o+len(z)]);e[o:o+len(z)]=z
    N,M=('BIN/PENNANT.BIN',0x9e9000),('BIN/PENA_SUB.BIN',0xb92000)
    for (k,B),a,w,t in((N,0xa440ac,(0x96090050,0x8e0a0070),p),(M,0xbd8bd0,(0x960a0052,0x8e0b04ec),q),(N,0xa43d2c,(0x1000000b,0x0000382d),s1),(M,0xbd884c,(0x1000000b,0x0000382d),s2),(N,0xa43b18,(0x000528c0,0x00042140),a1),(M,0xbd8618,(0x000528c0,0x00042140),a2)):
        o=a-B;assert R[k][o:o+8]==struct.pack('<2I',*w),(k,hex(a),R[k][o:o+8].hex());R[k][o:o+8]=asm(f' j {t}\n nop',a)[:8]
def ins(R):
    """마이라이프·페넌트 문구 해석기(0xa47900): 이름·숫자를 끼워 넣기 전, 앞 글자가 한글(제 는 빼고)·쉼표면 반 칸을 넣음. 별명 앞말과 별명 사이도 반 칸. 0x2a8000~"""
    from kc import code
    from cs import U2C
    e=R['SLPM_654.45'];k='BIN/PENNANT.BIN';r=R[k];B=0x9e9000;P0=0x2a8000;z=b'';J=code('제')
    def put(s):
        nonlocal z
        a=P0+len(z);z+=asm(s,a);return a
    # tr: 마지막 조각 끝에 남은 전각 빈칸(칸 채움)을 없앰
    tr=put(f'''
 slti $t0,$s4,4
 bnez $t0,q9x
 sll $t0,$s4,1
 addu $t0,$s5,$t0
 lhu $t1,0x56($t0)
 ori $t2,$zero,0xffff
 bne $t1,$t2,q9x
 move $t3,$s4
q1x:
 lhu $t1,0x54($t0)
 bnez $t1,q2x
 addiu $t0,$t0,-2
 addiu $t3,$t3,-1
 slti $t1,$t3,4
 beqz $t1,q1x
 nop
 b q9x
 nop
q2x:
 sltiu $t2,$t1,0x60
 bnez $t2,q9x
 xori $t2,$t1,0xffff
 beqz $t2,q9x
 ori $t2,$zero,0xffff
 sh $t2,0x58($t0)
 move $s4,$t3
q9x:
 jr $ra
 nop
''')
    g=put(f'''
 blez $s4,g9
 sll $t0,$s4,1
 addu $t0,$s5,$t0
 lhu $t1,0x56($t0)
 ori $t2,$zero,0xffff
 beq $t1,$t2,g1
 lhu $t3,0x54($t0)
 addiu $t1,$zero,9
 bne $t3,$t1,g9
 slti $t1,$s4,4
 bnez $t1,g9
 lhu $t1,0x52($t0)
 bne $t1,$t2,g9
 lhu $t3,0x50($t0)
g1:
 andi $t3,$t3,0x1fff
 addiu $t1,$zero,{J}
 beq $t3,$t1,g9
 addiu $t1,$zero,{0x1000|code(',')}
 beq $t3,$t1,g2x
 addiu $t1,$zero,0x1009
 beq $t3,$t1,g2x
 addiu $t1,$zero,0x1008
 beq $t3,$t1,g2x
 sltiu $t1,$t3,706
 bnez $t1,g9
 sltiu $t1,$t3,3715
 beqz $t1,g9
 nop
g2x:
 sh $zero,0x58($t0)
 addiu $t1,$zero,0x1ffd
 sh $t1,0x5a($t0)
 sh $t2,0x5c($t0)
 addiu $s4,$s4,3
g9:
 jr $ra
 nop
''')
    def va(tail):
        return put(f'''
 addiu $sp,$sp,-16
 sd $ra,0($sp)
 jal {tr}
 nop
 jal {g}
 nop
 ld $ra,0($sp)
 addiu $sp,$sp,16
{tail}
 jr $ra
 nop
''')
    a=va(' sw $a0,0x54($s5)\n sll $v0,$s4,1');b=va(' sw $a0,0x54($s5)\n addiu $v0,$zero,0xf');c=va(' lw $a0,0x54($s5)\n addiu $v0,$zero,0xf')
    t=put(f'''
 jal {tr}
 nop
 j 0xa482e0
 nop
''')
    u=put(f'''
 jal {tr}
 nop
 sll $a0,$s4,1
 j 0xa482cc
 sw $a1,0x54($s5)
''')
    k9=put(f'''
 jal {tr}
 nop
 sll $a0,$s4,1
 j 0xa47a34
 sw $a1,0x54($s5)
''')
    k0=put(f'''
 jal {tr}
 nop
 sll $v0,$s4,1
 j 0xa47a18
 addiu $a0,$s5,0x54
''')
    n=P0+len(z)+0x38
    d=put(f'''
 addiu $sp,$sp,-16
 sd $ra,0($sp)
 jal 0xa1dfb0
 nop
 nop
 lui $a1,{n>>16}
 addiu $a1,$a1,{n&0xffff if n&0xffff<0x8000 else (n&0xffff)-0x10000}
 jal 0xa1dfb0
 move $a2,$zero
 ld $ra,0($sp)
 addiu $sp,$sp,16
 jr $ra
 nop
''')
    if n&0xffff>=0x8000:
        i=d-P0+20;w=struct.unpack_from('<I',z,i)[0];z=z[:i]+struct.pack('<I',w+1)+z[i+4:]
    z+=bytes(n-P0-len(z))+struct.pack('<2H',0x1ffd,0xffff)
    o=P0-V;assert len(z)<=0x380 and not any(e[o:o+len(z)]),hex(len(z));e[o:o+len(z)]=z
    w=lambda *q:struct.pack('<%dI'%len(q),*q)
    def hook(a_,old,t):
        o=a_-B;assert bytes(r[o:o+len(old)])==old,(hex(a_),r[o:o+8].hex());r[o:o+8]=asm(f' jal {t}\n nop',a_)[:8]
    hook(0xa47a68,w(0x00141040,0xaea40054),a);hook(0xa47aa0,w(0x00141040,0xaea40054),a)
    hook(0xa47b90,w(0x2402000f,0xaea40054),b);hook(0xa47ad8,w(0x2402000f,0xaea40054),b)
    hook(0xa47c2c,w(0x8ea40054,0x2402000f),c)
    o=0xa482c4-B;assert bytes(r[o:o+8])==w(0x00142040,0xaea50054),r[o:o+8].hex();r[o:o+8]=asm(f' j {u}\n nop',0xa482c4)[:8]
    for a_,old,t_ in((0xa47a2c,w(0x00142040,0xaea50054),k9),(0xa47a10,w(0x00141040,0x26a40054),k0)):   # 색 바꾸기·글 앞에서도 앞 조각의 남은 칸을 없앰
        o=a_-B;assert bytes(r[o:o+8])==old,(hex(a_),r[o:o+8].hex());r[o:o+8]=asm(f' j {t_}\n nop',a_)[:8]
    for a_ in(0xa47a98,0xa47ad0):
        o=a_-B;assert struct.unpack_from('<I',r,o)[0]>>16==0x1000;r[o:o+4]=struct.pack('<I',0x08000000|t>>2)
    o=0xa47068-B;assert struct.unpack_from('<I',r,o)[0]==0x0c000000|0xa1dfb0>>2,r[o:o+4].hex();r[o:o+4]=struct.pack('<I',0x0c000000|d>>2)
    q=R['BIN/OREPENA.BIN']
    for a_ in(0xb96280,0xbd8560,0xbe7894):
        o=a_-0xb92000;assert struct.unpack_from('<I',q,o)[0]==0x0c000000|0xa1dfb0>>2,hex(a_);struct.pack_into('<I',q,o,0x0c000000|d>>2)
    # 별명 표(0xbf4580): 글 뒤에 남은 전각 빈칸을 없앰
    k='BIN/OREPENA.BIN';q=R[k];B=0xb92000
    for i in range(1,172):
        p=struct.unpack_from('<I',q,0xbf457c-B+4*i)[0]
        if not B<=p<B+len(q):continue
        p-=B;m=0
        while struct.unpack_from('<H',q,p+2*m)[0]!=0xffff:m+=1
        while m and struct.unpack_from('<H',q,p+2*m-2)[0]==0:m-=1;struct.pack_into('<H',q,p+2*m,0xffff)
def imm(R):
    """코드가 직접 넣는 글자: 돈 단위(억·만·엔), 이닝(회), 분수 앞(과)"""
    from kc import code
    from cs import U2C
    for k,B,L in(('BIN/PENNANT.BIN',0x9e9000,((0xa1dbc4,'〈원문〉','억'),(0xa1dbc8,'〈원문〉','만'),(0xa1dc40,'〈원문〉','엔'),(0xa46808,'〈원문〉','회'))),('BIN/MAIN_PRG.BIN',0x699800,((0x6dea0c,'〈원문〉','과'),(0x6dea40,'〈원문〉','과')))):
        for a,x,y in L:
            o=a-B;w=struct.unpack_from('<I',R[k],o)[0];assert w>>26 in(9,13) and w&0xffff==U2C[x],(hex(a),hex(w));struct.pack_into('<I',R[k],o,w&0xffff0000|code(y))
