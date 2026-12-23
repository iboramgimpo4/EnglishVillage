# 찾아오는 영어마을 · 사전 연습

'찾아오는 영어마을' 수업 전에 원어민 선생님과 나눌 단어와 대화를 **보고, 듣고, 따라 말하는** 웹페이지입니다.
2026-12-23에 받은 **「AROUND THE GLOBE · 2027 사전학습자료」 9쪽**(세계 화폐와 환전 · 5대양 6대륙과 위치 · 나라·수도·언어 · 세계의 문화)을 전부 담았습니다.

- 로그인 없음. 링크만 열면 바로 연습할 수 있습니다.
- 휴대폰 · 태블릿 · PC 어디서나 열립니다(GitHub Pages, `main` 브랜치 루트).
- 페이지: https://iboramgimpo4.github.io/EnglishVillage/

## 무엇이 들어 있나

| 구분 | 내용 |
| --- | --- |
| 세계 지도 | 대륙 7(오스트레일리아 포함) · 대양 5(남극해 포함) · 적도 · Korea 표시, 이름표 14개. 이름표를 누르면 발음이 나오고 그 단어 카드로 내려갑니다 |
| 1/9 Bills and Coins | US dollar · Korean won · Euro 지폐 12장 · 동전 6개, `100 cents = 1 US dollar / 1 euro`, 연습용 화폐 안내 |
| 단어 연습 | 9묶음 96개 단어 · 뜻 · 발음기호 · 예문과 해석 · 음성 · 카드마다 그림/SVG/국기/기호 |
| 상황별 대화 | 8상황 61문장 (상대 🗣️ / 나 🙋) · **골라 말하는 대답 37개** · 음성 |
| 나라와 문화 | 나라 카드 7개국(대륙·나라·수도·언어·국기·그림) + Ask a Partner, 문화 카드 12개국(명소·음식/물건 그림 24장, Culture·Landmark/Food 문장) |
| 음성 | 392개 mp3 (단어·예문 192, 대화·대답 93, 지폐·동전·나라·문화 107) |

- 단어 묶음(9): Bills and Coins(11) / At the Exchange Counter(8) / Money in 10 More Countries(10) / 지도에서 찾기(10) /
  7 Continents & 5 Oceans(12) / Where Is It?(13) / Where Are You From?(3) / 대륙별 명소와 자연(15) / 세계 문화 엑스포(14)
- 대화 상황(8): 환전 창구에서(4줄, Camp practice rate) · 지도에서 찾고 위치 말하기 · 어느 나라에서 왔어요? ·
  세계의 문화 · 5대양 6대륙 & 가보고 싶은 곳 · 환전소에서 더 연습하기 · 엑스포 부스에서 스탬프 받기 · 대륙 대표로 나라 소개하고 판매하기
- 지폐·동전 환율은 자료 그대로 캠프 연습용(`10,000 won = 7 dollars`, `50,000 won = 35 dollars`)입니다.

## 쓰는 방법

- **세계 지도**에서 대륙·대양 이름표를 누르면 그 이름의 발음이 나오고, 아래 단어 카드가 화면 가운데로 옵니다.
  화면이 좁아 이름표가 작으면 지도 아래 이름 목록을 눌러도 됩니다. 빨간 **Korea** 점을 누르면 아시아 카드로 갑니다.
- **단어 연습** 카드를 누르면 단어가, **▶ 문장 듣기**를 누르면 예문이 들립니다.
  맨 위 **Bills and Coins**에서는 지폐·동전 타일을 누르면 `1 dollar`, `50 cents`, `10,000 won`처럼 읽어 줍니다.
- **상황별 대화**에서 상대 말(🗣️)을 듣고 내 대답(🙋)을 소리 내어 말해 봅니다.
  **대답 고르기**에서는 골라 누른 대답이 **▶ 대화 전체 듣기**에 그대로 반영됩니다.
- **나라와 문화** 탭에서 나라 이름·수도·언어를 누르면 발음이 들리고, 문화 카드에서는 명소·음식(물건) 이름과
  Culture / Landmark / Food 문장을 들을 수 있습니다. **▶ 이 나라 듣기 / ▶ 문화 전체 듣기**로 이어 들을 수도 있습니다.
- 위쪽 설정 바에서 속도(`0.85×` 천천히 / `1.0×` 보통), 반복(`1회` / `2회`), 해석(보이기 / 숨기기)을 바꿀 수 있습니다.
  설정은 그 브라우저에 기억됩니다.
- **▶ … 전체 듣기**는 화면이 따라가며 자동으로 이어서 들려줍니다. 다시 누르거나 **⏹ 멈추기**로 멈춥니다.

## 폴더

```
index.html            화면
css/style.css         스타일(밝은 파스텔, 모바일 대응)
js/app.js             재생·설정·탭·세계 지도·카드 그림·국기 SVG·대답 고르기·지폐와 동전·나라와 문화
data/content.json     학습 내용 원본(단어·지폐와 동전·나라·문화·대화·지도 이름표)
data/content.js       같은 내용의 브라우저용 사본(window.EV_DATA)
data/geo.js           세계 지도 대륙 경계(자동 생성, 약 68KB)
assets/audio/         원어민 음성 mp3 392개 (words/ 192, dialogs/ 56, answers/ 37, misc/ 107)
assets/img/           묶음 머리 그림 10장(hero·currency·exchange·moremoney·where·country·world-map·continents·landmarks·expo), favicon
assets/img/cards/     카드 그림 32장
assets/img/culture/   문화 카드 명소·음식 그림 20장
tools/build_content.py   내용 → data/content.json, data/content.js
tools/build_geo.py       Natural Earth 국가 경계 → data/geo.js (대륙별 SVG path)
tools/gen_audio.py       edge-tts 로 음성 생성(바뀐 문장만)
tools/gen_thumbs.py      images CLI 로 카드 그림 생성 후 웹용 JPEG 로 축소
tools/gen_culture_imgs.py 문화 카드·새 묶음 머리 그림 생성
tools/gen_images.py      묶음 머리·히어로 그림 생성(초기)
tools/test_page.py       Playwright 자체 점검(지도 핀·지폐·카드 그림·대답 고르기·나라·문화·모바일)
screenshots/             점검 화면 캡처(저장소에는 올리지 않음)
```

## 내용 고치기

```bash
python3 tools/build_content.py   # 단어·대화·지폐·나라·문화·지도 이름표 수정 후
python3 tools/gen_audio.py       # 새로 바뀐 문장 음성만 생성
python3 tools/gen_thumbs.py      # 새 카드 그림 만들기(없는 것만)
python3 tools/gen_culture_imgs.py # 새 문화·머리 그림 만들기(없는 것만)
python3 tools/test_page.py       # 점검 + 스크린샷
git add -A && git commit -m "..." && git push
```

음성은 `edge-tts`(en-US-JennyNeural: 단어·지폐·나라·문화, en-US-AndrewNeural: 선생님·상대, en-US-AriaNeural: 나·대답)로
만들었습니다. 화면의 `£`, `=` 같은 기호는 소리로 읽을 때 헷갈리지 않게 `say` 문장을 따로 둡니다.
예문에는 특정 인물 이름을 넣지 않습니다(누구나 자기 문장처럼 말할 수 있게).
세계 지도 경계는 Natural Earth 1:110m(퍼블릭 도메인)를 정거원통도법으로 그린 것입니다.
