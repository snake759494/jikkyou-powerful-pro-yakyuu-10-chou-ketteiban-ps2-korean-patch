import sys,re,os
AL=set(' 0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz.,!?~…·()[]「」『』:;+-×÷=%&*/♪☆★○●◎◇◆□■△▲▽▼→←↑↓"\'<')
JO=r'<(?:은|이|을|과|으|이다|아)>'
def load(n):
    S={}
    for l in open('src/s_%s.txt'%n,encoding='utf8'):
        p=l.rstrip('\n').split('\t')
        if len(p)==3:S[int(p[0])]=(p[1],p[2])
    return S
def chk(n):
    S=load(n);T={};E=[]
    f='tr/s_%s.txt'%n
    if not os.path.exists(f):return ['파일 없음'],0
    for i,l in enumerate(open(f,encoding='utf8'),1):
        l=l.rstrip('\n')
        if not l.strip() or l.startswith('--') or '\t' not in l:
            if l.strip() and not l.startswith('--'):E.append('%d행: 탭 없음: %s'%(i,l[:40]))
            continue
        k,v=l.split('\t',1)
        try:k=int(k)
        except ValueError:E.append('%d행: 번호 아님'%i);continue
        if k in T:E.append('%d: 중복'%k)
        T[k]=v
        if k not in S:E.append('%d: 원고에 없는 번호'%k);continue
        a=sorted(re.findall(r'\{[^}]*\}',S[k][1]));b=sorted(re.findall(r'\{[^}]*\}',v))
        if a!=b:E.append('%d: 토큰 다름 %s / %s'%(k,a,b))
        w=re.sub(JO,'',re.sub(r'\{[^}]*\}','',v))
        bad=[c for c in w if not('가'<=c<='힣') and c not in AL]
        if bad:E.append('%d: 못 쓰는 글자 %s'%(k,''.join(bad)))
        if '<' in w:E.append('%d: 잘못된 조사표시 %s'%(k,v))
        if not v.strip():E.append('%d: 빈 번역'%k)
        o=len(re.sub(r'\{[^}]*\}','',S[k][1]));m=len(w)
        if m>max(12,o*1.45+6):E.append('%d: 너무 김 %d→%d %s'%(k,o,m,v))
    miss=[k for k in S if k not in T]
    if miss:E.append('빠진 번호 %d개: %s'%(len(miss),miss[:30]))
    return E,len(T)
if __name__=='__main__':
    for n in sys.argv[1:] or ['%02d'%i for i in range(30)]:
        E,c=chk(n);print(n,'번역',c,'오류',len(E))
        for e in E[:60 if len(sys.argv)>1 else 3]:print('  ',e)
