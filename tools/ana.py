import struct,sys,glob,os,numpy as np
sys.path.insert(0,'tools');import font
d=open('ext/SLPM_654.45','rb').read()
# 압축 글꼴 표 찾기: u16 0, u16 n, 증가하는 u32 오프셋(첫 값 0)
a=np.frombuffer(d[:len(d)//4*4],'<u4')
for i in range(len(a)-40):
    v=int(a[i])
    if v&0xffff==0 and 50<(v>>16)<6000 and a[i+1]==0:
        n=v>>16
        if i+1+n>len(a):continue
        t=a[i+1:i+1+n].astype(np.int64);df=np.diff(t)
        if (df>=0).all() and df.max()<700 and df.mean()>8:
            print('글꼴 %x 개수 %d 데이터끝 %x'%(i*4,n,i*4+4+4*n+int(t[-1])))
print('ELF 크기 %x'%len(d))
