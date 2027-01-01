"""실행 파일 보정: 네 글자 이름 간격, 긴 이름 그림 글꼴"""
import struct,sys,numpy as np;sys.path.insert(0,'tools')
import font,kc
from han import glyph
from stub import asm
V=0xfd000;STUB=0x292000
LONG=['랜드퀴스트','화이트사이드','카즈야마모토','이가라시료','이가라시타카','T.우즈','페르난데스','아프로이카리','야구마스크']
def pic(s):
    n=len(s);w=min(26,78/n);o=np.full((28,88),15,np.uint8)
    for i,c in enumerate(s):o=np.minimum(o,glyph(c,W=88,sw=min(18.6,w*.93-1.2),cx=w*(i+.5)+(0 if n<4 else .6)))
    return o
def sub(e):
    d=open('ext/SLPM_654.45','rb').read();b=font.BASES['sub'];n,t,p=font.table(d,b);lim=0x1acd80;off=[];D=bytearray()
    for s in LONG:
        o=pic(s)
        for i in range(4):off.append(len(D));D+=font.enc(font.pack(o[:,i*22:i*22+22]))
    r=d[b:b+4]+struct.pack('<%dI'%n,*off)+D;assert len(off)==n,(len(off),n);assert len(r)<=lim-b,(len(r),lim-b)
    e[b:b+len(r)]=r;return len(r),lim-b
def cond(tag,out):
    """한 줄 16칸 이하(대사창 18·19 제외, 오더 16), s0<4, 첫 줄, 네 글자(뒤 두 글자는 한글, 앞은 'Ｔ．'도 됨)이고 다섯째가 0(이름칸 빈칸)이거나 0xffff(경기 이름칸 끝)이면 통과, 아니면 out"""
    return f"""
 bnez $fp,{out}
 lhu $t2,0x20($s5)
 sltiu $t2,$t2,17
 beqz $t2,{out}
 sltiu $t2,$s0,4
 beqz $t2,{out}
 lw $t3,0xa0($sp)
 sll $t4,$s0,1
 subu $t3,$t3,$t4
 addiu $t3,$t3,-2
 lhu $t2,8($t3)
 ori $t4,$zero,0xffff
 beq $t2,$t4,{tag}k
 addiu $t5,$zero,4
 andi $t2,$t2,0x1fff
 bnez $t2,{out}
 nop
{tag}k:
{tag}:
 lhu $t2,0($t3)
 andi $t2,$t2,0x1fff
 addiu $t2,$t2,-{kc.LO}
 sltiu $t2,$t2,{kc.HI-kc.LO}
 slti $1,$t5,3
 xori $t2,$t2,1
 and $t2,$t2,$1
 bnez $t2,{out}
 addiu $t5,$t5,-1
 bnez $t5,{tag}
 addiu $t3,$t3,2
"""
def put(e,v,c):
    o=v-V;assert not any(e[o:o+len(c)]);e[o:o+len(c)]=c;assert STUB<=v and v+len(c)<=0x293000
def pitch(e):
    c=asm(f"""
 sll $t0,$s4,3
 sll $t2,$s4,1
 addu $t0,$t0,$t2
 addu $t0,$t0,$s4
"""+cond('lp','out')+"""
 sra $t2,$t0,3
 sra $t1,$t0,4
 subu $t0,$t0,$t2
 subu $t0,$t0,$t1
out:
 j 0x139e84
 addiu $t0,$t0,2
""",STUB);put(e,STUB,c)
    a=0x139e78-V;old=struct.unpack_from('<3I',e,a);assert old==(0x00d43821,0x001e30c0,0x24e80002),[hex(x) for x in old]
    e[a:a+4]=asm(f'j {STUB}\nnop',0x139e78)[:4]
    S2=STUB+(len(c)+15&~15)
    c=asm(cond('lp','out')+"""
 sra $t2,$a1,3
 sra $t1,$a1,4
 subu $a1,$a1,$t2
 subu $a1,$a1,$t1
out:
 addiu $a1,$a1,1
 j 0x13a410
 sh $a1,0xe($a0)
""",S2);put(e,S2,c)
    a=0x13a408-V;old=struct.unpack_from('<2I',e,a);assert old==(0x24a50001,0xa485000e),[hex(x) for x in old]
    e[a:a+4]=asm(f'j {S2}\nnop',0x13a408)[:4]
    # 전각 글자의 보통 갈래(선수 목록·경기 화면)
    S3=S2+(len(c)+15&~15)
    c=asm(cond('lp','out')+"""
 sra $t2,$a1,3
 sra $t1,$a1,4
 subu $a1,$a1,$t2
 subu $a1,$a1,$t1
out:
 addiu $a1,$a1,2
 j 0x13a410
 sh $a1,0xe($a0)
""",S3);put(e,S3,c)
    a=0x13a3b8-V;old=struct.unpack_from('<3I',e,a);assert old==(0x24a50002,0x10000014,0xa485000e),[hex(x) for x in old]
    e[a:a+8]=asm(f'j {S3}\nnop',0x13a3b8)[:8]
    assert S3+len(c)<=0x2a0000
def apply(e):
    print('긴 이름 글꼴',sub(e));pitch(e)
if __name__=='__main__':
    e=bytearray(open('ext/SLPM_654.45','rb').read());e[0x190000:0x1ab380]=bytes(0x1b380);apply(e)
