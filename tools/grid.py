"""번역 칸 좌표를 재는 확대판(3배, 눈금=10점, 숫자=50점): grid.py ARC 위치… [-n] → shots/g_ARC_0.png …  -n 이면 새 그림도 아래에
 화면에 글자 칸(자동으로 찾은 것)도 적어 줌"""
import sys,os;sys.path.insert(0,'tools');import arc,pic,numpy as np
from PIL import Image,ImageDraw
def main(n,ids,new,Z=3,W=1350,H=1300):
    pic.CF='txt2/rd_%s.pkl'%n;A=arc.get(n);S={r[1]:r for r in A.R if r[0]=='S'};J=dict(pic.parse(n)) if os.path.exists('tr3/%s.txt'%n) else {};P=[];im=None;x=y=rh=0
    for o in ids:
        R,sz=pic.pieces(A,S[o]);L=[pic.comp(R,sz)]
        if new and o in J:_,N,m,_=pic.make(A,S[o],J[o]);L.append(N);print('%x'%o,m) if m else 0
        print('%x'%o,'크기(w,h)',sz[::-1],'조각(번호,x,y,w,h,투명율)',[(i,a,b,C.shape[1],C.shape[0],round(float((C[...,3]==0).mean()),2)) for i,a,b,C in R][:14])
        for q in L:
            h,w=min(q.shape[0],400),min(q.shape[1],440);w2,h2=w*Z+34,h*Z+30
            if x+w2>W:x=0;y+=rh;rh=0
            if im is None or y+h2>H:im=Image.new('RGB',(W,H),(90,110,90));P.append(im);d=ImageDraw.Draw(im);x=y=rh=0
            i=Image.fromarray(q[:h,:w]).resize((w*Z,h*Z),0);im.paste(i,(x+26,y+22),i);d.text((x,y),'%x'%o,fill=(255,255,0))
            for k in range(0,w,10):
                d.line((x+26+k*Z,y+(12 if k%50==0 else 18),x+26+k*Z,y+21),fill=(255,255,255))
                if k%50==0:d.text((x+28+k*Z,y+9),str(k),fill=(255,200,120))
            for k in range(0,h,10):
                d.line((x+(16 if k%50 else 12),y+22+k*Z,x+25,y+22+k*Z),fill=(255,255,255))
                if k%50==0 and k:d.text((x,y+14+k*Z),str(k),fill=(255,200,120))
            x+=w2+6;rh=max(rh,h2+4)
    for i,p in enumerate(P):p.save('shots/g_%s_%d.png'%(n,i))
    print('쪽',len(P))
a=[q for q in sys.argv[1:] if q!='-n'];main(a[0],[int(q,16) for q in a[1:]],'-n' in sys.argv)
