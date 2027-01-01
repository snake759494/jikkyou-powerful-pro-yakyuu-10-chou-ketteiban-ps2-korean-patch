"""python mont.py 출력.png 열 배율 이름... : 캡처 모음판"""
import sys,os;from PIL import Image
if len(sys.argv)<5:sys.exit()
S=os.path.dirname(os.path.abspath(__file__))+('/../shots2/' if os.environ.get('EMUN')=='2' else '/../shots/');c=int(sys.argv[2]);k=float(sys.argv[3]);I=[Image.open(S+n+'.png').convert('RGB') for n in sys.argv[4:]];w,h=int(640*k),int(480*k)
o=Image.new('RGB',(w*c,h*-(-len(I)//c)))
for i,m in enumerate(I):o.paste(m.resize((w,h),1),(i%c*w,i//c*h))
o.save(S+sys.argv[1])
