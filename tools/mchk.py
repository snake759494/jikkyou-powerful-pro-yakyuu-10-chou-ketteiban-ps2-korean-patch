"""일반 문구 번역 검사: mchk.py NN"""
import re,sys,os;sys.path.insert(0,'tools')
from kc import H2C
from chk import AL
def load(n):
    S={}
    for l in open('mt/m_%s.txt'%n,encoding='utf8'):
        p=l.rstrip('\n').split('\t')
        if len(p)==4:S[p[0]]=(int(p[1][:-1]),p[1][-1],int(p[2] or 0),p[3])
    return S
def chk(n):
    S=load(n);T={};E=[];f='mt/t_%s.txt'%n
    if not os.path.exists(f):return ['파일 없음'],T
    for i,l in enumerate(open(f,encoding='utf8'),1):
        l=l.rstrip('\n')
        if not l.strip():continue
        if '\t' not in l:E.append('%d행 탭 없음: %s'%(i,l[:30]));continue
        k,v=l.split('\t',1);v=v.strip('\n')
        if k not in S:E.append('원고에 없는 번호 '+k);continue
        if k in T:E.append('중복 '+k)
        T[k]=v
        if v=='-':continue
        cap,kd,W,s=S[k];w=re.sub(r'\{\d\}','',v)
        a=re.findall(r'\{\d\}',s);b=re.findall(r'\{\d\}',v)
        if any(x not in a and x!='{0}' for x in b):E.append('%s 색표시 다름 %s/%s'%(k,a,b))
        if len(w)>cap:E.append('%s 길이 %d>%d %s'%(k,len(w),cap,v))
        bad=[c for c in w if not(c in H2C) and c not in AL and c not in '＿_—◎']
        if bad:E.append('%s 못 쓰는 글자 %s'%(k,''.join(bad)))
        if not v.strip():E.append(k+' 빈 번역')
    m=[k for k in S if k not in T]
    if m:E.append('빠짐 %d: %s'%(len(m),m[:20]))
    return E,T
if __name__=='__main__':
    for n in sys.argv[1:]:
        E,T=chk(n);print(n,'번역',len(T),'오류',len(E));print('\n'.join(E[:80]))
