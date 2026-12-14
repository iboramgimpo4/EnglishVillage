#!/usr/bin/env python3
"""단어 카드 위쪽에 넣을 그림을 만든다(명소·자연·엑스포).

images CLI 로 PNG 를 받아 카드용 JPEG(가로 640px)로 줄여 assets/img/cards/ 에 저장한다.
이미 파일이 있으면 건너뛴다(--force 로 다시 생성).

사용:
  python3 tools/gen_thumbs.py               # 없는 것만
  python3 tools/gen_thumbs.py castle booth  # 골라서
  python3 tools/gen_thumbs.py --force       # 전부 다시
"""
import argparse
import json
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN_DIR = os.path.join(ROOT, "assets", "_gen")
IMG_DIR = os.path.join(ROOT, "assets", "img", "cards")

STYLE = ("bright cheerful children's educational illustration, soft pastel colors, friendly rounded "
         "shapes, clean and simple, lots of light, centered subject, wide horizontal composition, "
         "no text, no letters, no words, no numbers, no watermark")

JOBS = {
    # ── 대륙별 명소와 자연 ──
    "himalaya": "Snow-capped Himalayan mountain peaks with colorful prayer flags and a small trail, blue sky",
    "great-wall": "The Great Wall of China winding along green mountain ridges, watchtowers, clear day",
    "castle": "A fairy-tale European stone castle with tall towers on a green hill, a small flag on top",
    "eiffel-tower": "The Eiffel Tower in Paris with spring trees, a small park and warm daylight",
    "sahara-desert": "Golden Sahara desert dunes with a camel caravan and a palm oasis",
    "safari": "A safari jeep watching lions, zebras and giraffes on an African savanna, acacia tree",
    "pyramid": "The great pyramids of Giza in Egypt with warm sand and a clear blue sky",
    "grand-canyon": "The Grand Canyon with layered red rock cliffs and a winding river far below",
    "statue-of-liberty": "The Statue of Liberty on its island in New York harbor with a boat passing",
    "amazon-rainforest": "The Amazon rainforest with a wide river, dense green trees and colorful macaws",
    "coral-reef": "A colorful coral reef with tropical fish and clear turquoise water, sunny",
    "kangaroo": "A cute kangaroo with a joey in its pouch on a sunny Australian grassland",
    "sydney-opera-house": "The Sydney Opera House beside the harbor with sailboats and a blue sky",
    "iceberg": "A big white iceberg floating in a cold blue polar sea with small ice pieces",
    "penguin": "A group of emperor penguins standing on Antarctic ice with snow and blue water",
    # ── 세계 문화 엑스포 ──
    "expo": "Colorful world expo tents and flag garlands with children walking between them, festive",
    "booth": "A small colorful country booth with a wooden counter, flag garland and small display shelves",
    "visitor": "A smiling child visitor with a small backpack and a passport, looking around happily",
    "stamp": "A round rubber stamp with a wooden handle and a passport page covered with colorful stamps",
    "passport": "An open passport booklet with colorful stamp marks and a tiny airplane charm, no readable text",
    "poster": "A colorful travel poster pinned on a board showing a small landmark, blank banner, no text",
    "landmark": "A row of miniature world landmarks: Eiffel Tower, Great Wall, pyramids and a statue",
    "cuisine": "A table with dishes from different countries: noodles, tacos, pasta, rice and fruit",
    "goods": "Small souvenirs and goods arranged neatly on a booth counter: cups, fans, magnets, dolls",
    "culture": "Children in traditional clothes from several countries dancing and smiling together",
    "traditional": "Traditional clothes and instruments from around the world: hanbok, kimono, drum, fan",
    "representative": "A smiling child wearing a plain sash standing beside a small country flag",
    "flag": "A string of colorful country flags hanging across a bright sky",
    "souvenir": "Souvenir keychains, magnets and a snow globe on a small shop counter",
    # ── 지도·방위(수업 활동) ──
    "relay": "Children in a classroom doing a relay race with puzzle pieces, passing pieces to teammates, "
             "cheerful teamwork, world map on the wall",
    "puzzle": "A colorful world map jigsaw puzzle half finished on a bright table with loose pieces around it",
    # ── 묶음 머리 그림 ──
    "continents": "A big colorful globe showing all continents and oceans, small landmark icons around it, "
                  "a compass and a starfish beside it, classroom friendly",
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
        if ok and os.path.exists(path) and os.path.getsize(path) > 30_000:
            return path
        print(f"  retry {attempt}/{retries} {out_rel}: {p.stdout.strip()[:160]} {p.stderr.strip()[:160]}",
              flush=True)
    return None


def to_web_jpeg(src, dst, width=640, max_kb=58):
    im = Image.open(src).convert("RGB")
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    for q in (84, 80, 76, 72, 68, 64):
        im.save(dst, "JPEG", quality=q, progressive=True, optimize=True)
        if os.path.getsize(dst) / 1024 <= max_kb:
            break
    return im.size, os.path.getsize(dst) / 1024


def one(key):
    prompt = JOBS[key]
    out_png = os.path.join(GEN_DIR, "cards", key + ".png")
    rel_png = os.path.relpath(out_png, ROOT)
    print(f"[{key}] 생성 중…", flush=True)
    got = run_images(prompt + ", " + STYLE, rel_png)
    if not got:
        print(f"[{key}] 실패", flush=True)
        return key, False
    size, kb = to_web_jpeg(got, os.path.join(IMG_DIR, key + ".jpg"))
    print(f"[{key}] OK {size[0]}x{size[1]} {kb:.0f}KB", flush=True)
    return key, True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("keys", nargs="*")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--workers", type=int, default=3)
    args = ap.parse_args()

    keys = args.keys or list(JOBS)
    todo = []
    for k in keys:
        if k not in JOBS:
            raise SystemExit(f"unknown key {k}")
        dst = os.path.join(IMG_DIR, k + ".jpg")
        if os.path.exists(dst) and not args.force:
            print(f"[{k}] 이미 있음 — 건너뜀")
            continue
        todo.append(k)

    if not todo:
        print("새로 만들 그림이 없습니다.")
        return 0

    results = {}
    with ThreadPoolExecutor(max_workers=min(args.workers, len(todo))) as ex:
        for k, ok in ex.map(one, todo):
            results[k] = ok
    bad = [k for k, ok in results.items() if not ok]
    print("실패:", bad if bad else "없음")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
