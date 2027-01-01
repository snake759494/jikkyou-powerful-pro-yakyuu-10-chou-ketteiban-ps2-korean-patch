"""그림 해시: hs.py 9|10 → txt2/h9.pkl, h10.pkl  {ARC:{위치:(색까지 해시, 모양 해시, 높이, 너비)}}"""
import sys,os,glob,hashlib,pickle,importlib.util,time
from concurrent.futures import ProcessPoolExecutor
G=sys.argv[1] if len(sys.argv)>1 else '10';W9='D:/ps2/실황파워풀프로야구9결정판/work'
def mod():
    p=(W9 if G=='9' else 'D:/ps2/실황파워풀프로야구10초결정판2003메모리얼/work')+'/tools/arc.py';sp=importlib.util.spec_from_file_location('arc',p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
A_=None
def one(n):
    global A_
    if A_ is None:A_=mod()
    import numpy as np
    R={}
    try:A=A_.get(n)
    except Exception as e:return n,{},repr(e)
    for r in A.R:
        if r[0]=='S' and r[1] in A.G:
            try:i=A.img(r)
            except Exception:continue
            if i is None:continue
            a=i[0];u,v=np.unique(a.reshape(-1,4).view('u4'),return_inverse=True);v=v.ravel();f=np.full(len(u),1<<30);np.minimum.at(f,v,np.arange(len(v)));o=np.argsort(np.argsort(f))
            R[r[1]]=(hashlib.md5(a.tobytes()+str(a.shape).encode()).hexdigest()[:16],hashlib.md5(o[v].astype('i4').tobytes()+str(a.shape).encode()).hexdigest()[:16],a.shape[0],a.shape[1])
    A_._A.clear();return n,R,None
if __name__=='__main__':
    t=time.time();A_=mod();N=sorted(set(A_.names().values()));D={}
    with ProcessPoolExecutor(5,initializer=None) as ex:
        for n,R,e in ex.map(one,N):
            D[n]=R
            if e:print(n,e)
    pickle.dump(D,open('txt2/h%s.pkl'%G,'wb'));print(G,len(D),sum(map(len,D.values())),'%.0f초'%(time.time()-t))
