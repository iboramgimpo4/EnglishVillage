#!/usr/bin/env python3
"""영어마을 사전 연습 페이지 자체 점검 (Playwright, AROUND THE GLOBE 2027 9쪽 반영).

로컬 서버로 띄워 데스크톱·모바일 화면에서
  - 콘솔 오류 0건, 404 요청 0건, 가로 넘침 0건
  - 단어 카드 96 / 묶음 9 / 대화 8상황 / 골라 말하는 대답 37
  - 1/9 지폐·동전(지폐 12·동전 6·사실 2), 6/9 나라 카드 7, 7~9/9 문화 카드 12
  - 세계 지도 핀 14, Korea 표시, Australia 핀 → Oceania 대륙 강조
  - 단어·예문·대화·대답·지폐·나라·문화 재생(실제 currentTime 증가), 배속 변경 반영
  - 대답 고르기: 고른 대답이 '대화 전체 듣기'에 반영되는지
  - 1회/2회 반복, 해석 숨기기, 탭 3개 전환, 전체 듣기/멈추기
를 확인하고 스크린샷을 남긴다.

사용: python3 tools/test_page.py
"""
import json
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.join(ROOT, "screenshots")
PORT = 8790
BASE = f"http://127.0.0.1:{PORT}"

SYSROOT = "/workspace/work/sysroot"
os.environ.setdefault("LD_LIBRARY_PATH", SYSROOT + "/usr/lib/x86_64-linux-gnu:" + SYSROOT + "/lib/x86_64-linux-gnu")

from playwright.sync_api import sync_playwright  # noqa: E402

with open(os.path.join(ROOT, "data", "content.json"), encoding="utf-8") as f:
    DATA = json.load(f)
N_WORDS = sum(len(g["words"]) for g in DATA["wordGroups"])
N_GROUPS = len(DATA["wordGroups"])
N_LINES = sum(len(d["lines"]) for d in DATA["dialogs"])
N_ANSWERS = sum(len(ln.get("answers", [])) for d in DATA["dialogs"] for ln in d["lines"])
N_CHOICE = sum(1 for d in DATA["dialogs"] for ln in d["lines"] if ln.get("answers"))
N_PINS = len(DATA["mapPins"])
N_IMGS = sum(1 for g in DATA["wordGroups"] for w in g["words"] if w["thumb"].startswith("img:"))
N_BILL_GROUPS = len(DATA["bills"]["groups"])
N_NOTES = sum(len(g["bills"]) + len(g["coins"]) for g in DATA["bills"]["groups"])
N_FACTS = len(DATA["bills"]["facts"])
N_COUNTRIES = len(DATA["countries"]["items"])
N_CULTURES = len(DATA["cultures"]["items"])

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(("  PASS " if ok else "  FAIL ") + name + ((" — " + detail) if detail else ""), flush=True)


def main():
    os.makedirs(SHOTS, exist_ok=True)
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT), "--bind", "127.0.0.1"],
                           cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(args=["--no-sandbox", "--autoplay-policy=no-user-gesture-required"])
            ctx = browser.new_context(viewport={"width": 1280, "height": 900}, device_scale_factor=1)
            page = ctx.new_page()
            errors, bad = [], []
            page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
            page.on("response", lambda r: bad.append(f"{r.status} {r.url}") if r.status >= 400 else None)

            page.goto(BASE + "/index.html", wait_until="networkidle")
            check("페이지 열림", page.title().startswith("찾아오는 영어마을"), page.title())
            ow = page.evaluate("document.documentElement.scrollWidth")
            check("데스크톱 가로 넘침 없음", ow <= 1280, f"scrollWidth={ow}")

            check("단어 카드 수", page.locator(".wcard").count() == N_WORDS,
                  f"{page.locator('.wcard').count()} / {N_WORDS}")
            check("단어 묶음 9개", page.locator(".group").count() == N_GROUPS,
                  str(page.locator(".group").count()))
            check("대화 문장 수(고르기 줄 제외)", page.locator(".dline").count() == N_LINES - N_CHOICE,
                  f"{page.locator('.dline').count()} / {N_LINES - N_CHOICE}")
            check("대화 8상황", page.locator(".dialog").count() == 8,
                  str(page.locator(".dialog").count()))
            check("골라 말하는 대답 수", page.locator(".answer").count() == N_ANSWERS,
                  f"{page.locator('.answer').count()} / {N_ANSWERS}")
            check("지폐·동전 화폐 3종", page.locator(".bill-group").count() == N_BILL_GROUPS,
                  str(page.locator(".bill-group").count()))
            check("지폐·동전 타일 수", page.locator(".note").count() == N_NOTES,
                  f"{page.locator('.note').count()} / {N_NOTES}")
            check("화폐 사실 문장 수", page.locator(".fact").count() == N_FACTS,
                  f"{page.locator('.fact').count()} / {N_FACTS}")
            check("나라 카드 7", page.locator(".ccard").count() == N_COUNTRIES,
                  str(page.locator(".ccard").count()))
            check("문화 카드 12", page.locator(".culcard").count() == N_CULTURES,
                  str(page.locator(".culcard").count()))
            check("국기 SVG 표시", page.locator(".flag svg").count() >= 32,
                  str(page.locator(".flag svg").count()))
            check("위치 그림 카드(주황 점·파란 사각형)", page.evaluate(
                "document.querySelectorAll('#g-where .thumb svg').length") >= 13,
                str(page.evaluate("document.querySelectorAll('#g-where .thumb svg').length")))
            check("환전소 그림 카드", page.evaluate(
                "document.querySelectorAll('#g-exchange .thumb svg').length") >= 8,
                str(page.evaluate("document.querySelectorAll('#g-exchange .thumb svg').length")))
            check("10개국 화폐 국기 배지", page.locator("#g-moremoney .thumb-flag").count() == 10,
                  str(page.locator("#g-moremoney .thumb-flag").count()))

            # ── 세계 지도 ──
            check("지도 핀 수", page.locator(".pin").count() == N_PINS,
                  f"{page.locator('.pin').count()} / {N_PINS}")
            check("지도 이름표(범례) 있음", page.locator(".map-legend .lg").count() >= 12,
                  str(page.locator(".map-legend .lg").count()))
            check("Korea 표시 있음", page.locator(".korea-mark").count() == 1)
            paths = page.evaluate("document.querySelectorAll('.mapsvg .cont').length")
            check("대륙 7개 그려짐", paths == 7, str(paths))
            page.hover(".pin[data-word='world-01']")
            page.wait_for_timeout(250)
            check("대륙 핀 → 지도 강조", page.evaluate(
                "document.querySelector('.cont[data-c=\"Asia\"]').classList.contains('hot')"))
            page.hover(".pin[data-word='world-09']")
            page.wait_for_timeout(250)
            check("대양 핀 → 바다 강조", page.evaluate(
                "!!document.querySelector('[data-sea=\"Atlantic\"].hot')"))
            page.hover(".pin[data-word='world-06']")
            page.wait_for_timeout(250)
            check("Australia 핀 → Oceania 대륙 강조", page.evaluate(
                "document.querySelector('.cont[data-c=\"Oceania\"]').classList.contains('hot')"))
            page.mouse.move(5, 5)
            page.locator(".mapsec").screenshot(path=os.path.join(SHOTS, "01-map-desktop.png"))

            # 지도 핀 → 발음 + 카드로 이동
            page.click(".pin[data-word='world-01']")
            page.wait_for_timeout(1700)
            st = page.evaluate("window.__evDebug()")
            check("핀 누르면 발음 재생", st["time"] > 0.1 and not st["paused"] and "world-01" in st["src"], str(st))
            check("핀 누르면 카드 강조", page.locator(".wcard.hit").count() >= 1)
            inview = page.evaluate(
                "(() => { const r = document.querySelector('.wcard[data-word=\"world-01\"]')"
                ".getBoundingClientRect(); return r.top > -40 && r.bottom < innerHeight + 40; })()")
            check("핀 누르면 카드가 화면에 보임", inview, str(inview))
            page.click("#stopAll")
            page.wait_for_timeout(2500)

            # Korea 표시 → 아시아 카드로 이동
            page.locator(".korea-mark").scroll_into_view_if_needed()
            page.wait_for_timeout(300)
            page.click(".korea-mark")
            page.wait_for_timeout(1200)
            st = page.evaluate("window.__evDebug()")
            check("Korea 표시 누르면 아시아 발음 재생", st["time"] > 0.1 and not st["paused"] and "world-01" in st["src"], str(st))
            page.click("#stopAll")
            page.wait_for_timeout(300)

            # ── 1/9 지폐와 동전 ──
            page.locator(".note").first.scroll_into_view_if_needed()
            page.wait_for_timeout(250)
            page.screenshot(path=os.path.join(SHOTS, "19-bills-desktop.png"))
            page.locator("#sec-bills").screenshot(path=os.path.join(SHOTS, "20-bills-section.png"))
            page.locator(".note").first.click()
            page.wait_for_timeout(800)
            st = page.evaluate("window.__evDebug()")
            check("지폐 타일 누르면 발음 재생", st["time"] > 0.1 and "bills-usd-b01" in st["src"], str(st["src"]))
            page.click("#stopAll")
            page.locator("[data-playall='bills-usd']").click()
            page.wait_for_timeout(700)
            label = page.locator("[data-playall='bills-usd']").inner_text()
            check("한 화폐 전체 듣기 시작", "멈추기" in label, label)
            page.wait_for_timeout(1100)
            check("한 화폐 전체 듣기 진행", "/" in page.locator("[data-playall='bills-usd']").inner_text(),
                  page.locator("[data-playall='bills-usd']").inner_text())
            page.locator("[data-playall='bills-usd']").click()
            page.wait_for_timeout(250)
            check("한 화폐 전체 듣기 멈춤", "듣기" in page.locator("[data-playall='bills-usd']").inner_text())
            page.locator(".fact").first.click()
            page.wait_for_timeout(800)
            st = page.evaluate("window.__evDebug()")
            check("화폐 사실 문장 재생", st["time"] > 0.1 and "bills-fact-01" in st["src"], str(st["src"]))
            page.click("#stopAll")

            # ── 그림 카드 ──
            page.evaluate("""(async () => { const h = document.body.scrollHeight;
                for (let y = 0; y <= h; y += 600) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 70)); }
                window.scrollTo(0, h); })()""")
            page.wait_for_timeout(1800)
            thumbs = page.evaluate(
                "Array.from(document.querySelectorAll('.wcard .thumb img')).map(i => i.naturalWidth)")
            check("카드 사진 로딩", len(thumbs) >= N_IMGS and all(w > 0 for w in thumbs),
                  f"{len(thumbs)}장 / 실패 {sum(1 for w in thumbs if not w)}")
            svg_thumbs = page.evaluate("document.querySelectorAll('.wcard .thumb--map svg, .wcard .thumb--icon svg').length")
            check("지도·아이콘 그림 카드", svg_thumbs >= 50, str(svg_thumbs))
            page.evaluate("window.scrollTo(0, 0)")
            page.wait_for_timeout(400)

            page.locator(".tabs").scroll_into_view_if_needed()
            page.wait_for_timeout(350)
            page.locator("#g-world").screenshot(path=os.path.join(SHOTS, "02-words-continents.png"))
            page.locator("#g-where").screenshot(path=os.path.join(SHOTS, "03-words-where.png"))
            page.locator("#g-moremoney").screenshot(path=os.path.join(SHOTS, "21-words-moremoney.png"))
            page.screenshot(path=os.path.join(SHOTS, "04-desktop-words.png"))

            # 단어 재생
            page.locator(".wcard").first.scroll_into_view_if_needed()
            page.locator(".wcard").first.click()
            page.wait_for_timeout(900)
            st = page.evaluate("window.__evDebug()")
            check("단어 재생(currentTime>0)", st["time"] > 0.1 and not st["paused"], str(st))
            check("재생 카드 강조", page.locator(".wcard.playing").count() == 1)
            check("기본 배속 0.85", abs(st["rate"] - 0.85) < 1e-6, str(st["rate"]))

            # 배속 변경
            page.click("#speedSeg button[data-speed='1']")
            page.wait_for_timeout(200)
            st = page.evaluate("window.__evDebug()")
            check("1.0× 즉시 반영", abs(st["rate"] - 1.0) < 1e-6, str(st["rate"]))
            page.click("#speedSeg button[data-speed='0.85']")

            # 해석 숨기기
            page.click("#koSeg button[data-ko='hide']")
            page.wait_for_timeout(200)
            hidden = page.evaluate("getComputedStyle(document.querySelector('.w-ko')).display")
            hidden2 = page.evaluate("getComputedStyle(document.querySelector('.note-ko')).display")
            hidden3 = page.evaluate("getComputedStyle(document.querySelector('.cul-txt .ko')).display")
            check("해석 숨기기(단어·지폐·문화)", hidden == "none" and hidden2 == "none" and hidden3 == "none",
                  f"{hidden}/{hidden2}/{hidden3}")
            page.screenshot(path=os.path.join(SHOTS, "05-desktop-hide-ko.png"))
            page.click("#koSeg button[data-ko='show']")

            # 2회 반복
            page.click("#repeatSeg button[data-repeat='2']")
            page.locator(".wcard").nth(1).click()
            page.wait_for_timeout(600)
            first = page.evaluate("window.__evDebug()")["time"]
            page.wait_for_timeout(1600)
            st = page.evaluate("window.__evDebug()")
            check("2회 반복 재생", st["seq"] and (st["time"] < first or not st["paused"]),
                  f"first={first:.2f} now={st['time']:.2f} seq={st['seq']}")
            page.click("#repeatSeg button[data-repeat='1']")
            page.click("#stopAll")
            page.wait_for_timeout(200)
            check("멈추기", page.evaluate("window.__evDebug()")["paused"] is True)

            # 문장 듣기
            page.locator(".wcard .ex-btn").first.click()
            page.wait_for_timeout(700)
            st = page.evaluate("window.__evDebug()")
            check("예문 재생", st["time"] > 0.1 and not st["paused"], str(st))
            page.click("#stopAll")

            # 묶음 전체 듣기
            page.locator("[data-playall='w-world']").first.click()
            page.wait_for_timeout(700)
            label = page.locator("[data-playall='w-world']").first.inner_text()
            check("전체 듣기 시작", "멈추기" in label, label)
            page.wait_for_timeout(1200)
            check("전체 듣기 진행 표시", "/" in page.locator("[data-playall='w-world']").first.inner_text(),
                  page.locator("[data-playall='w-world']").first.inner_text())
            page.locator("[data-playall='w-world']").first.click()
            page.wait_for_timeout(250)
            check("전체 듣기 멈춤", "전체" in page.locator("[data-playall='w-world']").first.inner_text())

            # ── 대화 탭 ──
            page.click(".tab[data-tab='dialogs']")
            page.wait_for_timeout(500)
            check("대화 탭 표시", page.locator("#panel-dialogs").is_visible()
                  and not page.locator("#panel-words").is_visible())
            ow = page.evaluate("document.documentElement.scrollWidth")
            check("데스크톱 가로 넘침 없음(대화)", ow <= 1280, f"scrollWidth={ow}")
            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            page.wait_for_timeout(1500)
            dimgs = page.evaluate("Array.from(document.querySelectorAll('.dialog-head img'))"
                                  ".map(i => i.naturalWidth)")
            check("대화 삽화 8장 로딩", len(dimgs) == 8 and all(w > 0 for w in dimgs), str(dimgs))
            page.locator("#d-exchange").scroll_into_view_if_needed()
            page.wait_for_timeout(300)
            page.locator("#d-exchange").screenshot(path=os.path.join(SHOTS, "06-dialog-exchange.png"))
            check("환전 대화 4줄", page.locator("#d-exchange .dline").count() == 4,
                  str(page.locator("#d-exchange .dline").count()))
            check("환전 대화 Traveler/Clerk 표시", "Traveler" in page.locator("#d-exchange").inner_text()
                  and "Clerk" in page.locator("#d-exchange").inner_text())
            check("Camp practice rate 안내", "Camp practice rate only" in page.locator("#d-exchange").inner_text())
            page.locator("#d-exchange .dline").first.click()
            page.wait_for_timeout(800)
            st = page.evaluate("window.__evDebug()")
            check("환전 대화 문장 재생", st["time"] > 0.1 and "exchange-01" in st["src"], str(st["src"]))
            page.click("#stopAll")
            page.wait_for_timeout(200)

            page.locator("#d-globe").scroll_into_view_if_needed()
            page.wait_for_timeout(300)
            page.locator("#d-globe").screenshot(path=os.path.join(SHOTS, "07-dialog-globe.png"))

            # 위치 대화 – 고르기
            gbox = page.locator("#d-where .choice").first
            check("위치 대화 고르는 대답 7개", gbox.locator(".answer").count() == 7,
                  str(gbox.locator(".answer").count()))
            gbox.locator(".answer[data-answer='2']").click()
            page.wait_for_timeout(900)
            st = page.evaluate("window.__evDebug()")
            check("위치 대화 대답 재생", st["time"] > 0.1 and "where-08-2" in st["src"], str(st["src"]))
            page.locator("#d-where").screenshot(path=os.path.join(SHOTS, "22-dialog-where.png"))
            page.click("#stopAll")
            page.wait_for_timeout(200)

            # 대답 고르기: globe 6번 줄 기본 1번 → 3번 고르고 대화 전체 듣기에 반영되는지
            gchoice = page.locator("#d-globe .choice").first
            first_on = gchoice.locator(".answer.on").get_attribute("data-answer")
            check("대답 기본 선택 1번", first_on == "1", str(first_on))
            gchoice.locator(".answer[data-answer='3']").click()
            page.wait_for_timeout(900)
            st = page.evaluate("window.__evDebug()")
            check("고른 대답 발음 재생", st["time"] > 0.1 and "globe-06-3" in st["src"], str(st["src"]))
            check("고른 대답 표시", gchoice.locator(".answer.on").get_attribute("data-answer") == "3")
            page.locator("#d-globe .choice").first.screenshot(path=os.path.join(SHOTS, "08-answers.png"))
            page.click("#stopAll")

            page.locator("[data-playall='d-globe']").click()
            played = []
            for _ in range(90):
                page.wait_for_timeout(400)
                src = page.evaluate("window.__evDebug()")["src"]
                name = src.rsplit("/", 1)[-1].split("?")[0]
                if name and name not in played:
                    played.append(name)
                if any(n.startswith("globe-06") for n in played):
                    break
            page.click("#stopAll")
            got = [n for n in played if n.startswith("globe-06")]
            check("전체 듣기에 고른 대답 반영", got[:1] == ["globe-06-3.mp3"], str(played))

            page.locator("[data-playall='a-globe-6']").click()
            page.wait_for_timeout(900)
            label = page.locator("[data-playall='a-globe-6']").inner_text()
            check("대답 모두 듣기 시작", "멈추기" in label, label)
            page.click("#stopAll")
            page.wait_for_timeout(200)

            # ── 나라와 문화 탭 ──
            page.click(".tab[data-tab='extra']")
            page.wait_for_timeout(500)
            check("나라와 문화 탭 표시", page.locator("#panel-extra").is_visible()
                  and not page.locator("#panel-dialogs").is_visible())
            ow = page.evaluate("document.documentElement.scrollWidth")
            check("데스크톱 가로 넘침 없음(나라와 문화)", ow <= 1280, f"scrollWidth={ow}")
            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            page.wait_for_timeout(1800)
            cimgs = page.evaluate("Array.from(document.querySelectorAll('.ccard-img img'))"
                                  ".map(i => i.naturalWidth)")
            check("나라 카드 그림 7장 로딩", len(cimgs) == 7 and all(w > 0 for w in cimgs), str(cimgs))
            culimgs = page.evaluate("Array.from(document.querySelectorAll('.cul-pic img'))"
                                    ".map(i => i.naturalWidth)")
            check("문화 카드 그림 24장 로딩", len(culimgs) == 24 and all(w > 0 for w in culimgs),
                  f"{len(culimgs)}장 / 실패 {sum(1 for w in culimgs if not w)}")
            page.evaluate("window.scrollTo(0, 0)")
            page.wait_for_timeout(300)
            page.locator("#sec-countries .group-head").scroll_into_view_if_needed()
            page.wait_for_timeout(300)
            page.locator("#sec-countries").screenshot(path=os.path.join(SHOTS, "09-countries.png"))
            page.locator("#sec-cultures").screenshot(path=os.path.join(SHOTS, "10-cultures.png"))

            page.locator(".crow-btn").first.click()
            page.wait_for_timeout(800)
            st = page.evaluate("window.__evDebug()")
            check("나라 수도 누르면 발음", st["time"] > 0.1 and "country-kr-capital" in st["src"], str(st["src"]))
            page.click("#stopAll")
            page.locator("[data-playall='countries-ask']").click()
            page.wait_for_timeout(700)
            label = page.locator("[data-playall='countries-ask']").inner_text()
            check("Ask a Partner 듣기 시작", "멈추기" in label, label)
            page.click("#stopAll")
            page.wait_for_timeout(200)

            page.locator(".cul-line").first.click()
            page.wait_for_timeout(800)
            st = page.evaluate("window.__evDebug()")
            check("문화 문장 누르면 발음", st["time"] > 0.1 and "culture-kr-culture" in st["src"], str(st["src"]))
            page.click("#stopAll")
            page.locator("[data-playall='cul-it']").click()
            page.wait_for_timeout(800)
            label = page.locator("[data-playall='cul-it']").inner_text()
            check("문화 이 나라 듣기 시작", "멈추기" in label, label)
            page.click("#stopAll")
            page.wait_for_timeout(200)
            page.locator("[data-playall='cultures-all']").click()
            page.wait_for_timeout(700)
            label = page.locator("[data-playall='cultures-all']").inner_text()
            check("문화 전체 듣기 시작", "멈추기" in label, label)
            page.click("#stopAll")
            page.wait_for_timeout(200)

            # 콘솔 오류 / 404
            page.wait_for_timeout(400)
            check("콘솔 오류 0건", len(errors) == 0, str(errors[:5]))
            check("HTTP 4xx/5xx 0건", len(bad) == 0, str(bad[:5]))

            # ── 모바일 ──
            m = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                    is_mobile=True, has_touch=True,
                                    user_agent=("Mozilla/5.0 (Linux; Android 13; SM-S911N) AppleWebKit/537.36 "
                                                "(KHTML, like Gecko) Chrome/120 Mobile Safari/537.36"))
            mp = m.new_page()
            merr, mbad = [], []
            mp.on("console", lambda x: merr.append(x.text) if x.type == "error" else None)
            mp.on("pageerror", lambda e: merr.append("pageerror: " + str(e)))
            mp.on("response", lambda r: mbad.append(f"{r.status} {r.url}") if r.status >= 400 else None)
            mp.goto(BASE + "/index.html", wait_until="networkidle")
            mp.screenshot(path=os.path.join(SHOTS, "11-mobile-top.png"))
            mp.locator(".mapsec").screenshot(path=os.path.join(SHOTS, "12-mobile-map.png"))
            ow = mp.evaluate("document.documentElement.scrollWidth")
            check("모바일 가로 넘침 없음(지도)", ow <= 391, f"scrollWidth={ow}")

            mp.locator(".pin[data-word='world-08']").first.tap()
            mp.wait_for_timeout(1000)
            st = mp.evaluate("window.__evDebug()")
            check("모바일 핀 → 발음", st["time"] > 0.1 and "world-08" in st["src"], str(st["src"]))
            mp.click("#stopAll")

            mp.locator("#sec-bills").scroll_into_view_if_needed()
            mp.wait_for_timeout(400)
            mp.locator("#sec-bills").screenshot(path=os.path.join(SHOTS, "13-mobile-bills.png"))
            mp.locator(".note").first.tap()
            mp.wait_for_timeout(800)
            st = mp.evaluate("window.__evDebug()")
            check("모바일 지폐 타일 재생", st["time"] > 0.1 and "bills-usd-b01" in st["src"], str(st["src"]))
            mp.click("#stopAll")
            ow = mp.evaluate("document.documentElement.scrollWidth")
            check("모바일 가로 넘침 없음(지폐)", ow <= 391, f"scrollWidth={ow}")

            mp.locator(".group").nth(5).scroll_into_view_if_needed()
            mp.wait_for_timeout(400)
            mp.screenshot(path=os.path.join(SHOTS, "14-mobile-words.png"))
            mp.locator(".wcard").nth(0).tap()
            mp.wait_for_timeout(700)
            st = mp.evaluate("window.__evDebug()")
            check("모바일 위치 단어 재생", st["time"] > 0.1 and not st["paused"], str(st))
            mp.click("#stopAll")

            mp.locator(".tab[data-tab='dialogs']").tap()
            mp.wait_for_timeout(600)
            mp.locator("#d-where .choice").first.scroll_into_view_if_needed()
            mp.wait_for_timeout(400)
            mp.screenshot(path=os.path.join(SHOTS, "15-mobile-answers.png"))
            mp.locator("#d-where .choice .answer[data-answer='5']").tap()
            mp.wait_for_timeout(900)
            st = mp.evaluate("window.__evDebug()")
            check("모바일 대답 재생", st["time"] > 0.1 and "where-08-5" in st["src"], str(st["src"]))
            mp.click("#stopAll")
            ow = mp.evaluate("document.documentElement.scrollWidth")
            check("모바일 가로 넘침 없음(대화)", ow <= 391, f"scrollWidth={ow}")

            mp.locator(".tab[data-tab='extra']").tap()
            mp.wait_for_timeout(600)
            ow = mp.evaluate("document.documentElement.scrollWidth")
            check("모바일 가로 넘침 없음(나라·문화)", ow <= 391, f"scrollWidth={ow}")
            mp.locator("#sec-countries .country-grid").scroll_into_view_if_needed()
            mp.wait_for_timeout(500)
            mp.screenshot(path=os.path.join(SHOTS, "16-mobile-countries.png"))
            mp.locator(".culcard").first.scroll_into_view_if_needed()
            mp.wait_for_timeout(600)
            mp.screenshot(path=os.path.join(SHOTS, "17-mobile-cultures.png"))
            mp.locator(".cul-line").first.tap()
            mp.wait_for_timeout(800)
            st = mp.evaluate("window.__evDebug()")
            check("모바일 문화 문장 재생", st["time"] > 0.1 and "culture-kr-culture" in st["src"], str(st["src"]))
            mp.click("#stopAll")
            ow = mp.evaluate("document.documentElement.scrollWidth")
            check("모바일 가로 넘침 없음(전체)", ow <= 391, f"scrollWidth={ow}")
            check("모바일 콘솔 오류 0건", len(merr) == 0, str(merr[:5]))
            check("모바일 HTTP 4xx 0건", len(mbad) == 0, str(mbad[:5]))
            m.close()
            browser.close()
    finally:
        srv.terminate()
        srv.wait(timeout=5)

    okn = sum(1 for _, ok, _ in results if ok)
    print(f"\n{okn}/{len(results)} 통과")
    return 0 if okn == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
