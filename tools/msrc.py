"""일반 모듈 원고: msrc/모듈.txt  '번호\t칸수\t너비\t원문' , msrc_index.json {모듈:[[시작,칸수,종류,너비,끝까지여유]…]}, 9편 번역 재사용 → mpre.json"""
import sys,json,struct,re,os,collections,glob;sys.path.insert(0,'tools')
from cs import C2U
N9='D:/ps2/실황파워풀프로야구9결정판/work/'
OP=set(range(1,0x41))-{5,0x1b,0x29,0x2d,0x2f}
def head(c):
    """본문 시작 위치"""
    m=[x&0x1fff for x in c];i=0
    while i<len(m) and not (0xcb<=m[i]<0x1000 or 0x10cb<=m[i]<0x1ffd):i+=1
    while i and m[i-1] in(5,0x1b,0x29,0x2d,0x2f,0x31,0x33) and c[i-1]<0xfff0:i-=1
    # 앞에 0 이 아닌 코드(〇△×… 명령)가 붙어 있으면 뒤로 물러나지 않음
    return i
def tx(c):
    s='';at=0
    for x in c:
        a,m=x>>13,x&0x1fff
        if m==0x1ffe:s+='/';continue
        if a!=at and m not in(0,0x1ffd):s+='{%d}'%a;at=a
        s+='　' if m==0 else '_' if m==0x1ffd else C2U.get(m&0xfff,'?')
    return s
def norm(s):return re.sub('[　_/]+',' ',re.sub(r'\{\d\}','',s)).strip()
def width(c):
    """칸 채움 줄바꿈 너비"""
    m=[x&0x1fff for x in c]
    if 0x1ffe in m:return max(map(len,re.sub(r'\{\d\}','',tx(c)).split('/')))
    S=[];i=0
    while i<len(m):
        if m[i]==0:
            j=i
            while j<len(m) and m[j]==0:j+=1
            if i and j<len(m) and j-i>=2:S.append(j)
            i=j
        else:i+=1
    if not S:return 0
    for w in range(30,9,-1):
        if all(x%w<=3 for x in S) and any(x%w==0 for x in S):return w
    return 0
def table9():
    IX=json.load(open(N9+'msrc_index.json'));T={}
    for p in sorted(glob.glob(N9+'tr2/*.txt')):
        k=os.path.basename(p)[:-4];f=k if k in IX else k+'.BIN';d=open(N9+'ext/'+('' if 'SLPM' in f else 'BIN/')+f,'rb').read()
        for l in open(p,encoding='utf8'):
            l=l.rstrip('\n')
            if '\t' not in l:continue
            a,b=l.split('\t')
            if b=='-' or a not in IX[f]:continue
            o=IX[f][a][0];g=[]
            while True:
                w,=struct.unpack_from('<H',d,o);o+=2
                if w&0x1fff==0x1fff or len(g)>2000:break
                g.append(w)
            g=g[head(g):] if b[0]=='@' else g
            s=norm(tx(g));T.setdefault(s,b.lstrip('@+['))
    return T
if __name__=='__main__':
    R=json.load(open('raw.json'));T=table9();IX={};PRE={};os.makedirs('msrc',exist_ok=True);tot=collections.Counter();D={}
    for f,o,c in R:
        i=head(c)
        if i>=len(c):continue
        g=c[i:];pre=[x&0x1fff for x in c[:i]];kind='B' if any(pre) or (i and c[0]>=0xfff0) else 'A'
        j=len(g)
        W=width([0]*((o+2*i)%8//2)+g) if kind=='A' else 0
        while j and g[j-1]&0x1fff in(0,0x1ffd):j-=1
        IX.setdefault(f,[]).append([o+2*i,len(g),kind,W,i,tx(g[:j])])
    n9=0
    for f,L in IX.items():
        with open('msrc/%s.txt'%f.replace('.BIN',''),'w',encoding='utf8',newline='\n') as h:
            pe=0
            for n,(o,cap,k,W,i,s) in enumerate(L):
                key=norm(s);r=T.get(key)
                if r:PRE.setdefault(f,{})[n]=r;n9+=1
                tot[f,'all']+=1;tot[f,'9']+=bool(r)
                if not r:
                    D.setdefault(s,(f,n));tot[f,'ch']+=len(s) if D[s]==(f,n) else 0
                if o-pe>40:h.write('\n')
                pe=o+2*cap;h.write('%d\t%d%s\t%s\t%s\n'%(n,cap,k,W or '',s+('  ◀'+r if r else '')))
    json.dump(IX,open('msrc_index.json','w'));json.dump(PRE,open('mpre.json','w'),ensure_ascii=False)
    print('9편 표',len(T),'재사용',n9)
    for f in IX:print(f,tot[f,'all'],'재사용',tot[f,'9'],'남은 글자',tot[f,'ch'])
