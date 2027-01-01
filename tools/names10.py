"""이름표 넣기: 이름 칸(6코드) 훑어 모두 한글로"""
import sys,json,struct;sys.path.insert(0,'tools')
from kc import code,H2C
from cs import C2U
K=json.load(open('names_ko.json',encoding='utf8'))
for l in open('names_add.txt',encoding='utf8'):
    a=l.split()
    if len(a)==2:K[a[0]]=a[1]
T=[('SLPM_654.45',0x1ad74a,0x1c1200),('BIN/MAIN_PRG.BIN',0x81070,0x91e80),('BIN/PENNANT.BIN',0x69cc0,0x6ae30),('BIN/PENNANT.BIN',0x6ae40,0x6c100),('BIN/PENNANT.BIN',0x700b0,0x72900),
   ('BIN/PENA_INI.BIN',0x22600,0x32f00),('BIN/SCS_MAIN.BIN',0x5fc10,0x5fd20),('BIN/SCS_MAIN.BIN',0x60000,0x61140),('BIN/SCS_MAIN.BIN',0x61200,0x6852e)]
def enc(k,n=6):
    o=[code(x)|(0x1000 if len(k)>4 else 0) for x in k];return o+[0]*(n-len(o))
MISS={}
def scan(d,a,b):
    p=a
    while p+12<=b:
        c=struct.unpack_from('<6H',d,p);m=[x for x in c]
        if all(x==0 or x==0x1ffd or 0x11b<=x<0xf00 or x in(0x1b,0x3c,0x103c) or 0x111b<=x<0x11d0 or x==0x101b or x in(0x17,0x18) for x in m) and any(x not in(0,0x1ffd) for x in m):
            s=''.join(C2U.get(x&0xfff,'?') for x in m if x not in(0,0x1ffd))
            s=s.replace('−','ー')
            raw=''.join(' ' if x in(0,0x1ffd) else C2U.get(x&0xfff,'?') for x in m)
            raw=raw.replace('−','ー')
            # 칸 모양: 앞에서 시작, 빈칸은 이름 사이 1칸까지
            t=raw.rstrip();ok=(t==s and len(s)>1 or t==' '+s and len(s)==1 or len(s)==2 and t==s[0]+' '+s[1])
            nx=struct.unpack_from('<H',d,p+12)[0] if p+14<=len(d) else 0
            pv=struct.unpack_from('<H',d,p-2)[0]
            if ok and s in K and not (len(t)==6 and (0x11b<=nx<0xf00) and s not in('〈원문〉','〈원문〉')):
                yield p,s,c;p+=12;continue
            if ok and s not in K and len(s)>1:MISS.setdefault(s,p)
        p+=2
def apply(R):
    n=0
    for f,a,b in T:
        d=open('ext/'+f,'rb').read();r=R.setdefault(f,bytearray(d));k=0
        for p,s,c in scan(d,a,b):
            v=K[s]
            if len(v)>6:print('이름 김',s,v);v=v[:6]
            e=enc(v) if len(v)>1 else [0]+enc(v,5);struct.pack_into('<6H',r,p,*e);k+=1
        n+=k;yield f,k
if __name__=='__main__':
    bad={c for v in K.values() for c in v if '가'<=c<='힣' and c not in H2C};print('없는 글자',bad)
    R={}
    for x in apply(R):print(x)
    print(len(MISS),' '.join('%x:%s'%(p,s) for s,p in list(MISS.items())[:250]))
