"""mk/w1·w2 → mt/t_91.txt (빈칸은 _ 로 고정) + 길이·글자 검사"""
import json,re,sys;sys.path.insert(0,'tools')
from kc import H2C
from chk import AL
IX=json.load(open('msrc_index.json'));dup=json.load(open('mt/x_dup.json'));re9={l.split('\t')[0] for l in open('mt/t_90.txt',encoding='utf8')}
o=open('mt/t_91.txt','w',encoding='utf8',newline='\n');m='';S=set();O={}
def eff(f,x):
    q,cap,k=x[:3]
    if k!='A':return cap
    d=O.setdefault(f,open('ext/BIN/'+f,'rb').read());e=q+2*cap;z=(e+9)&~7
    return cap if any(d[e+2:z]) else (z-2-q)//2
for p in('mk/w1.txt','mk/w2.txt'):
    for l in open(p,encoding='utf8'):
        l=l.rstrip('\n')
        if l[0]=='#':m=l[1:];continue
        n,v=l.split('\t');k=m+':'+n;x=IX[m+'.BIN'][int(n)]
        v=re.sub('^ | $','_',v);w=re.sub(r'\{\d\}','',v);S.add(k)
        if len(w)>eff(m+'.BIN',x):print(k,len(w),'>',eff(m+'.BIN',x),v,x[5])
        b=[c for c in w if c not in H2C and c not in AL and c not in '_—◎']
        if b:print(k,'못 쓰는 글자',b,v)
        o.write(k+'\t'+v+'\n')
o.close()
A=json.load(open('mk/msrc_index.bak.json'));L=['%s:%d'%(f[:-4],i) for f in IX for i in range(len(A[f]),len(IX[f]))]
print('남음',[k+' '+IX[k.split(':')[0]+'.BIN'][int(k.split(':')[1])][5] for k in L if k not in S and k not in re9 and not(k in dup and (dup[k] in S or dup[k] in re9))])
print('중복 원본 없는 번역',[k for k in S if k in dup])
