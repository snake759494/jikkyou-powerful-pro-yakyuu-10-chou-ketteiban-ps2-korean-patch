"""9편 그림 번역(tr3) 중 10편에 똑같은 그림이 있는 것 옮기기 → tr3/이름.txt 의 '; 9편' 아래, 요약"""
import sys,os,glob,re,pickle,collections
W9='D:/ps2/실황파워풀프로야구9결정판/work';H9=pickle.load(open('txt2/h9.pkl','rb'));H=pickle.load(open('txt2/h10.pkl','rb'))
T={};T2={}
for p in sorted(glob.glob(W9+'/tr3/*.txt')):
    n=os.path.basename(p)[:-4]
    for l in open(p,encoding='utf8'):
        l=l.rstrip('\n')
        if not l or l[0] in ';=' or '|' not in l:continue
        a,t=l.split('|',1)
        for o in a.split(','):
            h=H9.get(n,{}).get(int(o,16))
            if h:T.setdefault(h[0],(n,t));T2.setdefault(h[1],(n,t))
by=collections.defaultdict(dict)
for n in H:
    for o,h in H[n].items():by[n].setdefault(h[0],o)
OUT=collections.defaultdict(list);used=set();bad=0;c1=c2=0
for n in sorted(H,key=lambda n:(n not in H9,n)):
    for o,h in sorted(H[n].items()):
        q=T.get(h[0]);same=1
        if q is None:q=T2.get(h[1]);same=0
        if q is None or (h[0],q[1]) in used:continue
        s,t=q
        if same==0 and ('fam' in t or '@' in t or re.search(r'#[0-9a-f]{6}',t)):continue
        def rp(m):
            hh=H9.get(s,{}).get(int(m[1],16));z=by[n].get(hh[0]) if hh else None
            if z is None:raise KeyError
            return '+%x:'%z
        try:t=re.sub(r'\+(\w+):',rp,t)
        except KeyError:bad+=1;continue
        used.add((h[0],q[1]));OUT[n].append('%x|%s'%(o,t));c1+=same;c2+=1-same
print('같은 그림',c1,'색만 다른 그림',c2,'기준 그림 없음',bad,'9편 번역 그림 종류',len(T))
for n,L in OUT.items():
    open('tr3/%s.txt'%n,'w',encoding='utf8').write('\n'.join(L)+'\n');print(n,len(L),end=' ; ')
