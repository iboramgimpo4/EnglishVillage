/* 찾아오는 영어마을 사전 연습 — 오디오 재생, 세계 지도, 그림 카드, 화면 구성 */
(function () {
  "use strict";

  var D = window.EV_DATA;
  var GEO = window.EV_GEO || { w: 360, h: 180, continents: [] };
  if (!D) {
    document.body.innerHTML =
      '<p style="padding:48px 20px;text-align:center;font-size:16px">학습 내용을 불러오지 못했어요. 새로고침 해 주세요.</p>';
    return;
  }

  /* ── 설정 ───────────────────────────────────────────── */
  var state = { speed: 0.85, repeat: 1, ko: "show" };
  try {
    var saved = JSON.parse(localStorage.getItem("ev-settings") || "{}");
    if (saved.speed === 1 || saved.speed === 0.85) state.speed = saved.speed;
    if (saved.repeat === 1 || saved.repeat === 2) state.repeat = saved.repeat;
    if (saved.ko === "show" || saved.ko === "hide") state.ko = saved.ko;
  } catch (e) { /* 저장된 설정이 없으면 기본값 */ }

  function save() {
    try { localStorage.setItem("ev-settings", JSON.stringify(state)); } catch (e) { /* 무시 */ }
  }

  /* ── 오디오 ─────────────────────────────────────────── */
  var audio = new Audio();
  audio.preload = "auto";
  var texts = {};          // 오디오 경로 → 영어 문장(음성 대체용)
  var seq = null;          // 지금 재생 중인 묶음
  var playingEl = null;

  function applyRate() {
    audio.defaultPlaybackRate = state.speed;
    audio.playbackRate = state.speed;
  }
  applyRate();

  function markPlaying(el) {
    if (playingEl && playingEl !== el) playingEl.classList.remove("playing");
    playingEl = el;
    if (el) el.classList.add("playing");
  }

  function clearPlaying() {
    if (playingEl) playingEl.classList.remove("playing");
    playingEl = null;
  }

  /* 원어민 음성 파일 대신 브라우저 음성으로 읽어 주는 대비책 */
  function speak(text, done) {
    if (!("speechSynthesis" in window)) { done(); return; }
    var u = new SpeechSynthesisUtterance(text);
    u.lang = "en-US";
    u.rate = state.speed;
    u.onend = done;
    u.onerror = done;
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(u);
  }

  function updateSeqButtons() {
    document.getElementById("stopAll").hidden = !seq;
    document.querySelectorAll("[data-playall]").forEach(function (b) {
      var id = b.getAttribute("data-playall");
      if (seq && seq.owner === id) {
        b.classList.add("stop");
        b.innerHTML = "⏹ 멈추기 <span class='group-count'>" + Math.min(seq.i + 1, seq.items.length) +
          "/" + seq.items.length + "</span>";
      } else {
        b.classList.remove("stop");
        b.innerHTML = b.getAttribute("data-label");
      }
    });
  }

  function stopAll() {
    if (!seq) { audio.pause(); return; }
    seq = null;
    audio.pause();
    if ("speechSynthesis" in window) window.speechSynthesis.cancel();
    clearPlaying();
    updateSeqButtons();
  }

  function playSequence(owner, items) {
    if (!items.length) return;
    // 같은 버튼을 다시 누르면 멈춤
    if (seq && seq.owner === owner) { stopAll(); return; }
    audio.pause();
    if ("speechSynthesis" in window) window.speechSynthesis.cancel();
    seq = { owner: owner, items: items, i: 0, left: state.repeat, gap: items.length > 1 ? 520 : 420 };
    updateSeqButtons();
    step();
  }

  function step() {
    if (!seq) return;
    if (seq.i >= seq.items.length) {
      seq = null;
      clearPlaying();
      updateSeqButtons();
      return;
    }
    var item = seq.items[seq.i];
    markPlaying(item.el);
    if (seq.items.length > 1 && item.el && item.el.scrollIntoView) {
      try { item.el.scrollIntoView({ block: "center", behavior: "smooth" }); } catch (e) { /* 무시 */ }
    }
    updateSeqButtons();
    applyRate();
    var token = seq;
    audio.src = item.audio;
    audio.playbackRate = state.speed;
    token.fallbackFor = -1;
    var p = audio.play();
    if (p && p.catch) {
      p.catch(function () {
        if (seq !== token) return;
        fallback(token, item);
      });
    }
  }

  /* 음원을 틀지 못했을 때: 브라우저 음성으로 한 번만 읽고 넘어간다 */
  function fallback(token, item) {
    if (seq !== token || token.fallbackFor === token.i) return;
    token.fallbackFor = token.i;
    speak(texts[item.audio] || item.text || "", function () {
      if (seq === token) advance(token);
    });
  }

  function advance(token) {
    if (seq !== token) return;
    token.left -= 1;
    if (token.left <= 0) { token.i += 1; token.left = state.repeat; }
    setTimeout(function () { if (seq === token) step(); }, token.gap);
  }

  audio.addEventListener("ended", function () { if (seq) advance(seq); });
  audio.addEventListener("error", function () {
    if (!seq) return;
    fallback(seq, seq.items[seq.i] || {});
  });

  /* 하나만 듣기(같은 것을 다시 누르면 멈춤) */
  function playOne(owner, path, el, text) {
    texts[path] = texts[path] || text;
    playSequence(owner, [{ audio: path, el: el, text: text }]);
  }

  /* ── 공통 ───────────────────────────────────────────── */
  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  var TINT = { blue: "#2b86d9", teal: "#0d9488", green: "#12996b", amber: "#d98611", pink: "#d94f8c" };
  var GROUP = {};
  D.wordGroups.forEach(function (g) { GROUP[g.id] = g; });

  /* ── 세계 지도·미니 지도 (data/geo.js 의 대륙 경계) ── */
  var GEO_D = {};
  GEO.continents.forEach(function (c) { GEO_D[c.id] = c.d; });

  var LAND_TONES = {
    "North America": "#c6e2ae",
    "South America": "#bfe0c9",
    "Europe": "#f2d9a8",
    "Africa": "#f0cf9a",
    "Asia": "#f6d7a6",
    "Oceania": "#c8e3d6",
    "Antarctica": "#e4eef4"
  };

  /* 대양을 표시하는 도형(지도 좌표 0~360 × 0~180) */
  var SEA = {
    "Pacific": { type: "ellipse", shapes: [{ cx: 50, cy: 96, rx: 52, ry: 58 }, { cx: 344, cy: 96, rx: 30, ry: 58 }] },
    "Atlantic": { type: "ellipse", shapes: [{ cx: 163, cy: 78, rx: 36, ry: 50 }] },
    "Indian": { type: "ellipse", shapes: [{ cx: 256, cy: 106, rx: 36, ry: 44 }] },
    "Southern": { type: "band", y: 133, h: 33 },
    "Arctic": { type: "band", y: 0, h: 25 }
  };

  function seaShapes(name, cls) {
    var s = SEA[name];
    if (!s) return "";
    var out = "";
    if (s.type === "band") {
      out = '<rect class="' + cls + '" x="0" y="' + s.y + '" width="360" height="' + s.h + '" rx="6"/>';
    } else {
      s.shapes.forEach(function (e) {
        out += '<ellipse class="' + cls + '" cx="' + e.cx + '" cy="' + e.cy + '" rx="' + e.rx + '" ry="' + e.ry + '"/>';
      });
    }
    return out;
  }

  function landAll(cls) {
    var out = "";
    GEO.continents.forEach(function (c) {
      out += '<use href="#geo-' + slug(c.id) + '" class="' + cls + '" data-c="' + esc(c.id) + '"/>';
    });
    return out;
  }

  function slug(s) { return String(s).toLowerCase().replace(/[^a-z0-9]+/g, "-"); }

  /* 화면에 한 번만 넣는 대륙 경계 정의 */
  function injectGeoDefs() {
    var html = '<svg class="geodefs" aria-hidden="true" focusable="false" width="0" height="0">';
    GEO.continents.forEach(function (c) {
      html += '<g id="geo-' + slug(c.id) + '"><path d="' + c.d + '"/></g>';
    });
    html += "</svg>";
    var host = document.createElement("div");
    host.innerHTML = html;
    document.body.insertBefore(host.firstChild, document.body.firstChild);
  }

  /* 미니 지도: 카드 위쪽에 넣는 작은 세계 지도 */
  function miniMap(o) {
    o = o || {};
    var accent = o.accent || "#2b86d9";
    var h = '<svg class="thumb-svg" viewBox="0 0 360 180" role="img" aria-label="' +
      esc(o.label || "세계 지도에서 위치") + '">';
    h += '<rect class="sea" width="360" height="180"/>';
    if (o.sea) h += seaShapes(o.sea, "seahot");
    if (o.hemi) {
      h += '<rect class="hemi" x="0" y="' + (o.hemi === "n" ? 0 : 90) + '" width="360" height="90"/>';
    }
    h += landAll(o.allColored ? "land land--tone" : "land");
    if (o.region) h += '<use href="#geo-' + slug(o.region) + '" class="hot"/>';
    if (o.equator) h += '<line class="equator" x1="0" y1="90" x2="360" y2="90"/>';
    if (o.marker) h += '<circle class="marker" cx="' + o.marker[0] + '" cy="' + o.marker[1] + '" r="5"/>';
    h += "</svg>";
    return '<div class="thumb thumb--map" style="--accent:' + accent + '">' + h + "</div>";
  }

  /* 나침반 그림 */
  function compassSvg(accent, big) {
    return '<svg class="thumb-svg thumb-svg--icon" viewBox="0 0 120 120" role="img" aria-label="나침반">' +
      '<circle cx="60" cy="60" r="46" fill="#fff" stroke="' + accent + '" stroke-width="4"/>' +
      '<circle cx="60" cy="60" r="36" fill="#f2f9ff" stroke="#cfe4f6" stroke-width="2"/>' +
      '<path d="M60 24 L72 60 L60 54 L48 60 Z" fill="#e5533d"/>' +
      '<path d="M60 96 L48 60 L60 66 L72 60 Z" fill="#9fb3c4"/>' +
      '<text x="60" y="20" text-anchor="middle" font-size="16" font-weight="700" fill="#2b86d9">N</text>' +
      '<text x="60" y="112" text-anchor="middle" font-size="13" fill="#7d8fa3">S</text>' +
      '<text x="108" y="65" text-anchor="middle" font-size="13" fill="#7d8fa3">E</text>' +
      '<text x="12" y="65" text-anchor="middle" font-size="13" fill="#7d8fa3">W</text>' +
      "</svg>";
  }

  /* 화살표 그림(북·남·동·서) */
  function arrowSvg(dir, accent) {
    var rot = { n: 0, e: 90, s: 180, w: 270 }[dir] || 0;
    var label = { n: "N", e: "E", s: "S", w: "W" }[dir] || "";
    return '<svg class="thumb-svg thumb-svg--icon" viewBox="0 0 120 120" role="img" aria-label="' + label + '">' +
      '<circle cx="60" cy="60" r="44" fill="#fff" stroke="#dbe8f4" stroke-width="3"/>' +
      '<g transform="rotate(' + rot + ' 60 60)">' +
      '<path d="M60 24 L78 60 L66 58 L66 90 L54 90 L54 58 L42 60 Z" fill="' + accent + '"/>' +
      "</g>" +
      '<text x="60" y="112" text-anchor="middle" font-size="15" font-weight="700" fill="#7d8fa3">' + label + "</text>" +
      "</svg>";
  }

  /* 큰·작은 그림 */
  function sizeSvg(kind, accent) {
    var r = kind === "big" ? 30 : 13;
    return '<svg class="thumb-svg thumb-svg--icon" viewBox="0 0 120 120" role="img" aria-label="' +
      (kind === "big" ? "아주 큰" : "아주 작은") + '">' +
      '<rect x="10" y="10" width="100" height="100" rx="18" fill="#fff" stroke="#dbe8f4" stroke-width="3"/>' +
      (kind === "big"
        ? '<circle cx="60" cy="60" r="' + r + '" fill="' + accent + '"/><circle cx="60" cy="60" r="44" fill="none" stroke="' + accent + '" stroke-width="2" stroke-dasharray="5 5" opacity=".5"/>'
        : '<circle cx="60" cy="60" r="44" fill="none" stroke="#cfdbe3" stroke-width="2" stroke-dasharray="5 5"/>' +
          '<circle cx="60" cy="60" r="' + r + '" fill="' + accent + '"/>') +
      "</svg>";
  }

  /* 먼 곳 그림 */
  function farSvg(accent) {
    return '<svg class="thumb-svg" viewBox="0 0 360 180" role="img" aria-label="멀리 떨어진 두 곳">' +
      '<rect class="sea" width="360" height="180"/>' +
      landAll("land") +
      '<path d="M120 78 Q180 40 246 84" fill="none" stroke="' + accent + '" stroke-width="3" ' +
      'stroke-dasharray="7 6" stroke-linecap="round"/>' +
      '<circle cx="120" cy="78" r="8" fill="' + accent + '"/>' +
      '<circle cx="246" cy="84" r="8" fill="' + accent + '"/>' +
      '<circle cx="120" cy="78" r="14" fill="none" stroke="' + accent + '" stroke-width="2" opacity=".45"/>' +
      '<circle cx="246" cy="84" r="14" fill="none" stroke="' + accent + '" stroke-width="2" opacity=".45"/>' +
      "</svg>";
  }

  /* 퍼즐·릴레이 그림 */
  function gameSvg(kind, accent) {
    var inner;
    if (kind === "puzzle") {
      inner = '<g transform="translate(60 60)">' +
        '<path d="M-34 -30 h22 a12 12 0 0 1 24 0 h22 v22 a12 12 0 0 1 0 24 v22 h-68 z" fill="' + accent + '"/>' +
        '<circle cx="0" cy="0" r="6" fill="#fff" opacity=".35"/></g>';
    } else {
      inner = '<g transform="translate(60 60)" stroke="' + accent + '" stroke-width="9" fill="none" stroke-linecap="round">' +
        '<path d="M-34 18 h22"/><circle cx="-34" cy="18" r="9" fill="' + accent + '" stroke="none"/>' +
        '<circle cx="14" cy="18" r="9" fill="' + accent + '" stroke="none"/>' +
        '<path d="M-6 -26 L18 -50"/><circle cx="22" cy="-54" r="9" fill="' + accent + '" stroke="none"/>' +
        "</g>";
    }
    return '<svg class="thumb-svg thumb-svg--icon" viewBox="0 0 120 120" role="img" aria-label="' +
      (kind === "puzzle" ? "퍼즐" : "릴레이") + '">' +
      '<rect x="8" y="8" width="104" height="104" rx="18" fill="#fff" stroke="#dbe8f4" stroke-width="3"/>' +
      inner + "</svg>";
  }

  /* 화폐 그림 */
  var CUR = {
    currency: { sym: "₩$€", name: "currency" },
    exchange: { sym: "⇄", name: "exchange" },
    rate: { sym: "%", name: "exchange rate" },
    won: { sym: "₩", name: "won", note: "1,000" },
    dollar: { sym: "$", name: "dollar", note: "1" },
    euro: { sym: "€", name: "euro", note: "5" },
    pound: { sym: "£", name: "pound", note: "10" },
    yen: { sym: "¥", name: "yen", note: "1000" },
    yuan: { sym: "¥", name: "yuan", note: "5" },
    rupee: { sym: "₹", name: "rupee", note: "10" },
    change: { sym: "¢", name: "change" }
  };

  function currencySvg(key, accent) {
    var c = CUR[key] || CUR.currency;
    var bg = { currency: "#e8f4ff", exchange: "#e9f8f1", rate: "#fff4e2" }[key] || "#fff6e2";
    var h = '<svg class="thumb-svg thumb-svg--icon" viewBox="0 0 120 120" role="img" aria-label="' + esc(c.name) + '">' +
      '<rect x="6" y="6" width="108" height="108" rx="20" fill="' + bg + '"/>';
    if (key === "currency") {
      h += '<g transform="rotate(-8 60 60)"><rect x="20" y="34" width="80" height="46" rx="7" fill="#fff" stroke="' + accent + '" stroke-width="3"/></g>' +
        '<g transform="rotate(6 60 60)"><rect x="20" y="40" width="80" height="46" rx="7" fill="#fff" stroke="' + accent + '" stroke-width="3"/></g>' +
        '<text x="60" y="72" text-anchor="middle" font-size="24" font-weight="800" fill="' + accent + '">₩$€</text>' +
        '<circle cx="30" cy="94" r="9" fill="#f8d47a" stroke="' + accent + '" stroke-width="2"/>' +
        '<circle cx="48" cy="96" r="7" fill="#f8d47a" stroke="' + accent + '" stroke-width="2"/>';
    } else if (key === "exchange") {
      h += '<path d="M26 46 h58 l-10 -10 M94 74 h-58 l10 10" fill="none" stroke="' + accent +
        '" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>' +
        '<text x="34" y="110" text-anchor="middle" font-size="16" font-weight="800" fill="' + accent + '">₩</text>' +
        '<text x="88" y="110" text-anchor="middle" font-size="16" font-weight="800" fill="' + accent + '">$</text>';
    } else if (key === "rate") {
      h += '<rect x="22" y="30" width="76" height="60" rx="9" fill="#fff" stroke="' + accent + '" stroke-width="3"/>' +
        '<text x="60" y="70" text-anchor="middle" font-size="28" font-weight="800" fill="' + accent + '">%</text>' +
        '<path d="M30 96 h60" stroke="' + accent + '" stroke-width="4" stroke-linecap="round" opacity=".5"/>';
    } else if (key === "change") {
      h += '<circle cx="44" cy="62" r="22" fill="#f8d47a" stroke="' + accent + '" stroke-width="3"/>' +
        '<circle cx="72" cy="74" r="16" fill="#fff" stroke="' + accent + '" stroke-width="3"/>' +
        '<text x="44" y="70" text-anchor="middle" font-size="20" font-weight="800" fill="#a9741a">¢</text>' +
        '<circle cx="88" cy="44" r="10" fill="#fff" stroke="' + accent + '" stroke-width="3"/>';
    } else {
      h += '<g transform="rotate(-6 60 60)"><rect x="18" y="34" width="84" height="50" rx="8" fill="#fff" stroke="' + accent + '" stroke-width="3"/>' +
        '<text x="60" y="70" text-anchor="middle" font-size="30" font-weight="800" fill="' + accent + '">' + esc(c.sym) + "</text></g>" +
        '<circle cx="34" cy="92" r="10" fill="#f8d47a" stroke="' + accent + '" stroke-width="2"/>' +
        '<circle cx="56" cy="94" r="8" fill="#f8d47a" stroke="' + accent + '" stroke-width="2"/>';
    }
    return h + "</svg>";
  }

  /* 지구본 그림 */
  function globeSvg(accent) {
    return '<svg class="thumb-svg" viewBox="0 0 360 180" role="img" aria-label="지구본">' +
      '<defs><clipPath id="globe-clip"><circle cx="180" cy="86" r="70"/></clipPath></defs>' +
      '<rect width="360" height="180" fill="#eef7ff"/>' +
      '<g clip-path="url(#globe-clip)">' +
      '<circle cx="180" cy="86" r="70" fill="#d6ecfb"/>' +
      '<g transform="translate(180 86) scale(.44) translate(-180 -86)">' + landAll("land land--tone") + "</g>" +
      '<ellipse cx="180" cy="86" rx="70" ry="70" fill="none" stroke="#ffffff" stroke-width="1.5" opacity=".45"/>' +
      '<ellipse cx="180" cy="86" rx="40" ry="70" fill="none" stroke="#ffffff" stroke-width="1.5" opacity=".4"/>' +
      '<ellipse cx="180" cy="86" rx="14" ry="70" fill="none" stroke="#ffffff" stroke-width="1.5" opacity=".4"/>' +
      "</g>" +
      '<circle cx="180" cy="86" r="70" fill="none" stroke="' + accent + '" stroke-width="4"/>' +
      '<path d="M180 156 v14" stroke="' + accent + '" stroke-width="6" stroke-linecap="round"/>' +
      '<path d="M150 174 h60" stroke="' + accent + '" stroke-width="6" stroke-linecap="round"/>' +
      "</svg>";
  }

  /* 단어 카드 그림 만들기 */
  function thumbHTML(spec, accent) {
    if (!spec) return "";
    var p = spec.split(":");
    if (p[0] === "img") {
      return '<div class="thumb thumb--img"><img src="assets/img/cards/' + esc(p[1]) + '.jpg" alt="" ' +
        'loading="lazy" width="640" height="427"></div>';
    }
    if (p[0] === "cur") {
      return '<div class="thumb thumb--icon" style="--accent:' + accent + '">' + currencySvg(p[1], accent) + "</div>";
    }
    if (p[0] !== "svg") return "";
    var kind = p[1], arg = p[2];
    if (kind === "world") return miniMap({ allColored: true, accent: accent });
    if (kind === "region") return miniMap({ region: arg, accent: accent });
    if (kind === "sea") return miniMap({ sea: arg, accent: accent });
    if (kind === "band") return miniMap({ sea: arg, accent: accent });
    if (kind === "equator") return miniMap({ equator: true, accent: accent });
    if (kind === "hemi") return miniMap({ hemi: arg, accent: accent });
    if (kind === "globe") return '<div class="thumb thumb--map" style="--accent:' + accent + '">' + globeSvg(accent) + "</div>";
    if (kind === "far") return '<div class="thumb thumb--map" style="--accent:' + accent + '">' + farSvg(accent) + "</div>";
    if (kind === "arrow") return '<div class="thumb thumb--icon">' + arrowSvg(arg, accent) + "</div>";
    if (kind === "size") return '<div class="thumb thumb--icon">' + sizeSvg(arg, accent) + "</div>";
    if (kind === "compass") return '<div class="thumb thumb--icon">' + compassSvg(accent) + "</div>";
    if (kind === "puzzle" || kind === "relay") return '<div class="thumb thumb--icon">' + gameSvg(kind, accent) + "</div>";
    return "";
  }

  /* ── 세계 지도 ───────────────────────────────────────── */
  var WORD_EL = {};       // 단어 id → { el, audio, en, group }
  var PINS = {};          // 단어 id → 핀 요소들

  function buildMap() {
    var host = document.getElementById("worldMap");
    var pins = D.mapPins || [];
    var h = '<svg class="mapsvg" viewBox="0 0 360 180" role="img" ' +
      'aria-label="5대양 6대륙 세계 지도. 대륙과 대양의 위치가 이름표로 표시되어 있어요.">';
    h += '<rect class="sea" width="360" height="180"/>';
    // 대양 표시(땅 아래에 깔아 두고, 핀을 가리키면 켜진다)
    Object.keys(SEA).forEach(function (name) {
      var cls = "seahot seahot--map";
      h += '<g data-sea="' + esc(name) + '">' + seaShapes(name, cls) + "</g>";
    });
    h += '<g class="lands">';
    GEO.continents.forEach(function (c) {
      h += '<use href="#geo-' + slug(c.id) + '" class="cont" data-c="' + esc(c.id) + '"/>';
    });
    h += "</g>";
    h += '<line class="equator" x1="0" y1="90" x2="360" y2="90"/>';
    h += "</svg>";

    h += '<div class="map-compass">' + compassSvg("#2b86d9") + "</div>";
    h += '<div class="pins">';
    pins.forEach(function (p, i) {
      var left = p.lx;   // 지도 위 라벨 위치를 %로 직접 지정
      var top = p.ly;
      var anchor = left > 80 ? "right" : "left";
      h += '<button type="button" class="pin pin--' + esc(p.kind) + '" data-word="' + esc(p.word) +
        '" data-hot="' + esc(p.en) + '" data-anchor="' + anchor + '" ' +
        'style="left:' + left.toFixed(2) + "%;top:" + top.toFixed(2) + '%" ' +
        'aria-label="' + esc(p.en + " " + p.ko) + ' 듣고 단어 카드로 가기">' +
        '<span class="pin-dot"></span>' +
        '<span class="pin-txt"><b>' + esc(p.en) + '</b><i>' + esc(p.ko) + "</i></span></button>";
    });
    h += "</div>";
    host.innerHTML = h;

    // 핀 → 단어 카드
    host.querySelectorAll(".pin").forEach(function (btn) {
      var wid = btn.getAttribute("data-word");
      (PINS[wid] = PINS[wid] || []).push(btn);
      var hotEl = hotElement(btn.getAttribute("data-hot"));
      btn.addEventListener("click", function () { focusWord(wid, btn); });
      btn.addEventListener("mouseenter", function () { setHot(hotEl, true); });
      btn.addEventListener("focus", function () { setHot(hotEl, true); });
      btn.addEventListener("mouseleave", function () { setHot(hotEl, false); });
      btn.addEventListener("blur", function () { setHot(hotEl, false); });
    });

    // 지도 이름표
    var legend = document.getElementById("mapLegend");
    var seen = {};
    var lh = "";
    pins.forEach(function (p) {
      if (seen[p.word]) return;
      seen[p.word] = 1;
      lh += '<button type="button" class="lg lg--' + esc(p.kind) + '" data-word="' + esc(p.word) + '">' +
        "<b>" + esc(p.en) + "</b><span>" + esc(p.ko) + "</span></button>";
    });
    legend.innerHTML = lh;
    legend.querySelectorAll(".lg").forEach(function (b) {
      b.addEventListener("click", function () { focusWord(b.getAttribute("data-word"), b); });
    });
  }

  function hotElement(name) {
    var host = document.getElementById("worldMap");
    if (!host) return null;
    var c = null;
    GEO.continents.forEach(function (x) { if (x.id === name) c = x; });
    if (c) return host.querySelector('.cont[data-c="' + c.id + '"]');
    var g = null;
    var short = name.replace(/\s*ocean$/i, "");
    host.querySelectorAll("[data-sea]").forEach(function (x) {
      var k = x.getAttribute("data-sea");
      if (k === name || k === short) g = x;
    });
    return g;
  }

  function setHot(el, on) {
    if (!el) return;
    el.classList.toggle("hot", on);
  }

  /* 지도·이름표 → 단어 카드로 이동 + 발음 */
  function focusWord(wid, fromEl) {
    var rec = WORD_EL[wid];
    if (!rec) return;
    playOne("map-" + wid, rec.audio, null, rec.en);
    showTab("words");
    var pins = PINS[wid] || [];
    pins.forEach(function (p) { p.classList.add("hit"); });
    if (fromEl) fromEl.blur();
    setTimeout(function () {
      rec.el.scrollIntoView({ block: "center", behavior: "smooth" });
      rec.el.classList.add("hit");
      setTimeout(function () { rec.el.classList.remove("hit"); }, 2400);
      pins.forEach(function (p) { p.classList.remove("hit"); });
    }, 90);
  }

  /* ── 단어 카드 ───────────────────────────────────────── */
  var TOTAL_WORDS = 0;
  var TOTAL_LINES = 0;

  function buildWords() {
    var host = document.getElementById("wordGroups");
    var html = "";
    D.wordGroups.forEach(function (g) {
      var accent = TINT[g.tint] || TINT.blue;
      TOTAL_WORDS += g.words.length;
      html += '<section class="group" data-tint="' + esc(g.tint) + '" id="g-' + esc(g.id) + '">';
      html += '  <div class="group-head">';
      html += '    <img src="' + esc(g.img) + '" alt="' + esc(g.title) + ' 삽화" loading="lazy" width="1200" height="800">';
      html += '    <div class="gh-body">';
      html += '      <p class="group-kicker">' + esc(g.emoji) + " " + esc(g.titleEn) + "</p>";
      html += "      <h2>" + esc(g.title) + "</h2>";
      html += '      <p class="group-tip">' + esc(g.tip) + "</p>";
      html += "    </div>";
      html += "  </div>";
      html += '  <div class="group-bar">';
      html += '    <button type="button" class="play-all" data-playall="w-' + esc(g.id) + '" data-label="▶ 이 단어 전체 듣기">▶ 이 단어 전체 듣기</button>';
      html += '    <span class="group-count">' + g.words.length + "개 단어</span>";
      html += "  </div>";
      html += '  <div class="cards">';

      g.words.forEach(function (w) {
        texts[w.audio] = w.en;
        texts[w.exAudio] = w.ex;
        html += '<div class="wcard" data-owner="' + esc(g.id) + '-' + w.no + '" data-word="' + esc(w.id) +
          '" data-audio="' + esc(w.audio) + '" data-text="' + esc(w.en) + '" role="group" aria-label="' + esc(w.en) + '">';
        html += '  <span class="no">' + w.no + "</span>";
        html += "  " + thumbHTML(w.thumb, accent);
        html += '  <p class="w-en">' + esc(w.en) + "</p>";
        html += '  <p class="w-ipa">' + esc(w.ipa) + "</p>";
        html += '  <p class="w-ko ko">' + esc(w.ko) + "</p>";
        html += '  <div class="w-ex">';
        html += '    <p class="ex-en">' + esc(w.ex) + "</p>";
        html += '    <p class="ex-ko ko">' + esc(w.exKo) + "</p>";
        html += "  </div>";
        html += '  <div class="w-actions">';
        html += '    <button type="button" class="mini word-btn" aria-label="' + esc(w.en) + ' 발음 듣기">🔊 단어</button>';
        html += '    <button type="button" class="mini ex ex-btn" aria-label="예문 듣기" data-ex-audio="' + esc(w.exAudio) +
          '" data-ex-text="' + esc(w.ex) + '">▶ 문장 듣기</button>';
        html += "  </div>";
        html += "</div>";
      });

      html += "  </div>";
      html += "</section>";
    });
    host.innerHTML = html;

    host.querySelectorAll(".wcard").forEach(function (card) {
      var id = card.getAttribute("data-word");
      var rec = {
        el: card,
        audio: card.getAttribute("data-audio"),
        en: card.getAttribute("data-text")
      };
      WORD_EL[id] = rec;
      var owner = card.getAttribute("data-owner");
      var wordBtn = card.querySelector(".word-btn");
      var exBtn = card.querySelector(".ex-btn");

      function playWord() {
        playOne(owner + "-w", rec.audio, card, rec.en);
      }
      function playEx(e) {
        if (e) e.stopPropagation();
        playOne(owner + "-e", exBtn.getAttribute("data-ex-audio"), card, exBtn.getAttribute("data-ex-text"));
      }
      card.addEventListener("click", playWord);
      wordBtn.addEventListener("click", function (e) { e.stopPropagation(); playWord(); });
      exBtn.addEventListener("click", playEx);
      card.addEventListener("keydown", function (e) {
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); playWord(); }
      });
      card.tabIndex = 0;
    });

    host.querySelectorAll("[data-playall]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var gid = btn.getAttribute("data-playall").replace(/^w-/, "");
        var group = GROUP[gid];
        var items = group.words.map(function (w) {
          return { audio: w.audio, el: WORD_EL[w.id].el, text: w.en };
        });
        playSequence("w-" + gid, items);
      });
    });
  }

  /* ── 상황별 대화 ─────────────────────────────────────── */
  var DIALOG_IMG = {
    globe: "assets/img/world-map.jpg",
    money: "assets/img/currency.jpg",
    booth: "assets/img/expo.jpg",
    selling: "assets/img/landmarks.jpg"
  };
  var CHOICE_SEL = {};    // '대화id-줄번호' → 고른 대답 번호(1부터)

  function buildDialogs() {
    var host = document.getElementById("dialogs");
    var html = "";
    D.dialogs.forEach(function (d) {
      TOTAL_LINES += d.lines.length;
      html += '<article class="dialog" data-tint="' + esc(d.tint) + '" id="d-' + esc(d.id) + '">';
      html += '  <div class="dialog-head">';
      html += '    <img src="' + esc(DIALOG_IMG[d.id]) + '" alt="' + esc(d.title) + ' 상황 그림" loading="lazy" width="1200" height="800">';
      html += '    <div class="dh-body">';
      html += '      <p class="dialog-kicker">' + esc(d.emoji) + " " + esc(d.titleEn) + "</p>";
      html += "      <h3>" + esc(d.title) + "</h3>";
      html += '      <p class="dialog-scene ko">' + esc(d.scene) + "</p>";
      html += '      <button type="button" class="play-all" data-playall="d-' + esc(d.id) +
        '" data-label="▶ 대화 전체 듣기">▶ 대화 전체 듣기</button>';
      html += "    </div>";
      html += "  </div>";
      html += '  <div class="dlines">';

      d.lines.forEach(function (ln) {
        var key = d.id + "-" + ln.no;
        if (ln.answers && ln.answers.length) {
          CHOICE_SEL[key] = CHOICE_SEL[key] || 1;
          html += '<div class="choice" data-key="' + esc(key) + '" data-tint="' + esc(d.tint) + '">';
          html += '  <div class="choice-head"><span class="who">🙋 나 · 골라서 말해 보세요</span>' +
            '<span class="choice-hint">마음에 드는 대답을 누르면 발음이 들려요</span></div>';
          html += '  <div class="answers">';
          ln.answers.forEach(function (a) {
            texts[a.audio] = a.en;
            html += '<button type="button" class="answer" data-key="' + esc(key) + '" data-answer="' + a.no +
              '" data-audio="' + esc(a.audio) + '" data-text="' + esc(a.en) + '">';
            html += '  <span class="a-emoji" aria-hidden="true">' + esc(a.emoji) + "</span>";
            html += '  <span class="a-label">' + esc(a.label) + "</span>";
            html += '  <span class="a-main"><span class="a-en">' + esc(a.en) + "</span>" +
              '<span class="a-ko ko">' + esc(a.ko) + "</span></span>";
            html += '  <span class="a-play" aria-hidden="true">🔊</span>';
            html += "</button>";
          });
          html += '  <button type="button" class="choice-all" data-playall="a-' + esc(key) +
            '" data-label="▶ 대답 모두 듣기">▶ 대답 모두 듣기</button>';
          html += "  </div>";
          html += "</div>";
          return;
        }
        texts[ln.audio] = ln.en;
        var who = ln.who === "me"
          ? '<span class="who">🙋 나</span>'
          : '<span class="who">👩‍🏫 ' + esc(d.teacherLabel) + "</span>";
        html += '<div class="dline ' + (ln.who === "me" ? "me" : "teacher") + '" data-owner="' + esc(key) +
          '" data-audio="' + esc(ln.audio) + '" data-text="' + esc(ln.en) + '" role="group">';
        html += "  <div>" + who + '<p class="en">' + esc(ln.en) + '</p><p class="ko">' + esc(ln.ko) + "</p></div>";
        html += '  <button type="button" class="spk" aria-label="' + esc(ln.en) + ' 듣기">🔊</button>';
        html += "</div>";
      });

      html += "  </div>";
      html += "</article>";
    });
    host.innerHTML = html;

    host.querySelectorAll(".dline").forEach(function (line) {
      var owner = line.getAttribute("data-owner");
      line.addEventListener("click", function () {
        playOne(owner, line.getAttribute("data-audio"), line, line.getAttribute("data-text"));
      });
    });

    host.querySelectorAll(".choice").forEach(function (box) {
      var key = box.getAttribute("data-key");
      var btns = Array.prototype.slice.call(box.querySelectorAll(".answer"));
      function select(no) {
        CHOICE_SEL[key] = no;
        btns.forEach(function (b) {
          b.classList.toggle("on", Number(b.getAttribute("data-answer")) === no);
        });
      }
      select(CHOICE_SEL[key]);
      btns.forEach(function (b) {
        b.addEventListener("click", function () {
          select(Number(b.getAttribute("data-answer")));
          playOne(key + "-a" + b.getAttribute("data-answer"), b.getAttribute("data-audio"), b,
            b.getAttribute("data-text"));
        });
      });
    });

    host.querySelectorAll("[data-playall]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var owner = btn.getAttribute("data-playall");
        if (owner.indexOf("a-") === 0) {
          var key = owner.slice(2);
          var box = host.querySelector('.choice[data-key="' + key + '"]');
          var items = Array.prototype.map.call(box.querySelectorAll(".answer"), function (b) {
            return { audio: b.getAttribute("data-audio"), el: b, text: b.getAttribute("data-text") };
          });
          playSequence(owner, items);
          return;
        }
        var did = owner.replace(/^d-/, "");
        var dialog = D.dialogs.filter(function (d) { return d.id === did; })[0];
        var list = [];
        dialog.lines.forEach(function (ln) {
          if (ln.answers && ln.answers.length) {
            var sel = CHOICE_SEL[did + "-" + ln.no] || 1;
            var a = ln.answers[sel - 1] || ln.answers[0];
            var el = host.querySelector('.answer[data-key="' + did + "-" + ln.no + '"][data-answer="' + a.no + '"]');
            list.push({ audio: a.audio, el: el, text: a.en });
          } else {
            list.push({ audio: ln.audio, el: host.querySelector('.dline[data-owner="' + did + "-" + ln.no + '"]'),
              text: ln.en });
          }
        });
        playSequence(owner, list);
      });
    });
  }

  /* ── 설정 버튼 ──────────────────────────────────────── */
  function bindSeg(id, attr, apply) {
    var seg = document.getElementById(id);
    seg.addEventListener("click", function (e) {
      var btn = e.target.closest("button");
      if (!btn) return;
      seg.querySelectorAll("button").forEach(function (b) { b.classList.toggle("on", b === btn); });
      apply(btn.getAttribute(attr));
    });
  }

  function syncSeg() {
    document.querySelectorAll("#speedSeg button").forEach(function (b) {
      b.classList.toggle("on", Number(b.dataset.speed) === state.speed);
    });
    document.querySelectorAll("#repeatSeg button").forEach(function (b) {
      b.classList.toggle("on", Number(b.dataset.repeat) === state.repeat);
    });
    document.querySelectorAll("#koSeg button").forEach(function (b) {
      b.classList.toggle("on", b.dataset.ko === state.ko);
    });
    document.body.classList.toggle("hide-ko", state.ko === "hide");
  }

  bindSeg("speedSeg", "data-speed", function (v) {
    state.speed = Number(v);
    applyRate();
    save();
  });
  bindSeg("repeatSeg", "data-repeat", function (v) {
    state.repeat = Number(v);
    if (seq) { seq.left = state.repeat; }
    save();
  });
  bindSeg("koSeg", "data-ko", function (v) {
    state.ko = v;
    syncSeg();
    save();
  });

  document.getElementById("stopAll").addEventListener("click", stopAll);

  /* ── 탭 ─────────────────────────────────────────────── */
  function showTab(name) {
    document.querySelectorAll(".tab").forEach(function (t) {
      var on = t.getAttribute("data-tab") === name;
      t.classList.toggle("on", on);
      t.setAttribute("aria-selected", on ? "true" : "false");
    });
    document.querySelectorAll(".panel").forEach(function (p) {
      p.classList.toggle("on", p.id === "panel-" + name);
    });
  }

  document.querySelectorAll(".tab").forEach(function (tab) {
    tab.addEventListener("click", function () {
      var name = tab.getAttribute("data-tab");
      showTab(name);
      stopAll();
      window.scrollTo({ top: document.querySelector(".tabs").offsetTop - 4, behavior: "smooth" });
    });
  });

  /* ── 시작 ───────────────────────────────────────────── */
  injectGeoDefs();
  buildMap();
  buildWords();
  buildDialogs();
  syncSeg();

  document.getElementById("wordCount").textContent = TOTAL_WORDS + "개";
  document.getElementById("dialogCount").textContent = TOTAL_LINES + "문장";
  document.getElementById("footStat").textContent =
    "단어 " + TOTAL_WORDS + "개 · 대화 " + D.dialogs.length + "상황 " + TOTAL_LINES + "문장 · 지도 핀 " +
    (D.mapPins || []).length + "개";

  // 화면을 떠날 때 소리 끄기
  document.addEventListener("visibilitychange", function () {
    if (document.hidden) stopAll();
  });

  // 점검용 상태 읽기(화면에는 아무 영향 없음)
  window.__evDebug = function () {
    return { paused: audio.paused, time: audio.currentTime, rate: audio.playbackRate, seq: !!seq,
      src: audio.currentSrc || audio.src };
  };
})();
