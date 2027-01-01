import sys
def fix(s):
    M={}
    for l in s.strip('\n').split('\n'):
        k,t=l.split('|',1);f,n=k.split(':');M.setdefault(f,{})[n]=t
    for f,q in M.items():
        p='tr2/%s.txt'%f;L=open(p,encoding='utf8').read().split('\n');done=set()
        for i,l in enumerate(L):
            a=l.split('\t')[0]
            if a in q:L[i]=a+'\t'+q[a];done.add(a)
        L=[x for x in L if x]+['%s\t%s'%(n,t) for n,t in q.items() if n not in done]
        open(p,'w',encoding='utf8').write('\n'.join(L)+'\n')
if __name__=='__main__':fix(sys.stdin.read())
