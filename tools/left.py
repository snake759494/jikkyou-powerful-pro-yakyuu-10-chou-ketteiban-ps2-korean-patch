"""남은(안 본) 그림 모음판: left.py count | left.py 이름… → shots/n*.png | left.py done 이름…"""
import sys,os,json,pickle,glob;sys.path.insert(0,'tools');import arc,sheet,pic,numpy as np
H=pickle.load(open('txt2/h10.pkl','rb'));SEEN='tr3/seen.json'
def known():
    T=set(json.load(open(SEEN)))
    for p in glob.glob('tr3/*.txt'):
        n=os.path.basename(p)[:-4]
        for o,_ in pic.parse(n):
            if o in H.get(n,{}):T.add(H[n][o][0])
    return T
def left(n,T):
    A=arc.get(n);h=H[n];return [r for r in sheet.uniq(A) if r[1] in h and h[r[1]][0] not in T]
def one(n):
    global K
    try:K
    except NameError:K=known()
    r=left(n,K);arc._A.clear();return n,[(x[1],H[n][x[1]][0],H[n][x[1]][2]*H[n][x[1]][3]) for x in r]
if __name__=='__main__':
    a=sys.argv[1:];from PIL import Image
    if a[0]=='count':
        from concurrent.futures import ProcessPoolExecutor
        S=set();t=0;D={}
        with ProcessPoolExecutor(5) as ex:
            for n,L in ex.map(one,sorted(H),chunksize=4):
                L=[x for x in L if x[1] not in S];S|={x[1] for x in L};D[n]=L;t+=len(L)
        for n,L in sorted(D.items(),key=lambda x:-len(x[1])):
            if L:print(n,len(L),sum(x[2] for x in L)//10000,end=' ; ')
        print('\n합',t);json.dump({n:[x[0] for x in L] for n,L in D.items() if L},open('txt2/left.json','w'))
    elif a[0]=='done':
        s=set(json.load(open(SEEN)))
        for n in a[1:]:s|={v[0] for v in H[n].values()}
        json.dump(sorted(s),open(SEEN,'w'));print(len(s))
    else:
        L=json.load(open('txt2/left.json'));k=0
        for n in a:
            A=arc.get(n);S={r[1]:r for r in A.R if r[0]=='S'}
            for i,p in enumerate(sheet.pages(A,rs=[S[o] for o in L.get(n,[])])):
                b=np.asarray(p);y=np.where((b!=[90,110,90]).any((1,2)))[0].max()+4;p.crop((0,0,p.width,min(p.height,y))).save('shots/n_%s_%d.png'%(n,i));print(n,i,p.width,y)
