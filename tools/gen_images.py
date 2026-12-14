#!/usr/bin/env python3
"""영어마을 사전 연습 페이지에 넣을 삽화를 만든다.

images CLI 로 PNG 를 받아 웹용 JPEG(가로 1200px, quality 조정)로 줄여
assets/img/ 에 저장한다. 이미 파일이 있으면 건너뛴다(--force 로 다시 생성).

사용:
  python3 tools/gen_images.py            # 없는 것만
  python3 tools/gen_images.py --force    # 전부 다시
  python3 tools/gen_images.py map money  # 골라서
"""
import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN_DIR = os.path.join(ROOT, "assets", "_gen")
IMG_DIR = os.path.join(ROOT, "assets", "img")

STYLE = ("bright, cheerful children's educational illustration, soft pastel colors, "
         "friendly rounded shapes, clean and simple, lots of light, no text, no letters, no words, "
         "no watermark, wide horizontal composition")

JOBS = {
    "hero": ("A group of happy elementary school children of many nationalities holding small flags "
             "and a big world map, standing in front of colorful world expo booths, welcoming and warm",
             "hero.jpg"),
    "map": ("A colorful world map seen from above with the six continents and five oceans, cute little "
            "landmarks and animals on each continent, a small globe and compass beside it, "
            "classroom-friendly and easy to point at", "world-map.jpg"),
    "money": ("World currencies spread on a bright table: dollar, euro, pound, yen, yuan, rupee notes and "
              "coins, next to a friendly exchange booth counter with a small sign board (blank), "
              "a smiling cashier and a child handing a banknote", "currency.jpg"),
    "expo": ("A world culture expo booth with a small flag garland, a passport booklet open with colorful "
             "stamp marks, a rubber stamp and colorful souvenirs on the counter, a smiling booth helper "
             "giving a stamp to a child", "expo.jpg"),
    "landmark": ("Famous world landmarks around the globe - Eiffel Tower, Taj Mahal, Great Wall, "
                 "Statue of Liberty, pyramids - with traditional foods from different countries on a table "
                 "in the foreground, delicious and inviting", "landmarks.jpg"),
}


def run_images(prompt, out_rel, retries=3):
    ws_rel = os.path.relpath(os.path.join(ROOT, out_rel), "/workspace")
    os.makedirs(os.path.dirname(os.path.join(ROOT, out_rel)), exist_ok=True)
    for attempt in range(1, retries + 1):
        p = subprocess.run(["images", prompt, "--out", ws_rel], cwd="/workspace",
                           capture_output=True, text=True, timeout=280)
        path = os.path.join("/workspace", ws_rel)
        try:
            res = json.loads(p.stdout.strip().splitlines()[-1])
            ok = bool(res.get("ok"))
        except Exception:  # noqa: BLE001
            ok = False
        if ok and os.path.exists(path) and os.path.getsize(path) > 40_000:
            return path
        print(f"  retry {attempt}/{retries} {out_rel}: {p.stdout.strip()[:200]} {p.stderr.strip()[:200]}",
              flush=True)
    return None


def to_web_jpeg(src, dst, width=1200, max_kb=190):
    im = Image.open(src).convert("RGB")
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    for q in (84, 80, 76, 72, 68):
        im.save(dst, "JPEG", quality=q, progressive=True, optimize=True)
        if os.path.getsize(dst) / 1024 <= max_kb:
            break
    return im.size, os.path.getsize(dst) / 1024


def one(key):
    prompt, fname = JOBS[key]
    out_png = os.path.join(GEN_DIR, fname.replace(".jpg", ".png"))
    rel_png = os.path.relpath(out_png, ROOT)
    print(f"[{key}] 생성 중…", flush=True)
    got = run_images(prompt + ", " + STYLE, rel_png)
    if not got:
        print(f"[{key}] 실패", flush=True)
        return key, False
    size, kb = to_web_jpeg(got, os.path.join(IMG_DIR, fname))
    print(f"[{key}] OK {fname} {size[0]}x{size[1]} {kb:.0f}KB", flush=True)
    return key, True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("keys", nargs="*")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    keys = args.keys or list(JOBS)
    todo = []
    for k in keys:
        if k not in JOBS:
            raise SystemExit(f"unknown key {k}")
        dst = os.path.join(IMG_DIR, JOBS[k][1])
        if os.path.exists(dst) and not args.force:
            print(f"[{k}] 이미 있음 — 건너뜀")
            continue
        todo.append(k)

    if not todo:
        print("새로 만들 그림이 없습니다.")
        return 0

    results = {}
    with ThreadPoolExecutor(max_workers=min(3, len(todo))) as ex:
        for k, ok in ex.map(one, todo):
            results[k] = ok
    bad = [k for k, ok in results.items() if not ok]
    print("실패:", bad if bad else "없음")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
