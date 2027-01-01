"""스크립트 안 주소를 직접 쓰는 코드(lui/addiu)·자료 포인터 찾기 → {모듈:[(종류, lui위치, addiu위치, 값)]}"""
import sys,struct,glob;sys.path.insert(0,'tools');import scr
from r5 import load
from lines import blocks
def bounds(d):
    s=set()
    for a,b,I in blocks(d):
        for x in I:s.add(x[0]+scr.B)
    return s
def find(show=0):
    D=scr.load();E=bounds(D);R={}
    for f in sorted(glob.glob('ext/BIN/SCS_*.BIN')):
        d,S=load(f);o,v,s=S[0];cs=struct.unpack_from('<I',d,12)[0]+0x80;n=min(s,len(d))//4;ws=struct.unpack_from('<%dI'%n,d,0);hi={};L=[];k=f.replace('\\','/')[4:]
        for i,w in enumerate(ws):
            va=v+i*4
            if i*4>=cs:
                if 'SCS_MAIN' in f and va>=scr.START and va<scr.TAB+scr.NT*4:continue
                if scr.START<=w<scr.TAB and w in E:L.append(('p',i*4,i*4,w))
                continue
            op=w>>26;rs=w>>21&31;rt=w>>16&31;im=w&0xffff
            if op==15:hi[rt]=[im<<16,i]
            elif op==9 and rs in hi and i-hi[rs][1]<200:
                a=(hi[rs][0]+(im^0x8000)-0x8000)&0xffffffff
                if scr.START<=a<scr.TAB:L.append(('c' if a in E else 'x',hi[rs][1]*4,i*4,a))
        R[k]=L
        if show and L:
            print(k,len(L),{t:sum(x[0]==t for x in L) for t in 'cpx'})
            for x in L:
                if x[0]!='c':print('   ',x[0],hex(v+x[2]),hex(x[3]))
            u={}
            for x in L:
                if x[0]=='c':u.setdefault(x[1],set()).add(x[3])
            print('   lui 공유',[(hex(v+k),len(q)) for k,q in u.items() if len(q)>1],'lui',len(u))
    return R
if __name__=='__main__':find(1)
