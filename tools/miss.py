"""새 빌드에 그대로 남은 일본어 문자열(끝표시로 끝나는 것) 찾기: python tools/miss.py [파일…] → txt2/miss.txt"""
import sys,os,re,struct,pickle,numpy as np;sys.path.insert(0,'tools');os.environ.setdefault('X','1')
from cs import C2U
import iso
L={a:(l,s) for a,l,s,_,_ in iso.ls()}
def scan(k):
    a=open(iso.SRC,'rb');b=open(iso.OUT,'rb');l,s=L[k];a.seek(l*2048);b.seek(l*2048);A=a.read(s);B=b.read(s);R=[]
    n=len(A)//2;w=np.frombuffer(A[:n*2],'<u2');v=np.frombuffer(B[:n*2],'<u2');c=w&0x1fff
    end=np.where((w==0xffff)|(c==0x1fff))[0]
    for e in end:
        i=e;t=[]
        while i>0:
            x=int(c[i-1])
            if x==0x1ffe:t.append('/')
            elif x in(0,0x1ffd):t.append(' ')
            elif x&0x1000 and x<0x1ff0 and (x&0xfff) in C2U:t.append(C2U[x&0xfff])
            elif x in C2U:t.append(C2U[x])
            else:break
            i-=1
            if e-i>400:break
        s2=''.join(t[::-1]);p=len(s2)-len(s2.lstrip(' /'))
        body=s2.strip(' /')
        J=[ch for ch in body if '\u3041'<=ch<='\u30ff' or '\u4e00'<=ch<='\u9fff']
        if len(J)<2:continue
        a0=i+p
        S0=s2[p:p+e-a0];JJ=[q for q,ch in enumerate(S0) if '\u3041'<=ch<='\u30ff' or '\u4e00'<=ch<='\u9fff']
        sm=[q for q in JJ if w[a0+q]==v[a0+q]]
        if len(sm)<max(2,.6*len(JJ)):continue
        kana=sum('\u3041'<=ch<='\u30ff' for ch in body)
        R.append((a0*2,body,kana,len(J)))
    return R
if __name__=='__main__':
    ks=['BIN/%s.BIN'%x for x in sys.argv[1:]] or [k for k in L if k.endswith('.BIN') or k.startswith('SLPM')]
    with open('txt2/miss.txt','w',encoding='utf8') as f:
        for k in ks:
            R=scan(k)
            if R:print(k,len(R))
            for o,b,q,j in R:f.write('%s\t%x\t%d/%d\t%s\n'%(k,o,q,j,b[:150]))
