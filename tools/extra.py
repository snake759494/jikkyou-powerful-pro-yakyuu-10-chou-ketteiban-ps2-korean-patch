"""1차 추출이 놓친 문구 보충 → txt2/extra.json [[파일,시작,칸수,종류,너비,앞,원문,점수]]"""
import sys,glob,json,re,collections,bisect,struct;sys.path.insert(0,'tools')
import raw,msrc
from msrc import head,tx,width
import names10,mexp
IX=json.load(open('msrc_index.json'))
J=re.compile('[\u3041-\u30ff\u4e00-\u9fff]')
C=collections.Counter();B=collections.Counter()
SR=[x[5] for L in IX.values() for x in L]+[l.split('\t')[-1] for p in glob.glob('txt2/all.txt') for l in open(p,encoding='utf8')]
for t in SR:
    for r in re.findall('[\u3041-\u30ff\u4e00-\u9fff]+',t):C.update(set(r));B.update(r[i:i+2] for i in range(len(r)-1))
def sc(s):
    s=re.sub(r'\{\d\}|[　_/]+',' ',s).strip();n=J.findall(s)
    if not n:return 0
    a=sum(C[c]>=5 for c in n)/len(n);g=[s[i:i+2] for i in range(len(s)-1) if J.match(s[i]) and J.match(s[i+1])]
    b=sum(x in B for x in g)/max(1,len(g)) if g else a*.6
    sym=sum(not J.match(c) and c not in '　 ０１２３４５６７８９。、！？・○◎×「」（）ＡＢＣＤＥＦＧＨＩＫＭＮＯＰＲＳＴＵＶ％' for c in s)/len(s)
    return .4*a+.6*b-sym*.6
if __name__=='__main__':
    OUT=[]
    for f in sorted(glob.glob('ext/BIN/*.BIN')):
        b=f.replace('\\','/').split('/')[-1]
        if 'NFONT' in b:continue
        d=open(f,'rb').read();lo=struct.unpack_from('<I',d,12)[0]
        import scr
        if b=='SCS_MAIN.BIN':d=d[:scr.START-scr.B]
        I=sorted((x[0],x[0]+2*x[1]) for x in IX.get(b,[]));S=[x[0] for x in I];N=[(a,e) for g,a,e in names10.T if g.split('/')[-1]==b]
        L=[]
        for o,c,end in raw.runs(d):
            if not end or not c or o+2*len(c)<lo:continue
            i=head(c)
            if i>=len(c):continue
            q=o+2*i;e=o+2*len(c);k=bisect.bisect(S,q)
            if any(0<=h<len(I) and I[h][0]<e and I[h][1]>q for h in(k-1,k)):continue
            if any(a<=q<z for a,z in N):continue
            g=c[i:];pre=[x&0x1fff for x in c[:i]];kind='B' if any(pre) or (i and c[0]>=0xfff0) else 'A'
            W=width([0]*((q)%8//2)+g) if kind=='A' else 0;j=len(g)
            while j and g[j-1]&0x1fff in(0,0x1ffd):j-=1
            t=tx(g[:j]);L.append([b,q,len(g),kind,W,i,t,round(sc(t),2)])
        G=sorted(S+[x[1] for x in L if x[7]>.7])
        for x in L:
            near=bisect.bisect(G,x[1]+250)-bisect.bisect_left(G,x[1]-250)-(x[7]>.7)
            if x[7]>.75 and (near>=1 or len(x[6])>4) or x[7]>.3 and near>=3 or x[6].strip('　_') and near>=8:OUT.append(x+[near])
    json.dump(OUT,open('txt2/extra.json','w'),ensure_ascii=False)
    print(len(OUT),sum(len(x[6]) for x in OUT),collections.Counter(x[0] for x in OUT))
    open('txt2/extra.txt','w',encoding='utf8').write('\n'.join('%s %x %d%s %.2f %d %s'%(x[0][:-4],x[1],x[2],x[3],x[7],x[8],x[6]) for x in OUT))
