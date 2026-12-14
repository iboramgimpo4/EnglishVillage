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
  - 선생님 질문에 대한 '나의 대답'은 하나만 두지 않고 골라 말할 수 있게 여러 개 둔다.

카드 그림(thumb) 표기:
  svg:world / svg:globe / svg:equator / svg:hemi:n / svg:hemi:s / svg:compass
  svg:region:Asia … / svg:sea:Pacific … / svg:band:Arctic / svg:band:Southern
  svg:arrow:n|s|e|w / svg:size:big|small / svg:far / svg:relay / svg:puzzle
  img:<이름>   → assets/img/cards/<이름>.jpg
  cur:<이름>   → 화폐 그림(원·달러·유로 …)
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ── 단어 ────────────────────────────────────────────────────────────────────
# (영어, 발음, 뜻, 예문, 예문 해석, 카드 그림)
GROUPS = [
    {
        "id": "map",
        "title": "지도와 방위",
        "titleEn": "Map & Directions",
        "emoji": "🧭",
        "tint": "blue",
        "img": "assets/img/world-map.jpg",
        "tip": "지도를 손가락으로 짚으며 북쪽·남쪽·동쪽·서쪽을 말해 보세요.",
        "words": [
            ("world map", "/wɜːrld mæp/", "세계 지도", "This is a world map.", "이건 세계 지도예요.", "svg:world"),
            ("continent", "/ˈkɑːntɪnənt/", "대륙", "Asia is a big continent.", "아시아는 큰 대륙이에요.", "svg:region:Asia"),
            ("ocean", "/ˈoʊʃn/", "대양, 바다", "The ocean is deep and blue.", "대양은 깊고 파래요.", "svg:sea:Pacific"),
            ("globe", "/ɡloʊb/", "지구본", "We have a globe in our classroom.", "우리 교실에는 지구본이 있어요.", "svg:globe"),
            ("equator", "/ɪˈkweɪtər/", "적도", "The equator goes around the middle of the map.", "적도는 지도 가운데를 가로질러요.", "svg:equator"),
            ("Northern Hemisphere", "/ˈnɔːrðərn ˈhemɪsfɪr/", "북반구", "Korea is in the Northern Hemisphere.", "한국은 북반구에 있어요.", "svg:hemi:n"),
            ("Southern Hemisphere", "/ˈsʌðərn ˈhemɪsfɪr/", "남반구", "Australia is in the Southern Hemisphere.", "호주는 남반구에 있어요.", "svg:hemi:s"),
            ("compass", "/ˈkʌmpəs/", "나침반", "A compass shows north and south.", "나침반은 북쪽과 남쪽을 알려 줘요.", "svg:compass"),
            ("north", "/nɔːrθ/", "북쪽", "North is up on the map.", "지도에서 북쪽은 위쪽이에요.", "svg:arrow:n"),
            ("south", "/saʊθ/", "남쪽", "Antarctica is in the south.", "남극은 남쪽에 있어요.", "svg:arrow:s"),
            ("east", "/iːst/", "동쪽", "The sun comes up in the east.", "해는 동쪽에서 떠요.", "svg:arrow:e"),
            ("west", "/west/", "서쪽", "The sun goes down in the west.", "해는 서쪽으로 져요.", "svg:arrow:w"),
            ("huge", "/hjuːdʒ/", "아주 큰", "Asia is huge.", "아시아는 아주 커요.", "svg:size:big"),
            ("tiny", "/ˈtaɪni/", "아주 작은", "Some countries are tiny.", "어떤 나라는 아주 작아요.", "svg:size:small"),
            ("far", "/fɑːr/", "먼", "Africa is far from Korea.", "아프리카는 한국에서 멀어요.", "svg:far"),
            ("relay race", "/ˈriːleɪ reɪs/", "이어달리기, 릴레이", "We do a puzzle relay race in class.", "우리는 수업에서 퍼즐 릴레이를 해요.", "img:relay"),
            ("puzzle", "/ˈpʌzl/", "퍼즐", "Let's put the world map puzzle together.", "세계 지도 퍼즐을 같이 맞춰 봐요.", "img:puzzle"),
        ],
    },
    {
        "id": "world",
        "title": "5대양 6대륙",
        "titleEn": "Continents & Oceans",
        "emoji": "🌏",
        "tint": "teal",
        "img": "assets/img/continents.jpg",
        "tip": "카드 그림에서 색칠된 곳이 그 대륙·대양이에요. 지도에서도 찾아보세요.",
        "words": [
            ("Asia", "/ˈeɪʒə/", "아시아", "Korea is in Asia.", "한국은 아시아에 있어요.", "svg:region:Asia"),
            ("Europe", "/ˈjʊrəp/", "유럽", "I want to visit Europe.", "나는 유럽에 가 보고 싶어요.", "svg:region:Europe"),
            ("Africa", "/ˈæfrɪkə/", "아프리카", "Africa is hot and sunny.", "아프리카는 덥고 해가 쨍쨍해요.", "svg:region:Africa"),
            ("North America", "/nɔːrθ əˈmerɪkə/", "북아메리카", "North America is a big continent.", "북아메리카는 큰 대륙이에요.", "svg:region:North America"),
            ("South America", "/saʊθ əˈmerɪkə/", "남아메리카", "South America has big forests.", "남아메리카에는 커다란 숲이 있어요.", "svg:region:South America"),
            ("Oceania", "/ˌoʊʃiˈɑːniə/", "오세아니아", "Oceania has many islands.", "오세아니아에는 섬이 많아요.", "svg:region:Oceania"),
            ("Antarctica", "/ænˈtɑːrktɪkə/", "남극", "Antarctica is very cold.", "남극은 아주 추워요.", "svg:region:Antarctica"),
            ("Pacific Ocean", "/pəˈsɪfɪk ˈoʊʃn/", "태평양", "The Pacific Ocean is the biggest ocean.", "태평양은 가장 큰 대양이에요.", "svg:sea:Pacific"),
            ("Atlantic Ocean", "/ətˈlæntɪk ˈoʊʃn/", "대서양", "The Atlantic Ocean is between America and Europe.", "대서양은 아메리카와 유럽 사이에 있어요.", "svg:sea:Atlantic"),
            ("Indian Ocean", "/ˈɪndiən ˈoʊʃn/", "인도양", "The Indian Ocean is warm.", "인도양은 따뜻해요.", "svg:sea:Indian"),
            ("Southern Ocean", "/ˈsʌðərn ˈoʊʃn/", "남빙양", "The Southern Ocean is near Antarctica.", "남빙양은 남극 근처에 있어요.", "svg:band:Southern"),
            ("Arctic Ocean", "/ˈɑːrktɪk ˈoʊʃn/", "북극해", "The Arctic Ocean is cold and icy.", "북극해는 춥고 얼음이 많아요.", "svg:band:Arctic"),
        ],
    },
    {
        "id": "landmark",
        "title": "대륙별 명소와 자연",
        "titleEn": "Landmarks & Nature",
        "emoji": "🏞️",
        "tint": "green",
        "img": "assets/img/landmarks.jpg",
        "tip": "명소가 어느 대륙에 있는지 함께 말해 보세요. 예) The Great Wall is in Asia.",
        "words": [
            ("Himalaya", "/ˌhɪməˈleɪə/", "히말라야", "The Himalaya has the highest mountains.", "히말라야에는 가장 높은 산들이 있어요.", "img:himalaya"),
            ("Great Wall", "/ɡreɪt wɔːl/", "만리장성", "The Great Wall is in Asia.", "만리장성은 아시아에 있어요.", "img:great-wall"),
            ("castle", "/ˈkæsl/", "성", "I want to see an old castle in Europe.", "나는 유럽에서 오래된 성을 보고 싶어요.", "img:castle"),
            ("Eiffel Tower", "/ˈaɪfl ˈtaʊər/", "에펠탑", "The Eiffel Tower is in Paris.", "에펠탑은 파리에 있어요.", "img:eiffel-tower"),
            ("Sahara Desert", "/səˈhɑːrə ˈdezərt/", "사하라 사막", "The Sahara Desert is in Africa.", "사하라 사막은 아프리카에 있어요.", "img:sahara-desert"),
            ("safari", "/səˈfɑːri/", "사파리", "We can see wild animals on a safari.", "사파리에서는 야생 동물을 볼 수 있어요.", "img:safari"),
            ("pyramid", "/ˈpɪrəmɪd/", "피라미드", "The pyramids are in Egypt.", "피라미드는 이집트에 있어요.", "img:pyramid"),
            ("Grand Canyon", "/ɡrænd ˈkænjən/", "그랜드 캐니언", "The Grand Canyon is a huge canyon.", "그랜드 캐니언은 아주 큰 협곡이에요.", "img:grand-canyon"),
            ("Statue of Liberty", "/ˈstætʃuː əv ˈlɪbərti/", "자유의 여신상", "The Statue of Liberty is in New York.", "자유의 여신상은 뉴욕에 있어요.", "img:statue-of-liberty"),
            ("Amazon rainforest", "/ˈæməzɑːn ˈreɪnfɔːrɪst/", "아마존 열대우림", "The Amazon rainforest is in South America.", "아마존 열대우림은 남아메리카에 있어요.", "img:amazon-rainforest"),
            ("coral reef", "/ˈkɔːrəl riːf/", "산호초", "The coral reef is full of colorful fish.", "산호초에는 알록달록한 물고기가 가득해요.", "img:coral-reef"),
            ("kangaroo", "/ˌkæŋɡəˈruː/", "캥거루", "A kangaroo lives in Australia.", "캥거루는 호주에 살아요.", "img:kangaroo"),
            ("Sydney Opera House", "/ˈsɪdni ˈɑːprə haʊs/", "시드니 오페라 하우스", "The Sydney Opera House is near the sea.", "시드니 오페라 하우스는 바다 가까이에 있어요.", "img:sydney-opera-house"),
            ("iceberg", "/ˈaɪsbɜːrɡ/", "빙산", "An iceberg floats in the cold sea.", "빙산은 차가운 바다에 떠 있어요.", "img:iceberg"),
            ("penguin", "/ˈpeŋɡwɪn/", "펭귄", "Penguins live in Antarctica.", "펭귄은 남극에 살아요.", "img:penguin"),
        ],
    },
    {
        "id": "money",
        "title": "세계 화폐와 환전",
        "titleEn": "Currency & Exchange",
        "emoji": "💱",
        "tint": "amber",
        "img": "assets/img/currency.jpg",
        "tip": "화폐 이름을 말할 때 손가락으로 숫자를 함께 그려 보세요.",
        "words": [
            ("currency", "/ˈkɜːrənsi/", "화폐, 통화", "What currency do you use?", "어떤 화폐를 쓰나요?", "cur:currency"),
            ("exchange", "/ɪksˈtʃeɪndʒ/", "환전하다, 바꾸다", "I want to exchange money.", "저는 환전하고 싶어요.", "cur:exchange"),
            ("exchange rate", "/ɪksˈtʃeɪndʒ reɪt/", "환율", "What is the exchange rate today?", "오늘 환율은 얼마예요?", "cur:rate"),
            ("won", "/wʌn/", "원 (₩)", "This is ten thousand won.", "이건 1만 원이에요.", "cur:won"),
            ("dollar", "/ˈdɑːlər/", "달러 ($)", "It is five dollars.", "그건 5달러예요.", "cur:dollar"),
            ("euro", "/ˈjʊroʊ/", "유로 (€)", "Can I pay in euros?", "유로로 내도 되나요?", "cur:euro"),
            ("pound", "/paʊnd/", "파운드 (£)", "The British pound is strong.", "영국 파운드는 강해요.", "cur:pound"),
            ("yen", "/jen/", "엔 (¥)", "Japan uses the yen.", "일본은 엔을 써요.", "cur:yen"),
            ("yuan", "/juˈɑːn/", "위안 (¥)", "China uses the yuan.", "중국은 위안을 써요.", "cur:yuan"),
            ("rupee", "/ˈruːpiː/", "루피 (₹)", "India uses the rupee.", "인도는 루피를 써요.", "cur:rupee"),
            ("change", "/tʃeɪndʒ/", "거스름돈", "Here is your change.", "여기 거스름돈이에요.", "cur:change"),
        ],
    },
    {
        "id": "expo",
        "title": "세계 문화 엑스포",
        "titleEn": "World Culture Expo",
        "emoji": "🎪",
        "tint": "pink",
        "img": "assets/img/expo.jpg",
        "tip": "부스에서 쓸 말은 크게, 웃으면서 말해 보세요.",
        "words": [
            ("expo", "/ˈekspoʊ/", "엑스포, 박람회", "Welcome to the world expo!", "세계 엑스포에 오신 걸 환영해요!", "img:expo"),
            ("booth", "/buːð/", "부스, 창구", "This is the Africa booth.", "여기는 아프리카 부스예요.", "img:booth"),
            ("visitor", "/ˈvɪzɪtər/", "방문객, 관람객", "The visitor is from Korea.", "그 방문객은 한국에서 왔어요.", "img:visitor"),
            ("stamp", "/stæmp/", "스탬프, 도장", "Can I get a stamp?", "스탬프를 받을 수 있을까요?", "img:stamp"),
            ("passport", "/ˈpæspɔːrt/", "여권", "My passport is full of stamps.", "내 여권은 스탬프로 가득해요.", "img:passport"),
            ("poster", "/ˈpoʊstər/", "포스터", "We made a poster about Asia.", "우리는 아시아에 대한 포스터를 만들었어요.", "img:poster"),
            ("landmark", "/ˈlændmɑːrk/", "명소, 랜드마크", "This is a famous landmark.", "이건 유명한 명소예요.", "img:landmark"),
            ("cuisine", "/kwɪˈziːn/", "음식, 요리", "Our cuisine is very special.", "우리 음식은 아주 특별해요.", "img:cuisine"),
            ("goods", "/ɡʊdz/", "상품, 물건", "These goods are for sale.", "이 상품들은 판매 중이에요.", "img:goods"),
            ("culture", "/ˈkʌltʃər/", "문화", "Every country has its own culture.", "모든 나라에는 그 나라만의 문화가 있어요.", "img:culture"),
            ("traditional", "/trəˈdɪʃənl/", "전통적인", "This is traditional food.", "이건 전통 음식이에요.", "img:traditional"),
            ("representative", "/ˌreprɪˈzentətɪv/", "대표", "I am the representative of Asia.", "저는 아시아 대표예요.", "img:representative"),
            ("flag", "/flæɡ/", "국기", "This is the flag of Brazil.", "이건 브라질 국기예요.", "img:flag"),
            ("souvenir", "/ˌsuːvəˈnɪr/", "기념품", "I bought a small souvenir.", "나는 작은 기념품을 샀어요.", "img:souvenir"),
        ],
    },
]

# ── 세계 지도 핀 ────────────────────────────────────────────────────────────
# id = 단어 카드 id, lon/lat = 핀 위치, lx/ly = 라벨 위치(비우면 lon/lat 그대로),
# anchor: 라벨을 핀 기준으로 어느 쪽에 붙일지
PINS = [
    # 대륙 (lx·ly = 지도 위 이름표 위치 %, 지도 왼쪽 위가 0,0)
    {"id": "world-04", "en": "North America", "ko": "북아메리카", "kind": "continent",
     "lon": -100, "lat": 45, "lx": 19, "ly": 22},
    {"id": "world-05", "en": "South America", "ko": "남아메리카", "kind": "continent",
     "lon": -60, "lat": -20, "lx": 32.5, "ly": 63},
    {"id": "world-02", "en": "Europe", "ko": "유럽", "kind": "continent",
     "lon": 15, "lat": 50, "lx": 53, "ly": 12},
    {"id": "world-03", "en": "Africa", "ko": "아프리카", "kind": "continent",
     "lon": 20, "lat": 3, "lx": 55, "ly": 45},
    {"id": "world-01", "en": "Asia", "ko": "아시아", "kind": "continent",
     "lon": 95, "lat": 45, "lx": 75.5, "ly": 25},
    {"id": "world-06", "en": "Oceania", "ko": "오세아니아", "kind": "continent",
     "lon": 134, "lat": -25, "lx": 84, "ly": 59},
    {"id": "world-07", "en": "Antarctica", "ko": "남극", "kind": "continent",
     "lon": 30, "lat": -80, "lx": 54, "ly": 92},
    # 대양
    {"id": "world-12", "en": "Arctic Ocean", "ko": "북극해", "kind": "ocean",
     "lon": -25, "lat": 80, "lx": 30, "ly": 6},
    {"id": "world-08", "en": "Pacific Ocean", "ko": "태평양", "kind": "ocean",
     "lon": -140, "lat": 5, "lx": 8.5, "ly": 38},
    {"id": "world-08b", "en": "Pacific Ocean", "ko": "태평양", "kind": "ocean", "word": "world-08",
     "lon": 172, "lat": 6, "lx": 97, "ly": 38},
    {"id": "world-09", "en": "Atlantic Ocean", "ko": "대서양", "kind": "ocean",
     "lon": -32, "lat": 26, "lx": 40.5, "ly": 31},
    {"id": "world-10", "en": "Indian Ocean", "ko": "인도양", "kind": "ocean",
     "lon": 78, "lat": -26, "lx": 63, "ly": 72},
    {"id": "world-11", "en": "Southern Ocean", "ko": "남빙양", "kind": "ocean",
     "lon": 92, "lat": -58, "lx": 70, "ly": 84},
    # 적도(지도 가운데 점선)
    {"id": "map-05", "en": "Equator", "ko": "적도", "kind": "line",
     "lon": 150, "lat": 0, "lx": 98, "ly": 50},
]

# ── 상황별 대화 ──────────────────────────────────────────────────────────────
# (화자, 영어, 한국어)  화자: "teacher" = 원어민 선생님, "me" = 나
# answers 를 넣은 줄은 '골라 말하는 대답'이 된다(첫 번째가 기본).
DIALOGS = [
    {
        "id": "globe",
        "title": "5대양 6대륙 & 가보고 싶은 곳",
        "titleEn": "Around the Globe",
        "emoji": "🌏",
        "tint": "blue",
        "teacherLabel": "원어민 선생님",
        "scene": "세계 지도를 보며 대륙과 대양을 이야기하고, 가 보고 싶은 곳을 골라 말해요.",
        "lines": [
            ("teacher", "Hi! Let's look at the world map together. Which continent is Korea in?",
             "안녕! 같이 세계 지도를 보자. 한국은 어느 대륙에 있을까?"),
            ("me", "Korea is in Asia. Asia is a huge continent.",
             "한국은 아시아에 있어요. 아시아는 아주 큰 대륙이에요."),
            ("teacher", "That's right! Can you find the Pacific Ocean on the map?",
             "맞아! 지도에서 태평양을 찾을 수 있겠니?"),
            ("me", "Yes, it is next to Asia. It is the biggest ocean.",
             "네, 아시아 옆에 있어요. 가장 큰 대양이에요."),
            ("teacher", "Good job! Where do you want to visit?",
             "잘했어! 그럼 어디에 가 보고 싶어?"),
            ("me", None, None, [
                ("🏰", "Europe", "I want to visit Europe to see old castles.", "나는 오래된 성을 보러 유럽에 가고 싶어요."),
                ("🦁", "Africa", "I want to visit Africa to see wild animals on a safari.", "나는 사파리에서 야생 동물을 보러 아프리카에 가고 싶어요."),
                ("🌴", "South America", "I want to visit South America to explore the Amazon rainforest.", "나는 아마존 열대우림을 탐험하러 남아메리카에 가고 싶어요."),
                ("🦘", "Oceania", "I want to visit Oceania to see cute kangaroos.", "나는 귀여운 캥거루를 보러 오세아니아에 가고 싶어요."),
                ("🏜️", "North America", "I want to visit North America to see the Grand Canyon.", "나는 그랜드 캐니언을 보러 북아메리카에 가고 싶어요."),
                ("🏯", "Asia", "I want to visit Asia to see the Great Wall.", "나는 만리장성을 보러 아시아에 가고 싶어요."),
                ("🐧", "Antarctica", "I want to visit Antarctica to see penguins and icebergs.", "나는 펭귄과 빙산을 보러 남극에 가고 싶어요."),
                ("🌊", "Pacific Ocean", "I like the Pacific Ocean because it has many beautiful islands.", "나는 아름다운 섬이 많은 태평양이 좋아요."),
            ]),
            ("teacher", "That sounds great! How do you want to go there?",
             "정말 좋겠다! 거기에는 어떻게 가고 싶어?"),
            ("me", None, None, [
                ("✈️", "Plane", "I want to go by plane because it is fast.", "빠르니까 비행기를 타고 가고 싶어요."),
                ("🚢", "Ship", "I want to go by ship so I can see the ocean.", "바다를 볼 수 있게 배를 타고 가고 싶어요."),
                ("🚆", "Train", "I want to go by train and look out the window.", "기차를 타고 창밖을 보고 싶어요."),
            ]),
            ("teacher", "Great! Let's find it on the map and say hello to our friends there.",
             "좋아! 지도에서 찾아보고, 그곳 친구들에게 인사해 보자."),
        ],
    },
    {
        "id": "money",
        "title": "환전소에서 환전하기",
        "titleEn": "At the Money Exchange",
        "emoji": "💱",
        "tint": "amber",
        "teacherLabel": "환전소 선생님",
        "scene": "1만 원을 달러로 바꾸고 거스름돈을 받아요.",
        "lines": [
            ("teacher", "Hello! How can I help you?", "안녕하세요! 무엇을 도와 드릴까요?"),
            ("me", "I'd like to exchange ten thousand won into dollars.",
             "1만 원을 달러로 바꾸고 싶어요."),
            ("teacher", "Sure. Today's exchange rate is one thousand three hundred won for one dollar.",
             "네. 오늘 환율은 1달러에 1,300원이에요."),
            ("me", "Okay. How much will I get in dollars?", "네. 그러면 달러로 얼마를 받게 되나요?"),
            ("teacher", "You will get about seven dollars and seventy cents. Here you are.",
             "약 7달러 70센트를 받으시게 돼요. 여기 있습니다."),
            ("me", "Thank you. Here is your change.", "고맙습니다. 여기 거스름돈이에요."),
            ("teacher", "Thank you very much. Enjoy your trip!", "정말 고맙습니다. 즐거운 여행 되세요!"),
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
            ("me", "Our traditional cuisine is very special. It is spicy and sweet.",
             "우리 전통 음식은 아주 특별해요. 맵고 달아요."),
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
        "mapPins": [],
        "dialogs": [],
    }

    for g in GROUPS:
        words = []
        for i, (en, ipa, ko, ex, exko, thumb) in enumerate(g["words"], start=1):
            wid = f"{g['id']}-{i:02d}"
            words.append({
                "id": wid,
                "no": i,
                "en": en,
                "ipa": ipa,
                "ko": ko,
                "ex": ex,
                "exKo": exko,
                "thumb": thumb,
                "audio": f"assets/audio/words/{wid}.mp3",
                "exAudio": f"assets/audio/words/{wid}_ex.mp3",
            })
        data["wordGroups"].append({
            "id": g["id"], "title": g["title"], "titleEn": g["titleEn"], "emoji": g["emoji"],
            "tint": g["tint"], "img": g["img"], "tip": g["tip"], "words": words,
        })

    # 지도 핀: id 로 단어 카드를 찾아 붙인다(카드와 이름이 어긋나면 바로 실패)
    ids = {w["id"]: w for g in data["wordGroups"] for w in g["words"]}
    for p in PINS:
        target = p.get("word", p["id"])
        if target not in ids:
            raise SystemExit(f"지도 핀의 단어 카드가 없습니다: {p['en']} → {target}")
        if ids[target]["en"].lower() != p["en"].lower():
            raise SystemExit(f"지도 핀 이름 불일치: {p['en']} ≠ {ids[target]['en']} ({target})")
        data["mapPins"].append({
            "id": p["id"], "word": target, "en": p["en"], "ko": p["ko"], "kind": p["kind"],
            "lon": p["lon"], "lat": p["lat"],
            "lx": p.get("lx", p["lon"]), "ly": p.get("ly", p["lat"]),
        })

    for d in DIALOGS:
        lines = []
        for i, item in enumerate(d["lines"], start=1):
            who, en, ko = item[0], item[1], item[2]
            line = {"no": i, "who": who}
            if len(item) > 3 and item[3]:
                answers = []
                for j, (emoji, label, aen, ako) in enumerate(item[3], start=1):
                    answers.append({
                        "no": j, "emoji": emoji, "label": label, "en": aen, "ko": ako,
                        "audio": f"assets/audio/answers/{d['id']}-{i:02d}-{j}.mp3",
                    })
                line.update({
                    "choice": True,
                    "en": answers[0]["en"], "ko": answers[0]["ko"], "audio": answers[0]["audio"],
                    "answers": answers,
                })
            else:
                line.update({"en": en, "ko": ko,
                             "audio": f"assets/audio/dialogs/{d['id']}-{i:02d}.mp3"})
            lines.append(line)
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
            for a in ln.get("answers", []):
                texts.append(a["en"])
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
    na = sum(len(ln.get("answers", [])) for d in data["dialogs"] for ln in d["lines"])
    print(f"단어 {nw}개 / 대화 {len(data['dialogs'])}상황 {nd}문장 (골라 말하는 대답 {na}개) "
          f"/ 지도 핀 {len(data['mapPins'])}개 → data/content.json, data/content.js")


if __name__ == "__main__":
    build()
