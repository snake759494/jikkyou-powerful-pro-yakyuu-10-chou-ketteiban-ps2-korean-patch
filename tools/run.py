"""python run.py boot o|k [초] | go '키 @이름 w초 키*n' [열] [배율] | save n | load n | stop"""
import sys,os,time;os.environ.setdefault('WIN','1');sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import emu,pine,iso as disc
W=disc.W
def boot(p,wait=8):
    emu.start(p);t=time.time();ok=0
    while time.time()-t<60:
        time.sleep(.4);emu.hide()
        if not emu._mypids():print('에뮬이 꺼짐');return
        try:
            pine.P.reset();d=pine.P().read(0x100000,0x100)
            if any(d):ok=time.time();break
        except (OSError,AssertionError):pass
    if not ok:print('응답 없음');return
    while time.time()-ok<wait:time.sleep(.4);emu.hide()
    print('준비 %.1f초'%(time.time()-t))
def go(s,c=3,k=.6):
    n=[]
    for x in s.split():
        if x[0]=='@':emu.pshot(W+('/shots2/' if os.environ.get('EMUN')=='2' else '/shots/')+'%s.png'%x[1:]);n.append(x[1:])
        elif x[0]=='w' and x[1:].replace('.','').isdigit():time.sleep(float(x[1:]))
        elif x[:4]=='save' or x[:4]=='load':pine.P().cmd(bytes([9 if x[0]=='s' else 10,int(x[4:])]));time.sleep(1.5)
        elif '*' in x:
            q,m=x.split('*')
            for _ in range(int(m)):emu.key(q,gap=.35)
        elif ':' in x:q,m=x.split(':');emu.key(q,hold=float(m),gap=.3)
        else:emu.key(x,gap=.4)
    if n:os.system(f'python "{W}/tools/mont.py" z.png {c} {k} '+' '.join(n))
if __name__=='__main__':
    c=sys.argv[1]
    if c=='boot':boot({'o':disc.SRC,'k':disc.OUT}[sys.argv[2]],float(sys.argv[3]) if len(sys.argv)>3 else 12)
    elif c=='go':go(sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 3,float(sys.argv[4]) if len(sys.argv)>4 else .6)
    elif c in('save','load'):pine.P().cmd(bytes([9 if c=='save' else 10,int(sys.argv[2])]));time.sleep(2.5);emu.hide()
    elif c=='stop':emu.stop()
