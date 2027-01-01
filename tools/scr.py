"""10편 석세스 스크립트 해체/조립. SCS_MAIN.BIN, 분기표 0xae6c00"""
import struct,collections,sys;sys.path.insert(0,__import__('os').path.dirname(__file__))
from cs import C2U
B=0x948000;TAB=0xae6c00;CODE_END=0x948000+0x5df40+0x80
N=dict.fromkeys(range(0xae),0)
for i in range(2,0x12):N[i]=3
for i in range(0x12,0x22):N[i]=2
for i in [0x40,0x49,0x4a]+list(range(0x4c,0x53))+list(range(0x54,0x5a))+list(range(0x5d,0x68))+[0x69,0x6a]+list(range(0x6c,0x75))+list(range(0x76,0x8b))+list(range(0x8c,0x93))+[0x9b,0x9d,0x9e]+list(range(0xa9,0xad)):N[i]=1
N[0x6b]=2;N[0x75]=1
LAB={0x69:0,0x6a:0,0x6b:1,0x6c:0};LAB.update({i:2 for i in range(2,0x12)})
def load(p='ext/BIN/SCS_MAIN.BIN'):return open(p,'rb').read()
def _n(d):
    k=0
    while 1:
        v,=struct.unpack_from('<I',d,TAB-B+4*k)
        if B<=v<CODE_END:return k
        k+=1
NT=_n(load())
def table(d):return list(struct.unpack_from('<%dI'%NT,d,TAB-B))
def text(d,p):
    c=[];nib=0
    while 1:
        w=struct.unpack_from('<2H',d,p+nib//4*2);v=(w[0]<<16|w[1])>>(20-4*(nib%4))&0xfff;nib+=3
        if v==0xfff:break
        c.append(v)
    return c,p+(nib+3)//4*2
def dis(d,p,end,pad=True):
    while p<end:
        if pad and end-p<16 and not any(d[p:end]):return
        w,=struct.unpack_from('<H',d,p);op=w&255;q=p+2
        if op>0xad:yield p,None,w,(),None;p=q;continue
        if op==0x46:
            a=[]
            while 1:
                x,=struct.unpack_from('<H',d,q);q+=2
                if not x:break
                a.append(x)
            yield p,op,w>>8,tuple(a)+(0,),None;p=q;continue
        n=N[op];a=struct.unpack_from('<%dH'%n,d,q);q+=2*n;t=None
        if op==0:t,q=text(d,q)
        yield p,op,w>>8,a,t;p=q
        if op in(1,0x69):
            while p<end and d[p:p+2]==b'\0\0':p+=2
START=min(x for x in table(load()) if x>=CODE_END)
if __name__=='__main__':
    d=load();t=table(d);A=sorted({x for x in t if START<=x<TAB}|{START,TAB});bad=[];blame=collections.Counter();app=collections.Counter()
    print('표 개수',NT,'시작 %x'%START,'낮은 값',len([x for x in t if x<START]));ns=nt=0;U=collections.Counter();un=0
    for a,b in zip(A,A[1:]):
        I=list(dis(d,a-B,b-B))
        if not I:continue
        x=I[-1];err=None
        if any(y[1] is None for y in I):err='op'
        else:
            q=x[0]+2+2*(len(x[3]))
            if x[1]==0:q=text(d,x[0]+2)[1]
            if q>b-B or (b-B-q and any(d[q:b-B])):err='끝%+d'%(q-(b-B))
        S={y[1] for y in I}
        for o in S:app[o]+=1
        if err:
            bad.append((hex(a),hex(b),err,[hex(y[1]) for y in I[-4:] if y[1] is not None]))
            for o in S:blame[o]+=1
        for y in I:
            if y[4] is not None:
                ns+=1;nt+=len(y[4]);U[tuple(y[4])]+=1;un+=sum(c not in C2U and c!=0xffe for c in y[4])
    print('구간',len(A)-1,'불량',len(bad),'문자열',ns,nt,'고유',len(U),sum(map(len,U)),'모르는 글자',un)
    print(sorted(((round(blame[o]/app[o],2),hex(o),blame[o],app[o]) for o in blame if o is not None),reverse=True)[:20])
    for x in bad[:12]:print(x)
