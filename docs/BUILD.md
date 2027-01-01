# 재빌드

준비물: Python 3(numpy, Pillow, opencv-python, scipy, av, imageio-ffmpeg, capstone, keystone-engine), 원본 ISO, 갈무리·나눔스퀘어네오·서울한강체 글꼴, xdelta3. 작업 폴더의 상위 폴더에 원본 ISO와 글꼴을 두고, 디스크 파일을 `ext/`에 풀어 둔다.

```powershell
python tools/mvsub.py MOVIE/OPENING    # 오프닝 자막(로고 아래 한글 제목 포함)
python tools/arcs.py -1 PENNANT       # 그림 글자 다시 그리기(ARC마다)
python tools/hrletter.py              # 홈런 입체 글자(shapely, mapbox_earcut 필요)
python tools/build.py                 # 글과 그림을 넣어 (Korean).iso 생성
python tools/wide10.py                # PCSX2 와이드 패치 내용
python tools/hashes.py                # xdelta 생성(압축 없음), 역적용 확인, 해시 기록
```

공개본은 도구 안의 일본어 낱말을 `〈원문〉`으로 가리고, 번역(`translation/`)도 원문 없이 번호와 한국어만 남겼다. 그래서 이 저장소만으로는 바로 빌드되지 않으며, 제작 방법을 살펴보기 위한 자료다.
