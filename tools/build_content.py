#!/usr/bin/env python3
"""영어마을 사전 연습 페이지의 학습 내용을 만든다 (AROUND THE GLOBE · 2027 사전학습자료 9쪽 반영).

이 파일이 유일한 원본이다. 단어·대화·나라·문화를 고치면 이 스크립트를 다시 돌리고
(tools/gen_audio.py 로 새 음원을 만든 뒤) 푸시하면 된다.

출력:
  data/content.json   (음원 생성 스크립트가 읽는 원본)
  data/content.js     (브라우저가 바로 읽는 window.EV_DATA — file:// 에서도 동작)

규칙(사용자 취향):
  - 특정 한국인 인물 이름을 예문에 넣지 않는다. 누구나 자기 문장처럼 말할 수 있게.
  - 대화는 원어민 선생님(teacher)과 나(me) 두 화자.
  - 선생님 질문에 대한 '나의 대답'은 하나만 두지 않고 골라 말할 수 있게 여러 개 둔다.
  - 화면에 보이는 기호(£, =)는 소리로 읽을 때 헷갈리지 않게 say 로 따로 적어 둔다.

카드 그림(thumb) 표기:
  svg:world / svg:globe / svg:equator / svg:hemi:n / svg:hemi:s / svg:compass
  svg:region:Asia … / svg:sea:Pacific … / svg:band:Arctic / svg:band:Southern
  svg:arrow:n|s|e|w
  svg:pos:near|far|huge|small|below|above|next|between|in
  svg:place:bank|atm|safe|piggy|wallet|card|exchange|rate
  svg:icon:country|capital|language
  svg:relay / svg:puzzle
  img:<이름>   → assets/img/cards/<이름>.jpg
  cur:<이름>   → 화폐 그림(원·달러·유로·파운드 …)
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ── 단어 ────────────────────────────────────────────────────────────────────
# (영어, 발음, 뜻, 예문, 예문 해석, 카드 그림[, {"say":…, "exSay":…}])
GROUPS = [
    {
        "id": "bills",
        "title": "Bills and Coins · 세계의 지폐와 동전",
        "titleEn": "Section 1 · Currency of the World",
        "emoji": "💵",
        "tint": "amber",
        "img": "assets/img/currency.jpg",
        "tip": "지폐와 동전을 누르면 영어로 읽어 줘요. 100 cents = 1 dollar!",
        "words": [
            ("currency", "/ˈkɜːrənsi/", "화폐, 통화", "What currency do you use?", "어떤 화폐를 쓰나요?", "cur:currency"),
            ("symbol", "/ˈsɪmbl/", "기호", "£ is the pound symbol.", "£는 파운드 기호예요.", "cur:symbol",
             {"exSay": "The pound sign is the pound symbol."}),
            ("bill", "/bɪl/", "지폐", "This is a ten-dollar bill.", "이건 10달러 지폐예요.", "cur:bill"),
            ("banknote", "/ˈbæŋknoʊt/", "지폐, 은행권", "A banknote is paper money.", "지폐는 종이로 만든 돈이에요.", "cur:banknote"),
            ("coin", "/kɔɪn/", "동전", "This coin is one euro.", "이 동전은 1유로예요.", "cur:coin"),
            ("cent", "/sent/", "센트", "100 cents = 1 US dollar.", "100센트는 1달러예요.", "cur:cent",
             {"exSay": "One hundred cents equals one US dollar."}),
            ("penny", "/ˈpeni/", "1센트 동전", "One cent is a penny.", "1센트는 페니라고 해요.", "cur:penny"),
            ("dollar", "/ˈdɑːlər/", "달러 ($)", "It's five dollars.", "5달러예요.", "cur:dollar"),
            ("won", "/wʌn/", "원 (₩)", "This is ten thousand won.", "이건 1만 원이에요.", "cur:won"),
            ("euro", "/ˈjʊroʊ/", "유로 (€)", "Can I pay in euros?", "유로로 내도 되나요?", "cur:euro"),
            ("change", "/tʃeɪndʒ/", "거스름돈", "Here is your change.", "여기 거스름돈이에요.", "cur:change"),
        ],
    },
    {
        "id": "exchange",
        "title": "At the Exchange Counter · 환전소에서",
        "titleEn": "Section 1 · Currency of the World",
        "emoji": "🏦",
        "tint": "blue",
        "img": "assets/img/exchange.jpg",
        "tip": "환전소에서 쓸 단어를 익히고, 아래 대화로 환율을 물어보세요.",
        "words": [
            ("bank", "/bæŋk/", "은행", "I go to the bank to change money.", "환전하러 은행에 가요.", "svg:place:bank"),
            ("ATM", "/ˌeɪ tiː ˈem/", "현금자동입출금기", "You can get cash from an ATM.", "ATM에서 현금을 뽑을 수 있어요.", "svg:place:atm",
             {"say": "A T M"}),
            ("safe", "/seɪf/", "금고", "The money is in the safe.", "돈은 금고 안에 있어요.", "svg:place:safe"),
            ("piggy bank", "/ˈpɪɡi bæŋk/", "저금통", "I save coins in my piggy bank.", "나는 저금통에 동전을 모아요.", "svg:place:piggy"),
            ("wallet", "/ˈwɑːlɪt/", "지갑", "My wallet is full of coins.", "내 지갑에는 동전이 가득해요.", "svg:place:wallet"),
            ("credit card", "/ˈkredɪt kɑːrd/", "신용카드", "Can I pay by credit card?", "신용카드로 낼 수 있나요?", "svg:place:card"),
            ("currency exchange", "/ˈkɜːrənsi ɪksˈtʃeɪndʒ/", "환전, 환전소", "Let's go to the currency exchange.", "환전소에 가 봐요.", "svg:place:exchange"),
            ("exchange rate", "/ɪksˈtʃeɪndʒ reɪt/", "환율", "What's the exchange rate today?", "오늘 환율은 어떻게 되나요?", "svg:place:rate"),
        ],
    },
    {
        "id": "moremoney",
        "title": "Money in 10 More Countries · 10개국의 화폐",
        "titleEn": "Section 1 · Learn More",
        "emoji": "🌐",
        "tint": "teal",
        "img": "assets/img/moremoney.jpg",
        "tip": "나라와 화폐를 짝지어 말해 보세요. 화폐 이름을 소리 내어 읽어 보세요.",
        "words": [
            ("pound sterling", "/ˈpaʊnd ˈstɜːrlɪŋ/", "영국 파운드 (GBP £)", "£ is the pound symbol. It's five pounds.", "£는 파운드 기호예요. 5파운드예요.", "cur:gbp",
             {"exSay": "The pound sign is the pound symbol. It's five pounds."}),
            ("Japanese yen", "/ˌdʒæpəˈniːz jen/", "일본 엔 (JPY ¥)", "What currency do people use in Japan? They use the yen.", "일본에서는 어떤 화폐를 써요? 엔화를 써요.", "cur:jpy"),
            ("Canadian dollar", "/kəˈneɪdiən ˈdɑːlər/", "캐나다 달러 (CAD $)", "Canada uses the Canadian dollar.", "캐나다는 캐나다 달러를 써요.", "cur:cad"),
            ("Australian dollar", "/ɔːˈstreɪliən ˈdɑːlər/", "호주 달러 (AUD $)", "Australia uses the Australian dollar.", "호주는 호주 달러를 써요.", "cur:aud"),
            ("Chinese yuan (renminbi)", "/ˌtʃaɪˈniːz juˈɑːn/", "중국 위안 (CNY ¥)", "China uses the Chinese yuan, or renminbi.", "중국은 위안(런민비)을 써요.", "cur:cny",
             {"say": "Chinese yuan, renminbi"}),
            ("Indian rupee", "/ˈɪndiən ˈruːpiː/", "인도 루피 (INR ₹)", "India uses the Indian rupee.", "인도는 인도 루피를 써요.", "cur:inr"),
            ("Swiss franc", "/swɪs fræŋk/", "스위스 프랑 (CHF)", "Switzerland uses the Swiss franc.", "스위스는 스위스 프랑을 써요.", "cur:chf"),
            ("Mexican peso", "/ˈmeksɪkən ˈpeɪsoʊ/", "멕시코 페소 (MXN $)", "Mexico uses the Mexican peso.", "멕시코는 멕시코 페소를 써요.", "cur:mxn"),
            ("Brazilian real", "/brəˈzɪliən reɪˈɑːl/", "브라질 레알 (BRL R$)", "Brazil uses the Brazilian real.", "브라질은 브라질 레알을 써요.", "cur:brl"),
            ("Kenyan shilling", "/ˈkenjən ˈʃɪlɪŋ/", "케냐 실링 (KSh)", "Kenya uses the Kenyan shilling.", "케냐는 케냐 실링을 써요.", "cur:kes"),
        ],
    },
    {
        "id": "map",
        "title": "지도에서 찾기",
        "titleEn": "Section 2 · Find It on the Map",
        "emoji": "🧭",
        "tint": "blue",
        "img": "assets/img/world-map.jpg",
        "tip": "지도를 손가락으로 짚으며 대륙과 대양의 이름을 말해 보세요.",
        "words": [
            ("world map", "/wɜːrld mæp/", "세계 지도", "This is a world map.", "이건 세계 지도예요.", "svg:world"),
            ("continent", "/ˈkɑːntɪnənt/", "대륙", "Asia is a big continent.", "아시아는 큰 대륙이에요.", "svg:region:Asia"),
            ("ocean", "/ˈoʊʃn/", "대양, 바다", "The ocean is deep and blue.", "대양은 깊고 파래요.", "svg:sea:Pacific"),
            ("globe", "/ɡloʊb/", "지구본", "We have a globe in our classroom.", "우리 교실에는 지구본이 있어요.", "svg:globe"),
            ("equator", "/ɪˈkweɪtər/", "적도", "The equator goes around the middle of the map.", "적도는 지도 가운데를 가로질러요.", "svg:equator"),
            ("Northern Hemisphere", "/ˈnɔːrðərn ˈhemɪsfɪr/", "북반구", "Korea is in the Northern Hemisphere.", "한국은 북반구에 있어요.", "svg:hemi:n"),
            ("Southern Hemisphere", "/ˈsʌðərn ˈhemɪsfɪr/", "남반구", "Australia is in the Southern Hemisphere.", "호주는 남반구에 있어요.", "svg:hemi:s"),
            ("compass", "/ˈkʌmpəs/", "나침반", "A compass shows north and south.", "나침반은 북쪽과 남쪽을 알려 줘요.", "svg:compass"),
            ("relay race", "/ˈriːleɪ reɪs/", "이어달리기, 릴레이", "We do a puzzle relay race in class.", "우리는 수업에서 퍼즐 릴레이를 해요.", "img:relay"),
            ("puzzle", "/ˈpʌzl/", "퍼즐", "Let's put the world map puzzle together.", "세계 지도 퍼즐을 같이 맞춰 봐요.", "img:puzzle"),
        ],
    },
    {
        "id": "world",
        "title": "7 Continents & 5 Oceans · 7대륙 5대양",
        "titleEn": "Section 2 · Continents and Oceans",
        "emoji": "🌏",
        "tint": "teal",
        "img": "assets/img/continents.jpg",
        "tip": "대륙 7개와 대양 5개를 지도에서 찾아 이름을 말해 보세요.",
        "words": [
            ("Asia", "/ˈeɪʒə/", "아시아", "Korea is in Asia.", "한국은 아시아에 있어요.", "svg:region:Asia"),
            ("Europe", "/ˈjʊrəp/", "유럽", "I want to visit Europe.", "나는 유럽에 가 보고 싶어요.", "svg:region:Europe"),
            ("Africa", "/ˈæfrɪkə/", "아프리카", "Africa is hot and sunny.", "아프리카는 덥고 해가 쨍쨍해요.", "svg:region:Africa"),
            ("North America", "/nɔːrθ əˈmerɪkə/", "북아메리카", "North America is a big continent.", "북아메리카는 큰 대륙이에요.", "svg:region:North America"),
            ("South America", "/saʊθ əˈmerɪkə/", "남아메리카", "South America has big forests.", "남아메리카에는 커다란 숲이 있어요.", "svg:region:South America"),
            ("Australia", "/ɔːˈstreɪliə/", "오스트레일리아 (오세아니아)", "Australia is a continent and a country.", "오스트레일리아는 대륙이자 나라예요.", "svg:region:Australia"),
            ("Antarctica", "/ænˈtɑːrktɪkə/", "남극", "Antarctica is very cold.", "남극은 아주 추워요.", "svg:region:Antarctica"),
            ("Pacific Ocean", "/pəˈsɪfɪk ˈoʊʃn/", "태평양", "The Pacific Ocean is the biggest ocean.", "태평양은 가장 큰 대양이에요.", "svg:sea:Pacific"),
            ("Atlantic Ocean", "/ətˈlæntɪk ˈoʊʃn/", "대서양", "The Atlantic Ocean is between America and Europe.", "대서양은 아메리카와 유럽 사이에 있어요.", "svg:sea:Atlantic"),
            ("Indian Ocean", "/ˈɪndiən ˈoʊʃn/", "인도양", "The Indian Ocean is warm.", "인도양은 따뜻해요.", "svg:sea:Indian"),
            ("Southern Ocean", "/ˈsʌðərn ˈoʊʃn/", "남극해", "The Southern Ocean is near Antarctica.", "남극해는 남극 근처에 있어요.", "svg:band:Southern"),
            ("Arctic Ocean", "/ˈɑːrktɪk ˈoʊʃn/", "북극해", "The Arctic Ocean is north of Asia.", "북극해는 아시아의 북쪽에 있어요.", "svg:band:Arctic"),
        ],
    },
    {
        "id": "where",
        "title": "Where Is It? · 방위와 위치",
        "titleEn": "Section 2 · Where Is It?",
        "emoji": "📍",
        "tint": "green",
        "img": "assets/img/where.jpg",
        "tip": "그림 속 주황색 점과 파란색 사각형을 보며 위치를 말해 보세요.",
        "words": [
            ("north", "/nɔːrθ/", "북쪽", "The Arctic Ocean is north of Asia.", "북극해는 아시아의 북쪽에 있어요.", "svg:arrow:n"),
            ("south", "/saʊθ/", "남쪽", "Antarctica is in the south.", "남극은 남쪽에 있어요.", "svg:arrow:s"),
            ("east", "/iːst/", "동쪽", "The sun comes up in the east.", "해는 동쪽에서 떠요.", "svg:arrow:e"),
            ("west", "/west/", "서쪽", "The sun goes down in the west.", "해는 서쪽으로 져요.", "svg:arrow:w"),
            ("near", "/nɪr/", "가까이", "The orange dot is near the blue square.", "주황색 점은 파란색 사각형 가까이에 있어요.", "svg:pos:near"),
            ("far from", "/fɑːr frʌm/", "~에서 멀리", "The orange dot is far from the blue square.", "주황색 점은 파란색 사각형에서 멀리 있어요.", "svg:pos:far"),
            ("huge", "/hjuːdʒ/", "아주 큰", "The orange circle is huge.", "주황색 원은 아주 커요.", "svg:pos:huge"),
            ("small", "/smɔːl/", "작은", "The orange dot is small.", "주황색 점은 작아요.", "svg:pos:small"),
            ("below", "/bɪˈloʊ/", "~의 아래에", "The orange dot is below the blue square.", "주황색 점은 파란색 사각형 아래에 있어요.", "svg:pos:below"),
            ("right above", "/raɪt əˈbʌv/", "~의 바로 위에", "The orange dot is right above the blue square.", "주황색 점은 파란색 사각형 바로 위에 있어요.", "svg:pos:above"),
            ("next to", "/ˈnekst tuː/", "~의 옆에", "The orange dot is next to the blue square.", "주황색 점은 파란색 사각형 옆에 있어요.", "svg:pos:next"),
            ("between", "/bɪˈtwiːn/", "~의 사이에", "The orange dot is between the blue squares.", "주황색 점은 파란색 사각형들 사이에 있어요.", "svg:pos:between"),
            ("in", "/ɪn/", "~의 안에", "The orange dot is in the blue square.", "주황색 점은 파란색 사각형 안에 있어요.", "svg:pos:in"),
        ],
    },
    {
        "id": "country",
        "title": "Where Are You From? · 나라·수도·언어",
        "titleEn": "Section 3 · Countries, Capitals and Languages",
        "emoji": "🌍",
        "tint": "pink",
        "img": "assets/img/country.jpg",
        "tip": "country · capital · language 세 단어를 익히고, 아래 나라 카드에서 수도와 언어를 말해 보세요.",
        "words": [
            ("country", "/ˈkʌntri/", "나라, 국가", "South Korea is a country.", "한국은 나라예요.", "svg:icon:country"),
            ("capital", "/ˈkæpɪtl/", "수도", "Seoul is the capital of South Korea.", "서울은 한국의 수도예요.", "svg:icon:capital"),
            ("language", "/ˈlæŋɡwɪdʒ/", "언어, 말", "People speak Korean in South Korea.", "한국에서는 한국어를 써요.", "svg:icon:language"),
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

# ── 1/9 Bills and Coins ─────────────────────────────────────────────────────
BILLS = {
    "title": "Bills and Coins",
    "titleKo": "세계의 지폐와 동전",
    "titleEn": "Section 1 · Currency of the World",
    "emoji": "💵",
    "tint": "amber",
    "tip": "지폐와 동전을 누르면 영어로 읽어 줘요. 100 cents = 1 dollar!",
    "note": {"en": "The pictures show practice money.", "ko": "그림은 연습용 화폐예요."},
    "groups": [
        {
            "id": "usd", "name": "US dollar", "ko": "미국 달러", "symbol": "$", "flag": "US",
            "bills": [
                ("1 dollar", "1달러", "1", "blue"),
                ("5 dollars", "5달러", "5", "violet"),
                ("10 dollars", "10달러", "10", "amber"),
                ("100 dollars", "100달러", "100", "sky"),
            ],
            "coins": [
                ("1 cent (a penny)", "1센트 (페니)", "1", "copper"),
                ("50 cents", "50센트", "50", "silver"),
            ],
        },
        {
            "id": "krw", "name": "Korean won", "ko": "한국 원화", "symbol": "₩", "flag": "KR",
            "bills": [
                ("1,000 won", "1,000원", "1000", "blue"),
                ("5,000 won", "5,000원", "5000", "red"),
                ("10,000 won", "10,000원", "10000", "green"),
                ("50,000 won", "50,000원", "50000", "gold"),
            ],
            "coins": [
                ("100 won", "100원", "100", "silver"),
                ("500 won", "500원", "500", "brass"),
            ],
        },
        {
            "id": "eur", "name": "Euro", "ko": "유로", "symbol": "€", "flag": "EU",
            "bills": [
                ("5 euros", "5유로", "5", "gray"),
                ("10 euros", "10유로", "10", "red"),
                ("20 euros", "20유로", "20", "blue"),
                ("50 euros", "50유로", "50", "orange"),
            ],
            "coins": [
                ("1 euro", "1유로", "1", "gold"),
                ("2 euros", "2유로", "2", "gold"),
            ],
        },
    ],
    "facts": [
        ("100 cents = 1 US dollar.", "100센트는 1달러예요.", "One hundred cents equals one US dollar."),
        ("100 cents = 1 euro.", "100센트는 1유로예요.", "One hundred cents equals one euro."),
    ],
}

# ── 6/9 Where Are You From? ─────────────────────────────────────────────────
COUNTRIES = {
    "title": "Where Are You From?",
    "titleKo": "어느 나라에서 왔어요?",
    "titleEn": "Section 3 · Countries, Capitals and Languages",
    "emoji": "🌍",
    "tint": "pink",
    "img": "assets/img/country.jpg",
    "tip": "나라 카드를 누르면 나라 이름·수도·언어를 차례로 들을 수 있어요.",
    "words": ["country", "capital", "language"],
    "ask": {
        "q": "What's the capital of Peru?", "qKo": "페루의 수도는 어디예요?",
        "a": "It's Lima.", "aKo": "리마예요.",
    },
    "items": [
        {"id": "kr", "continent": "Asia", "continentKo": "아시아", "country": "South Korea", "countryKo": "대한민국",
         "capital": "Seoul", "capitalKo": "서울", "language": "Korean", "languageKo": "한국어", "flag": "KR",
         "img": "assets/img/culture/han-river.jpg"},
        {"id": "fr", "continent": "Europe", "continentKo": "유럽", "country": "France", "countryKo": "프랑스",
         "capital": "Paris", "capitalKo": "파리", "language": "French", "languageKo": "프랑스어", "flag": "FR",
         "img": "assets/img/cards/eiffel-tower.jpg"},
        {"id": "gb", "continent": "Europe", "continentKo": "유럽", "country": "United Kingdom", "countryKo": "영국",
         "capital": "London", "capitalKo": "런던", "language": "English", "languageKo": "영어", "flag": "GB",
         "img": "assets/img/culture/big-ben.jpg"},
        {"id": "eg", "continent": "Africa", "continentKo": "아프리카", "country": "Egypt", "countryKo": "이집트",
         "capital": "Cairo", "capitalKo": "카이로", "language": "Arabic", "languageKo": "아랍어", "flag": "EG",
         "img": "assets/img/cards/pyramid.jpg"},
        {"id": "us", "continent": "North America", "continentKo": "북아메리카", "country": "United States", "countryKo": "미국",
         "capital": "Washington, D.C.", "capitalKo": "워싱턴 D.C.", "language": "English", "languageKo": "영어", "flag": "US",
         "img": "assets/img/cards/statue-of-liberty.jpg"},
        {"id": "pe", "continent": "South America", "continentKo": "남아메리카", "country": "Peru", "countryKo": "페루",
         "capital": "Lima", "capitalKo": "리마", "language": "Spanish", "languageKo": "스페인어", "flag": "PE",
         "img": "assets/img/culture/machu-picchu.jpg"},
        {"id": "au", "continent": "Australia", "continentKo": "오스트레일리아", "country": "Australia", "countryKo": "호주",
         "capital": "Canberra", "capitalKo": "캔버라", "language": "English", "languageKo": "영어", "flag": "AU",
         "img": "assets/img/cards/sydney-opera-house.jpg"},
    ],
}

# ── 7~9/9 Cultures Around the Globe ─────────────────────────────────────────
CULTURES = {
    "title": "Cultures Around the Globe",
    "titleKo": "세계의 문화",
    "titleEn": "Section 4 · Cultures Around the Globe",
    "emoji": "🎭",
    "tint": "pink",
    "img": "assets/img/expo.jpg",
    "tip": "그림 속 명소와 음식(또는 물건)을 누르면 이름을 들을 수 있어요. Culture와 Landmark/Food 문장도 같이 들어 보세요.",
    "items": [
        {"id": "kr", "country": "South Korea", "countryKo": "대한민국", "flag": "KR",
         "landmark": "Han River", "landmarkKo": "한강", "landmarkImg": "assets/img/culture/han-river.jpg",
         "item": "hanbok", "itemKo": "한복", "itemImg": "assets/img/culture/hanbok.jpg",
         "culture": "Wear a hanbok.", "cultureKo": "한복을 입어 보세요.",
         "factLabel": "Food", "fact": "Try a sweet yakgwa.", "factKo": "달콤한 약과를 맛보세요."},
        {"id": "fr", "country": "France", "countryKo": "프랑스", "flag": "FR",
         "landmark": "Eiffel Tower", "landmarkKo": "에펠탑", "landmarkImg": "assets/img/cards/eiffel-tower.jpg",
         "item": "croissant", "itemKo": "크루아상", "itemImg": "assets/img/culture/croissant.jpg",
         "culture": "Visit a bakery in Paris.", "cultureKo": "파리의 빵집에 가 보세요.",
         "factLabel": "Food", "fact": "Try a croissant.", "factKo": "크루아상을 맛보세요."},
        {"id": "gb", "country": "United Kingdom", "countryKo": "영국", "flag": "GB",
         "landmark": "Big Ben", "landmarkKo": "빅벤", "landmarkImg": "assets/img/culture/big-ben.jpg",
         "item": "scone", "itemKo": "스콘", "itemImg": "assets/img/culture/scone.jpg",
         "culture": "See a royal guard in London.", "cultureKo": "런던에서 근위병을 보세요.",
         "factLabel": "Food", "fact": "Try a scone.", "factKo": "스콘을 맛보세요."},
        {"id": "eg", "country": "Egypt", "countryKo": "이집트", "flag": "EG",
         "landmark": "Pyramids of Giza", "landmarkKo": "기자의 피라미드", "landmarkImg": "assets/img/cards/pyramid.jpg",
         "item": "koshari", "itemKo": "코샤리", "itemImg": "assets/img/culture/koshari.jpg",
         "culture": "Learn about ancient Egypt.", "cultureKo": "고대 이집트에 대해 알아보세요.",
         "factLabel": "Food", "fact": "Try koshari.", "factKo": "코샤리를 맛보세요."},
        {"id": "us", "country": "United States", "countryKo": "미국", "flag": "US",
         "landmark": "Statue of Liberty", "landmarkKo": "자유의 여신상", "landmarkImg": "assets/img/cards/statue-of-liberty.jpg",
         "item": "popcorn", "itemKo": "팝콘", "itemImg": "assets/img/culture/popcorn.jpg",
         "culture": "Watch a baseball game.", "cultureKo": "야구 경기를 보세요.",
         "factLabel": "Landmark", "fact": "The United States is famous for the Statue of Liberty.", "factKo": "미국은 자유의 여신상으로 유명해요."},
        {"id": "pe", "country": "Peru", "countryKo": "페루", "flag": "PE",
         "landmark": "Machu Picchu", "landmarkKo": "마추픽추", "landmarkImg": "assets/img/culture/machu-picchu.jpg",
         "item": "ceviche", "itemKo": "세비체", "itemImg": "assets/img/culture/ceviche.jpg",
         "culture": "Learn about the Inca.", "cultureKo": "잉카에 대해 알아보세요.",
         "factLabel": "Landmark", "fact": "Peru is famous for Machu Picchu.", "factKo": "페루는 마추픽추로 유명해요."},
        {"id": "au", "country": "Australia", "countryKo": "호주", "flag": "AU",
         "landmark": "Sydney Opera House", "landmarkKo": "시드니 오페라하우스", "landmarkImg": "assets/img/cards/sydney-opera-house.jpg",
         "item": "koala", "itemKo": "코알라", "itemImg": "assets/img/culture/koala.jpg",
         "culture": "See a show at the opera house.", "cultureKo": "오페라 하우스에서 공연을 보세요.",
         "factLabel": "Landmark", "fact": "Australia is famous for the Sydney Opera House.", "factKo": "호주는 시드니 오페라 하우스로 유명해요."},
        {"id": "jp", "country": "Japan", "countryKo": "일본", "flag": "JP",
         "landmark": "Mount Fuji", "landmarkKo": "후지산", "landmarkImg": "assets/img/culture/mount-fuji.jpg",
         "item": "sushi", "itemKo": "초밥", "itemImg": "assets/img/culture/sushi.jpg",
         "culture": "See cherry blossoms in spring.", "cultureKo": "봄에는 벚꽃을 보세요.",
         "factLabel": "Landmark", "fact": "Japan is famous for Mount Fuji.", "factKo": "일본은 후지산으로 유명해요."},
        {"id": "ca", "country": "Canada", "countryKo": "캐나다", "flag": "CA",
         "landmark": "Niagara Falls", "landmarkKo": "나이아가라 폭포", "landmarkImg": "assets/img/culture/niagara-falls.jpg",
         "item": "maple syrup", "itemKo": "메이플 시럽", "itemImg": "assets/img/culture/maple-syrup.jpg",
         "culture": "Watch an ice hockey game.", "cultureKo": "아이스하키 경기를 보세요.",
         "factLabel": "Food", "fact": "You can enjoy maple syrup in Canada.", "factKo": "캐나다에서 메이플 시럽을 즐길 수 있어요."},
        {"id": "in", "country": "India", "countryKo": "인도", "flag": "IN",
         "landmark": "Taj Mahal", "landmarkKo": "타지마할", "landmarkImg": "assets/img/culture/taj-mahal.jpg",
         "item": "samosa", "itemKo": "사모사", "itemImg": "assets/img/culture/samosa.jpg",
         "culture": "See colorful rangoli patterns.", "cultureKo": "알록달록한 랑골리 문양을 보세요.",
         "factLabel": "Landmark", "fact": "You can see the Taj Mahal in India.", "factKo": "인도에서 타지마할을 볼 수 있어요."},
        {"id": "mx", "country": "Mexico", "countryKo": "멕시코", "flag": "MX",
         "landmark": "Chichén Itzá", "landmarkKo": "치첸이트사", "landmarkImg": "assets/img/culture/chichen-itza.jpg",
         "item": "taco", "itemKo": "타코", "itemImg": "assets/img/culture/taco.jpg",
         "culture": "Learn about the Maya.", "cultureKo": "마야에 대해 알아보세요.",
         "factLabel": "Food", "fact": "You can enjoy delicious tacos in Mexico.", "factKo": "멕시코에서 맛있는 타코를 즐길 수 있어요."},
        {"id": "it", "country": "Italy", "countryKo": "이탈리아", "flag": "IT",
         "landmark": "Colosseum", "landmarkKo": "콜로세움", "landmarkImg": "assets/img/culture/colosseum.jpg",
         "item": "Margherita pizza", "itemKo": "마르게리타 피자", "itemImg": "assets/img/culture/margherita-pizza.jpg",
         "culture": "Explore ancient Rome.", "cultureKo": "고대 로마를 살펴보세요.",
         "factLabel": "Landmark", "fact": "You can see the Colosseum in Italy.", "factKo": "이탈리아에서 콜로세움을 볼 수 있어요."},
    ],
}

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
    {"id": "world-06", "en": "Australia", "ko": "오스트레일리아", "kind": "continent",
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
    {"id": "world-11", "en": "Southern Ocean", "ko": "남극해", "kind": "ocean",
     "lon": 92, "lat": -58, "lx": 70, "ly": 84},
    # 적도(지도 가운데 점선)
    {"id": "map-05", "en": "Equator", "ko": "적도", "kind": "line",
     "lon": 150, "lat": 0, "lx": 98, "ly": 50},
]

# ── 상황별 대화 ──────────────────────────────────────────────────────────────
# (화자, 영어, 한국어)  화자: "teacher" = 원어민 선생님(또는 상대), "me" = 나
# answers 를 넣은 줄은 '골라 말하는 대답'이 된다(첫 번째가 기본).
DIALOGS = [
    {
        "id": "exchange",
        "title": "환전 창구에서 (At the Exchange Counter)",
        "titleEn": "Section 1 · Currency of the World",
        "emoji": "🏦",
        "tint": "amber",
        "teacherLabel": "Clerk · 환전소 직원",
        "meLabel": "Traveler · 여행객",
        "scene": "세계 여행을 떠난다고 상상해 봐요! 환전소에서 환율을 묻고 원하는 돈을 영어로 바꿔 봐요.",
        "note": "Camp practice rate only.",
        "lines": [
            ("me", "What's the exchange rate?", "환율이 어떻게 되나요?"),
            ("teacher", "10,000 won gets you 7 dollars.", "만 원이 7달러예요."),
            ("me", "I'd like to exchange 50,000 won for dollars.", "5만 원을 달러로 바꾸고 싶어요."),
            ("teacher", "Here you go. That's 35 dollars.", "여기 있습니다. 35달러예요."),
        ],
    },
    {
        "id": "where",
        "title": "지도에서 찾고 위치 말하기 (Find It on the Map)",
        "titleEn": "Section 2 · Continents and Oceans",
        "emoji": "🗺️",
        "tint": "blue",
        "teacherLabel": "원어민 선생님",
        "scene": "지도에서 대륙과 대양을 찾고, 방위와 위치를 나타내는 말로 말해 봐요.",
        "lines": [
            ("teacher", "Where is Korea?", "한국은 어디에 있어요?"),
            ("me", "Korea is in Asia.", "한국은 아시아에 있어요."),
            ("teacher", "Which ocean is this?", "이 대양은 뭐예요?"),
            ("me", "It's the Pacific Ocean.", "태평양이에요."),
            ("teacher", "Let's try position words. Where is the Arctic Ocean?", "위치를 나타내는 말을 연습해 보자. 북극해는 어디에 있니?"),
            ("me", "The Arctic Ocean is north of Asia.", "북극해는 아시아의 북쪽에 있어요."),
            ("teacher", "Now look at the orange dot and the blue square. Where is the orange dot?", "이제 주황색 점과 파란색 사각형을 봐. 주황색 점은 어디에 있니?"),
            ("me", None, None, [
                ("📍", "next to", "The orange dot is next to the blue square.", "주황색 점은 파란색 사각형 옆에 있어요."),
                ("⬇️", "below", "The orange dot is below the blue square.", "주황색 점은 파란색 사각형 아래에 있어요."),
                ("⬆️", "right above", "The orange dot is right above the blue square.", "주황색 점은 파란색 사각형 바로 위에 있어요."),
                ("↔️", "between", "The orange dot is between the blue squares.", "주황색 점은 파란색 사각형들 사이에 있어요."),
                ("🔲", "in", "The orange dot is in the blue square.", "주황색 점은 파란색 사각형 안에 있어요."),
                ("🤏", "near", "The orange dot is near the blue square.", "주황색 점은 파란색 사각형 가까이에 있어요."),
                ("➡️", "far from", "The orange dot is far from the blue square.", "주황색 점은 파란색 사각형에서 멀리 있어요."),
            ]),
        ],
    },
    {
        "id": "countries",
        "title": "어느 나라에서 왔어요? (Where Are You From?)",
        "titleEn": "Section 3 · Countries, Capitals and Languages",
        "emoji": "🌍",
        "tint": "pink",
        "teacherLabel": "원어민 선생님",
        "scene": "여섯 대륙의 나라를 돌며 나라 이름, 수도, 언어를 묻고 답해요.",
        "lines": [
            ("teacher", "Where are you from?", "어느 나라에서 왔어요?"),
            ("me", "I'm from South Korea. It's in Asia.", "한국에서 왔어요. 아시아에 있어요."),
            ("teacher", "What's the capital of South Korea?", "한국의 수도는 어디예요?"),
            ("me", "It's Seoul. People speak Korean.", "서울이에요. 사람들은 한국어를 써요."),
            ("teacher", "What's the capital of Peru?", "페루의 수도는 어디예요?"),
            ("me", "It's Lima.", "리마예요."),
            ("teacher", "Now, tell me about a country you know.", "이제 네가 아는 나라에 대해 말해 보자."),
            ("me", None, None, [
                ("🇰🇷", "South Korea", "The capital of South Korea is Seoul. People speak Korean.", "한국의 수도는 서울이에요. 사람들은 한국어를 써요."),
                ("🇫🇷", "France", "The capital of France is Paris. People speak French.", "프랑스의 수도는 파리예요. 사람들은 프랑스어를 써요."),
                ("🇬🇧", "United Kingdom", "The capital of the United Kingdom is London. People speak English.", "영국의 수도는 런던이에요. 사람들은 영어를 써요."),
                ("🇪🇬", "Egypt", "The capital of Egypt is Cairo. People speak Arabic.", "이집트의 수도는 카이로예요. 사람들은 아랍어를 써요."),
                ("🇺🇸", "United States", "The capital of the United States is Washington, D.C. People speak English.", "미국의 수도는 워싱턴 D.C.예요. 사람들은 영어를 써요."),
                ("🇵🇪", "Peru", "The capital of Peru is Lima. People speak Spanish.", "페루의 수도는 리마예요. 사람들은 스페인어를 써요."),
                ("🇦🇺", "Australia", "The capital of Australia is Canberra. People speak English.", "호주의 수도는 캔버라예요. 사람들은 영어를 써요."),
            ]),
        ],
    },
    {
        "id": "cultures",
        "title": "세계의 문화 (Cultures Around the Globe)",
        "titleEn": "Section 4 · Cultures Around the Globe",
        "emoji": "🎭",
        "tint": "green",
        "teacherLabel": "원어민 선생님",
        "scene": "나라별 명소와 음식을 보며 무엇을 할 수 있고, 무엇으로 유명한지 말해 봐요.",
        "lines": [
            ("teacher", "This is the Han River. It's in Seoul.", "이건 한강이에요. 서울에 있어요."),
            ("teacher", "What is Australia famous for?", "호주는 무엇으로 유명해요?"),
            ("me", "Australia is famous for the Sydney Opera House and koalas.", "호주는 시드니 오페라 하우스와 코알라로 유명해요."),
            ("teacher", "What can you see in Italy?", "이탈리아에서 무엇을 볼 수 있어요?"),
            ("me", "I can see the Colosseum.", "콜로세움을 볼 수 있어요."),
            ("teacher", "What can you enjoy in Italy?", "이탈리아에서 무엇을 즐길 수 있어요?"),
            ("me", "I can enjoy Margherita pizza.", "마르게리타 피자를 즐길 수 있어요."),
            ("teacher", "Now, tell me about another country!", "이제 다른 나라에 대해 말해 보자!"),
            ("me", None, None, [
                ("🇰🇷", "South Korea", "In South Korea, you can wear a hanbok and try a sweet yakgwa.", "한국에서는 한복을 입고 달콤한 약과를 맛볼 수 있어요."),
                ("🇫🇷", "France", "In France, you can visit a bakery in Paris and try a croissant.", "프랑스에서는 파리의 빵집에 가서 크루아상을 맛볼 수 있어요."),
                ("🇬🇧", "United Kingdom", "In the United Kingdom, you can see a royal guard in London and try a scone.", "영국에서는 런던에서 근위병을 보고 스콘을 맛볼 수 있어요."),
                ("🇪🇬", "Egypt", "In Egypt, you can learn about ancient Egypt and try koshari.", "이집트에서는 고대 이집트에 대해 배우고 코샤리를 맛볼 수 있어요."),
                ("🇺🇸", "United States", "The United States is famous for the Statue of Liberty. You can watch a baseball game.", "미국은 자유의 여신상으로 유명해요. 야구 경기를 볼 수 있어요."),
                ("🇵🇪", "Peru", "Peru is famous for Machu Picchu. You can learn about the Inca.", "페루는 마추픽추로 유명해요. 잉카에 대해 배울 수 있어요."),
                ("🇦🇺", "Australia", "Australia is famous for the Sydney Opera House and koalas. You can see a show at the opera house.", "호주는 시드니 오페라 하우스와 코알라로 유명해요. 오페라 하우스에서 공연을 볼 수 있어요."),
                ("🇯🇵", "Japan", "Japan is famous for Mount Fuji. You can see cherry blossoms in spring.", "일본은 후지산으로 유명해요. 봄에는 벚꽃을 볼 수 있어요."),
                ("🇨🇦", "Canada", "In Canada, you can watch an ice hockey game and enjoy maple syrup.", "캐나다에서는 아이스하키 경기를 보고 메이플 시럽을 즐길 수 있어요."),
                ("🇮🇳", "India", "You can see the Taj Mahal in India and colorful rangoli patterns.", "인도에서 타지마할과 알록달록한 랑골리 문양을 볼 수 있어요."),
                ("🇲🇽", "Mexico", "You can learn about the Maya and enjoy delicious tacos in Mexico.", "멕시코에서 마야에 대해 배우고 맛있는 타코를 즐길 수 있어요."),
                ("🇮🇹", "Italy", "You can see the Colosseum in Italy and enjoy Margherita pizza.", "이탈리아에서 콜로세움을 보고 마르게리타 피자를 즐길 수 있어요."),
            ]),
        ],
    },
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
                ("🦘", "Australia", "I want to visit Australia to see cute kangaroos.", "나는 귀여운 캥거루를 보러 호주에 가고 싶어요."),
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
        "title": "환전소에서 더 연습하기",
        "titleEn": "At the Money Exchange",
        "emoji": "💱",
        "tint": "amber",
        "teacherLabel": "환전소 선생님",
        "scene": "만 원이 7달러(캠프 연습 환율)예요. 5만 원을 달러와 동전으로 바꿔 봐요.",
        "note": "Camp practice rate only.",
        "lines": [
            ("teacher", "Hello! Welcome to the currency exchange. How can I help you?",
             "안녕하세요! 환전소에 오신 걸 환영해요. 무엇을 도와 드릴까요?"),
            ("me", "I want to change some money. What is the exchange rate today?",
             "돈을 좀 바꾸고 싶어요. 오늘 환율은 어떻게 되나요?"),
            ("teacher", "Today, 10,000 won gets you 7 dollars.",
             "오늘은 만 원이 7달러예요."),
            ("me", "Okay. I'd like to exchange 50,000 won for dollars. How much will I get?",
             "좋아요. 5만 원을 달러로 바꾸고 싶어요. 얼마를 받게 되나요?"),
            ("teacher", "50,000 won gets you 35 dollars. Here you go.",
             "5만 원은 35달러예요. 여기 있습니다."),
            ("me", "Thank you! Can I have some coins, too?",
             "고맙습니다! 동전도 좀 받을 수 있을까요?"),
            ("teacher", "Sure. Here are your coins and your change. Enjoy your trip!",
             "그럼요. 여기 동전과 거스름돈이에요. 즐거운 여행 되세요!"),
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
            "subtitle": "AROUND THE GLOBE · 2027 사전학습자료",
        },
        "voice": {"word": VOICE_WORD, "teacher": VOICE_TEACHER, "me": VOICE_ME,
                  "rateWord": RATE_WORD, "rateTeacher": RATE_TEACHER, "rateMe": RATE_ME},
        "wordGroups": [],
        "bills": None,
        "countries": None,
        "cultures": None,
        "mapPins": [],
        "dialogs": [],
    }

    for g in GROUPS:
        words = []
        for i, item in enumerate(g["words"], start=1):
            en, ipa, ko, ex, exko, thumb = item[:6]
            extra = item[6] if len(item) > 6 else {}
            wid = f"{g['id']}-{i:02d}"
            w = {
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
            }
            if extra.get("say"):
                w["say"] = extra["say"]
            if extra.get("exSay"):
                w["exSay"] = extra["exSay"]
            words.append(w)
        data["wordGroups"].append({
            "id": g["id"], "title": g["title"], "titleEn": g["titleEn"], "emoji": g["emoji"],
            "tint": g["tint"], "img": g["img"], "tip": g["tip"], "words": words,
        })

    # ── 1/9 Bills and Coins ──
    b = {
        "title": BILLS["title"], "titleKo": BILLS["titleKo"], "titleEn": BILLS["titleEn"],
        "emoji": BILLS["emoji"], "tint": BILLS["tint"], "tip": BILLS["tip"],
        "note": {"en": BILLS["note"]["en"], "ko": BILLS["note"]["ko"],
                 "audio": "assets/audio/misc/bills-note.mp3",
                 "say": BILLS["note"]["en"]},
        "groups": [],
        "facts": [],
    }
    for g in BILLS["groups"]:
        gg = {"id": g["id"], "name": g["name"], "ko": g["ko"], "symbol": g["symbol"], "flag": g["flag"],
              "nameAudio": f"assets/audio/misc/bills-{g['id']}-name.mp3", "bills": [], "coins": []}
        for j, (label, lko, amount, tone) in enumerate(g["bills"], start=1):
            gg["bills"].append({"label": label, "ko": lko, "amount": amount, "tone": tone,
                                "audio": f"assets/audio/misc/bills-{g['id']}-b{j:02d}.mp3"})
        for j, (label, lko, amount, tone) in enumerate(g["coins"], start=1):
            gg["coins"].append({"label": label, "ko": lko, "amount": amount, "tone": tone,
                                "audio": f"assets/audio/misc/bills-{g['id']}-c{j:02d}.mp3"})
        b["groups"].append(gg)
    for j, (en, ko, say) in enumerate(BILLS["facts"], start=1):
        b["facts"].append({"en": en, "ko": ko, "say": say,
                           "audio": f"assets/audio/misc/bills-fact-{j:02d}.mp3"})
    data["bills"] = b

    # ── 6/9 Where Are You From? ──
    c = {
        "title": COUNTRIES["title"], "titleKo": COUNTRIES["titleKo"], "titleEn": COUNTRIES["titleEn"],
        "emoji": COUNTRIES["emoji"], "tint": COUNTRIES["tint"], "img": COUNTRIES["img"],
        "tip": COUNTRIES["tip"], "words": COUNTRIES["words"],
        "ask": {
            "q": COUNTRIES["ask"]["q"], "qKo": COUNTRIES["ask"]["qKo"],
            "a": COUNTRIES["ask"]["a"], "aKo": COUNTRIES["ask"]["aKo"],
            "audioQ": "assets/audio/misc/countries-ask-q.mp3",
            "audioA": "assets/audio/misc/countries-ask-a.mp3",
        },
        "items": [],
    }
    for it in COUNTRIES["items"]:
        ci = dict(it)
        ci["audio"] = {k: f"assets/audio/misc/country-{it['id']}-{k}.mp3"
                       for k in ("country", "capital", "language")}
        c["items"].append(ci)
    data["countries"] = c

    # ── 7~9/9 Cultures Around the Globe ──
    cu = {
        "title": CULTURES["title"], "titleKo": CULTURES["titleKo"], "titleEn": CULTURES["titleEn"],
        "emoji": CULTURES["emoji"], "tint": CULTURES["tint"], "img": CULTURES["img"],
        "tip": CULTURES["tip"], "items": [],
    }
    for it in CULTURES["items"]:
        ci = dict(it)
        ci["audio"] = {k: f"assets/audio/misc/culture-{it['id']}-{k}.mp3"
                       for k in ("country", "landmark", "item", "culture", "fact")}
        cu["items"].append(ci)
    data["cultures"] = cu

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
        dd = {
            "id": d["id"], "title": d["title"], "titleEn": d["titleEn"],
            "emoji": d["emoji"], "tint": d["tint"], "teacherLabel": d["teacherLabel"],
            "meLabel": d.get("meLabel"), "scene": d["scene"], "note": d.get("note"), "lines": lines,
        }
        data["dialogs"].append(dd)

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
    hits = [(b_, t) for t in texts for b_ in banned if b_.lower() in t.lower()]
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
    nb = sum(len(g["bills"]) + len(g["coins"]) for g in data["bills"]["groups"])
    print(f"단어 {nw}개 / 대화 {len(data['dialogs'])}상황 {nd}문장 (골라 말하는 대답 {na}개) "
          f"/ 지폐·동전 {nb}개 / 나라 {len(data['countries']['items'])}개 / 문화 {len(data['cultures']['items'])}개 "
          f"/ 지도 핀 {len(data['mapPins'])}개 → data/content.json, data/content.js")


if __name__ == "__main__":
    build()
