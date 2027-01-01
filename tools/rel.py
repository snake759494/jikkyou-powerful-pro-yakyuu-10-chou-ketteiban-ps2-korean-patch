import sys,glob,numpy as np
def jis(c):
    b=c.encode('euc_jp');return (b[0]-0xa1)*94+b[1]-0xa1
def search(d,w):
    J=[jis(c) for c in w];K=[i for i in range(len(w)) if 282<=J[i]<470]   # 히라가나·가타카나 (0x24,0x25)
    for off in(0,1):
        for e in('<u2','>u2'):
            a=np.frombuffer(d[off:len(d)-(len(d)-off)%2],e).astype(np.int32)
            n=len(a)-len(w);
            # 히라가나끼리, 가타카나끼리만 비교
            ok=np.ones(n,bool)
            for lo,hi in((282,376),(376,470)):
                k=[i for i in range(len(w)) if lo<=J[i]<hi]
                for i in k[1:]:ok&=(a[k[0]:k[0]+n]-J[k[0]])==(a[i:i+n]-J[i])
            for i in np.nonzero(ok)[0][:5]:
                yield off+i*2,e,[hex(x) for x in a[i:i+len(w)]]
if __name__=='__main__':
    for f in ['ext/SLPM_622.74']+glob.glob('ext/BIN/*.*'):
        d=open(f,'rb').read()
        for w in ['〈원문〉','〈원문〉','〈원문〉']:
            for r in search(d,w):
                if len(set(r[2]))>3:print(f,w,r)
