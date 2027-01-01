"""번역한 그림 확인판(위=원본, 아래=한글): gv.py 이름 [위치…] → shots/v_이름_0.png …  (-n 숫자: 배율 %)"""
import sys,os,time;sys.path.insert(0,'tools');import pic,arc
def main(n,only):
    from PIL import Image,ImageDraw
    pic.CF='txt2/rd_%s.pkl'%n;A=arc.get(n);pic.prepare(n);S={r[1]:r for r in A.R if r[0]=='S'};P=[];im=None;W,H=1100,1100;x=y=rh=0
    for o,J in pic.parse(n):
        if only and o not in only:continue
        if o not in S or o not in A.G:print('그림 없음 %x'%o);continue
        try:O,N,m,_=pic.make(A,S[o],J)
        except Exception as e:print('오류 %x %r'%(o,e));continue
        if m:print('%x'%o,m)
        h,w=max(O.shape[0],N.shape[0]),max(O.shape[1],N.shape[1]);h=min(h,500)
        if x+max(w,38)>W:x=0;y+=rh+4;rh=0
        if im is None or y+2*h+12>H:im=Image.new('RGB',(W,H),(90,110,90));P.append(im);dr=ImageDraw.Draw(im);x=y=rh=0
        dr.text((x,y),'%x'%o,fill=(255,255,0))
        for k,q in enumerate((O,N)):i=Image.fromarray(q[:500]);im.paste(i,(x,y+10+k*(h+1)),i)
        x+=max(w,38)+6;rh=max(rh,2*h+12)
    for i,p in enumerate(P):p.save('shots/v_%s_%d.png'%(n,i))
    print(n,'쪽',len(P))
if __name__=='__main__':main(sys.argv[1],[int(x,16) for x in sys.argv[2:]])
