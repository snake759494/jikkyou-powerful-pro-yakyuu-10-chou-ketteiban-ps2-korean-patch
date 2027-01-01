"""9편 코드 위치 → 10편 대응: cfind.py 모듈 9편VA … (명령 종류 순서가 가장 비슷한 곳)"""
import sys,struct,numpy as np,glob,os
W9='D:/ps2/실황파워풀프로야구9결정판/work'
def ld(p):
    b=open(p,'rb').read()
    if 'SLPM' in p:v=0xfe000 if '622.74' in p else 0xfd000
    else:v=struct.unpack_from('<I',b,8)[0]
    n=0x40+struct.unpack_from('<I',b,12)[0] if b[:4]==b'MWo3' else len(b)
    return b,v,np.frombuffer(b[:n//4*4],'<u4')
def ops(w):
    o=w>>26;return np.where(o==0,64+(w&63),np.where(o==1,128+((w>>16)&31),np.where(o==17,200+((w>>21)&31),o))).astype(int)
def go(k,va,ks,B=10,A=22):
    a,v9,w9=ld(W9+'/ext/'+k);i=(va-v9)//4;s=ops(w9)[max(0,i-B):i+A];R=[]
    for q in ks:
        b,v,w=ld('ext/'+q);t=ops(w);n=len(t)-len(s)
        if n<=0:continue
        c=np.zeros(n+1,int)
        for j,x in enumerate(s):c+=t[j:j+n+1]==x
        for z in np.argsort(-c)[:3]:R.append((int(c[z]),q,hex(v+4*(int(z)+min(B,i)))))
    R.sort(reverse=True);print(k,hex(va),'/%d'%len(s),R[:4])
if __name__=='__main__':
    k=sys.argv[1];ks=['BIN/'+x for x in('SCS_MAIN.BIN','GAMEPLAY.BIN','PENNANT.BIN','MAIN_PRG.BIN','PENA_SUB.BIN','PENA_INI.BIN','OREPENA.BIN','PN_AUTO.BIN','SCS_MAKE.BIN')]+['SLPM_654.45']
    for a in sys.argv[2:]:go(k,int(a,16),[q for q in ks if os.path.exists('ext/'+q)])
