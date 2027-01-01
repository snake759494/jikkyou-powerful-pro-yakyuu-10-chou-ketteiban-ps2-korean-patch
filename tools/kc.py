"""한글 코드 배치. 706~3714 = 한글 3009자, 받침없음 → ㄹ받침 → 그밖 순"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cs import U2C,C2U
LO,HI=706,3715
def jong(c):return (ord(c)-0xac00)%28
def _set():
    ks=[]
    for a in range(0xb0,0xc9):
        for b in range(0xa1,0xff):
            ks.append(bytes([a,b]).decode('euc_kr'))
    S=set(ks);assert len(S)==2350
    # 모자란 글자: 흔한 받침·모음·초성 순으로 채움(이름 입력용)
    J=[0,4,21,8,1,16,19,20,17,7,24,25,26,27,22,23,2,5,6,9,10,11,12,13,14,15,18,3]
    M=[0,4,8,13,20,18,1,5,6,2,12,17,9,14,16,11,15,19,10,7,3]
    C=[11,0,6,9,18,2,3,5,7,12,14,15,16,17,1,4,8,10,13]
    X=[]
    for ch in (__import__('json').load(open('extra.json',encoding='utf8')) if os.path.exists('extra.json') else []):
        if ch not in S and ch not in X:X.append(ch)
    R=[]
    for i in range(19):
        for m in range(21):
            for j in range(28):
                ch=chr(0xac00+C[i]*588+M[m]*28+J[j])
                if ch not in S:R.append((J.index(J[j])*1.6+m*1.0+i*.7,ch))
    for _,ch in sorted(R):
        if len(S)+len(X)>=HI-LO:break
        if ch not in X:X.append(ch)
    return sorted(S|set(X),key=lambda c:(0 if jong(c)==0 else 1 if jong(c)==8 else 2,c))
H=_set();assert len(H)==HI-LO
N0=LO+sum(jong(c)==0 for c in H);N1=N0+sum(jong(c)==8 for c in H)
KEEP=[3703,3704]                     # ➡(선택지 커서) ☜ : 게임이 기호로 쓰므로 원래 글자를 둠
for k in KEEP:H[k-LO]=C2U[k]
H2C={c:LO+i for i,c in enumerate(H) if LO+i not in KEEP}
FW=str.maketrans({' ':'　','.':'．',',':'，','!':'！','?':'？','~':'〜','(':'（',')':'）','[':'［',']':'］',':':'：',';':'；','+':'＋','-':'−','=':'＝','%':'％','&':'＆','*':'＊','/':'／','"':'”',"'":'’','·':'・'})
def fw(c):
    c=c.translate(FW)
    if '0'<=c<='9' or 'A'<=c<='Z' or 'a'<=c<='z':c=chr(ord(c)+0xfee0)
    return c
def code(c):
    """유니코드 → 13비트 코드(전각)"""
    if c in H2C:return H2C[c]
    c=fw(c);k=U2C.get(c)
    if k is None or LO<=k<HI:raise KeyError(c)
    return k
if __name__=='__main__':
    print(hex(N0),hex(N1),''.join(H[i] for i in range(0,3009,97)))
    for c in '.,!?~…·()[]「」『』:;+-×÷=%&*/♪☆★○●◎◇◆□■△▲▽▼→←↑↓"\'0Az ':
        try:code(c)
        except KeyError as e:print('없음',c)
