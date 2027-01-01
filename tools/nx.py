"""번역할 그림 모음판: nx.py ARC…  (이미 본 그림·번역한 그림은 뺌) / nx.py done ARC… (본 것으로 표시)"""
import sys,json,os,hashlib,glob,pickle;sys.path.insert(0,'tools');import arc,sheet,pic,numpy as np
SEEN='tr3/seen.json'
def h(a):return hashlib.md5(a.tobytes()+str(a.shape).encode()).hexdigest()[:16]
MEM={}
def hashes(n):
    if n not in MEM:MEM[n]=_hashes(n)
    return MEM[n]
def _hashes(n):
    f='txt2/hash.pkl';D=pickle.load(open(f,'rb')) if os.path.exists(f) else {}
    if n not in D:
        A=arc.get(n);D[n]={}
        for r in A.R:
            if r[0]=='S' and r[1] in A.G:
                try:i=A.img(r)
                except Exception:continue
                if i is not None:D[n][r[1]]=h(i[0])
        t=f+'.%d'%os.getpid()
        try:D={**pickle.load(open(f,'rb')),n:D[n]}
        except Exception:pass
        with open(t,'wb') as g:pickle.dump(D,g)
        try:os.replace(t,f)
        except OSError:os.remove(t)
    return D[n]
def table(skip=None):
    """번역된 그림 해시 → 글"""
    T={}
    for p in sorted(glob.glob('tr3/*.txt')):
        n=os.path.basename(p)[:-4]
        if n==skip:continue
        H=hashes(n)
        for o,J in pic.parse(n):
            if o in H:T[H[o]]=J
            else:print('없는 위치',n,hex(o))
    return T
if __name__=='__main__':
    a=sys.argv[1:];S=json.load(open(SEEN)) if os.path.exists(SEEN) else []
    if a[0]=='done':
        s=set(S)
        for n in a[1:]:s|=set(hashes(n).values())
        json.dump(sorted(s),open(SEEN,'w'));print('본 그림',len(s))
    elif a[0]=='count':
        T=set(table())|set(S);N=sorted(set(arc.names().values()))
        for n in N:
            H=hashes(n);L=[r for r in sheet.uniq(arc.get(n)) if r[1] in H and H[r[1]] not in T];T|=set(H.values());arc._A.pop(n,None)
            if L:print(n,len(L),end=' ; ',flush=True)
    else:
        T=set(table())|set(S);k=0
        from PIL import Image
        for n in a:
            A=arc.get(n);H=hashes(n);L=[r for r in sheet.uniq(A) if r[1] in H and H[r[1]] not in T]
            for i,p in enumerate(sheet.pages(A,rs=L)):
                b=np.asarray(p);y=np.where((b!=[90,110,90]).any((1,2)))[0].max()+4;p.crop((0,0,p.width,min(p.height,y))).save('shots/n%d.png'%k);print('n%d'%k,n,i,p.width,y,len(L));k+=1
