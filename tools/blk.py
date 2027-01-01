"""블록 보기(원문)와 부르는 곳: blk.py 주소…"""
import sys;sys.path.insert(0,'tools');import scr,show
d=scr.load();t=scr.table(d);A=sorted({x for x in t if scr.B<=x<scr.TAB}|{scr.START,scr.TAB});E=dict(zip(A,A[1:]))
for q in sys.argv[1:]:
    a=int(q,16);print(q,'번호',[i for i,x in enumerate(t) if x==a][:3],show.line(d,a-scr.B,E[a]-scr.B)[:900])
    n=[i for i,x in enumerate(t) if x==a]
    for b in A[:-1]:
        for x in scr.dis(d,b-scr.B,E[b]-scr.B):
            if x[1] in scr.LAB and x[3][scr.LAB[x[1]]] in n:print('   ← %x'%b,show.line(d,b-scr.B,E[b]-scr.B)[-200:]);break
