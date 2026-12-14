#!/usr/bin/env python3
"""세계 지도 그림(data/geo.js)을 만든다.

Natural Earth 1:110m 국가 경계(퍼블릭 도메인)를 받아 대륙별로 묶고,
정거원통도법(equirectangular)으로 x=경도+180, y=90-위도 인 좌표(0~360 × 0~180)로
단순화해 SVG path 문자열로 저장한다. 러시아는 우랄(동경 60도)에서 갈라
유럽과 아시아에 나눠 넣는다.

출력: data/geo.js  →  window.EV_GEO = {w, h, continents:[{id,name,ko,d}...]}
사용: python3 tools/build_geo.py
"""
import json
import os
import urllib.request

from shapely.geometry import box, shape
from shapely.geometry.polygon import orient

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ne_110m_countries.geojson")
URL = ("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/"
       "geojson/ne_110m_admin_0_countries.geojson")

CONTINENTS = [
    ("North America", "North America", "북아메리카"),
    ("South America", "South America", "남아메리카"),
    ("Europe", "Europe", "유럽"),
    ("Africa", "Africa", "아프리카"),
    ("Asia", "Asia", "아시아"),
    ("Oceania", "Oceania", "오세아니아"),
    ("Antarctica", "Antarctica", "남극"),
]
LON0, LAT0, LON1, LAT1 = -180.0, -90.0, 180.0, 90.0
PREC = 0.18      # 단순화 정도(도). 0.18도 ≈ 20km
DEC = 1          # 좌표 소수 자릿수(0.1도 ≈ 11km)


def load():
    if not os.path.exists(SRC) or os.path.getsize(SRC) < 100_000:
        print("내려받는 중…", URL, flush=True)
        urllib.request.urlretrieve(URL, SRC)
    with open(SRC, encoding="utf-8") as f:
        return json.load(f)


def poly_parts(geom):
    """shapely 지오메트리 → 바깥 링 목록 (구멍은 버린다: 이 크기에서는 보이지 않음)"""
    out = []
    if geom.is_empty:
        return out
    geoms = getattr(geom, "geoms", None)
    if geoms is None:
        geoms = [geom]
    for g in geoms:
        if g.geom_type == "Polygon":
            rings = [g.exterior] + list(g.interiors)
            for r in rings:
                pts = list(r.coords)
                if len(pts) > 3:
                    out.append(pts)
        elif g.geom_type in ("MultiPolygon", "GeometryCollection"):
            out += poly_parts(g)
    return out


def to_path(rings):
    segs = []
    for pts in rings:
        coords = []
        prev = None
        for lon, lat in pts:
            x = round(lon - LON0, DEC)
            y = round(LAT1 - lat, DEC)
            if prev == (x, y):
                continue
            prev = (x, y)
            coords.append((x, y))
        if len(coords) < 3:
            continue
        d = "M" + " ".join(("%g,%g" % (x, y)) for x, y in coords) + "Z"
        segs.append(d)
    return "".join(segs)


def main():
    data = load()
    buckets = {c[0]: [] for c in CONTINENTS}
    ural = box(60, -90, 180, 90)

    for f in data["features"]:
        props = f["properties"]
        cont = props.get("CONTINENT")
        if cont not in buckets or f.get("geometry") is None:
            continue
        geom = shape(f["geometry"])
        if props.get("ADMIN") == "Russia":
            west = geom.intersection(box(-180, -90, 60, 90))
            east = geom.intersection(ural)
            buckets["Europe"].append(west)
            buckets["Asia"].append(east)
            continue
        buckets[cont].append(geom)

    out = {"w": 360, "h": 180, "continents": []}
    total = 0
    for cid, name, ko in CONTINENTS:
        rings = []
        for g in buckets[cid]:
            simp = g.simplify(PREC, preserve_topology=True)
            rings += poly_parts(simp)
        d = to_path(rings)
        total += len(d)
        out["continents"].append({"id": cid, "name": name, "ko": ko, "d": d})
        print(f"{name:15s} {len(d) / 1024:6.1f}KB  링 {len(rings)}개", flush=True)

    dst = os.path.join(ROOT, "data", "geo.js")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "w", encoding="utf-8") as f:
        f.write("/* 자동 생성: tools/build_geo.py — 직접 고치지 말고 스크립트를 고치세요 */\n")
        f.write("window.EV_GEO = ")
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")
    print(f"→ data/geo.js  합계 {os.path.getsize(dst) / 1024:.1f}KB")


if __name__ == "__main__":
    main()
