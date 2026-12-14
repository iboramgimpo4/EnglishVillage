#!/usr/bin/env python3
"""배포된 GitHub Pages 주소를 실제로 열어 확인한다.

  python3 tools/test_live.py
  python3 tools/test_live.py https://iboramgimpo4.github.io/EnglishVillage/

확인: 200 응답, 단어/대화 수, 음성 재생(라이브 mp3), 배속·해석 토글, 탭, 콘솔 오류 0건,
      데스크톱·모바일 스크린샷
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
N_PINS = len(DATA["mapPins"])

results = []


def check(name, ok, detail=""):
    results.append(ok)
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
        check("대화 문장", page.locator(".dline").count() == N_LINES - 2, page.locator(".dline").count())
        check("지도 핀", page.locator(".pin").count() == N_PINS, page.locator(".pin").count())
        check("골라 말하는 대답", page.locator(".answer").count() == N_ANSWERS, page.locator(".answer").count())

        page.screenshot(path=os.path.join(SHOTS, "10-live-desktop-top.png"))
        page.locator(".mapsec").screenshot(path=os.path.join(SHOTS, "16-live-map-desktop.png"))

        # 지도 핀 → 발음 + 카드
        page.click(".pin[data-word='world-08']")
        page.wait_for_timeout(1100)
        st = page.evaluate("window.__evDebug()")
        check("라이브 지도 핀 → 발음", st["time"] > 0.1 and "world-08" in st["src"], st["src"])
        page.click("#stopAll")

        # 카드 그림 로딩
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        page.wait_for_timeout(1800)
        imgs = page.evaluate("Array.from(document.querySelectorAll('.thumb img')).map(i => i.naturalWidth)")
        check("라이브 카드 그림 로딩", len(imgs) > 25 and all(w > 0 for w in imgs),
              f"{len(imgs)}장 / 실패 {sum(1 for w in imgs if not w)}")
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(300)
        page.locator(".wcard").first.click()
        page.wait_for_timeout(900)
        st = page.evaluate("window.__evDebug()")
        check("라이브 음성 재생", st["time"] > 0.1 and not st["paused"], st)

        page.evaluate("document.querySelector('#panel-words .group').scrollIntoView({block:'start'})")
        page.wait_for_timeout(600)
        page.screenshot(path=os.path.join(SHOTS, "11-live-desktop-words.png"))

        page.click(".tab[data-tab='dialogs']")
        page.wait_for_timeout(700)
        page.evaluate("document.querySelector('.dialog').scrollIntoView({block:'start'})")
        page.wait_for_timeout(400)
        page.screenshot(path=os.path.join(SHOTS, "12-live-desktop-dialogs.png"))
        page.locator(".dline").first.click()
        page.wait_for_timeout(800)
        st = page.evaluate("window.__evDebug()")
        check("라이브 대화 재생", st["time"] > 0.1 and not st["paused"], st)
        page.click("#stopAll")

        # 대답 고르기 → 라이브 음성
        page.locator(".choice").first.scroll_into_view_if_needed()
        page.wait_for_timeout(300)
        page.locator(".choice .answer[data-answer='4']").click()
        page.wait_for_timeout(900)
        st = page.evaluate("window.__evDebug()")
        check("라이브 대답 재생", st["time"] > 0.1 and "globe-06-4" in st["src"], st["src"])
        page.locator(".choice").first.screenshot(path=os.path.join(SHOTS, "17-live-answers.png"))
        page.click("#stopAll")

        check("콘솔 오류 0건", not errs, errs[:5])
        check("4xx/5xx 0건", not bad, bad[:5])

        m = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True,
                          has_touch=True,
                          user_agent=("Mozilla/5.0 (Linux; Android 13; SM-S911N) AppleWebKit/537.36 "
                                      "(KHTML, like Gecko) Chrome/120 Mobile Safari/537.36"))
        mp = m.new_page()
        merr = []
        mp.on("console", lambda x: merr.append(x.text) if x.type == "error" else None)
        mp.goto(URL, wait_until="networkidle")
        mp.screenshot(path=os.path.join(SHOTS, "13-live-mobile-top.png"))
        mp.locator(".mapsec").screenshot(path=os.path.join(SHOTS, "18-live-map-mobile.png"))
        ow = mp.evaluate("document.documentElement.scrollWidth")
        check("모바일 가로 넘침 없음", ow <= 391, ow)
        mp.locator(".group").first.scroll_into_view_if_needed()
        mp.wait_for_timeout(400)
        mp.screenshot(path=os.path.join(SHOTS, "14-live-mobile-words.png"))
        mp.locator(".tab[data-tab='dialogs']").tap()
        mp.wait_for_timeout(600)
        mp.evaluate("document.querySelector('.dialog').scrollIntoView({block:'start'})")
        mp.wait_for_timeout(400)
        mp.screenshot(path=os.path.join(SHOTS, "15-live-mobile-dialogs.png"))
        check("모바일 콘솔 오류 0건", not merr, merr[:5])
        m.close()
        b.close()
    print(f"\n{sum(results)}/{len(results)} 통과")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
