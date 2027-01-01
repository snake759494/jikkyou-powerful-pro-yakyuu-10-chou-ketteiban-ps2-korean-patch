"""SCS_MAIN 분기 표(jr 용 주소표) 찾기: 코드 영역을 가리키는 연속 포인터 표"""
import struct,sys
d=open('ext/BIN/SCS_MAIN.BIN','rb').read();B=0x948000;C=0x948000+0x5df40+0x80
a=struct.unpack_from('<%dI'%(len(d)//4),d);i=0x5df40//4;R=[]
while i<len(a):
    j=i
    while j<len(a) and B<=a[j]<C and a[j]%4==0:j+=1
    if j-i>=60:R.append((j-i,i*4+B,a[i:j]))
    i=max(j,i+1)
for n,p,v in R:print(n,hex(p),[hex(x) for x in v[:12]])
