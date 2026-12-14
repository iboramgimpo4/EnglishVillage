#!/usr/bin/env python3
"""영어마을 사전 연습 페이지의 학습 내용을 만든다.

이 파일이 유일한 원본이다. 단어·대화를 고치면 이 스크립트를 다시 돌리고
(tools/gen_audio.py 로 새 음원을 만든 뒤) 푸시하면 된다.

출력:
  data/content.json   (음원 생성 스크립트가 읽는 원본)
  data/content.js     (브라우저가 바로 읽는 window.EV_DATA — file:// 에서도 동작)

규칙(사용자 취향):
  - 특정 한국인 인물 이름을 예문에 넣지 않는다. 누구나 자기 문장처럼 말할 수 있게.
  - 대화는 원어민 선생님(teacher)과 나(me) 두 화자.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ── 단어 ────────────────────────────────────────────────────────────────────
# (영어, 발음, 뜻, 예문, 예문 해석)
GROUPS = [
    {
        "id": "globe",
        "title": "5대양 6대륙",
        "titleEn": "Continents & Oceans",
        "emoji": "🌏",
        "tint": "blue",
        "tip": "지도에서 대륙과 대양을 손으로 짚으며 말해 보세요.",
        "words": [
            ("world map", "/wɜːrld mæp/", "세계 지도", "This is a world map.", "이건 세계 지도예요."),
            ("continent", "/ˈkɑːntɪnənt/", "대륙", "Asia is a continent.", "아시아는 대륙이에요."),
            ("ocean", "/ˈoʊʃn/", "대양, 바다", "The ocean is very deep.", "대양은 아주 깊어요."),
            ("Asia", "/ˈeɪʒə/", "아시아", "Korea is in Asia.", "한국은 아시아에 있어요."),
            ("Europe", "/ˈjʊrəp/", "유럽", "I want to visit Europe.", "나는 유럽에 가 보고 싶어요."),
            ("Africa", "/ˈæfrɪkə/", "아프리카", "Africa is hot and sunny.", "아프리카는 덥고 해가 쨍쨍해요."),
            ("North America", "/nɔːrθ əˈmerɪkə/", "북아메리카", "North America is a big continent.", "북아메리카는 큰 대륙이에요."),
            ("South America", "/saʊθ əˈmerɪkə/", "남아메리카", "South America has big forests.", "남아메리카에는 커다란 숲이 있어요."),
            ("Oceania", "/ˌoʊʃiˈɑːniə/", "오세아니아", "Australia is in Oceania.", "호주는 오세아니아에 있어요."),
            ("Australia", "/ɔːˈstreɪliə/", "호주", "I want to see Australia.", "나는 호주를 보고 싶어요."),
            ("Antarctica", "/ænˈtɑːrktɪkə/", "남극", "Antarctica is very cold.", "남극은 아주 추워요."),
            ("Pacific Ocean", "/pəˈsɪfɪk ˈoʊʃn/", "태평양", "The Pacific Ocean is huge.", "태평양은 아주 커요."),
            ("Atlantic Ocean", "/ətˈlæntɪk ˈoʊʃn/", "대서양", "The Atlantic Ocean is between America and Europe.", "대서양은 아메리카와 유럽 사이에 있어요."),
            ("Indian Ocean", "/ˈɪndiən ˈoʊʃn/", "인도양", "The Indian Ocean is warm.", "인도양은 따뜻해요."),
            ("Southern Ocean", "/ˈsʌðərn ˈoʊʃn/", "남빙양", "The Southern Ocean is near Antarctica.", "남빙양은 남극 근처에 있어요."),
            ("Arctic Ocean", "/ˈɑːrktɪk ˈoʊʃn/", "북극해", "The Arctic Ocean is cold and icy.", "북극해는 춥고 얼음이 많아요."),
            ("globe", "/ɡloʊb/", "지구본", "Let's look at the globe.", "지구본을 봐요."),
            ("huge", "/hjuːdʒ/", "아주 큰", "The world is huge.", "세상은 아주 커요."),
            ("far", "/fɑːr/", "먼", "Europe is far from Korea.", "유럽은 한국에서 멀어요."),
            ("tiny", "/ˈtaɪni/", "아주 작은", "This country is tiny.", "이 나라는 아주 작아요."),
        ],
    },
    {
        "id": "money",
        "title": "세계 화폐와 환전",
        "titleEn": "Currency & Money Exchange",
        "emoji": "💱",
        "tint": "amber",
        "tip": "화폐 이름을 말할 때 손가락으로 숫자를 함께 그려 보세요.",
        "words": [
            ("currency", "/ˈkɜːrənsi/", "화폐, 통화", "What currency do you use?", "어떤 화폐를 쓰나요?"),
            ("money", "/ˈmʌni/", "돈", "I have some money.", "나는 돈이 좀 있어요."),
            ("won", "/wʌn/", "원 (₩)", "This is ten thousand won.", "이건 1만 원이에요."),
            ("dollar", "/ˈdɑːlər/", "달러 ($)", "It is five dollars.", "그건 5달러예요."),
            ("euro", "/ˈjʊroʊ/", "유로 (€)", "Can I pay in euros?", "유로로 내도 되나요?"),
            ("pound", "/paʊnd/", "파운드 (£)", "The British pound is strong.", "영국 파운드는 강해요."),
            ("yen", "/jen/", "엔 (¥)", "Japan uses the yen.", "일본은 엔을 써요."),
            ("yuan", "/juˈɑːn/", "위안 (¥)", "China uses the yuan.", "중국은 위안을 써요."),
            ("rupee", "/ˈruːpiː/", "루피", "India uses the rupee.", "인도는 루피를 써요."),
            ("franc", "/fræŋk/", "프랑", "Switzerland uses the franc.", "스위스는 프랑을 써요."),
            ("lira", "/ˈlɪrə/", "리라", "Turkey uses the lira.", "터키는 리라를 써요."),
            ("exchange", "/ɪksˈtʃeɪndʒ/", "환전하다, 바꾸다", "I want to exchange money.", "저는 환전하고 싶어요."),
            ("exchange rate", "/ɪksˈtʃeɪndʒ reɪt/", "환율", "What is the exchange rate today?", "오늘 환율은 얼마예요?"),
            ("bill", "/bɪl/", "지폐", "Here is a fifty thousand won bill.", "여기 5만 원 지폐가 있어요."),
            ("coin", "/kɔɪn/", "동전", "I have a coin in my pocket.", "주머니에 동전이 있어요."),
            ("change", "/tʃeɪndʒ/", "거스름돈", "Here is your change.", "여기 거스름돈이에요."),
            ("booth", "/buːð/", "부스, 창구", "The exchange booth is over there.", "환전 창구는 저쪽에 있어요."),
            ("pay", "/peɪ/", "지불하다, 내다", "Can I pay with a card?", "카드로 내도 되나요?"),
            ("cashier", "/kæˈʃɪr/", "계산원", "The cashier gave me a receipt.", "계산원이 영수증을 줬어요."),
            ("price", "/praɪs/", "가격", "The price is three dollars.", "가격은 3달러예요."),
        ],
    },
    {
        "id": "expo",
        "title": "세계 문화 엑스포",
        "titleEn": "World Culture Expo",
        "emoji": "🎪",
        "tint": "pink",
        "tip": "부스에서 쓸 말은 크게, 웃으면서 말해 보세요.",
        "words": [
            ("expo", "/ˈekspoʊ/", "엑스포, 박람회", "Welcome to the world expo!", "세계 엑스포에 오신 걸 환영해요!"),
            ("visitor", "/ˈvɪzɪtər/", "방문객, 관람객", "The visitor is from Korea.", "그 방문객은 한국에서 왔어요."),
            ("stamp", "/stæmp/", "스탬프, 도장", "Can I get a stamp?", "스탬프를 받을 수 있을까요?"),
            ("passport", "/ˈpæspɔːrt/", "여권", "My passport is full of stamps.", "내 여권은 스탬프로 가득해요."),
            ("poster", "/ˈpoʊstər/", "포스터", "We made a poster about Asia.", "우리는 아시아에 대한 포스터를 만들었어요."),
            ("landmark", "/ˈlændmɑːrk/", "명소, 랜드마크", "This is a famous landmark.", "이건 유명한 명소예요."),
            ("cuisine", "/kwɪˈziːn/", "음식, 요리", "Our cuisine is delicious.", "우리 음식은 맛있어요."),
            ("goods", "/ɡʊdz/", "상품, 물건", "These goods are for sale.", "이 상품들은 판매 중이에요."),
            ("culture", "/ˈkʌltʃər/", "문화", "Every country has its own culture.", "모든 나라에는 그 나라만의 문화가 있어요."),
            ("country", "/ˈkʌntri/", "나라", "What country are you from?", "어느 나라에서 왔어요?"),
            ("flag", "/flæɡ/", "국기", "This is the flag of Brazil.", "이건 브라질 국기예요."),
            ("traditional", "/trəˈdɪʃənl/", "전통적인", "This is traditional food.", "이건 전통 음식이에요."),
            ("representative", "/ˌreprɪˈzentətɪv/", "대표", "I am the representative of Asia.", "저는 아시아 대표예요."),
            ("souvenir", "/ˌsuːvəˈnɪr/", "기념품", "I bought a small souvenir.", "나는 작은 기념품을 샀어요."),
            ("ticket", "/ˈtɪkɪt/", "입장권, 표", "This is your expo ticket.", "이건 네 엑스포 입장권이에요."),
            ("welcome", "/ˈwelkəm/", "환영합니다", "Welcome to our booth!", "우리 부스에 오신 걸 환영해요!"),
            ("delicious", "/dɪˈlɪʃəs/", "맛있는", "The food is really delicious.", "그 음식은 정말 맛있어요."),
        ],
    },
]

# ── 상황별 대화 ──────────────────────────────────────────────────────────────
# (화자, 영어, 한국어)  화자: "teacher" = 원어민 선생님, "me" = 나
DIALOGS = [
    {
        "id": "globe",
        "title": "5대양 6대륙 & 가보고 싶은 곳",
        "titleEn": "Around the Globe",
        "emoji": "🌏",
        "tint": "blue",
        "teacherLabel": "원어민 선생님",
        "scene": "세계 지도를 보며 대륙과 대양을 이야기해요.",
        "lines": [
            ("teacher", "Hi! Let's look at the world map together. Which continent is Korea in?",
             "안녕! 같이 세계 지도를 보자. 한국은 어느 대륙에 있을까?"),
            ("me", "Korea is in Asia.", "한국은 아시아에 있어요."),
            ("teacher", "That's right! Asia is a huge continent. How many continents are there?",
             "맞아! 아시아는 아주 큰 대륙이야. 대륙은 모두 몇 개일까?"),
            ("me", "There are six continents, and there are five oceans.",
             "대륙은 6개이고, 대양은 5개예요."),
            ("teacher", "Good job! Then where do you want to visit?",
             "잘했어! 그럼 어디에 가 보고 싶어?"),
            ("me", "I want to visit Europe because I like old castles.",
             "나는 오래된 성을 좋아해서 유럽에 가 보고 싶어요."),
            ("teacher", "Nice! Europe is far from Korea. What about the ocean? Which one is the biggest?",
             "좋아! 유럽은 한국에서 멀어. 바다는 어때? 어느 대양이 가장 클까?"),
            ("me", "The Pacific Ocean is the biggest, and it is huge!",
             "태평양이 가장 크고, 정말 거대해요!"),
        ],
    },
    {
        "id": "money",
        "title": "환전소에서 환전하기",
        "titleEn": "At the Money Exchange",
        "emoji": "💱",
        "tint": "amber",
        "teacherLabel": "환전소 선생님",
        "scene": "1만 원을 달러로 바꾸고 거스름돈과 동전을 받아요.",
        "lines": [
            ("teacher", "Hello! How can I help you?", "안녕하세요! 무엇을 도와 드릴까요?"),
            ("me", "I'd like to exchange ten thousand won into dollars.",
             "1만 원을 달러로 바꾸고 싶어요."),
            ("teacher", "Sure. Today's exchange rate is one thousand three hundred won for one dollar.",
             "네. 오늘 환율은 1달러에 1,300원이에요."),
            ("me", "Okay. How much will I get in dollars?", "네. 그러면 달러로 얼마를 받게 되나요?"),
            ("teacher", "You will get about seven dollars and seventy cents. Here you are.",
             "약 7달러 70센트를 받으시게 돼요. 여기 있습니다."),
            ("me", "Thank you. Can I also get some coins for the expo booth?",
             "고맙습니다. 엑스포 부스에서 쓸 동전도 좀 받을 수 있을까요?"),
            ("teacher", "Of course. Here is your change and your coins.",
             "물론이죠. 여기 거스름돈과 동전입니다."),
            ("me", "Great! Thank you very much.", "좋아요! 정말 감사합니다."),
        ],
    },
    {
        "id": "booth",
        "title": "엑스포 부스에서 스탬프 받기",
        "titleEn": "Visiting a Booth",
        "emoji": "🎪",
        "tint": "pink",
        "teacherLabel": "부스 선생님",
        "scene": "부스를 구경하고 물건 값을 묻고, 스탬프를 부탁해요.",
        "lines": [
            ("teacher", "Welcome to our booth! This is the Africa booth.",
             "우리 부스에 오신 걸 환영해요! 여기는 아프리카 부스예요."),
            ("me", "Hello! What country is this?", "안녕하세요! 여기는 어느 나라예요?"),
            ("teacher", "This is Kenya. Kenya is famous for its animals.",
             "케냐예요. 케냐는 동물로 유명해요."),
            ("me", "Wow. How much is this cup?", "와. 이 컵은 얼마예요?"),
            ("teacher", "It's three dollars.", "3달러예요."),
            ("me", "I'll take it. Can I get a stamp, please?",
             "이걸로 할게요. 스탬프를 받을 수 있을까요?"),
            ("teacher", "Sure. Here is your stamp. Enjoy your visit!",
             "그럼요. 여기 스탬프요. 즐거운 관람 되세요!"),
            ("me", "Thank you! I have five stamps now.", "고맙습니다! 이제 스탬프가 5개예요."),
        ],
    },
    {
        "id": "selling",
        "title": "대륙 대표로 나라 소개하고 판매하기",
        "titleEn": "Representing & Selling",
        "emoji": "🏪",
        "tint": "green",
        "teacherLabel": "부스에 온 방문객",
        "scene": "내가 아시아 대표가 되어 명소와 음식, 상품을 소개해요.",
        "lines": [
            ("teacher", "Hello! What is your booth about?", "안녕하세요! 이 부스는 무엇을 소개하나요?"),
            ("me", "Welcome to our booth! I represent Asia.", "우리 부스에 오신 걸 환영해요! 저는 아시아 대표예요."),
            ("teacher", "Oh, nice! What is this landmark?", "오, 좋네요! 이 명소는 뭐예요?"),
            ("me", "This is a famous landmark in Korea. It is very old and beautiful.",
             "한국의 유명한 명소예요. 아주 오래되고 아름다워요."),
            ("teacher", "Wow. And what is this food?", "와. 그리고 이 음식은 뭐예요?"),
            ("me", "Our traditional cuisine is delicious. It is spicy and sweet.",
             "우리 전통 음식은 맛있어요. 맵고 달아요."),
            ("teacher", "It smells great. How much is it?", "냄새가 정말 좋네요. 얼마예요?"),
            ("me", "It's five dollars, and these goods are two dollars each.",
             "5달러예요. 그리고 이 상품들은 하나에 2달러예요."),
        ],
    },
]

VOICE_TEACHER = "en-US-AndrewNeural"
VOICE_ME = "en-US-AriaNeural"
VOICE_WORD = "en-US-JennyNeural"

RATE_WORD = "-5%"
RATE_TEACHER = "-4%"
RATE_ME = "-3%"


def build():
    data = {
        "meta": {
            "title": "찾아오는 영어마을 사전 연습",
            "subtitle": "5대양 6대륙 퍼즐 릴레이 · 세계 문화 엑스포",
        },
        "voice": {"word": VOICE_WORD, "teacher": VOICE_TEACHER, "me": VOICE_ME,
                  "rateWord": RATE_WORD, "rateTeacher": RATE_TEACHER, "rateMe": RATE_ME},
        "wordGroups": [],
        "dialogs": [],
    }

    for g in GROUPS:
        words = []
        for i, (en, ipa, ko, ex, exko) in enumerate(g["words"], start=1):
            wid = f"{g['id']}-{i:02d}"
            words.append({
                "id": wid,
                "no": i,
                "en": en,
                "ipa": ipa,
                "ko": ko,
                "ex": ex,
                "exKo": exko,
                "audio": f"assets/audio/words/{wid}.mp3",
                "exAudio": f"assets/audio/words/{wid}_ex.mp3",
            })
        data["wordGroups"].append({
            "id": g["id"], "title": g["title"], "titleEn": g["titleEn"],
            "emoji": g["emoji"], "tint": g["tint"], "tip": g["tip"], "words": words,
        })

    for d in DIALOGS:
        lines = []
        for i, (who, en, ko) in enumerate(d["lines"], start=1):
            lines.append({
                "no": i,
                "who": who,
                "en": en,
                "ko": ko,
                "audio": f"assets/audio/dialogs/{d['id']}-{i:02d}.mp3",
            })
        data["dialogs"].append({
            "id": d["id"], "title": d["title"], "titleEn": d["titleEn"],
            "emoji": d["emoji"], "tint": d["tint"], "teacherLabel": d["teacherLabel"],
            "scene": d["scene"], "lines": lines,
        })

    # 검사: 예문/대사에 한국인 인물 이름이 들어가지 않았는지
    banned = ["Jisoo", "Minji", "Jimin", "Sumin", "Jiho", "Minho", "Sujin", "Yuna", "Hyun", "Minsu"]
    texts = []
    for g in data["wordGroups"]:
        for w in g["words"]:
            texts += [w["en"], w["ex"]]
    for d in data["dialogs"]:
        for ln in d["lines"]:
            texts.append(ln["en"])
    hits = [(b, t) for t in texts for b in banned if b.lower() in t.lower()]
    if hits:
        raise SystemExit(f"인물 이름이 들어갔습니다: {hits}")

    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    with open(os.path.join(ROOT, "data", "content.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    with open(os.path.join(ROOT, "data", "content.js"), "w", encoding="utf-8") as f:
        f.write("/* 자동 생성: tools/build_content.py — 직접 고치지 말고 스크립트를 고치세요 */\n")
        f.write("window.EV_DATA = ")
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write(";\n")

    nw = sum(len(g["words"]) for g in data["wordGroups"])
    nd = sum(len(d["lines"]) for d in data["dialogs"])
    print(f"단어 {nw}개 / 대화 {len(data['dialogs'])}상황 {nd}문장 → data/content.json, data/content.js")


if __name__ == "__main__":
    build()
