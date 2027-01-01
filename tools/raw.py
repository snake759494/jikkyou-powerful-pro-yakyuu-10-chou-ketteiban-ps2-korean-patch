"""일반 모듈의 16비트 문구 추출 → raw.json : [파일, 오프셋, 코드열]"""
import sys,glob,struct,math,collections,json,re;sys.path.insert(0,'tools')
import numpy as np;from ext import V,K,txt;from cs import C2U;import scr
d=scr.load();t=scr.table(d);A=sorted({x for x in t if scr.START<=x<scr.TAB}|{scr.START,scr.TAB});F=collections.Counter()
for a,b in zip(A,A[1:]):
    for x in scr.dis(d,a-scr.B,b-scr.B):
        if x[1]==0:F.update(x[4])
T=sum(F.values());P=np.full(8192,-13.0)
for c in C2U:P[c]=math.log((F.get(c,0)+.3)/T)
for c in range(203,213):P[c]=-6
P[0]=-4.5
def runs(d):
    n=len(d)//2*2
    a=np.frombuffer(d[:n],'<u2');m=a&0x1fff;ok=V[m]|(m==0x1fff)|(m==0x1ffe)
    z=np.concatenate([[0],ok.astype(np.int8),[0]]);s=np.nonzero(np.diff(z)==1)[0];e=np.nonzero(np.diff(z)==-1)[0]
    for i,j in zip(s,e):
        p=i
        for q in list(np.nonzero(m[i:j]==0x1fff)[0]+i)+[j]:
            yield int(p*2),a[p:q].tolist(),bool(q<j);p=q+1
def good(c):
    m=[x&0x1fff for x in c]
    while m and m[0]==0:m=m[1:];c=c[1:]
    while m and m[-1]==0:m=m[:-1];c=c[:-1]
    if not m:return None
    if not any(K[x] for x in m if x<8190):return None
    at=[x>>13 for x in c];ch=sum(a!=b for a,b in zip(at,at[1:]))
    return sum(P[x] if x<8190 else -4 for x in m)/len(m)-ch*3/len(m),len(m)
R=[]
if __name__=='__main__':
    for f in ['ext/SLPM_654.45']+sorted(glob.glob('ext/BIN/*.BIN')):
        if 'NFONT' in f:continue
        d=open(f,'rb').read();b=f.replace('\\','/').split('/')[-1]
        lo=0x100000 if 'SLPM' in f else struct.unpack_from('<I',d,12)[0]
        if 'SCS_MAIN' in f:d=d[:scr.START-scr.B]
        L=[]
        for o,c,end in runs(d):
            if o+2*len(c)<lo:continue
            g=good(c)
            if g:L.append([o,c,g[0],g[1],end])
        ok=[];no=[]
        for i,x in enumerate(L):
            s,n=x[2],x[3];nb=sum(1 for j in(i-2,i-1,i+1,i+2) if 0<=j<len(L) and L[j][2]>-6.8 and abs(L[j][0]-x[0])<400)
            th=-7.4 if nb>=2 else(-6.6 if nb else -5.6)
            (ok if s>th and x[4] and (n>1 or nb>=2) else no).append(x)
        R+=[[b,x[0],x[1]] for x in ok]
        if ok:print(b,len(ok),sum(x[3] for x in ok),'제외',len(no),sum(x[3] for x in no))
        for k,q in(('no_',no),('ok_',ok)):open('txt/'+k+b+'.txt','w',encoding='utf8').write('\n'.join('%x %.1f %s'%(x[0],x[2],txt([c if c&0x1fff!=0x1ffe else 1 for c in x[1]])) for x in q))
    json.dump(R,open('raw.json','w'));print(len(R),sum(len(x[2]) for x in R))
