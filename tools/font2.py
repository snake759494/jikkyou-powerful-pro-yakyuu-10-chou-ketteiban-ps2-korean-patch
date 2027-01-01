"""한글을 넣은 main 글꼴 재구성 → 패치 바이트"""
import sys,os,struct,numpy as np;sys.path.insert(0,'tools');import font,kc
from han import glyph
from concurrent.futures import ProcessPoolExecutor
A='〈원문〉'
B='애아의이왜우예에외오카가키기쿠구케게코고사자시지스즈세제소조타다치디쓰츠드테데토도나니누네노하바파히비피후부푸헤베페호보포마미무메모얘야으유여요라리루레로위와웨워을응'
A2='〈원문〉'
B2='강건경곽광국권균근금김길남단달동란만명문민박방배백범변별병빈삼상새석선설성송수순승신안양연열영옥완용욱운원윤은인일임장재전정종주준진찬창철최태택하한해허현형홍환훈휘희승'
B2=''.join(sorted(dict.fromkeys(B2)))+'규학혁호'
B2=''.join(c for c in dict.fromkeys(B2) if c not in B)
B2=(B2+'곰별빛꿈힘짱왕킹'.replace('별',''))[:len(A2)]
assert len(A)==len(B)==len(set(B)) and len(B2)==len(set(B2))==len(A2),(len(B2),len(A2))
KANA=dict(zip(A+A2,B+B2))
def one(c):return font.enc(font.pack(glyph(c)))
def build(d):
    import hashlib;b=font.BASES['main'];n,t,p=font.table(d,b);lim=0x1ab380
    K=hashlib.md5(repr(kc.H).encode()+open('tools/font2.py','rb').read()+open('tools/han.py','rb').read()).hexdigest();F='font_built_'+K[:8]+'.bin'
    if os.path.exists(F):return b,open(F,'rb').read()
    old=[d[p+t[i]:p+t[i]+font.dec(d,p+t[i])[1]] for i in range(n)]
    ck='han_enc.npy'
    C={}
    if os.path.exists(ck):C=np.load(ck,allow_pickle=True).item()
    need=[c for c in kc.H2C if c not in C]
    if need:
        with ProcessPoolExecutor(8) as e:
            for c,x in zip(need,e.map(one,need,chunksize=64)):C[c]=x
        np.save(ck,C)
    G=list(old)
    for c,k in kc.H2C.items():G[k]=C[c]
    G[1]=G[kc.code(',')&0xfff];G[2]=G[kc.code('.')&0xfff]   # 、。도 , . 모양으로
    J='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'
    for i,c in enumerate(J):G[564+i]=one(c)
    # 패스워드용 히라가나 자리 = 서로 다른 한글 음절
    from cs import U2C
    for a,c in KANA.items():G[U2C[a]]=C[c]
    off=[];o=0;D=bytearray();seen={}
    for g in G:
        if g in seen:off.append(seen[g]);continue
        seen[g]=len(D);off.append(len(D));D+=g
    r=d[b:b+4]+struct.pack('<%dI'%n,*off)+D
    print('글꼴',len(r),'한도',lim-b);assert len(r)<=lim-b
    open(F,'wb').write(bytes(r));return b,bytes(r)
if __name__=='__main__':
    d=open('ext/SLPM_654.45','rb').read();b,r=build(d)
    e=bytearray(d);e[b:b+len(r)]=r;n,t,p=font.table(e,b)
    for c in '가힣뷁펭':
        k=kc.H2C.get(c)
        if k:assert (font.pix(font.dec(e,p+t[k])[0])==glyph(c)).all()
