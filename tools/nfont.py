"""신문 큰 제목 글꼴(BIN/NFONTLIB.BIN): 글자 128x128 4비트, 32x32 조각 16개, 사각형 반복 압축"""
import struct,numpy as np
TAB=((0x3280,0),(0x18f40,0x1000),(0xe0e0,0),(0x23da0,0x1000))   # NEWSFONT.BIN 안 위치표(글꼴 1 전각·반각, 글꼴 2 전각·반각)
def entry(nf,t,i):return struct.unpack_from('<3I',nf,TAB[t][0]+12*i)
def unblock(b,o):
    n=b[o];f=o+1;p=f+n;cnt=[0]*16;val=[0]*16;out=bytearray();bit=0
    for y in range(32):
        for x in range(16):
            if cnt[x]:cnt[x]-=1;out.append(val[x]);continue
            if b[f]&(0x80>>bit):
                w=b[p]>>4 or 16;h=b[p]&15 or 16
                for k in range(w):cnt[x+k]=h;val[x+k]=b[p+1]
                p+=2;cnt[x]-=1;out.append(val[x])
            else:out.append(b[p]);p+=1
            bit+=1
            if bit==8:bit=0;f+=1
    return out,p
def dec(b):
    n,=struct.unpack_from('<H',b,2);T=struct.unpack_from('<%dI'%n,b,4);im=np.zeros((128,128),'u1');base=4+4*n
    for k in range(16):
        o,_=unblock(b,base+T[k]);a=np.frombuffer(bytes(o),'u1').reshape(32,16)
        im[k//4*32:k//4*32+32,k%4*32:k%4*32+32]=np.stack([a&15,a>>4],2).reshape(32,32)
    return im

# ---- 한글 글자 만들기 ----
import os
FONT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','NanumSquareNeo-dEb.ttf')
BOX=((14,102,13,113),(14,52,13,115),(12,77,11,88),(13,76,10,47))      # 글꼴별 획이 차지하는 칸 y0,y1,x0,x1
RING=((5.2,9.4,11.6),(5.0,8.6,10.4),(4.6,8.2,10.0),(4.0,7.0,8.6))      # 획 가장자리에서 11·7·3 단계가 끝나는 거리
def draw(ch,t,K=3):
    from PIL import Image,ImageDraw,ImageFont
    from scipy.ndimage import distance_transform_edt as edt
    y0,y1,x0,x1=BOX[t];S=200
    f=_f.setdefault(S,ImageFont.truetype(FONT,S));im=Image.new('L',(S*2,S*2));ImageDraw.Draw(im).text((S//2,S//4),ch,255,font=f)
    # 글꼴의 한글 칸 전체를 원본 한자 칸에 맞춤(글자마다 늘리지 않음)
    bx=_b.setdefault(S,_cell(f,S));im=im.crop(bx).resize(((x1-x0)*K,(y1-y0)*K),Image.LANCZOS)
    m=np.zeros((128*K,128*K),bool);m[y0*K:y1*K,x0*K:x1*K]=np.asarray(im)>127
    d=edt(~m)/K;a,b,c=RING[t];v=np.where(m,15,np.where(d<=a,11,np.where(d<=b,7,np.where(d<=c,3,0)))).astype('f4')
    v=v.reshape(128,K,128,K).mean((1,3));q=np.round(v).astype('u1')
    return q
_f={};_b={}
def _cell(f,S):
    from PIL import Image,ImageDraw
    im=Image.new('L',(S*2,S*2));d=ImageDraw.Draw(im)
    for c in '가각갸뺏뽈쑬훌밟를흙봤왕웩':d.text((S//2,S//4),c,255,font=f)
    return im.getbbox()
def block(q):
    """32x16 바이트 칸 → 압축"""
    W=[bytes(r) for r in q.tolist()];D=[0]*33;fl=[];out=bytearray()      # D: 줄마다 이미 덮인 칸(비트)
    # 줄·칸마다 오른쪽으로 같은 값이 이어지는 길이
    L=[]
    for r in W:
        l=[1]*16
        for x in range(14,-1,-1):
            if r[x]==r[x+1]:l[x]=l[x+1]+1
        L.append(l)
    for y in range(32):
        r=W[y];ly=L[y]
        for x in range(16):
            if D[y]>>x&1:continue
            v=r[x];n=w=h=1;mw=16
            for j in range(y,min(32,y+16)):
                if W[j][x]!=v or D[j]>>x&1:break
                k=L[j][x];z=D[j]>>x
                if z:k=min(k,(z&-z).bit_length()-1)
                if k<mw:mw=k
                a=mw*(j-y+1)
                if a>n:n,w,h=a,mw,j-y+1
            if n>=3:
                fl.append(1);out+=bytes([(w&15)<<4|h&15,v]);m=((1<<w)-1)<<x
                for j in range(y,y+h):D[j]|=m
            else:fl.append(0);out.append(v)
    F=bytearray((len(fl)+7)//8)
    for i,b in enumerate(fl):
        if b:F[i>>3]|=0x80>>(i&7)
    return bytes([len(F)])+F+out
def enc(q):
    B=[];T=[];p=0
    for k in range(16):
        s=q[k//4*32:k//4*32+32,k%4*32:k%4*32+32];s=(s[:,::2]|s[:,1::2]<<4);b=block(s);T.append(p);B.append(b);p+=len(b)
    r=struct.pack('<HH16I',0,16,*T)+b''.join(B)
    return r+bytes(-len(r)%2048)
def build():
    import kc
    out=[{} for _ in range(4)]
    for t in range(4):
        for ch,c in kc.H2C.items():
            q=draw(ch,t);b=enc(q)
            if len(out[t])%500==0:assert (dec(b)==q).all();print(t,len(out[t]),len(b),flush=True)
            assert len(b)<=5*2048;out[t][c]=b
    return out
def pack():
    """9편에서 그린 한글 글자(같은 글꼴·같은 틀)를 가져오고 나머지는 10편 원본"""
    import kc,importlib.util
    W9='D:/ps2/실황파워풀프로야구9결정판/work/';W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
    sp=importlib.util.spec_from_file_location('kc9',W9+'tools/kc.py');k9=importlib.util.module_from_spec(sp);sp.loader.exec_module(k9)
    P9=open(W9+'tr3/nfont.bin','rb').read();t9=np.load(W9+'tr3/nfont_tab.npy')
    lib=open(W+'/ext/BIN/NFONTLIB.BIN','rb').read();nf=open(W+'/ext/BIN/NEWSFONT.BIN','rb').read()
    P=bytearray();tab=np.zeros((4,0xe88,3),'u4');seen={};new=0;C2H={c:h for h,c in kc.H2C.items()}
    for t in range(4):
        for c in range(0xe88):
            if c in C2H:
                h=C2H[c]
                if h in k9.H2C:_,o,n=t9[t,k9.H2C[h]];b=P9[o*2048:(o+n)*2048]
                else:b=enc(draw(h,t));new+=1
            else:
                _,o,n=entry(nf,t,c);b=lib[o*2048:(o+n)*2048]
            if b not in seen:seen[b]=len(P)//2048;P+=b
            tab[t,c]=1,seen[b],len(b)//2048
    print('새로 그림',new,'섹터',len(P)//2048,'한도',len(lib)//2048);assert len(P)<=len(lib)
    open(W+'/tr3/nfont.bin','wb').write(P);np.save(W+'/tr3/nfont_tab.npy',tab)
def apply(R):
    W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');P=open(W+'/tr3/nfont.bin','rb').read();tab=np.load(W+'/tr3/nfont_tab.npy')
    n=R['BIN/NEWSFONT.BIN']
    for t in range(4):
        b=tab[t].astype('<u4').tobytes();n[TAB[t][0]:TAB[t][0]+len(b)]=b
    L=open(W+'/ext/BIN/NFONTLIB.BIN','rb').read();R['BIN/NFONTLIB.BIN']=P+L[len(P):];return heads(R)
def word(t):
    import kc
    from cs import U2C
    h=0
    if t[0]=='~':h=0x1000;t=t[1:];t+='　'*(len(t)%2)
    return b''.join(struct.pack('<H',h|(kc.H2C[c] if c in kc.H2C else U2C[c])) for c in t)+b'\xff\xff'
TEAM='~요미우리 ~주니치 ~히로시마 ~야쿠르트 ~요코하마 한신 ~오릭스 ~닛폰햄 ~세이부 ~긴테쓰 롯데 ~다이에 올센 올퍼 올센 올퍼'.split()
def heads(R):
    """신문 제목 낱말 953개(tr2/heads.txt)를 다시 채워 넣음"""
    import kc
    from cs import U2C
    W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');v=0xde0000;A,E=0x23100,0x25d50
    d=open(W+'/ext/BIN/NEWS_DIS.BIN','rb').read();r=R['BIN/NEWS_DIS.BIN']
    T={int(l.split('\t')[0]):l.rstrip('\n').split('\t')[1] for l in open(W+'/tr3/nfont_heads.tsv',encoding='utf8')}
    p=A;seen={}
    for i in range(954):
        if i in T:                                   # 앞의 ~ = 납작한 글자(반 칸), 홀수면 빈 반 칸을 덧댐
            b=word(T[i])
        else:
            o=struct.unpack_from('<I',d,E+4*i)[0]-v;q=o
            while d[q:q+2]!=b'\xff\xff':q+=2
            b=d[o:q+2]
        if b not in seen:assert p+len(b)<=E,i;seen[b]=p;r[p:p+len(b)]=b;p+=len(b)
        struct.pack_into('<I',r,E+4*i,seen[b]+v)
    for o in (0x9f38,0xa1b4,0xa34c,0xa4a4):       # 〈원문〉·〈원문〉 뒤의 조사 → 빈칸
        assert r[o+2:o+4]==d[o+2:o+4] and d[o+3]>>2==0x23;struct.pack_into('<H',r,o,(v+E+68*4)&0xffff)
    for i,t in enumerate(TEAM):                      # 팀 이름이 큰 제목으로 나올 때
        b=word(t)
        if b not in seen:seen[b]=p;r[p:p+len(b)]=b;p+=len(b)
        struct.pack_into('<I',r,0x27610+4*i,v+seen[b])
    # 이어지는 낱말에 따라 앞 낱말을 바꿈: ○〈원문〉 → 질/쾌/역주, ○〈원문〉 → 대/쾌/압/완승, 〈원문〉 → 매격파
    S=[]
    for o in range(0x40,0x23100,4):
        w,=struct.unpack_from('<I',d,o)
        if w>>26==0x23:
            im=(w&0xffff)-(0x10000 if w&0x8000 else 0);rs=w>>21&31
            for k in range(4,120,4):
                x,=struct.unpack_from('<I',d,o-k)
                if x>>26==0xf and x>>16&31==rs:
                    q=((x&0xffff)<<16)+im-v-E
                    if 0<=q<954*4:S.append((o,q//4))
                    break
    PRE=(283,284,285,286,287,288,289,290,291,292,296,297,298,299,300,302);n={350:0,139:0}
    for (o,a),(o2,c) in zip(S,S[1:]):
        if a not in PRE:continue
        if c in n:z=((1,6,2),(3,6,4,5))[c==139];new=z[n[c]%len(z)];n[c]+=1
        elif a==286 and c not in (150,139):new=196
        else:continue
        lo,=struct.unpack_from('<H',d,o);nl=lo+(new-a)*4;assert 0<=nl<0x8000;struct.pack_into('<H',r,o,nl)
    names(R,p);return hex(p),n
NM='''
 addiu $a2,$v0,0x68
 addiu $t0,$a2,12
 ori $a1,$zero,0xffff
L: lhu $a3,0($a2)
 beq $a3,$a1,E
 nop
 beqz $a3,N
 sll $t1,$a0,1
 addu $t1,$t1,$sp
 sh $a3,0x70($t1)
 addiu $a0,$a0,1
 slti $t1,$a3,0x1000
 xori $t1,$t1,1
 addu $v1,$v1,$t1
N: addiu $a2,$a2,2
 bne $a2,$t0,L
 nop
E: slti $t1,$a0,4
 bnez $t1,F
 sll $t1,$a0,1
 addiu $a2,$sp,0x70
 addu $t1,$t1,$a2
 or $v1,$a0,$zero
G: lhu $a3,0($a2)
 ori $a3,$a3,0x1000
 sh $a3,0($a2)
 addiu $a2,$a2,2
 bne $a2,$t1,G
 nop
F: or $a2,$v1,$zero
 or $v1,$a0,$zero
'''
def names(R,p):
    """제목 옆 선수 이름: 네 글자부터 납작한 글자로. 외국인 이름은 뒤 빈칸을 뺀 표를 따로 씀"""
    import stub
    r=R['BIN/NEWS_DIS.BIN'];f=R['BIN/NEWSFONT.BIN'];e=R['SLPM_654.45'];v=0xde0000
    c=stub.asm(NM,v+0x1d6c8);A,Z=0x1d6c8,0x1d760;assert len(c)<=Z-A,len(c)
    assert r[A:A+4]==bytes.fromhex('2d380000') and r[Z:Z+4]==bytes.fromhex('0500c228'),(r[A:A+4].hex(),r[Z:Z+4].hex())
    r[A:Z]=c+bytes(Z-A-len(c))
    T=0x25780;assert p<=T,hex(p)
    for i in range(64):
        o=0x2aa750-0xfd000+20*i;q=list(struct.unpack_from('<10H',e,o))
        if 0x1fff in q:
            n=q.index(0x1fff)
            while n and q[n-1]&0xfff==0:n-=1
            q=q[:n]+[0x1fff]*(10-n)
        struct.pack_into('<10H',r,T+20*i,*q)
    h,l=(v+T+0x8000)>>16,(v+T)&0xffff
    for m,a,b in((r,0x1d8f4,0x1d8fc),(f,0x2918,0x2920)):
        assert m[a:a+2]==b'\x2b\0' and m[b:b+2]==b'\x50\xa7';struct.pack_into('<H',m,a,h);struct.pack_into('<H',m,b,l)
    pick(R)
def pick(R):
    """신문 고르기 화면"""
    from mods import enc as E
    r=R['BIN/NEWS_DIS.BIN'];v=0xde0000
    def put(o,t,cap):
        e=E(t)+[0xffff];assert len(e)<=cap,(t,len(e));struct.pack_into('<%dH'%len(e),r,o,*e)
    put(0x29510,'를 볼 수 있습니다',12);put(0x29528,'는 쉽니다',12);put(0x29540,'전국의 파워스포를 볼 수 있습니다',20)
    p=0x29568;r[p:0x29630]=bytes(0x29630-p);L=['','도카이','세토우치','도쿄','요코하마','간사이','고베','간토','사이타마','나니와','게이요','규슈']
    for i,n in enumerate(L):
        t='나니와 파워스포' if n=='나니와' else '파워스포 '+n
        if n=='나니와':base=p+8
        e=E(t.strip())+[0xffff]
        if not n:continue
        struct.pack_into('<%dH'%len(e),r,p,*e);struct.pack_into('<I',r,0x29630+16+4*i,p+v);p+=2*len(e);assert p<=0x29630,hex(p)
    for i in (4,16,17,18,19):struct.pack_into('<I',r,0x29630+4*i,base+v)
if __name__=='__main__':pack()
