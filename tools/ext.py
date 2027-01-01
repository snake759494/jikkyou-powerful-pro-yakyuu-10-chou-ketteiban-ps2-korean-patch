import sys,glob,struct,numpy as np,collections;sys.path.insert(0,'tools')
from cs import C2U
V=np.zeros(8192,bool);K=np.zeros(8192,bool)
for c,u in C2U.items():
    V[c]=1
    if c>=282 and c<470 or c>=706:K[c]=1
def scan(d,o,n):
    """(오프셋, 코드열) 목록: 끝표시 사이의 유효한 줄"""
    a=np.frombuffer(d[o:o+n//2*2],'<u2');m=a&0x1fff;e=np.nonzero(m==0x1fff)[0];p=0;R=[]
    bad=np.cumsum(np.concatenate([[0],(~V[m]&(m!=0x1fff)).astype(int)]))
    for q in e:
        s=p
        if bad[q]-bad[p]:   # 마지막 무효 코드 뒤부터
            s=p+int(np.nonzero(~V[m[p:q]])[0][-1])+1
        if q>s and K[m[s:q]].sum()>=1:R.append((o+int(s)*2,a[s:q].tolist()))
        p=q+1
    return R
def txt(cs):
    s='';at=0
    for c in cs:
        if c>>13!=at:at=c>>13;s+='{%d}'%at
        s+=C2U[c&0x1fff]
    return s
if __name__=='__main__':
    T=0;U=collections.Counter()
    for f in ['ext/SLPM_622.74']+sorted(glob.glob('ext/BIN/*.*')):
        if 'NFONT' in f:continue
        d=open(f,'rb').read();R=scan(d,0,len(d))
        # 잡음 거르기: 흔한 글자 비율
        R=[r for r in R if len(r[1])>=2]
        if R:print(f[8:],len(R),sum(len(r[1]) for r in R));
        for r in R:U[txt(r[1])]+=1
        open('txt_'+f.replace('/','_').replace('\\','_')+'.txt','w',encoding='utf8').write('\n'.join('%x|%s'%(o,txt(c)) for o,c in R)) if R else 0
    print(len(U),sum(len(k) for k in U))
