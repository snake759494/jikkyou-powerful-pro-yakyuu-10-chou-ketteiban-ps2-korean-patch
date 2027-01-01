"""동영상 장면표: mvshow.py 파일 간격(초) [시작 끝] → shots/m_0.png…"""
import sys,subprocess,imageio_ffmpeg,glob,os
FF=imageio_ffmpeg.get_ffmpeg_exe();p,dt=sys.argv[1],float(sys.argv[2]);a=sys.argv[3:]
for f in glob.glob('shots/m_*.png'):os.remove(f)
ss=['-ss',a[0],'-t',str(float(a[1])-float(a[0]))] if a else []
W=320 if len(sys.argv)<6 else int(sys.argv[5]);n=1280//W
subprocess.run([FF,'-v','error','-y','-i',p]+ss+['-vf',f"fps={1/dt},scale={W}:-2,drawtext=text='%{{pts\\:hms}}':fontsize=16:fontcolor=yellow:box=1:boxcolor=black:x=2:y=2:fontfile='C\\:/Windows/Fonts/arial.ttf',tile={n}x{5 if W==320 else 3}",'shots/m_%d.png'])
print(sorted(glob.glob('shots/m_*.png')))
