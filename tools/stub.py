"""석세스 대사기에 끼우는 코드: 낱말 줄바꿈 · 자동 조사 · 반각 문장부호"""
import struct,re,kc
from keystone import *
SP=0xe90;JOS=0xea0;HW=0xeb0
HALF='.,!?~…()\'":;-+0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz·/'
JO={'은':0,'이':1,'을':2,'과':3,'으':4,'이다':5,'아':6}
def asm(s,va):
    k=Ks(KS_ARCH_MIPS,KS_MODE_MIPS64|KS_MODE_LITTLE_ENDIAN)
    s=re.sub(r'\$t(\d)',lambda m:'$%d'%(int(m[1])+8 if int(m[1])<8 else int(m[1])+16),s)
    b,n=k.asm('.set noreorder\n.set noat\n'+s,va);return bytes(b)
def klass():
    t=bytearray(64) # 코드 203..266 (숫자·영문 앞부분)
    for d,v in((0,2),(1,1),(3,2),(6,2),(7,1),(8,1)):t[d]=v
    return t
def build(base):
    """base에 놓일 바이트와 후킹 목록 [(주소, 바이트)]"""
    c=kc.code
    pair=[(c('은'),c('는')),(c('이'),c('가')),(c('을'),c('를')),(c('과'),c('와')),(c('으'),0xffff),(c('이'),0xffff),(c('아'),c('야'))]
    fix=[(c('나'),c('내')),(c('저'),c('제')),(c('너'),c('네'))]
    data=bytearray()
    PAIR=base;data+=b''.join(struct.pack('<2H',*p) for p in pair)
    FIX=base+len(data);data+=b''.join(struct.pack('<2H',*p) for p in fix)
    HT=base+len(data);data+=b''.join(struct.pack('<H',0x1000|c(x)) for x in HALF)
    while len(data)%4:data+=b'\0'
    KL=base+len(data);data+=klass()
    code=base+len(data)
    hi=lambda a:(a+0x8000)>>16
    lo=lambda a:((a&0xffff)^0x8000)-0x8000
    def la(r,a):return f'lui {r},{hi(a)}\naddiu {r},{r},{lo(a)}\n'
    S=f'''
main:
 lhu $a0,0($a0)
 ori $v1,$zero,0xffff
 beq $a0,$v1,end
 ori $v1,$zero,0x1ffe
 beq $a0,$v1,back
 lhu $t0,0x90($s4)
 lhu $t1,0x8c($s4)
 div $zero,$t0,$t1
 lhu $t8,0x7c($s4)
 addiu $t9,$zero,7
 mfhi $t2
 addiu $t1,$t1,-1
 sltiu $t3,$a0,{SP}
 bnez $t3,norm
 sltiu $t3,$a0,{HW+80}
 beqz $t3,norm
 sltiu $t3,$a0,{JOS}
 bnez $t3,space
 sltiu $t3,$a0,{HW}
 bnez $t3,josa
 nop
 addiu $t4,$a0,-{HW}
 sll $t4,$t4,1
 lui $t5,{hi(HT)}
 addu $t5,$t5,$t4
 lhu $a0,{lo(HT)}($t5)
 b store
 nop
space:
 beq $t8,$t9,half
 addiu $t4,$a0,-{SP}
 beqz $t2,skip
 addu $t4,$t4,$t2
 addiu $t4,$t4,1
 slt $t5,$t1,$t4
 beqz $t5,half
 ori $a0,$zero,0x1ffe
 b store2
 nop
half:
 ori $a0,$zero,0x1ffd
 b store
 nop
josa:
 lw $t3,0x144($s4)
 lw $t4,0x140($s4)
 move $t7,$zero
look:
 addiu $t3,$t3,-2
 sltu $t5,$t3,$t4
 bnez $t5,cls
 move $t6,$zero
 lhu $t5,0($t3)
 andi $t5,$t5,0x1fff
 sltiu $t6,$t5,0x1ffd
 beqz $t6,look
 move $t6,$zero
 andi $t7,$t5,0xfff
 sltiu $t5,$t7,{kc.LO}
 beqz $t5,hangul
 addiu $t5,$t7,-203
 sltiu $t6,$t5,64
 beqz $t6,cls
 move $t6,$zero
 lui $t6,{hi(KL)}
 addu $t6,$t6,$t5
 b cls
 lbu $t6,{lo(KL)}($t6)
hangul:
 sltiu $t5,$t7,{kc.N0}
 bnez $t5,cls
 move $t6,$zero
 sltiu $t5,$t7,{kc.N1}
 bnez $t5,cls
 addiu $t6,$zero,1
 addiu $t6,$zero,2
cls:
 addiu $t4,$a0,-{JOS}
 addiu $t5,$zero,4
 bne $t4,$t5,sel
 addiu $t5,$zero,1
 bne $t6,$t5,sel
 nop
 move $t6,$zero
sel:
 lui $t5,{hi(PAIR)}
 sll $t0,$t4,2
 addu $t5,$t5,$t0
 lhu $a0,{lo(PAIR)}($t5)
 bnez $t6,store
 nop
 lhu $a0,{lo(PAIR)+2}($t5)
 ori $t0,$zero,0xffff
 beq $a0,$t0,skip
 addiu $t5,$zero,1
 bne $t4,$t5,store
 lui $t5,{hi(FIX)}
 addiu $t5,$t5,{lo(FIX)}
 addiu $t0,$zero,3
fx:
 lhu $t4,0($t5)
 beq $t4,$t7,fixit
 addiu $t0,$t0,-1
 bnez $t0,fx
 addiu $t5,$t5,4
 b store
 nop
fixit:
 lw $t0,0x140($s4)
 beq $t3,$t0,fxok
 lhu $t4,-2($t3)
 andi $t4,$t4,0xfff
 addiu $t4,$t4,-{kc.LO}
 sltiu $t4,$t4,{SP-kc.LO}
 bnez $t4,store
 nop
fxok:
 lhu $t4,2($t5)
 lhu $t0,0($t3)
 andi $t0,$t0,0xe000
 or $t4,$t4,$t0
 sh $t4,0($t3)
 lhu $t0,-0x633c($gp)
 beqz $t0,store
 lhu $t5,-0x6344($gp)
 sll $t6,$t5,3
 addu $t6,$t6,$t5
 sll $t6,$t6,1
 addu $t6,$t6,$t5
 addu $t6,$t6,$t0
 sll $t6,$t6,1
 lui $t0,0xb0
 lw $t0,-0x6078($t0)
 addu $t0,$t0,$t6
 b store
 sh $t4,-2($t0)
norm:
 beqz $a0,back
 nop
store:
 beq $t8,$t9,store2
 nop
 bne $t2,$t1,store2
 nop
 lw $t0,0x144($s4)
 ori $t3,$zero,0x1ffe
 sh $t3,0($t0)
 addiu $t0,$t0,2
 sw $t0,0x144($s4)
 lhu $t0,0x90($s4)
 addiu $t0,$t0,1
 sh $t0,0x90($s4)
 lhu $t0,0x80($s4)
 bnez $t0,nr
 nop
 lw $t0,0x14c($s4)
 sw $t0,0x148($s4)
nr:
 jal 0x953020
 move $a0,$s4
 j 0x954688
 nop
store2:
 lw $t0,0x148($s4)
 sh $a0,0($t0)
back:
 j 0x954564
 nop
end:
 j 0x95471c
 nop
skip:
 lw $v1,0x148($s4)
 move $a0,$s4
 addiu $v0,$v1,2
 jal 0x959510
 sw $v0,0x148($s4)
 j 0x9547c4
 nop
pada:
 lhu $t0,0x7c($s4)
 addiu $t1,$zero,7
 beq $t0,$t1,pa
 nop
 beqz $a1,pa
 lw $t0,0x144($s4)
 ori $t1,$zero,0x1ffe
 sh $t1,-2($t0)
pa:
 lw $v0,0x148($s4)
 j 0x954610
 move $a0,$s4
padb:
 lw $v0,0x144($s4)
 ori $t1,$zero,0x1ffe
 sh $t1,-2($v0)
 j 0x954d78
 ori $v1,$zero,0xffff
cur:
 sll $a1,$a2,1
 addu $a1,$a1,$a2
 sll $a1,$a1,3
 beqz $a2,cr
 lw $t2,0x144($s0)
 sll $t1,$a2,1
 subu $t1,$t2,$t1
cl:
 lhu $t3,0($t1)
 andi $t3,$t3,0x1fff
 addiu $t1,$t1,2
 sltiu $t4,$t3,0x1000
 bnez $t4,cn
 ori $t4,$zero,0x1ffe
 beq $t3,$t4,cn
 nop
 addiu $a1,$a1,-12
cn:
 bne $t1,$t2,cl
 nop
cr:
 jr $ra
 nop
'''
    # 라벨 주소 얻기: 라벨마다 표식을 셀 수 없으므로 한 번 더 어셈블해 위치를 구한다
    b=asm(S,code)
    def pos(l):return code+len(asm(S.split('\n'+l+':\n')[0].replace('b store\n','nop\n') and _cut(S,l),code))
    L={l:pos(l) for l in('main','pada','padb','cur')}
    J=lambda a,t,s='nop':asm(f' j {t}\n {s}\n',a)
    H=[(0x954550,J(0x954550,L['main'],'lw $a0,0x148($s4)')),(0x954608,J(0x954608,L['pada'])),(0x954d70,J(0x954d70,L['padb'])),
       (0x953350,asm(f' jal {L["cur"]}\n nop\n nop\n',0x953350))]
    return bytes(data)+b,H,L
import re
def _cut(S,l):
    """라벨 l 앞까지의 명령 수만큼 nop"""
    h=S.split('\n'+l+':\n')[0] if l!='main' else ''
    n=sum(1 for x in h.split('\n') if x.startswith(' ') and x.strip())
    return ' nop\n'*n if n else ' .set noreorder\n'
if __name__=='__main__':
    from capstone import *
    b,H,L=build(0x9bd440);print(len(b),{k:hex(v) for k,v in L.items()},[(hex(a),x.hex()) for a,x in H])
    C=Cs(CS_ARCH_MIPS,CS_MODE_MIPS64|CS_MODE_LITTLE_ENDIAN);o=L['main']-0x9bd440
    for i in C.disasm(b[o:],L['main']):print('%x %s %s'%(i.address,i.mnemonic,i.op_str))
