"""번역한 그림 묶음 전부 만들기 → arcout/이름.ARC   arcs.py [-j 수] [이름…]   (바뀐 것만 다시)"""
import sys,os,glob,hashlib,re,subprocess,time;sys.path.insert(0,'tools')
O='arcout'
def names():return [l for l in open('txt2/all.txt',encoding='utf8').read().split()]
TK=None
def key(n):
    global TK
    import pic,nx
    J=pic.jobs(n)+pic.alias(n)
    raw='tr3/raw_%s.npz'%n
    if not J and not os.path.exists(raw):return None
    h=hashlib.md5(repr(J).encode())
    for f in sorted(set(re.findall(r'@(\w+):',repr(J)))):
        p='tr3/fam_%s.npy'%f
        if os.path.exists(p):h.update(open(p,'rb').read())
    if os.path.exists(raw):h.update(open(raw,'rb').read())
    return h.hexdigest()
def one(n):
    import picput,arc,pic;pic.CF='txt2/rd_%s.pkl'%n
    k=key(n)
    if k is None:print(n,'없음');return
    kf=O+'/%s.key'%n
    if os.path.exists(kf) and open(kf).read()==k and os.path.exists(O+'/%s.ARC'%n):print(n,'그대로');return
    L=[];b=arc.get(n).unborrow(bytes(picput.build(n,L.append)));open(O+'/%s.ARC'%n,'wb').write(b);open(O+'/%s.log'%n,'w',encoding='utf8').write('\n'.join(map(str,L)));open(kf,'w').write(k)
    print(n,'만듦',len(b),*[x for x in L if '자리' in str(x) or '오류' in str(x) or '없음' in str(x)][:12],sep=' | ',flush=True)
if __name__=='__main__':
    os.makedirs(O,exist_ok=True);a=sys.argv[1:]
    if a[:1]==['-1']:one(a[1]);sys.exit()
    j=3
    if a[:1]==['-j']:j=int(a[1]);a=a[2:]
    N=a or names();P=[]
    while N or P:
        while N and len(P)<j:P.append((N[0],subprocess.Popen([sys.executable,'tools/arcs.py','-1',N.pop(0)],creationflags=0x4000)))
        P=[(n,p) for n,p in P if p.poll() is None or (p.returncode and print(n,'실패',p.returncode,flush=True))];time.sleep(.5)
