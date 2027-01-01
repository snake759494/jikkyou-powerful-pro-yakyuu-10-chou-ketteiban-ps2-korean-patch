"""한글 글리프 생성 22x28 4bpp : 1=본체 9=테두리 f=투명"""
import numpy as np,sys
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
S=8;R='D:/ps2/실황파워풀프로야구10초결정판2003메모리얼/'
_f={}
def glyph(ch,font='NanumSquareNeo-cBd.ttf',W=22,H=28,sw=18.6,sh=23.2,cx=11,cy=13.6,out=2.0,soft=1.0):
    k=(font,)
    if k not in _f:
        f=ImageFont.truetype(R+font,200)
        # 표준 한글 상자
        b=[f.getbbox(c) for c in '뺄뿔를쀍홰쌔웩'];_f[k]=(f,min(x[0] for x in b),min(x[1] for x in b),max(x[2] for x in b),max(x[3] for x in b))
    f,x0,y0,x1,y1=_f[k]
    im=Image.new('L',(400,400));ImageDraw.Draw(im).text((100,100),ch,font=f,fill=255)
    # 상자 → (sw,sh)로 배치, S배 해상도
    a=(x1-x0)/(sw*S);e=(y1-y0)/(sh*S)
    mx=100+(x0+x1)/2;my=100+(y0+y1)/2
    g=im.transform((W*S,H*S),Image.AFFINE,(a,0,mx-cx*S*a,0,e,my-cy*S*e),Image.BICUBIC)
    c=np.asarray(g,float)/255
    d=nd.distance_transform_edt(c<.5)/S
    o=np.clip((out+soft-d)/soft,0,1)
    dn=lambda z:z.reshape(H,S,W,S).mean((1,3))
    c=dn(c);o=dn(o);v=15-6*o-8*np.clip(c*1.08,0,1)
    return np.clip(np.rint(v),1,15).astype(np.uint8)
if __name__=='__main__':
    from cs import U2C
    G=np.load('font_main.npy');rows=[np.concatenate([G[U2C[c]] for c in '〈원문〉'],1)]
    for f in('NanumSquareNeo-bRg.ttf','NanumSquareNeo-cBd.ttf','NanumSquareNeo-dEb.ttf','SeoulHangangB.ttf','SeoulHangangEB.ttf'):
        rows.append(np.concatenate([glyph(c,f) for c in '실황파워풀프로야구뺄뿔했쟁훈련멋'],1))
    im=np.concatenate(rows).astype(np.uint8)*17;Image.fromarray(im).resize((im.shape[1]*3,im.shape[0]*3),0).save('shots/x.png')
