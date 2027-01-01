import sys,struct
def ch(c):
    a,i=c>>12,c&0xfff
    if i<752:
        try:return bytes([i//94+0xa1,i%94+0xa1]).decode('euc_jp')
        except Exception:return '<%x>'%c
    return '[%x]'%c
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read();o=int(sys.argv[2],0);n=int(sys.argv[3],0)
    print(''.join(ch(x) for x in struct.unpack_from('<%dH'%n,d,o)))
