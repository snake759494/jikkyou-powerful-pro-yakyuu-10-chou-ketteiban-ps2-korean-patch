"""이름 뒤에 읽기가 겹친 줄 정리"""
import re,glob
FIX={861:'데이.',867:'입니다.',872:'임다!',878:'입니다.',886:'입니다.',892:'다.',899:'입니다.',905:'입니다.',5875:' (Kakenishi Akira) ',11447:' (Takano Yuki)',11865:' 선수가',11877:' (Kato Rika)',11988:'다.',12017:' (Fukuya Hanao)',12035:' 선수네.',12071:' 씨와',12074:' 씨의 연습을 봤습니다.',13152:'「코바 스나오다~!」',13570:' 선생님이죠.',13837:'라고',14740:'입니다.',14797:'다.',14823:'입니다.',16133:'예요.',16591:'라는',20404:' 스구루도',7712:'아이자와 우미/라고 해요.',7812:'히메노 카렌/',16543:' 토모자와 료',12504:' 타테니시 츠토무',7715:'야. 성은 말 안 해도 되겠지.'}
n=0
for p in glob.glob('tr/s_*.txt'):
    L=open(p,encoding='utf8').read().split('\n')
    for i,l in enumerate(L):
        k,t,v=l.partition('\t')
        if k.isdigit() and int(k) in FIX and FIX[int(k)]!=v:L[i]=k+t+FIX[int(k)];n+=1
    open(p,'w',encoding='utf8',newline='\n').write('\n'.join(L))
print(n,'/',len(FIX))
