"""번역 원고 만들기 : src/s_NN.txt  (번호<TAB>말색<TAB>원문)  + src/index.json"""
import sys,json,os,re;sys.path.insert(0,'tools');import scr
from lines import blocks,group,C2U
d=scr.load();U={};L=[];SKIP=set()
# 말투 표 블록(손으로 따로 넣음)
def walk(i,t,B,seen):
    a=t[i]
    if a in seen or a not in B:return
    I=B[a]
    if any(x[1]==0 and len(x[4])>9 for x in I) or len(I)>4:return
    seen.add(a)
    for x in I:
        if x[1] in(0xb,0xf):walk(x[3][-1],t,B,seen)
if __name__=='__main__':
    t=scr.table(d);B={a:I for a,b,I in blocks(d)}
    PRE=json.load(open('pre.json',encoding='utf8'));ix={}
    for i,x in enumerate(t):ix.setdefault(x,i)
    for a,I in B.items():
        if a in SKIP:continue
        first=True;adj=False
        for g in group(I):
            if g[0]!='ln':
                if g[1][1] in(0x22,0x24,0x25,0x26,1,0x69,0x1f):adj=False
                continue
            s=g[2];pl='+' if adj else '';adj=True
            if not re.search(r'[^{}/　・ー。、！？…]',re.sub(r'\{[^}]*\}','',s)):continue
            k=(g[1]==6,s)
            if k in U:continue
            U[k]=len(U)
            if first:L.append('--')
            first=False
            L.append('# (번역됨) %s'%PRE[str(U[k])] if str(U[k]) in PRE else '%d\t%d%s\t%s'%(U[k],g[1],pl,s))
    os.makedirs('src',exist_ok=True);os.makedirs('tr',exist_ok=True)
    N=30;tot=sum(len(x) for x in L);cur=[];c=0;n=0
    for x in L:
        if c>tot/N*(n+1) and x=='--':open('src/s_%02d.txt'%n,'w',encoding='utf8').write('\n'.join(cur)+'\n');cur=[];n+=1
        cur.append(x);c+=len(x)
    open('src/s_%02d.txt'%n,'w',encoding='utf8').write('\n'.join(cur)+'\n')
    json.dump([[a,b] for a,b in U],open('src_index.json','w',encoding='utf8'),ensure_ascii=False)
    print(len(U),sum(len(k[1]) for k in U),len(SKIP),n+1)
