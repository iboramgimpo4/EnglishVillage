#!/usr/bin/env python3
"""2027 자료의 문화 카드(명소·음식/물건) 그림과 새 묶음 머리 그림을 만든다.

images CLI 로 PNG 를 받아 카드용 JPEG(가로 640px)로 줄여 저장한다.
이미 파일이 있으면 건너뛴다(--force 로 다시 생성).

  문화 카드 그림 → assets/img/culture/<key>.jpg
  묶음 머리 그림 → assets/img/<key>.jpg  (키: h_exchange, h_moremoney, h_where, h_country)

사용:
  python3 tools/gen_culture_imgs.py               # 없는 것만
  python3 tools/gen_culture_imgs.py taco sushi    # 골라서
  python3 tools/gen_culture_imgs.py --force       # 전부 다시
"""
import argparse
import json
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN_DIR = os.path.join(ROOT, "assets", "_gen")

STYLE = ("bright cheerful children's educational illustration, soft pastel colors, friendly rounded "
         "shapes, clean and simple, lots of light, centered subject, wide horizontal composition, "
         "no text, no letters, no words, no numbers, no watermark")

STYLE_HEAD = ("bright cheerful children's educational illustration, soft pastel colors, friendly rounded "
              "shapes, clean and simple, lots of light, centered subject, wide horizontal composition, "
              "no watermark, no readable text")

# key -> (prompt, out_rel)
JOBS = {
    # ── 7~9/9 Cultures Around the Globe: 명소 ──
    "han-river": ("The Han River in Seoul, Korea, wide blue river with a long bridge, city skyline and green park along the bank, sunny day", "assets/img/culture/han-river.jpg"),
    "big-ben": ("Big Ben clock tower and the Houses of Parliament in London, green trees and a red double-decker bus, sunny day", "assets/img/culture/big-ben.jpg"),
    "machu-picchu": ("Machu Picchu Inca stone ruins on a green mountain ridge with terraces, blue sky and clouds, Peru", "assets/img/culture/machu-picchu.jpg"),
    "mount-fuji": ("Mount Fuji with snow on top, pink cherry blossom trees in the foreground and a calm blue lake, spring day in Japan", "assets/img/culture/mount-fuji.jpg"),
    "niagara-falls": ("Niagara Falls, a wide powerful waterfall with mist and a rainbow, green trees, sunny day", "assets/img/culture/niagara-falls.jpg"),
    "taj-mahal": ("The Taj Mahal, white marble domes and minarets, a long reflecting pool and garden path, blue sky, India", "assets/img/culture/taj-mahal.jpg"),
    "chichen-itza": ("El Castillo step pyramid of Chichen Itza on a green grassy field, blue sky with clouds, Mexico", "assets/img/culture/chichen-itza.jpg"),
    "colosseum": ("The Colosseum in Rome, ancient stone arches, green trees and a sunny blue sky, Italy", "assets/img/culture/colosseum.jpg"),
    # ── 7~9/9 Cultures Around the Globe: 음식·물건 ──
    "hanbok": ("A beautiful traditional Korean hanbok outfit, pink jacket and blue skirt, neatly displayed, soft pastel background", "assets/img/culture/hanbok.jpg"),
    "croissant": ("A golden flaky butter croissant on a small plate, warm bakery light, soft pastel background", "assets/img/culture/croissant.jpg"),
    "scone": ("Two golden scones with jam and cream on a small plate, cozy bakery style, soft pastel background", "assets/img/culture/scone.jpg"),
    "koshari": ("A bowl of Egyptian koshari with rice, lentils, pasta, tomato sauce and crispy onions, colorful bowl, soft pastel background", "assets/img/culture/koshari.jpg"),
    "popcorn": ("A red-and-white striped box full of fluffy yellow popcorn, soft pastel background", "assets/img/culture/popcorn.jpg"),
    "ceviche": ("A bowl of Peruvian ceviche with fish, red onion, corn and cilantro, lime wedges on the side, soft pastel background", "assets/img/culture/ceviche.jpg"),
    "koala": ("A cute gray koala hugging a tree branch with green eucalyptus leaves, soft pastel background, Australia", "assets/img/culture/koala.jpg"),
    "sushi": ("A wooden plate of assorted sushi, salmon and tuna nigiri and maki rolls with wasabi and pickled ginger, soft pastel background", "assets/img/culture/sushi.jpg"),
    "maple-syrup": ("A glass jar of golden maple syrup with a red maple leaf beside it, soft pastel background", "assets/img/culture/maple-syrup.jpg"),
    "samosa": ("A plate of crispy golden samosas with green chutney and cilantro, soft pastel background", "assets/img/culture/samosa.jpg"),
    "taco": ("Two Mexican tacos filled with meat, lettuce, tomato and cheese with lime wedges, soft pastel background", "assets/img/culture/taco.jpg"),
    "margherita-pizza": ("A whole Margherita pizza with tomato sauce, melted mozzarella, basil leaves and tomato slices, soft pastel background", "assets/img/culture/margherita-pizza.jpg"),
    # ── 새 묶음 머리 그림 ──
    "h_exchange": ("A friendly currency exchange counter with a smiling clerk, banknotes and coins, an exchange rate board with dollar, euro, pound and yen symbols, bright cheerful classroom illustration", "assets/img/exchange.jpg"),
    "h_moremoney": ("Colorful world flags, coins and banknotes from many countries arranged around a small globe, bright cheerful classroom illustration", "assets/img/moremoney.jpg"),
    "h_where": ("A bright classroom illustration of a compass with north south east west and orange dots and blue squares showing next to, between, above and in, soft pastel colors", "assets/img/where.jpg"),
    "h_country": ("A group of country flags around a world map with capital city markers, bright cheerful classroom illustration", "assets/img/country.jpg"),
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


def to_web_jpeg(src, dst, width=640, max_kb=64):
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
    prompt, out_rel = JOBS[key]
    style = STYLE_HEAD if key.startswith("h_") else STYLE
    out_png = os.path.join(GEN_DIR, os.path.basename(out_rel).replace(".jpg", ".png"))
    rel_png = os.path.relpath(out_png, ROOT)
    print(f"[{key}] 생성 중…", flush=True)
    got = run_images(prompt + ", " + style, rel_png)
    if not got:
        print(f"[{key}] 실패", flush=True)
        return key, False
    size, kb = to_web_jpeg(got, os.path.join(ROOT, out_rel))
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
        dst = os.path.join(ROOT, JOBS[k][1])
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
