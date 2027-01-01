"""석세스 대사를 번역 단위(줄)로 묶기. 줄 = 연속한 op0 + 이름삽입/호출"""
import sys;sys.path.insert(0,'tools');import scr,json,collections
from cs import C2U
INS={0x27,0x31,0x32,0x41,0x6d,0x70,0x71,0x74,0x75,0x89,0x8a}
CALL=0x6a
def tok(x):
    _,op,hi,a,_=x
    return '{%s%s%s}'%('c' if op==0x6a else '%x'%op,'.%x'%hi if hi else '',''.join(':%d'%v for v in a))
def T(c):return ''.join('/' if k==0xffe else C2U.get(k,'<%x>'%k) for k in c)
def blocks(d):
    t=scr.table(d);A=sorted({x for x in t if scr.START<=x<scr.TAB}|{scr.START,scr.TAB})
    for a,b in zip(A,A[1:]):yield a,b,list(scr.dis(d,a-scr.B,b-scr.B))
def group(I):
    """명령 목록 → [('op',x) | ('ln',hi,text,[x..])]"""
    o=[];i=0
    while i<len(I):
        x=I[i]
        if x[1]==0:
            G=[x];s=T(x[4]);j=i+1
            while j<len(I):
                k=j
                while k<len(I) and I[k][1] in INS:k+=1
                if k==j and I[j][1]==CALL and j+1<len(I) and I[j+1][1]==0 and I[j+1][2]==6:k=j+1
                if k==j:break
                if k<len(I) and I[k][1]==0 and I[k][2]==6:
                    s+=''.join(map(tok,I[j:k]))+T(I[k][4]);G+=I[j:k+1];j=k+1
                else:
                    if I[j][1] in INS:s+=''.join(map(tok,I[j:k]));G+=I[j:k];j=k
                    break
            o.append(('ln',x[2],s,G));i=j
        else:o.append(('op',x));i+=1
    return o
if __name__=='__main__':
    d=scr.load();U={};n=0;orph=collections.Counter();tk=collections.Counter()
    import re
    for a,b,I in blocks(d):
        for g in group(I):
            if g[0]=='ln':
                n+=1;U.setdefault((g[1]==6,g[2]),[]).append(a)
                for m in re.findall(r'\{[^}]*\}',g[2]):tk[m]+=1
            elif g[1][1] in INS:orph[hex(g[1][1])]+=1
    print(n,len(U),sum(len(k[1]) for k in U),orph);print(tk.most_common(150))
