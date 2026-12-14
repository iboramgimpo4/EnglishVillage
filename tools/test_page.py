#!/usr/bin/env python3
"""영어마을 사전 연습 페이지 자체 점검 (Playwright).

로컬 서버로 띄워 데스크톱·모바일 화면에서
  - 콘솔 오류 0건, 404 요청 0건
  - 단어 카드 수 / 대화 문장 수
  - 단어·예문·대화 재생(실제 currentTime 증가), 배속 변경 반영
  - 1회/2회 반복, 해석 숨기기, 탭 전환, 전체 듣기/멈추기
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
N_LINES = sum(len(d["lines"]) for d in DATA["dialogs"])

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

            check("단어 카드 수", page.locator(".wcard").count() == N_WORDS,
                  f"{page.locator('.wcard').count()} / {N_WORDS}")
            check("대화 문장 수", page.locator(".dline").count() == N_LINES,
                  f"{page.locator('.dline').count()} / {N_LINES}")
            check("그룹 3개", page.locator(".group").count() == 3)
            check("대화 4상황", page.locator(".dialog").count() == 4)

            # 그림 로딩(아래쪽 그림은 lazy 로딩이라 끝까지 내려서 확인)
            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            page.wait_for_timeout(900)
            imgs = page.evaluate("Array.from(document.images).map(i => [i.src.split('/').pop(), i.naturalWidth])")
            page.evaluate("window.scrollTo(0, 0)")
            page.wait_for_timeout(300)
            check("삽화 로딩(히어로·단어)", all(w > 0 for _, w in imgs[:7]) and len(imgs) >= 7, str(imgs[:7]))

            page.screenshot(path=os.path.join(SHOTS, "01-desktop-top.png"))
            page.locator(".tabs").scroll_into_view_if_needed()
            page.wait_for_timeout(350)
            page.screenshot(path=os.path.join(SHOTS, "02-desktop-words.png"))

            # 단어 재생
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
            check("해석 숨기기", hidden == "none", hidden)
            page.screenshot(path=os.path.join(SHOTS, "03-desktop-hide-ko.png"))
            page.click("#koSeg button[data-ko='show']")

            # 2회 반복: 한 번 재생이 끝나면 자동으로 다시 시작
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

            # 문장 듣기 버튼
            page.locator(".wcard .ex-btn").first.click()
            page.wait_for_timeout(700)
            st = page.evaluate("window.__evDebug()")
            check("예문 재생", st["time"] > 0.1 and not st["paused"], str(st))
            page.click("#stopAll")

            # 그룹 전체 듣기
            page.locator("[data-playall='w-globe']").first.click()
            page.wait_for_timeout(700)
            label = page.locator("[data-playall='w-globe']").first.inner_text()
            check("전체 듣기 시작", "멈추기" in label, label)
            page.wait_for_timeout(1200)
            check("전체 듣기 진행 표시", "/" in page.locator("[data-playall='w-globe']").first.inner_text(),
                  page.locator("[data-playall='w-globe']").first.inner_text())
            page.locator("[data-playall='w-globe']").first.click()
            page.wait_for_timeout(250)
            check("전체 듣기 멈춤", "전체" in page.locator("[data-playall='w-globe']").first.inner_text())

            # 대화 탭
            page.click(".tab[data-tab='dialogs']")
            page.wait_for_timeout(500)
            check("대화 탭 표시", page.locator("#panel-dialogs").is_visible()
                  and not page.locator("#panel-words").is_visible())
            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            page.wait_for_timeout(900)
            dimgs = page.evaluate("Array.from(document.images).map(i => [i.src.split('/').pop(), i.naturalWidth])")
            check("삽화 5장 모두 로딩", all(w > 0 for _, w in dimgs), str(dimgs))
            page.locator("#panel-dialogs").scroll_into_view_if_needed()
            page.wait_for_timeout(300)
            page.screenshot(path=os.path.join(SHOTS, "04-desktop-dialogs.png"))

            page.locator(".dline").first.click()
            page.wait_for_timeout(800)
            st = page.evaluate("window.__evDebug()")
            check("대화 문장 재생", st["time"] > 0.1 and not st["paused"], str(st))
            page.click("#stopAll")
            page.wait_for_timeout(200)

            page.locator("[data-playall='d-money']").click()
            page.wait_for_timeout(900)
            check("대화 전체 듣기", "멈추기" in page.locator("[data-playall='d-money']").inner_text())
            page.click("#stopAll")

            # 콘솔 오류 / 404
            page.wait_for_timeout(500)
            check("콘솔 오류 0건", len(errors) == 0, str(errors[:5]))
            check("HTTP 4xx/5xx 0건", len(bad) == 0, str(bad[:5]))

            # ── 모바일 ──
            m = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                    is_mobile=True, has_touch=True,
                                    user_agent=("Mozilla/5.0 (Linux; Android 13; SM-S911N) AppleWebKit/537.36 "
                                                "(KHTML, like Gecko) Chrome/120 Mobile Safari/537.36"))
            mp = m.new_page()
            merr = []
            mp.on("console", lambda x: merr.append(x.text) if x.type == "error" else None)
            mp.on("pageerror", lambda e: merr.append("pageerror: " + str(e)))
            mp.goto(BASE + "/index.html", wait_until="networkidle")
            mp.screenshot(path=os.path.join(SHOTS, "05-mobile-top.png"))
            mp.locator(".group").first.scroll_into_view_if_needed()
            mp.wait_for_timeout(300)
            mp.screenshot(path=os.path.join(SHOTS, "06-mobile-words.png"))
            mp.locator(".wcard").first.tap()
            mp.wait_for_timeout(800)
            st = mp.evaluate("window.__evDebug()")
            check("모바일 단어 재생", st["time"] > 0.1 and not st["paused"], str(st))
            mp.locator(".tab[data-tab='dialogs']").tap()
            mp.wait_for_timeout(600)
            mp.locator(".dialog").first.scroll_into_view_if_needed()
            mp.wait_for_timeout(300)
            mp.screenshot(path=os.path.join(SHOTS, "07-mobile-dialogs.png"))
            # 가로 넘침 없음
            ow = mp.evaluate("document.documentElement.scrollWidth")
            check("모바일 가로 넘침 없음", ow <= 391, f"scrollWidth={ow}")
            check("모바일 콘솔 오류 0건", len(merr) == 0, str(merr[:5]))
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
