import sys;sys.path.insert(0,'tools');import scr
from lines import T
d=scr.load()
for a in sys.argv[1:]:
    a,b=[int(x,16) for x in a.split('-')];print('== %x'%a)
    for x in scr.dis(d,a-scr.B,b-scr.B):print('%x %s.%x %s %s'%(x[0]+scr.B,'?' if x[1] is None else '%x'%x[1],x[2],' '.join('%x'%v for v in x[3]),T(x[4]) if x[4] is not None else ''))
