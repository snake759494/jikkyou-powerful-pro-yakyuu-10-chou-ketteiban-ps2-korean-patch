"""모듈 자료에 직접 적힌 그림 주소를, 묶음 안에서 옮겨 간 새 자리로 고침"""
import struct,sys;sys.path.insert(0,'tools');import arc
# 모듈, 묶음, 묶음 적재주소, 표 처음, 간격, 개수
T=[('SCS_MAIN','SCS_MAIN',0xafb900,0x9b4910,16,18),('SCS_MAKE','SCS_MAKE',0xe71500,0xe6fbe0,32,5),('SCS_FAC2','SCS_PSEL',0xd3a000,0x125a90c,32,122)]
def moved(n,a,b):
    no={v:k for k,v in arc.names().items()}[n];M={}
    for x,y in zip([r for r in arc.lists(a) if r[0]=='L'],[r for r in arc.lists(b) if r[0]=='L']):
        assert len(x[2])==len(y[2])
        for u,v in zip(x[2],y[2]):
            if arc.ref_no(u)==no:M[u&0x7fff00]=v&0x7fff00
    return M
def trim(R):
    """마이라이프 글에 끼우는 구종 이름(PENNANT 0xa49430 표) 끝의 전각 빈칸을 끝 표시로"""
    k='BIN/PENNANT.BIN';r=R[k];V=0x9e9000;c=0
    for i in range(25):
        p=struct.unpack_from('<I',r,0xa49430-V+4*i)[0]-V;q=p
        while struct.unpack_from('<H',r,q)[0]!=0xffff:q+=2
        while q>p and struct.unpack_from('<H',r,q-2)[0]==0:q-=2;struct.pack_into('<H',r,q,0xffff);c+=1
    from kc import code
    from cs import U2C
    for m in('OREPENA','PENA_SUB'):              # 따로 떨어진 문장부호 조각을 반각으로
        k='BIN/%s.BIN'%m;r=R[k];o=open('ext/'+k,'rb').read()
        for a,b in(('。','.'),('！','!'),('？','?')):
            q=struct.pack('<3H',0,U2C[a],0xffff);i=o.find(q)
            while i>=0:
                if i%2==0 and r[i:i+6]==q:struct.pack_into('<H',r,i+2,0x1000|code(b));c+=1
                i=o.find(q,i+1)
        lo={'OREPENA':0x60000,'PENA_SUB':0x50000}[m]//2;w=struct.unpack('<%dH'%(len(r)//2),r[:len(r)//2*2]);g=0
        for i in range(lo,len(w)-4):              # 이름 뒤 '！　'·'？　' → 반각, '、' → '，', '。' → '．'
            if w[i]==0 and w[i+1] in(8,9) and w[i+2]==0 and 706<=w[i+3]&0x1fff<=3714:struct.pack_into('<2H',r,2*i+2,w[i+1]|0x1000,0x1ffd);g+=1
            elif w[i]==0 and w[i+1]==U2C['、'] and (w[i+2] in(0xffff,0x1ffd) or 706<=w[i+2]&0x1fff<=3714):struct.pack_into('<H',r,2*i+2,U2C['，']);g+=1
            elif w[i]==U2C['・'] and w[i+1]==U2C['。'] and w[i+2]==0xffff:struct.pack_into('<H',r,2*i+2,U2C['．']);g+=1
        print(m,'문장부호',g)
        w=struct.unpack('<%dH'%(len(r)//2),r[:len(r)//2*2]);z=struct.unpack('<%dH'%(len(o)//2),o[:len(o)//2*2]);h=0
        for i in range(8,min(len(w),len(z))-2):   # 줄 머리의 군더더기 반 칸(원문에는 없던 것)을 없앰
            if w[i]==0 and z[i]==0 and w[i+1]==0x1ffd and 706<=w[i+2]&0x1fff<=3714 and 0<z[i+1]&0x1fff<0x1ffd:
                j=i-1
                while w[j-1]==9 and w[j]<8:j-=2
                if w[j]!=1 or w[j-1]!=0xffff:continue
                e=i+1
                while w[e]!=0xffff:e+=1
                if e-i>40:continue
                struct.pack_into('<%dH'%(e-i-1),r,2*i+2,*w[i+2:e],0);h+=1
        print(m,'줄 머리 반 칸 뺌',h)
    return c
def apply(R):
    c=0
    for m,n,V,a,st,k in T:
        q='BIN/%s.BIN'%m
        if q not in R:R[q]=bytearray(open('ext/'+q,'rb').read())
        r=R[q];B=struct.unpack_from('<I',r,8)[0];M=moved(n,arc.load(n),bytes(R['BIN/%s.ARC'%n]))
        for i in range(k):
            o=a-B+i*st;w=struct.unpack_from('<I',r,o)[0]-V;assert w in M,(m,hex(a+i*st),hex(w))
            struct.pack_into('<I',r,o,V+M[w]);c+=M[w]!=w
    return c
