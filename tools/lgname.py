"""리그 참가자 이름(글자당 1바이트, 16×24 글꼴): 가나 160자리 → 자주 쓰는 한글 음절 160자"""
import struct,sys,os;sys.path.insert(0,'tools')
from kc import code
T1='가간감강개건경계고공관광구국군권규균금기길김나남내노누니다단달대도돌동두드디라란람랑래레로롱루류르리린림마만명모무문미민바박반배백범병보복봉부북불비빈'
T2='사산상서석선설성세소손송수순스승시신심아안양어여연영예오왕요용우운웅원유윤은이인일임자장재전정제조주준중지진차찬창천철최카코쿠크키타태토투트파포하학한해혁현호홍화환황훈희'
PG={'PENNANT':(0xeb00,0xc9f00)}
def apply(R):
    k='BIN/PENA_INI.BIN';r=R[k];V=0x833000;n=1
    for i,T in enumerate((T1,T2)):
        b=(0x21ee0,0x21fb0)[i];struct.pack_into('<102H',r,b,*[0xcd]*102)
        for j in range(len(T)):struct.pack_into('<H',r,b+2*(j//15*17+j%15+j%15//5),n+j)
        n+=len(T)
        for y in range(6):
            p=struct.unpack_from('<I',r,0x22160+4*(6*i+y))[0]-V;s=[code(c) for c in T[y*15:y*15+15]];o=[]
            for g in range(0,len(s),5):o+=([0] if g else [])+s[g:g+5]
            assert len(o)<(16 if y==5 else 24);o+=[0]*((13 if y==5 else 17)-len(o))+[0xffff];struct.pack_into('<%dH'%len(o),r,p,*o)
def pics():
    import numpy as np,arc
    from PIL import Image,ImageDraw,ImageFont
    F=ImageFont.truetype('../NanumSquareNeo-bRg.ttf',14*8);S=T1+T2;P=[np.ones((128,128),'u1') for _ in range(4)]
    for i,c in enumerate(S):
        im=Image.new('L',(16*8,24*8));ImageDraw.Draw(im).text((64,96),c,255,F,'mm');im=im.crop(im.getbbox()) if 0 else im
        a=np.asarray(im.resize((16,24),Image.BOX)).astype(float)/255;v=np.round(1+14*np.minimum(1,a*1.15)).astype('u1')
        q=i%40;P[i//40][q//8*24:q//8*24+24,q%8*16:q%8*16+16]=v
    Q=[]                                     # 두 번째 벌: 흰 획 4(옅은 곳 2) + 오른쪽 회색 그림자 12
    for p in P:
        v=p.astype(int);q=np.where(v>9,4,np.where(v>5,2,0));sh=np.zeros_like(q);sh[:,1:]=np.where(v[:,:-1]>8,12,0);Q.append(np.where(q>0,q,sh).astype('u1'))
    for n,bb in PG.items():
        f='tr3/raw_%s.npz'%n;D=dict(np.load(f)) if os.path.exists(f) else {}
        A=arc.Arc(n);al=sorted({A.off(x) for r in A.R if r[0]=='L' for x in r[2] if A.own(x) is A and A.kind(x)=='t'})
        for b,X in zip(bb,(P,Q)):
            off=[o for o in al if o>=b][:4];print(n,[hex(o) for o in off])
            for o,p in zip(off,X):D['%x'%o]=p
        np.savez_compressed(f,**D)
    Image.fromarray(np.vstack([np.hstack(P)*17,np.hstack(Q)*60])).resize((1536,768),0).save('shots/r276.png')
if __name__=='__main__':pics()
