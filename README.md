# 찾아오는 영어마을 · 사전 연습

'찾아오는 영어마을' 수업(5대양 6대륙 퍼즐 릴레이 · 세계 문화 엑스포 · 주요 화폐와 환전) 전에
원어민 선생님과 나눌 단어와 대화를 **듣고 따라 말하는** 웹페이지입니다.

- 로그인 없음. 링크만 열면 바로 연습할 수 있습니다.
- 휴대폰 · 태블릿 · PC 어디서나 열립니다(GitHub Pages, `main` 브랜치 루트).
- 페이지: https://iboramgimpo4.github.io/EnglishVillage/

## 무엇이 들어 있나

| 구분 | 내용 |
| --- | --- |
| 단어 연습 | 3묶음 57개 단어 · 단어 뜻 · 발음기호 · 예문과 해석 · 음성 |
| 상황별 대화 | 4상황 32문장 (선생님 👩‍🏫 / 나 🙋 순서로 이어지는 대화) · 음성 |
| 삽화 | 5장 (히어로, 세계 지도, 화폐·환전, 엑스포 부스, 랜드마크와 음식) |

- 단어 묶음: 5대양 6대륙 / 세계 화폐와 환전 / 세계 문화 엑스포
- 대화 상황: 5대양 6대륙 & 가보고 싶은 곳 · 환전소에서 환전하기 · 엑스포 부스에서 스탬프 받기 ·
  대륙 대표로 나라 소개하고 판매하기

## 쓰는 방법

- 카드를 누르면 단어가, **▶ 문장 듣기**를 누르면 예문이 들립니다.
- 위쪽 설정 바에서 속도(`0.85×` 천천히 / `1.0×` 보통), 반복(`1회` / `2회`), 해석(보이기 / 숨기기)을
  바꿀 수 있습니다. 설정은 그 브라우저에 기억됩니다.
- **▶ 이 단어 전체 듣기 / ▶ 대화 전체 듣기**는 화면이 따라가며 자동으로 이어서 들려줍니다.
  다시 누르거나 **⏹ 멈추기**로 멈춥니다.

## 폴더

```
index.html            화면
css/style.css         스타일(밝은 파스텔, 모바일 대응)
js/app.js             재생·설정·탭
data/content.json     학습 내용 원본(단어·대화)
data/content.js       같은 내용의 브라우저용 사본(window.EV_DATA)
assets/audio/         원어민 음성 mp3 146개 (words/ 114, dialogs/ 32)
assets/img/           삽화 5장 + favicon
tools/build_content.py  내용 → data/content.json, data/content.js
tools/gen_audio.py      edge-tts 로 음성 생성(바뀐 문장만)
tools/gen_images.py     images CLI 로 삽화 생성 후 웹용 JPEG 로 축소
tools/test_page.py      Playwright 자체 점검(콘솔 오류·재생·토글·모바일)
screenshots/            점검 화면 캡처
```

## 내용 고치기

```bash
python3 tools/build_content.py   # 단어·대화 수정 후
python3 tools/gen_audio.py       # 새로 바뀐 문장 음성만 생성
python3 tools/test_page.py       # 점검 + 스크린샷
git add -A && git commit -m "..." && git push
```

음성은 `edge-tts`(en-US-JennyNeural: 단어, en-US-AndrewNeural: 선생님, en-US-AriaNeural: 나)로
만들었습니다. 예문에는 특정 인물 이름을 넣지 않습니다(누구나 자기 문장처럼 말할 수 있게).
