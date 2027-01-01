"""같은 틀에 글만 다른 그림들 → 글 없는 틀 : fam.py 이름 ARC 위치…"""
import sys;sys.path.insert(0,'tools');import arc,numpy as np
from PIL import Image
nm,n=sys.argv[1:3];A=arc.get(n);S={r[1]:r for r in A.R if r[0]=='S'};K=np.stack([A.img(S[int(o,16)])[0] for o in sys.argv[3:]]).astype(int);n,h,w=K.shape[:3]
D=np.abs(K[:,None]-K[None]).sum(4)<30;bad=(K[...,3]>0)&(K[...,:3].sum(3)<400);D&=~bad[:,None]&~bad[None];c=D.sum(1);i=c.argmax(0);y,x=np.mgrid[:h,:w];B=K[i,y,x].astype('u1');ok=c.max(0)>=3
ok&=B[...,:3].astype(int).sum(2)+(B[...,3]==0)*999>=400
# 흰 테두리·글자가 우연히 겹친 점 거르기: 아래위·양옆과 많이 다르면 의심
for yy in range(h):
    g=np.where(ok[yy])[0]
    if len(g)>=2:
        z=np.where(~ok[yy])[0]
        for k in range(4):B[yy,z,k]=np.interp(z,g,B[yy,g,k])
import cv2
if nm.startswith('box'):
    ys,xs=np.where(~ok);x0,x1=xs.min()-3,xs.max()+4
    for yy in range(ys.min()-2,ys.max()+3):
        g=[q for q in range(x0,x1) if ok[yy,q]];B[yy,x0:x1]=np.median(B[yy,g],axis=0)
    ok[:]=True
else:
    e=cv2.erode(ok.astype('u1'),np.ones((3,3),'u1'))>0;M2=B[:,::-1];eo=e[:,::-1]&~e;B[eo]=M2[eo];ok=e|eo
m=(~ok).astype('u1');m=cv2.dilate(m,np.ones((3,3),'u1'))
B2=cv2.inpaint(cv2.medianBlur(B[...,:3].copy(),3),m*255,4,cv2.INPAINT_TELEA);z=cv2.dilate(m,np.ones((3,3),'u1'))>0;B[z,:3]=B2[z]
np.save('tr3/fam_%s.npy'%nm,B);Image.fromarray(np.hstack([B,(np.dstack([ok*255]*3+[ok*0+255])).astype('u1')])).resize((w*6,h*3),0).save('shots/f_%s.png'%nm);print(ok.mean())
