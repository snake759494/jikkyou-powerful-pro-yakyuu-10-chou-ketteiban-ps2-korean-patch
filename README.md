# 실황 파워풀 프로야구 10 초결정판 2003 메모리얼 PS2 한글패치

PS2 일본판 **実況パワフルプロ野球10 超決定版 2003メモリアル (SLPM-65445)**용 비공식 한국어 패치입니다. 석세스 대사와 모든 메뉴, 시나리오, 선수·구단·구장 이름을 한국어로 바꿨고, **한글 조합형 이름 자판**과 **16:9 와이드 패치**(Tokman5 제작)를 함께 제공합니다. 현재 배포판은 **v1.0 (2027-01-01)**입니다.

[패치 다운로드](https://github.com/snake759494/jikkyou-powerful-pro-yakyuu-10-chou-ketteiban-ps2-korean-patch/releases/latest) · [16:9 와이드 패치](#169-와이드-패치-pcsx2) · [기술 설명](docs/TECHNICAL.md) · [재빌드](docs/BUILD.md) · [변경 기록](CHANGELOG.md) · [권리 안내](RIGHTS.md)

릴리즈 첨부 파일은 한글패치 **Jikkyou_Powerful_Pro_Yakyuu_10_Chou_Ketteiban_PS2_KO_v1.0.xdelta**와 와이드 패치 **SLPM-65445_F163F411.pnach**(한글판용), **SLPM-65445_5AF37531.pnach**(일본 원본용)입니다. 원본 및 완성 이미지, 추출한 게임 파일, 글꼴 파일, 외부 실행 파일은 포함하지 않습니다.

![타이틀](docs/images/01_title.jpg)

## 게임 소개 및 대상 버전

코나미가 2003년 12월 18일에 일본에서 낸 야구 게임입니다. 머리와 몸이 둥근 2등신 선수들이 뛰지만, 투구와 타격은 코스와 구종을 읽어야 하는 본격 야구입니다. 같은 해 7월에 나온 「실황 파워풀 프로야구 10」에 2003년 시즌을 마친 선수 데이터를 담은 초결정판입니다. 프로 2군에서 시작해 1군을 노리는 **석세스**, 역대 석세스 인물들이 모이는 **석세스 올스타즈**, 구단을 맡아 여러 해를 이끄는 **페넌트**, 선수 한 명이 되어 은퇴할 때까지 살아가는 **마이라이프**, 실제 경기의 승부처를 다시 해 보는 **시나리오** 등을 즐길 수 있습니다.

## 적용할 원본

| 확인 대상 | 값 |
| --- | --- |
| 원본 파일 | `Jikkyou Powerful Pro Yakyuu 10 - Chou Ketteiban - 2003 Memorial (Japan).iso` |
| 원본 크기 | 1,559,527,424 바이트 |
| xdelta 크기 | 27,353,689 바이트 |
| 결과 크기 | 1,559,527,424 바이트 |
| 원본 ISO MD5 | `215072b63e4c4e81a6aa6ac554a3c6df` |
| 원본 ISO SHA-256 | `98912c7878beaa96a3f6ae143c6407b333fe33e8c812bf06aebf3614ff300399` |
| xdelta SHA-256 | `46ce51a76761e7daa2bc38fdea53f686a2bba53988cf65d1b7e818f6a3392572` |
| 완성 ISO MD5 | `bd69f4343a8f7e364395b406a6955d3e` |
| 완성 ISO SHA-256 | `ffc91ba815918098b935f4ee022fac81d240bffeef3651ab554e0e7fdabf54f5` |

원본 게임 파일은 사용자가 별도로 준비해야 합니다. 다른 패치가 적용된 이미지에 덧씌우지 말고 항상 위 원본에 적용하세요. CHD, CSO 등으로 압축한 이미지는 ISO로 풀어서 준비하세요.

## 패치 적용 방법

1. 릴리즈에서 `Jikkyou_Powerful_Pro_Yakyuu_10_Chou_Ketteiban_PS2_KO_v1.0.xdelta`를 받습니다(약 27MB).
2. xdeltaUI의 **Apply Patch** 탭에서 **Patch**에 xdelta 파일, **Source File**에 원본 ISO, **Output File**에 새 이름 `Jikkyou Powerful Pro Yakyuu 10 - Chou Ketteiban - 2003 Memorial (Korean).iso`을 지정하고 **Patch**를 누릅니다.
3. 결과 ISO의 해시를 위 표와 비교한 뒤 PCSX2에서 엽니다.

명령줄에서는 다음과 같이 적용합니다.

```powershell
.\xdelta3.exe -d -s '.\Jikkyou Powerful Pro Yakyuu 10 - Chou Ketteiban - 2003 Memorial (Japan).iso' '.\Jikkyou_Powerful_Pro_Yakyuu_10_Chou_Ketteiban_PS2_KO_v1.0.xdelta' '.\Jikkyou Powerful Pro Yakyuu 10 - Chou Ketteiban - 2003 Memorial (Korean).iso'
```

원본·패치·결과 해시를 자동 검사하는 도구도 있습니다(Python 3 필요).

```powershell
python tools/apply_release.py --xdelta '.\xdelta3.exe' --source '.\Jikkyou Powerful Pro Yakyuu 10 - Chou Ketteiban - 2003 Memorial (Japan).iso' --patch '.\Jikkyou_Powerful_Pro_Yakyuu_10_Chou_Ketteiban_PS2_KO_v1.0.xdelta' --output '.\Jikkyou Powerful Pro Yakyuu 10 - Chou Ketteiban - 2003 Memorial (Korean).iso'
```

패치판은 실행 파일이 달라 원본판 세이브 스테이트를 쓸 수 없습니다.

## 16:9 와이드 패치 (PCSX2)

이 게임에는 와이드 화면 설정이 없습니다. PCSX2 공식 패치 모음에 있는 **Tokman5**의 와이드 패치를 한글판에서도 쓸 수 있게 파일 이름을 맞춰 넣었습니다. **경기 화면은 늘어나지 않고 좌우로 더 넓게** 보입니다. 쓰지 않아도 한글패치는 그대로 작동합니다.

1. 자기 게임에 맞는 파일을 PCSX2의 `patches` 폴더에 넣습니다. 한글판은 `SLPM-65445_F163F411.pnach`, 일본 원본은 `SLPM-65445_5AF37531.pnach`입니다. 파일 이름은 바꾸지 마세요. 폴더는 PCSX2 메뉴 **도구 → 데이터 폴더 열기**로 찾을 수 있고, 설치판은 보통 `문서\PCSX2\patches`, 포터블판은 PCSX2 폴더 안의 `patches`입니다.
2. PCSX2 게임 목록에서 게임을 오른쪽 클릭 → **속성 → 패치**에서 **Widescreen 16:9**를 켭니다.
3. 게임을 완전히 종료한 뒤 다시 실행합니다. 화면 비율은 패치가 자동으로 16:9로 바꿉니다.

- 메뉴와 석세스 화면, 경기 중 점수·선수 표시, 동영상은 2D라서 가로로 늘어나 화면을 채웁니다.
- **패치 탭에 항목이 없을 때:** 게임 속성의 CRC가 `F163F411`(한글판) 또는 `5AF37531`(일본 원본)인지, 파일이 `patches` 폴더 바로 아래에 있는지 확인하세요.

| 원래 화면 (4:3) | 와이드 패치 (16:9) |
| --- | --- |
| ![4:3](docs/images/16_batting_43.jpg) | ![경기 화면 (16:9)](docs/images/14_batting_wide.jpg) |

![다른 구장 (16:9)](docs/images/15_batting2_wide.jpg)

## 작업 내용과 범위

| 구분 | 내용 |
| --- | --- |
| 글 | 석세스 대사, 도움말, 시나리오 해설, 선수 이름 등 약 28,900줄 |
| 그림 글자 | 메뉴·창·표·판정·신문 등 약 6,100개 |
| 이름 입력 | 두벌식 한글 조합형 자판(한글 약 3,000자) |
| 대사 엔진 | 낱말 단위 줄바꿈, 이름의 받침에 맞는 조사 |
| 동영상 | 오프닝의 화면 글자에 자막 추가 (노래 가사는 번역하지 않음) |
| 입체 글자 | 홈런 때 날아오는 글자(끝내기, 만루, 역전 등)를 한글 모델로 새로 만듦 |
| 엔딩 | 시나리오·리그 엔딩의 제작진 명단 |
| 로고 | 원본 그대로 두고 작은 한글 제목 추가 |
| 와이드 | PCSX2용 16:9 패치 |
| 번역하지 않은 것 | 로고 원본, 구단·학교 마크, 구장 광고판, 원작의 영어 표기, 노래 가사, 음성 |

모든 문장을 기계 번역 없이 직접 번역했습니다.

## 스크린샷

| | |
| --- | --- |
| ![메인 메뉴](docs/images/02_menu.jpg) | ![대전 팀 선택](docs/images/03_match.jpg) |
| ![구장 선택](docs/images/04_stadium.jpg) | ![경기 화면](docs/images/05_batting.jpg) |
| ![홈런 경쟁](docs/images/17_hrderby.jpg) | ![석세스 대사](docs/images/06_success.jpg) |
| ![한글 조합형 이름 자판](docs/images/07_name.jpg) | ![석세스 연습](docs/images/08_train.jpg) |
| ![페넌트 오늘의 경기](docs/images/09_pennant.jpg) | ![마이라이프](docs/images/10_mylife.jpg) |
| ![페넌트 신문 가판대](docs/images/11_news.jpg) | ![대결! 전설 선수](docs/images/18_legend.jpg) |
| ![시나리오](docs/images/12_scenario.jpg) | ![어레인지](docs/images/13_arrange.jpg) |

## 검증 범위와 제한

- 게임 안의 글을 원문과 다시 대조해 빠진 문장을 찾고, 글자가 든 그림도 전수 검사했습니다.
- PCSX2에서 치트를 써 가며 모든 메뉴, 대전, 홈런 경쟁, 리그, 시나리오, 전설 선수, 어레인지, 연습, 데이터 이것저것을 확인했습니다.
- 석세스는 다섯 구단(올스타즈 포함)을 여러 해 진행하고 엔딩을 봤으며, 페넌트는 한 시즌과 드래프트·재계약·FA를 거쳐 이듬해 4월까지, 마이라이프는 여러 시즌과 계약 협상, 이벤트 장면 209개, 은퇴 엔딩까지 확인했습니다.
- 원본 ISO → xdelta → 결과 ISO의 해시가 맞는지 확인했습니다.
- **치트로 건너뛰며 본 것이라 처음부터 끝까지 정상적으로 이어서 플레이하지는 않았습니다.** 석세스의 모든 분기와 숨은 요소 일부는 화면으로 보지 못했습니다.
- 일본판에서 저장한 메모리 카드의 선수·팀 이름은 글자표가 달라 다르게 보입니다. 일본판 패스워드와도 글자가 다릅니다.
- 리그 참가자 이름은 저장 방식 때문에 조합형 대신 정해진 음절표에서 고릅니다.
- 모자와 유니폼의 글자, 구장 광고판, 배경에 옅게 깔린 게임 로고, 드래프트 제목 그림의 흐린 명패는 원본 그대로입니다.
- **PS2 실기에서는 확인하지 못했습니다.**

오류 제보에는 패치 버전, PCSX2 버전, 화면과 재현 순서를 적어 주세요. 게임 이미지나 추출 파일은 첨부하지 마세요.

## 저장소 구성 및 권리

- `translation/`: 한국어 번역(일본어 원문은 뺌)
- `tools/`: 제작 도구와 패치 적용(`apply_release.py`)
- `patches/`: PCSX2용 16:9 와이드 패치
- `docs/`, `validation/`, `LICENSES/`: 문서, 해시 기록, 글꼴 라이선스

이 프로젝트는 공식 한국어판이 아니며 권리자의 지원·승인을 뜻하지 않습니다. [글꼴 출처](docs/FONT_CREDITS.md)와 [권리 안내](RIGHTS.md)를 참고하세요.
