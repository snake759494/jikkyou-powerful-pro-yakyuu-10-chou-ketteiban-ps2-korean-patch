"""PCSX2 16:9 와이드 패치(원작자 Tokman5, PCSX2 공식 patches.zip 의 SLPM-65445_5AF37531)를 한글판 CRC에도 쓸 수 있게 낸다."""
def text(ko=1):
    return f'''gametitle=Jikkyou Powerful Pro Yakyuu 10 Chou Ketteiban - 2003 Memorial{' (Korean)' if ko else ''}(SLPM-65445)

[Widescreen 16:9]
gsaspectratio=16:9
author=Tokman5

//X-Fov
patch=1,EE,002D16FC,word,3F19999A //3F4CCCCD
'''
if __name__=='__main__':print(text())
