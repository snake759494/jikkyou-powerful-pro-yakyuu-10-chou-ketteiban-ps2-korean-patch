"""게임 문자 코드 <-> 유니코드"""
EXTRA='〈원문〉﨑〈원문〉➡☜〈원문〉𠮷〈원문〉'
C2U={}
for i in range(94*46+51):
    c=i if i<94*7 else (None if i<94*8 else i)
    try:u=bytes([i//94+0xa1,i%94+0xa1]).decode('euc_jp')
    except Exception:continue
    if i<658:C2U[i]=u
    elif i<690:C2U[i]=u
    elif i>=1410:C2U[i-704]=u
for i,u in enumerate(EXTRA):C2U[3671+i]=u
C2U[0]='　'
U2C={u:c for c,u in C2U.items()}
if __name__=='__main__':
    import numpy as np,disc
    G=np.load(disc.W+'/font_main.npy');print(sorted(k for k in C2U if not G[k].any())[:20],[hex(i) for i in range(len(G)) if G[i].any() and i not in C2U][:60]);print(C2U[0x98d],C2U[0x8f0],C2U[0xe56],C2U[3670],C2U[3671+31])
