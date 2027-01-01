import sys,struct;sys.path.insert(0,'tools');from cs import C2U
def fld(d,p,n=6):
    c=struct.unpack_from('<%dH'%n,d,p);o=''
    for x in c:
        m=x&0x1fff
        o+=(('{%d}'%(x>>13)) if x>>13 else '')+(' ' if m==0 else '<%x>'%m if 0xf00<=m<0x1000 or m not in C2U else C2U[m])
    return o
if __name__=='__main__':
    f,a,b,st=sys.argv[1],int(sys.argv[2],16),int(sys.argv[3],16),int(sys.argv[4],16);d=open('ext/'+f,'rb').read()
    print('|'.join(fld(d,p).rstrip() for p in range(a,b,st)))
