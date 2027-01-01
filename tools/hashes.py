"""xdelta 생성(압축 없음)·역적용 확인·해시 기록 -> work/hash.json"""
import os,sys,json,hashlib,subprocess,glob,re
from concurrent.futures import ThreadPoolExecutor
R=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../..')
S=R+'/Jikkyou Powerful Pro Yakyuu 10 - Chou Ketteiban - 2003 Memorial (Japan).iso';O=S.replace('Japan','Korean');X=R+'/Jikkyou_Powerful_Pro_Yakyuu_10_Chou_Ketteiban_PS2_KO_v1.0.xdelta';T=R+'/work/_t.iso'
subprocess.run([R+'/xdelta.exe','-e','-0','-S','none','-f','-s',S,O,X],check=True)
subprocess.run([R+'/xdelta.exe','-d','-f','-s',S,X,T],check=True)
def h(p):
    a,b,n=hashlib.md5(),hashlib.sha256(),0
    with open(p,'rb') as f:
        while d:=f.read(1<<24):a.update(d);b.update(d);n+=len(d)
    return dict(name=os.path.basename(p),size=n,md5=a.hexdigest(),sha256=b.hexdigest())
s,o,p,t=ThreadPoolExecutor(4).map(h,(S,O,X,T));os.remove(T);assert t['sha256']==o['sha256'],'역적용 불일치'
import struct
def crc(p):                                   # ISO9660 최상위 폴더의 SLPM_654.45
    f=open(p,'rb');f.seek(16*2048+156);r=f.read(34);l,s=struct.unpack_from('<I',r,2)[0],struct.unpack_from('<I',r,10)[0];f.seek(l*2048);d=f.read(s)
    i=d.index(b'SLPM_654.45;1')-33;l,s=struct.unpack_from('<I',d,i+2)[0],struct.unpack_from('<I',d,i+10)[0];f.seek(l*2048);e=f.read(s);c=0
    for x in struct.unpack('<%dI'%(len(e)//4),e[:len(e)//4*4]):c^=x
    return '%08X'%c
json.dump(dict(date='2027-01-01',crc=crc(O),src_crc=crc(S),src=s,out=o,patch=p),open(R+'/work/hash.json','w',encoding='utf8'),ensure_ascii=False,indent=1);print('역적용 일치',crc(O),crc(S),s,o,p,sep='\n')
