#!/usr/bin/env python3
"""영어마을 사전 연습 페이지의 음원을 edge-tts 로 만든다.

data/content.json 이 원본이다. 문장이 바뀌면 다시 돌리면 바뀐 것만 새로 만든다.

  단어(영어)       assets/audio/words/<id>.mp3       en-US-JennyNeural
  단어 예문        assets/audio/words/<id>_ex.mp3    en-US-JennyNeural
  대화 선생님       assets/audio/dialogs/<id>.mp3     en-US-AndrewNeural
  대화 나          assets/audio/dialogs/<id>.mp3     en-US-AriaNeural
  골라 말하는 대답  assets/audio/answers/<id>.mp3     en-US-AriaNeural(나)
  지폐·동전·사실   assets/audio/misc/bills-*.mp3     en-US-JennyNeural
  나라 이름·수도·언어 assets/audio/misc/country-*.mp3  en-US-JennyNeural
  문화 명소·음식·문장 assets/audio/misc/culture-*.mp3  en-US-JennyNeural

사용:
  python3 tools/gen_audio.py            # 없는 파일 + 문장이 바뀐 파일만
  python3 tools/gen_audio.py --force    # 전부 다시
"""
import argparse
import asyncio
import hashlib
import json
import os

import edge_tts

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, "data", "content.json")
MANIFEST = os.path.join(ROOT, "tools", "audio_manifest.json")


def load_manifest():
    if os.path.exists(MANIFEST):
        with open(MANIFEST, encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_manifest(m):
    with open(MANIFEST, "w", encoding="utf-8") as f:
        json.dump(m, f, ensure_ascii=False, indent=1, sort_keys=True)


def key_hash(voice, rate, text):
    return hashlib.sha1((voice + "|" + rate + "|" + text).encode("utf-8")).hexdigest()


async def synth(job, sem, retries=4):
    key, text, path, voice, rate = job
    os.makedirs(os.path.dirname(path), exist_ok=True)
    async with sem:
        for attempt in range(1, retries + 1):
            try:
                comm = edge_tts.Communicate(text, voice, rate=rate)
                tmp = path + ".part"
                await comm.save(tmp)
                if os.path.getsize(tmp) < 1200:
                    raise RuntimeError("too small %d" % os.path.getsize(tmp))
                os.replace(tmp, path)
                return key, True
            except Exception as e:  # noqa: BLE001
                print(f"  retry {attempt}/{retries} {os.path.basename(path)}: {e}", flush=True)
                await asyncio.sleep(1.2 * attempt)
        return key, False


async def main_async(args):
    with open(CONTENT, encoding="utf-8") as f:
        data = json.load(f)
    v = data["voice"]
    manifest = load_manifest()
    jobs = []
    all_keys = set()

    def add(key, text, relpath, voice, rate, legacy=None):
        path = os.path.join(ROOT, relpath)
        h = key_hash(voice, rate, text)
        all_keys.add(key)
        # 예전 manifest 키(단어 id 와 겹치던 대화·대답 키)를 새 키로 옮긴다
        if key not in manifest and legacy and manifest.get(legacy) == h:
            manifest[key] = h
        if not args.force and os.path.exists(path) and manifest.get(key) == h:
            return
        jobs.append((key, text, path, voice, rate, h))

    for g in data["wordGroups"]:
        for w in g["words"]:
            add(w["id"], w.get("say") or w["en"], w["audio"], v["word"], v["rateWord"])
            add(w["id"] + "_ex", w.get("exSay") or w["ex"], w["exAudio"], v["word"], v["rateWord"])

    # 1/9 Bills and Coins
    b = data.get("bills")
    if b:
        add("bills-note", b["note"].get("say") or b["note"]["en"], b["note"]["audio"], v["word"], v["rateWord"])
        for g in b["groups"]:
            add(f"bills-{g['id']}-name", g["name"], g["nameAudio"], v["word"], v["rateWord"])
            for i, n in enumerate(g["bills"], start=1):
                add(f"bills-{g['id']}-b{i:02d}", n.get("say") or n["label"], n["audio"], v["word"], v["rateWord"])
            for i, n in enumerate(g["coins"], start=1):
                add(f"bills-{g['id']}-c{i:02d}", n.get("say") or n["label"], n["audio"], v["word"], v["rateWord"])
        for i, fact in enumerate(b["facts"], start=1):
            add(f"bills-fact-{i:02d}", fact.get("say") or fact["en"], fact["audio"], v["word"], v["rateWord"])

    # 6/9 Where Are You From?
    c = data.get("countries")
    if c:
        ask = c["ask"]
        add("countries-ask-q", ask["q"], ask["audioQ"], v["word"], v["rateWord"])
        add("countries-ask-a", ask["a"], ask["audioA"], v["word"], v["rateWord"])
        for it in c["items"]:
            for k in ("country", "capital", "language"):
                add(f"country-{it['id']}-{k}", it[k], it["audio"][k], v["word"], v["rateWord"])

    # 7~9/9 Cultures Around the Globe
    cu = data.get("cultures")
    if cu:
        for it in cu["items"]:
            for k in ("country", "landmark", "item", "culture", "fact"):
                add(f"culture-{it['id']}-{k}", it[k], it["audio"][k], v["word"], v["rateWord"])

    # 대화·대답 키에는 d: / a: 를 붙인다 (단어 id exchange-01·where-01 과 겹치지 않게)
    for d in data["dialogs"]:
        for ln in d["lines"]:
            voice = v["teacher"] if ln["who"] == "teacher" else v["me"]
            rate = v["rateTeacher"] if ln["who"] == "teacher" else v["rateMe"]
            old_key = f"{d['id']}-{ln['no']:02d}"
            if not ln.get("answers"):
                add("d:" + old_key, ln["en"], ln["audio"], voice, rate, legacy=old_key)
            for a in ln.get("answers", []):
                old_ak = f"{d['id']}-{ln['no']:02d}-{a['no']}"
                add("a:" + old_ak, a["en"], a["audio"], v["me"], v["rateMe"], legacy=old_ak)

    # 쓰지 않는 예전 키는 manifest 에서 정리
    manifest = {k: h for k, h in manifest.items() if k in all_keys}

    if not jobs:
        save_manifest(manifest)
        print("모든 음원이 최신입니다.")
        return 0

    print(f"생성할 음원 {len(jobs)}개 (동시 6)")
    sem = asyncio.Semaphore(6)
    results = await asyncio.gather(*[synth(j[:5], sem) for j in jobs])
    ok = 0
    for (key, _t, _p, _v, _r, h), (k, good) in zip(jobs, results):
        if good:
            manifest[k] = h
            ok += 1
    save_manifest(manifest)
    print(f"완료 {ok}/{len(jobs)}")
    return 0 if ok == len(jobs) else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    raise SystemExit(asyncio.run(main_async(args)))


if __name__ == "__main__":
    main()
