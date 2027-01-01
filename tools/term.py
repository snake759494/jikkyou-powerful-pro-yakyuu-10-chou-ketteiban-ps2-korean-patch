"""표기 갈림 조사: 원문 낱말이 있는 줄에서 후보 번역별 개수"""
import glob,re,sys
S={};T={}
for p in sorted(glob.glob('src/s_*.txt')):
    for l in open(p,encoding='utf8'):
        q=l.rstrip('\n').split('\t')
        if len(q)==3:S[int(q[0])]=q[2]
for p in sorted(glob.glob('tr/s_*.txt')):
    for l in open(p,encoding='utf8'):
        if '\t' in l:
            k,v=l.rstrip('\n').split('\t',1)
            if k.isdigit():T[int(k)]=v
if __name__=='__main__':
    for a in sys.argv[1:]:
        w,*c=a.split('=');c=c[0].split('|') if c else []
        L=[k for k in S if w in S[k] and k in T];D={x:[k for k in L if x in T[k]] for x in c};r=[k for k in L if not any(k in D[x] for x in c)]
        print(w,len(L),{x:len(D[x]) for x in c},'나머지',[(k,S[k][:26],T[k][:30]) for k in r[:4]])
