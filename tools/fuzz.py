"""남은 그림과 9편 번역 그림을 모양으로 비교 → txt2/hint.json {ARC:{위치:[점수,9편ARC,9편위치,글]}}"""
import sys,os,glob,json,pickle,importlib.util,numpy as np,cv2,time
from concurrent.futures import ProcessPoolExecutor
W9='D:/ps2/실황파워풀프로야구9결정판/work';W='D:/ps2/실황파워풀프로야구10초결정판2003메모리얼/work'
def mod(p):
    sp=importlib.util.spec_from_file_location('arcx',p+'/tools/arc.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def feat(a):
    g=(a[...,:3].astype('f4')@np.array([.3,.6,.1],'f4'))*(a[...,3]>0)
    v=[]
    for q in(g,(a[...,3]>0)*255.):
        s=cv2.resize(q.astype('f4'),(56,14),interpolation=cv2.INTER_AREA);s=s-s.mean();n=np.linalg.norm(s);v.append((s/n if n>1 else s*0).ravel())
    e=cv2.resize(np.abs(cv2.Laplacian(g.astype('f4'),cv2.CV_32F)),(56,14),interpolation=cv2.INTER_AREA);e-=e.mean();n=np.linalg.norm(e);v.append((e/n if n>1 else e*0).ravel())
    return np.concatenate(v)
def f1(j):
    g,n,O=j;m=mod(W9 if g==9 else W);A=m.get(n);S={r[1]:r for r in A.R if r[0]=='S'};R=[]
    for o in O:
        try:i=A.img(S[o])
        except Exception:i=None
        if i is not None and i[0].shape[0]>=6 and i[0].shape[1]>=6:R.append((n,o,i[0].shape[:2],feat(i[0])))
    return g,R
if __name__=='__main__':
    t=time.time();J=[];TX={}
    for p in glob.glob(W9+'/tr3/*.txt'):
        n=os.path.basename(p)[:-4];O=[]
        for l in open(p,encoding='utf8'):
            l=l.rstrip('\n')
            if l and l[0] not in ';=' and '|' in l:
                a,x=l.split('|',1)
                for o in a.split(','):O.append(int(o,16));TX[n,int(o,16)]=x
        J.append((9,n,O))
    L=json.load(open('txt2/left.json'));J+=[(10,n,O) for n,O in L.items()]
    F={9:[],10:[]}
    with ProcessPoolExecutor(5) as ex:
        for g,R in ex.map(f1,sorted(J,key=lambda j:-len(j[2]))):F[g]+=R
    K=np.stack([f[3] for f in F[9]]);HW=np.array([f[2] for f in F[9]]);OUT={};c=0
    for n,o,(h,w),v in F[10]:
        s=K@v/3;ok=(np.abs(HW[:,0]-h)<=max(4,h*.2))&(np.abs(HW[:,1]-w)<=max(6,w*.12));s[~ok]=-1;i=int(s.argmax())
        if s[i]>.80:q=F[9][i];OUT.setdefault(n,{})['%x'%o]=[round(float(s[i]),3),q[0],'%x'%q[1],TX.get((q[0],q[1]),'')];c+=1
    json.dump(OUT,open('txt2/hint.json','w',encoding='utf8'),ensure_ascii=False);import collections
    print(len(F[9]),len(F[10]),'후보',c,'%.0f초'%(time.time()-t),collections.Counter(int(q[0]*20)/20 for d in OUT.values() for q in d.values()))
