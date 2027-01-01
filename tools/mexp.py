"""번역할 문구만 모아 mt/m_NN.txt 로 (번호 = 모듈:번호, 같은 원문은 한 번)"""
import json,re,os,sys,glob;sys.path.insert(0,'tools')
import names10
from kana import kana
IX=json.load(open('msrc_index.json'));P=json.load(open('mpre.json'))
KEY=re.compile('〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|ＡＢＣＤ|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉|〈원문〉')
def noise(s):
    t=re.sub(r'[　_/{}\d]','',s)
    if len(t)<2 and t not in '〈원문〉':return 1
    if KEY.search(s):return 1
    if re.search('[²-῿Ͱ-Ͽ≦≧∧∨]',s) or '?' in s:return 1
    return 0
if __name__=='__main__':
    OUT=[];seen={};KA={};dup={}
    for f,L in IX.items():
        m=f.replace('.BIN','');last=0
        for n,(o,cap,k,W,i,s) in enumerate(L):
            if P.get(f,{}).get(str(n)) or noise(s):continue
            if any(a<=o<b for g,a,b in names10.T if g.split('/')[-1]==f):continue
            if m=='SLPM_654.45':continue
            t=s.replace('　','')
            if m=='AREKORE' and re.fullmatch('[ぁ-んー−]+',t) and n>140:KA[n]=kana(t);continue
            if s in seen:
                a=seen[s];OUT[a][1]=min(OUT[a][1],cap);dup['%s:%d'%(m,n)]=OUT[a][0];continue
            if o-last>64 and OUT:OUT.append(None)
            last=o+2*cap;seen[s]=len(OUT);OUT.append(['%s:%d'%(m,n),cap,k,W,s])
    c=sum(len(x[4]) for x in OUT if x);print(sum(1 for x in OUT if x),'줄',c,'자','읽기',len(KA),'중복',len(dup))
    json.dump({'dup':dup,'kana':KA},open('mdup.json','w'),ensure_ascii=False)
    os.makedirs('mt',exist_ok=True);N=int(sys.argv[1]);lim=c/N;k=0;a=0;h=open('mt/m_00.txt','w',encoding='utf8',newline='\n')
    for x in OUT:
        if x is None:
            if a>lim*(k+1) and k<N-1:h.close();k+=1;h=open('mt/m_%02d.txt'%k,'w',encoding='utf8',newline='\n')
            else:h.write('\n')
            continue
        h.write('%s\t%d%s\t%s\t%s\n'%(x[0],x[1],x[2],x[3] or '',x[4]));a+=len(x[4])
    h.close()
