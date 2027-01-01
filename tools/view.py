"""python view.py 파일 오프셋 폭 bpp 글자높이 개수 열 출력 : 글리프 격자 보기"""
import sys,numpy as np;from PIL import Image
f,o,w,b,h,n,c,out=sys.argv[1:9];o=int(o,0);w,b,h,n,c=map(int,(w,b,h,n,c))
d=np.fromfile(f,np.uint8)[o:];g=w*b*h//8
d=d[:g*n];n=len(d)//g;d=d[:g*n]
if b==4:p=np.stack([d&15,d>>4],1).reshape(-1)*17
elif b==2:p=np.stack([d>>i&3 for i in(0,2,4,6)],1).reshape(-1)*85
elif b==1:p=np.stack([d>>i&1 for i in range(8)],1).reshape(-1)*255
else:p=d
p=p.reshape(n,h,w);r=-(-n//c);im=np.zeros((r*(h+1),c*(w+1)),np.uint8)
for i in range(n):y,x=i//c*(h+1),i%c*(w+1);im[y:y+h,x:x+w]=p[i]
Image.fromarray(im).save(out)
