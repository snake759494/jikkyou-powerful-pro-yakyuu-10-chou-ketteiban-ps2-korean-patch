"""한글판 이미지 빌드. 파일 단위로 갈아끼움(크기 같음)"""
import sys,os,shutil,time,json;sys.path.insert(0,'tools');import iso
def files():
    import font2,bscr,scr
    R={};d=open('ext/SLPM_654.45','rb').read();e=bytearray(d);b,g=font2.build(bytes(e));e[b:b+len(g)]=g
    e[b+len(g):0x1ab380]=bytes(0x1ab380-b-len(g));import ime;ime.elf(e,0);import elf10;elf10.apply(e);import half;half.apply(e);R['SLPM_654.45']=e
    R['BIN/SCS_MAIN.BIN']=bytearray(bscr.build(scr.load()))
    for k,c in {'SCS_ALLS':1,'SCS_EBAD':1,'SCS_ECOA':1,'SCS_ELOS':3,'SCS_OPE2':15,'SCS_OPEN':12,'SCS_RENS':2}.items():
        k='BIN/%s.BIN'%k;R[k]=bytearray(open('ext/'+k,'rb').read());n=bscr.refs(k,R[k]);assert n==c,(k,n)
    try:import mods
    except ModuleNotFoundError as x:
        if x.name!='mods':raise
    else:mods.apply(R)
    import lgname;lgname.apply(R)
    import nfont
    for k in('BIN/NEWSFONT.BIN','BIN/NEWS_DIS.BIN'):R.setdefault(k,bytearray(open('ext/'+k,'rb').read()))
    print('신문 낱말 끝',nfont.apply(R));import ballname;ballname.apply(R);import sur;print('성씨 코드',sur.apply(R));import xname;print('옮긴 이름',xname.apply(R));import wrap;wrap.apply(R);wrap.pena(R);wrap.gap(R);wrap.pins(R);wrap.ins(R);wrap.imm(R);pics(R);import absp;print('그림 주소 고침',absp.apply(R));print('구종 이름 뒤 빈칸 뺌',absp.trim(R))
    return R
def pics(R):
    """그림 묶음(arcs.py 로 만든 것)과 자막 넣은 동영상"""
    import glob
    for p in sorted(glob.glob('arcout/*.ARC')):
        n=os.path.basename(p)
        if os.path.exists(p[:-4]+'.key'):
            assert 'BIN/'+n not in R,n
            R['BIN/'+n]=open(p,'rb').read()
    import pickle
    for p in glob.glob('arcout/*.bor'):                    # 다른 파일 그림 장을 빌려 쓰는 배치
        for (f,o),b in pickle.load(open(p,'rb')).items():
            k='BIN/%s.ARC'%f;R[k]=bytearray(R[k] if k in R else open('ext/'+k,'rb').read());R[k][o:o+len(b)]=b
    for k,p in(('BIN/MDL_SUB.ARC','arcout/MDL_SUB.ARC'),('MOVIE/P10_OPEN.PSS','mv/P10_OPEN.PSS')):R[k]=open(p,'rb').read()
if __name__=='__main__':
    t=time.time();R=files();L={a:(l,s) for a,l,s,_,_ in iso.ls()}
    if not os.path.exists(iso.OUT):shutil.copyfile(iso.SRC,iso.OUT)
    with open(iso.OUT,'r+b') as f:
        for k,(l,s) in L.items():              # 예전 빌드에서 바꿨다가 이제 안 바꾸는 파일은 원본으로 되돌림
            if k in R or not os.path.exists('ext/'+k):continue
            v=open('ext/'+k,'rb').read();assert len(v)==s,k;f.seek(l*2048)
            if f.read(s)!=v:f.seek(l*2048);f.write(v);print('되돌림',k)
        for k,v in R.items():
            l,s=L[k];v=bytes(v);assert len(v)==s,(k,len(v),s);f.seek(l*2048)
            if f.read(s)!=v:f.seek(l*2048);f.write(v);print('고침',k)
    print('%.0f초'%(time.time()-t))
