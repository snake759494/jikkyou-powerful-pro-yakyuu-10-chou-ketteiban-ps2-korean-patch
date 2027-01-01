import struct,numpy as np,sys
d=open('ext/BIN/SCS_MAIN.BIN','rb').read();B,=struct.unpack_from('<I',d,8);n=len(d)
print('적재 %x 크기 %x 코드 %x 자료 %x'%(B,n,*struct.unpack_from('<2I',d,12)))
a=np.frombuffer(d[:n//4*4],'<u4');ok=(a>=B)&(a<B+n);i=0;R=[]
while i<len(a):
    if ok[i]:
        j=i
        while j<len(a) and (ok[j] or a[j]==0):j+=1
        if j-i>400:R.append((j-i,i*4+B,int(a[i:j][a[i:j]>0].min()),int(a[i:j].max()),len(set(a[i:j].tolist()))))
        i=j
    else:i+=1
for r in sorted(R,reverse=True)[:12]:print('개수 %d 위치 %x 값 %x~%x 고유 %d'%r)
