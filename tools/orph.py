"""스프라이트가 하나도 쓰지 않는 그림 장 모음: orph.py → shots/o_*.png, txt2/orph.json"""
import sys,os,json,hashlib;sys.path.insert(0,'tools');import arc,numpy as np
from concurrent.futures import ProcessPoolExecutor
def one(n):
    try:A=arc.get(n)
    except Exception as e:return n,[],[],repr(e)
    use=set();noG=[r[1] for r in A.R if r[0]=='S' and r[1] not in A.G]
    for r in A.R:
        if r[0]=='S' and r[1] in A.G:
            L=A.G[r[1]][0][2]
            for p in r[3]:
                if (p[0]&63)<len(L):use.add(A.off(L[p[0]&63]))
    R=[];seen=set()
    for r in A.R:
        if r[0]!='L':continue
        for x in r[2]:
            o=A.off(x)
            if arc.names().get(arc.ref_no(x))!=n or o in use or o in seen or A.kind(x)!='t':continue
            seen.add(o)
            try:t=A.rtex(x)[0]
            except Exception:continue
            if t.size<256 or t.min()==t.max():continue
            R.append((o,r[1],t.astype('u1'),A.rtex(x)[1]))
    arc._A.clear();return n,R,noG,''
if __name__=='__main__':
    from PIL import Image,ImageDraw
    N=[n for n in open('txt2/all.txt').read().split() if '-a' in sys.argv or n in('N_S_A1_D','SCS_VCB0','SCS_VYK1') or not n.startswith(('N_S_','SCS_V')) or n in('SCS_VRAM','SCS_VS')];O={};P=[];im=None;x=y=rh=0;seen=set();k=0
    with ProcessPoolExecutor(3) as ex:
        for n,R,G,e in ex.map(one,N,chunksize=8):
            if e:print(n,e)
            if G:print(n,'그림 장 없는 스프라이트',len(G),[hex(g) for g in G[:3]])
            for o,l,t,ty in R:
                h=hashlib.md5(t.tobytes()).hexdigest()
                if h in seen:continue
                seen.add(h);O.setdefault(n,[]).append(['%x'%o,'%x'%l,list(t.shape),str(ty)]);k+=1
                q=t.astype(int);u=np.unique(q);g=(np.searchsorted(u,q)*255//max(1,len(u)-1)).astype('u1')
                H,W=g.shape
                if W>1024 or H>600:g=g[:600,:1024];H,W=g.shape
                if x+W>1300:x=0;y+=rh+14;rh=0
                if im is None or y+H+14>1300:im=Image.new('L',(1300,1300),40);P.append(im);d=ImageDraw.Draw(im);x=y=rh=0
                d.text((x,y),n+' %x'%o,fill=255);im.paste(Image.fromarray(g),(x,y+11));x+=max(W,90)+4;rh=max(rh,H)
    for i,p in enumerate(P):p.save('shots/o_%d.png'%i)
    json.dump(O,open('txt2/orph.json','w'));print('장',k,'쪽',len(P),{n:len(v) for n,v in O.items()})
