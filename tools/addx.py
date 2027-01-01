"""extra2.json 을 msrc_index.json 뒤에 덧붙이고(번호 고정) 재사용표 mt/t_90.txt, 남은 원고 mt/x_src.txt 를 만듦"""
import json,re,sys,collections;sys.path.insert(0,'tools');import mods
from msrc import norm
BASE='mk/msrc_index.bak.json'
bad=re.compile(r'^(\{\d\})?.(\{0\})?[〈원문〉]?$')
BADM={'CAMP','HOMERUN','OB_VS','OB_VS_R','PRESENT','RECORD','SD_MODE','TIME','SCENARIO','NAMEIN','SCS_LOAD','SCS_MANA','PENA_INI','ARRANGE'}
CT=set('｛［］＿ヽヾ〈원문〉＾￣；：｜＼…‖《》〈원문〉〔〕〃〈원문〉〇｝＄￥')
def strip(t):
    """명령 접두부 떼기 → (건너뛸 칸 수, 본문)"""
    cs=[];col=0;i=0
    while i<len(t):
        if t[i]=='{':j=t.index('}',i);col=int(t[i+1:j]);i=j+1;continue
        cs.append((t[i],col));i+=1
    s=''.join(c for c,_ in cs);tag=re.search('［[^［］、。！？　]{2,}(（.*）)?］$',s);end=tag.start() if tag else len(s)
    p=-1
    for i in range(end):
        if s[i] in CT or (i and s[i-1]=='｛') or (i>1 and s[i-2:i]=='｛　'):p=i
    q=p+1
    m=re.match('[、。！？，．・〈원문〉´｀¨‘＞＜°′″」％]{%d,4}　+'%(p<0),s[q:])
    if p<0 and not m:
        m=re.match('.　{2,}',s) if re.match(r'\{5\}.\{0\}Ｅ　　',t) else None
        if re.match(r'\{5\}.\{0\}Ｅ　　',t):q=2;m=re.match('　+',s[2:])
        if not m:return 0,t
    if m:q+=m.end()
    o='';at=0
    for c,k in cs[q:]:
        if k!=at and c not in '　_':o+='{%d}'%k;at=k
        o+=c
    return q,o
def main():
    IX=json.load(open(BASE));json.dump(IX,open('msrc_index.json','w'));_,T=mods.table();S=collections.defaultdict(list)
    for (f,k),(v,src) in T.items():
        if k<len(IX[f]) and v.strip() not in('-','') and '#' not in v:S[norm(IX[f][k][5])].append((f,v,src))
    X=json.load(open('txt2/extra2.json'));re9=open('mt/t_90.txt','w',encoding='utf8',newline='\n');src=open('mt/x_src.txt','w',encoding='utf8',newline='\n')
    seen={};n=r=u=0;dup={};last=None
    for b,q,cap,k,W,i,t,s,nr in X:
        m=b[:-4]
        if m in BADM or m=='NEWS_DIS' and 0x23100<=q<0x25d50:continue
        if t in('〈원문〉{3}＋',):continue
        if m=='ORDER' and len(norm(t))<4:continue
        if m=='AREKORE' and len(t)<9 or m=='REC_ROOM' and cap==6 and 'Ｆ' in t:continue
        if m=='SCS_MAIN' and q==0x73730 and 0:continue
        if m in('PN_AUTO','DRAFT','GAMEPLAY') and re.search(r'\{[57]\}',t) :continue
        j,t=strip(t);q+=2*j;cap-=j
        if not norm(t):continue
        L=IX[b];no=len(L);L.append([q,cap,k,W,i,t]);n+=1;key='%s:%d'%(m,no)
        c=[v for f,v,z in S.get(norm(t),[]) if f==b] or [v for f,v,z in S.get(norm(t),[])]
        c=[v for v in c if len(re.sub(r'\{\d\}','',v))<=cap]
        if c:re9.write('%s\t%s\n'%(key,c[0]));r+=1;src.write('%s\t%d%s\t%s\t◀%s\n'%(key,cap,k,t,c[0]));continue
        if t in seen and seen[t][1]<=cap:dup[key]=seen[t][0];src.write('%s\t=%s\t%s\n'%(key,seen[t][0],t));continue
        seen[t]=(key,cap);u+=1
        src.write('%s\t%d%s\t%s\n'%(key,cap,k,t))
    json.dump(IX,open('msrc_index.json','w'));json.dump(dup,open('mt/x_dup.json','w'))
    print('추가',n,'재사용',r,'같은것',len(dup),'새로 번역',u)
main()
