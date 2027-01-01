"""이름 칸(6코드) 훑기"""
import sys,struct,json,re;sys.path.insert(0,'tools')
from cs import C2U
KJ='〈원문〉-鿿〈원문〉﨑〈원문〉';KT='ァ-ヶー−'
P=re.compile(r'^(?:[%s] [%s]   |[%s]{3}   | [%s]    |[%s]{4}  |[%s]{2,6} *|[%s] [%s]   |〈원문〉?〈원문〉 〈원문〉  )$'%(KJ,KJ,KJ,KJ,KJ,KT,KT,KT))
def scan(d,a,b):
    R=[];p=a
    while p+12<=b:
        c=struct.unpack_from('<6H',d,p)
        if any(x>=0x2000 for x in c):p+=2;continue
        h=[x>=0x1000 for x in c]
        s=''.join(C2U.get(x&0xfff,'?') if x else ' ' for x in c)
        nz=[y for x,y in zip(c,h) if x]
        if nz and P.match(s) and (all(nz) or not any(nz)):
            t=s.replace(' ','')
            R.append((p,t,any(nz)));p+=12
        else:p+=2
    return R
if __name__=='__main__':
    K=json.load(open('names_ko.json',encoding='utf8'))
    f,a,b=sys.argv[1],int(sys.argv[2],16),int(sys.argv[3],16);d=open('ext/BIN/%s.BIN'%f,'rb').read()
    R=scan(d,a,b);U={}
    for p,t,h in R:
        if t not in K:U.setdefault(t+('*' if h else ''),[]).append('%x'%p)
    print(len(R),len(U),' '.join(k+(':'+v[0]) for k,v in U.items()))
