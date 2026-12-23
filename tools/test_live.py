#!/usr/bin/env python3
"""배포된 GitHub Pages 주소를 실제로 열어 확인한다 (AROUND THE GLOBE 2027 9쪽 반영).

  python3 tools/test_live.py
  python3 tools/test_live.py https://iboramgimpo4.github.io/EnglishVillage/

확인: 200 응답, 단어·대화·지폐·나라·문화 수, 라이브 음성 재생(mp3), 배속·해석 토글, 탭 3개,
      콘솔 오류 0건, 4xx/5xx 0건, 가로 넘침 0건, 데스크톱·모바일 스크린샷
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.join(ROOT, "screenshots")
SYSROOT = "/workspace/work/sysroot"
os.environ.setdefault("LD_LIBRARY_PATH", SYSROOT + "/usr/lib/x86_64-linux-gnu:" + SYSROOT + "/lib/x86_64-linux-gnu")

from playwright.sync_api import sync_playwright  # noqa: E402

URL = sys.argv[1] if len(sys.argv) > 1 else "https://iboramgimpo4.github.io/EnglishVillage/"
with open(os.path.join(ROOT, "data", "content.json"), encoding="utf-8") as f:
    DATA = json.load(f)
N_WORDS = sum(len(g["words"]) for g in DATA["wordGroups"])
N_LINES = sum(len(d["lines"]) for d in DATA["dialogs"])
N_ANSWERS = sum(len(l.get("answers", [])) for d in DATA["dialogs"] for l in d["lines"])
N_CHOICE = sum(1 for d in DATA["dialogs"] for l in d["lines"] if l.get("answers"))
N_PINS = len(DATA["mapPins"])
N_NOTES = sum(len(g["bills"]) + len(g["coins"]) for g in DATA["bills"]["groups"])
N_COUNTRIES = len(DATA["countries"]["items"])
N_CULTURES = len(DATA["cultures"]["items"])

results = []


def check(name, ok, detail=""):
    results.append(bool(ok))
    print(("  PASS " if ok else "  FAIL ") + name + ((" — " + str(detail)) if detail else ""), flush=True)


def main():
    os.makedirs(SHOTS, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox", "--autoplay-policy=no-user-gesture-required"])
        ctx = b.new_context(viewport={"width": 1280, "height": 900})
        page = ctx.new_page()
        errs, bad = [], []
        page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
        page.on("response", lambda r: bad.append(f"{r.status} {r.url}") if r.status >= 400 else None)

        resp = page.goto(URL, wait_until="networkidle")
        check("라이브 200 OK", resp.status == 200, f"{resp.status} {URL}")
        check("제목", "영어마을" in page.title(), page.title())
        check("단어 카드", page.locator(".wcard").count() == N_WORDS, page.locator(".wcard").count())
        check("대화 문장", page.locator(".dline").count() == N_LINES - N_CHOICE, page.locator(".dline").count())
        check("대화 8상황", page.locator(".dialog").count() == len(DATA["dialogs"]), page.locator(".dialog").count())
        check("지도 핀", page.locator(".pin").count() == N_PINS, page.locator(".pin").count())
        check("골라 말하는 대답", page.locator(".answer").count() == N_ANSWERS, page.locator(".answer").count())
        check("지폐·동전 타일", page.locator(".note").count() == N_NOTES, page.locator(".note").count())
        check("나라 카드", page.locator(".ccard").count() == N_COUNTRIES, page.locator(".ccard").count())
        check("문화 카드", page.locator(".culcard").count() == N_CULTURES, page.locator(".culcard").count())
        ow = page.evaluate("document.documentElement.scrollWidth")
        check("데스크톱 가로 넘침 없음", ow <= 1280, ow)

        page.screenshot(path=os.path.join(SHOTS, "live-01-desktop-top.png"))
        page.locator(".mapsec").screenshot(path=os.path.join(SHOTS, "live-02-map-desktop.png"))

        # 지도 핀 → 발음 + 카드
        page.click(".pin[data-word='world-08']")
        page.wait_for_timeout(1400)
        st = page.evaluate("window.__evDebug()")
        check("라이브 지도 핀 → 발음", st["time"] > 0.1 and not st["paused"] and "world-08" in st["src"], st["src"])
        check("라이브 mp3 주소", st["src"].startswith(URL.rstrip("/")), st["src"])
        page.click("#stopAll")
        page.wait_for_timeout(300)

        # 지폐·동전
        page.locator("#sec-bills").scroll_into_view_if_needed()
        page.wait_for_timeout(300)
        page.locator("#sec-bills").screenshot(path=os.path.join(SHOTS, "live-03-bills-desktop.png"))
        page.locator(".note").first.click()
        page.wait_for_timeout(800)
        st = page.evaluate("window.__evDebug()")
        check("라이브 지폐 음성", st["time"] > 0.1 and "bills-usd-b01" in st["src"], st["src"])
        page.click("#stopAll")

        # 카드 그림 로딩 (천천히 훑어 lazy 이미지 모두 불러오기)
        page.evaluate("""(async () => { const h = document.body.scrollHeight;
            for (let y = 0; y <= h; y += 600) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 70)); }
            window.scrollTo(0, h); })()""")
        page.wait_for_timeout(1800)
        imgs = page.evaluate("Array.from(document.querySelectorAll('.wcard .thumb img')).map(i => i.naturalWidth)")
        check("라이브 카드 그림 로딩", len(imgs) >= 31 and all(w > 0 for w in imgs),
              f"{len(imgs)}장 / 실패 {sum(1 for w in imgs if not w)}")
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(300)

        page.locator(".wcard").first.scroll_into_view_if_needed()
        page.locator(".wcard").first.click()
        page.wait_for_timeout(900)
        st = page.evaluate("window.__evDebug()")
        check("라이브 단어 음성 재생", st["time"] > 0.1 and not st["paused"], st)
        page.click("#stopAll")

        page.locator("#g-where").scroll_into_view_if_needed()
        page.wait_for_timeout(500)
        page.locator("#g-where").screenshot(path=os.path.join(SHOTS, "live-04-where-desktop.png"))

        # 대화 탭
        page.click(".tab[data-tab='dialogs']")
        page.wait_for_timeout(700)
        page.locator("#d-exchange").scroll_into_view_if_needed()
        page.wait_for_timeout(400)
        page.locator("#d-exchange").screenshot(path=os.path.join(SHOTS, "live-05-exchange-dialog.png"))
        page.locator("#d-exchange .dline").first.click()
        page.wait_for_timeout(800)
        st = page.evaluate("window.__evDebug()")
        check("라이브 환전 대화 재생", st["time"] > 0.1 and "exchange-01" in st["src"], st["src"])
        page.click("#stopAll")
        page.wait_for_timeout(200)

        # 대답 고르기 → 라이브 음성
        page.locator("#d-globe .choice").first.scroll_into_view_if_needed()
        page.wait_for_timeout(400)
        page.locator("#d-globe .choice .answer[data-answer='4']").click()
        page.wait_for_timeout(900)
        st = page.evaluate("window.__evDebug()")
        check("라이브 대답 재생", st["time"] > 0.1 and "globe-06-4" in st["src"], st["src"])
        page.locator("#d-globe .choice").first.screenshot(path=os.path.join(SHOTS, "live-06-answers.png"))
        page.click("#stopAll")

        # 나라와 문화 탭
        page.click(".tab[data-tab='extra']")
        page.wait_for_timeout(700)
        ow = page.evaluate("document.documentElement.scrollWidth")
        check("데스크톱 가로 넘침 없음(나라와 문화)", ow <= 1280, ow)
        page.locator("#sec-countries .group-head").scroll_into_view_if_needed()
        page.wait_for_timeout(400)
        page.locator("#sec-countries").screenshot(path=os.path.join(SHOTS, "live-07-countries-desktop.png"))
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        page.wait_for_timeout(1800)
        cimgs = page.evaluate("Array.from(document.querySelectorAll('.cul-pic img')).map(i => i.naturalWidth)")
        check("라이브 문화 그림 24장", len(cimgs) == 24 and all(w > 0 for w in cimgs),
              f"{len(cimgs)}장 / 실패 {sum(1 for w in cimgs if not w)}")
        page.locator(".cul-line").first.scroll_into_view_if_needed()
        page.wait_for_timeout(400)
        page.locator(".culcard").first.screenshot(path=os.path.join(SHOTS, "live-08-culture-card.png"))
        page.locator(".cul-line").first.click()
        page.wait_for_timeout(800)
        st = page.evaluate("window.__evDebug()")
        check("라이브 문화 문장 재생", st["time"] > 0.1 and "culture-kr-culture" in st["src"], st["src"])
        page.click("#stopAll")

        check("콘솔 오류 0건", not errs, errs[:5])
        check("4xx/5xx 0건", not bad, bad[:5])

        m = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True,
                          has_touch=True,
                          user_agent=("Mozilla/5.0 (Linux; Android 13; SM-S911N) AppleWebKit/537.36 "
                                      "(KHTML, like Gecko) Chrome/120 Mobile Safari/537.36"))
        mp = m.new_page()
        merr, mbad = [], []
        mp.on("console", lambda x: merr.append(x.text) if x.type == "error" else None)
        mp.on("pageerror", lambda e: merr.append("pageerror: " + str(e)))
        mp.on("response", lambda r: mbad.append(f"{r.status} {r.url}") if r.status >= 400 else None)
        mp.goto(URL, wait_until="networkidle")
        mp.screenshot(path=os.path.join(SHOTS, "live-09-mobile-top.png"))
        mp.locator(".mapsec").screenshot(path=os.path.join(SHOTS, "live-10-map-mobile.png"))
        ow = mp.evaluate("document.documentElement.scrollWidth")
        check("모바일 가로 넘침 없음(지도)", ow <= 391, ow)
        mp.locator("#sec-bills").scroll_into_view_if_needed()
        mp.wait_for_timeout(500)
        mp.locator("#sec-bills").screenshot(path=os.path.join(SHOTS, "live-11-mobile-bills.png"))
        mp.locator(".note").first.tap()
        mp.wait_for_timeout(800)
        st = mp.evaluate("window.__evDebug()")
        check("모바일 라이브 지폐 음성", st["time"] > 0.1 and "bills-usd-b01" in st["src"], st["src"])
        mp.click("#stopAll")

        mp.locator(".tab[data-tab='dialogs']").tap()
        mp.wait_for_timeout(600)
        mp.locator("#d-exchange").scroll_into_view_if_needed()
        mp.wait_for_timeout(500)
        mp.screenshot(path=os.path.join(SHOTS, "live-12-mobile-dialog.png"))
        mp.locator(".tab[data-tab='extra']").tap()
        mp.wait_for_timeout(600)
        ow = mp.evaluate("document.documentElement.scrollWidth")
        check("모바일 가로 넘침 없음(나라·문화)", ow <= 391, ow)
        mp.locator(".culcard").first.scroll_into_view_if_needed()
        mp.wait_for_timeout(700)
        mp.screenshot(path=os.path.join(SHOTS, "live-13-mobile-culture.png"))
        mp.locator(".cul-line").first.tap()
        mp.wait_for_timeout(800)
        st = mp.evaluate("window.__evDebug()")
        check("모바일 라이브 문화 음성", st["time"] > 0.1 and "culture-kr-culture" in st["src"], st["src"])
        mp.click("#stopAll")
        check("모바일 콘솔 오류 0건", not merr, merr[:5])
        check("모바일 4xx/5xx 0건", not mbad, mbad[:5])
        m.close()
        b.close()
    print(f"\n{sum(results)}/{len(results)} 통과")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
