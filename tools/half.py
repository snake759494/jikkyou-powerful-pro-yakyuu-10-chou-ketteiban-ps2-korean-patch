"""반각 글자(안내창 등): 간격 너비에 맞춰 면적 평균으로 줄여 그리기 (원래는 16점으로 그려 앞 글자 오른쪽 획이 가려짐)"""
import struct,sys;sys.path.insert(0,'tools')
from stub import asm
V=0xfd000;BASE=0x293000;SRC=22;K=1.5
def tab():
    o=bytearray()
    for w in range(6,17):
        for x in range(16):
            if x>=w:o+=bytes(4);continue
            a,b=x*SRC/w,(x+1)*SRC/w;c=int(a);q=[max(0,min(b,c+i+1)-max(a,c+i)) for i in range(3)]
            if x*SRC/w+SRC/w>c+3:q[2]+=b-(c+3)
            s=sum(q);r=[round(16*v/s) for v in q];r[r.index(max(r))]+=16-sum(r);o+=bytes([c]+r)
    lut=bytes(int(min(15,max(1,round(9-(9-v)*K if v<9 else v)))) for v in range(16))
    return bytes(o)+lut
def code():
    T=tab();LU=BASE+11*64;C=(BASE+len(T)+15)&~15
    s=f"""
 addiu $t1,$a3,-6
 sltiu $t2,$t1,11
 beqz $t2,old
 nop
 bne $a2,$t0,old
 sll $t1,$t1,6
 lui $t2,{BASE>>16}
 ori $t2,$t2,{BASE&0xffff}
 addu $t2,$t2,$t1
 lui $a1,{LU>>16}
 ori $a1,$a1,{LU&0xffff}
 move $t3,$a0
 move $t4,$a3
lx:
 lbu $t5,0($t2)
 sll $t5,$t5,5
 addu $t5,$t5,$t3
 addiu $t9,$zero,32
ly:
 lbu $v0,0($t5)
 lbu $t6,1($t2)
 mult $v0,$t6
 mflo $v1
 lbu $v0,32($t5)
 lbu $t6,2($t2)
 mult $v0,$t6
 mflo $t7
 addu $v1,$v1,$t7
 lbu $v0,64($t5)
 lbu $t6,3($t2)
 mult $v0,$t6
 mflo $t7
 addu $v1,$v1,$t7
 addiu $v1,$v1,8
 srl $v1,$v1,4
 addu $v1,$v1,$a1
 lbu $v1,0($v1)
 sb $v1,0($a0)
 addiu $t5,$t5,1
 addiu $t9,$t9,-1
 bnez $t9,ly
 addiu $a0,$a0,1
 addiu $t4,$t4,-1
 bnez $t4,lx
 addiu $t2,$t2,4
 addiu $t4,$t3,1024
 addiu $v1,$zero,15
fl:
 beq $a0,$t4,done
 nop
 sb $v1,0($a0)
 b fl
 addiu $a0,$a0,1
done:
 jr $ra
 nop
old:
 j 0x139600
 nop
"""
    return T,C,asm(s,C)
P={0x13a2a4:'lhu $a2,0x26($s5)',0x13a2b8:'srl $a2,$a2,1'}
OLD={0x13a2a4:0,0x13a2b8:0x24060010,0x139470:0x0c04e580,0x139468:0x8fa800b8}
def patches():
    T,C,c=code();o=[(BASE,T),(C,c)]
    for a,s in P.items():o.append((a,asm(s,a)[:4]))
    o.append((0x139470,struct.pack('<I',3<<26|C>>2)));return o
def apply(e):
    for a,v in OLD.items():assert struct.unpack_from('<I',e,a-V)[0]==v,(hex(a),hex(struct.unpack_from('<I',e,a-V)[0]))
    for a,b in patches():
        if a>=0x290000:assert not any(e[a-V:a-V+len(b)]) and a+len(b)<=0x2a0000,hex(a)
        e[a-V:a-V+len(b)]=b
    print('반각 글자 코드',hex(BASE),len(patches()[1][1]))
if __name__=='__main__':
    import pine
    p=pine.P()
    for a,b in patches():
        b=b+bytes(-len(b)%4)
        for i in range(0,len(b),256):p.write(a+i,b[i:i+256])
    print(len(patches()))
