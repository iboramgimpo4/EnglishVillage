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

  /* 지도 경계 데이터(geo.js)의 대륙 id 와 자료의 대륙 이름이 다른 곳 */
  var GEO_ALIAS = { "Australia": "Oceania" };
  function geoSlug(name) { return slug(GEO_ALIAS[name] || name); }

  /* ── 국기 (SVG) ─────────────────────────────────────── */
  function flagInner(code) {
    switch (code) {
      case "KR":
        return '<rect width="60" height="40" fill="#fff"/>' +
          '<circle cx="30" cy="20" r="9.5" fill="#cd2e3a"/>' +
          '<path d="M30 29.5 A9.5 9.5 0 0 1 30 10.5 A4.75 4.75 0 0 1 30 20 A4.75 4.75 0 0 0 30 29.5Z" fill="#0f4c9a"/>' +
          '<g stroke="#1d2b3a" stroke-width="1.5" stroke-linecap="round">' +
          '<path d="M7 8 h11 M7 11 h11 M7 14 h11"/><path d="M42 8 h11 M42 11 h11 M42 14 h11"/>' +
          '<path d="M7 26 h11 M7 29 h11 M7 32 h11"/><path d="M42 26 h11 M42 29 h11 M42 32 h11"/></g>';
      case "FR":
        return '<rect width="20" height="40" fill="#0055a4"/><rect x="20" width="20" height="40" fill="#fff"/><rect x="40" width="20" height="40" fill="#ef4135"/>';
      case "GB":
        return '<rect width="60" height="40" fill="#012169"/>' +
          '<path d="M0 0 L60 40 M60 0 L0 40" stroke="#fff" stroke-width="7"/>' +
          '<path d="M0 0 L60 40 M60 0 L0 40" stroke="#c8102e" stroke-width="2.8"/>' +
          '<path d="M30 0 V40 M0 20 H60" stroke="#fff" stroke-width="12"/>' +
          '<path d="M30 0 V40 M0 20 H60" stroke="#c8102e" stroke-width="6"/>';
      case "EG":
        return '<rect width="60" height="13.4" fill="#ce1126"/><rect y="13.3" width="60" height="13.4" fill="#fff"/><rect y="26.6" width="60" height="13.4" fill="#000"/>' +
          '<circle cx="30" cy="20" r="4.6" fill="#c9a227"/>';
      case "US":
        return (function () {
          var s = "";
          for (var i = 0; i < 13; i++) s += '<rect y="' + (i * 40 / 13).toFixed(2) + '" width="60" height="' + (40 / 13 + 0.1).toFixed(2) + '" fill="' + (i % 2 === 0 ? "#b22234" : "#fff") + '"/>';
          s += '<rect width="25" height="18.5" fill="#3c3b6e"/>';
          for (var r = 0; r < 3; r++) for (var c = 0; c < 5; c++)
            s += '<circle cx="' + (3 + c * 4.6).toFixed(1) + '" cy="' + (3.5 + r * 5.2).toFixed(1) + '" r="1.05" fill="#fff"/>';
          return s;
        })();
      case "PE":
        return '<rect width="18" height="40" fill="#d91023"/><rect x="18" width="24" height="40" fill="#fff"/><rect x="42" width="18" height="40" fill="#d91023"/>' +
          '<circle cx="30" cy="20" r="4" fill="#d9b44a" opacity=".85"/>';
      case "AU":
        return '<rect width="60" height="40" fill="#012169"/>' +
          '<g><rect width="28" height="19" fill="#012169"/>' +
          '<path d="M0 0 L28 19 M28 0 L0 19" stroke="#fff" stroke-width="3.4"/>' +
          '<path d="M0 0 L28 19 M28 0 L0 19" stroke="#c8102e" stroke-width="1.4"/>' +
          '<path d="M14 0 V19 M0 9.5 H28" stroke="#fff" stroke-width="5.6"/>' +
          '<path d="M14 0 V19 M0 9.5 H28" stroke="#c8102e" stroke-width="2.8"/></g>' +
          '<circle cx="15" cy="28.5" r="2.6" fill="#fff"/>' +
          '<circle cx="44" cy="20" r="2.2" fill="#fff"/>' +
          '<circle cx="47.5" cy="9" r="1.5" fill="#fff"/><circle cx="52.5" cy="14.5" r="1.5" fill="#fff"/>' +
          '<circle cx="51" cy="28" r="1.5" fill="#fff"/><circle cx="41" cy="31" r="1.5" fill="#fff"/>';
      case "JP":
        return '<rect width="60" height="40" fill="#fff"/><circle cx="30" cy="20" r="11" fill="#bc002d"/>';
      case "CA":
        return '<rect width="15" height="40" fill="#d52b1e"/><rect x="15" width="30" height="40" fill="#fff"/><rect x="45" width="15" height="40" fill="#d52b1e"/>' +
          '<path d="M30 8 l2.6 5.4 5-1.6 -1.8 5.2 4.8 2.6 -4 3 .8 4.6 -5-2.2 -1.6 3.2 -1.6-3.2 -5 2.2 .8-4.6 -4-3 4.8-2.6 -1.8-5.2 5 1.6z" fill="#d52b1e"/>';
      case "IN":
        return '<rect width="60" height="13.4" fill="#ff9933"/><rect y="13.3" width="60" height="13.4" fill="#fff"/><rect y="26.6" width="60" height="13.4" fill="#138808"/>' +
          '<circle cx="30" cy="20" r="4.8" fill="none" stroke="#000080" stroke-width="1.5"/><circle cx="30" cy="20" r="1.3" fill="#000080"/>' +
          '<g stroke="#000080" stroke-width=".7">' + [0, 30, 60, 90, 120, 150].map(function (a) {
            return '<line x1="30" y1="20" x2="' + (30 + 4.6 * Math.cos(a * Math.PI / 180)).toFixed(1) + '" y2="' + (20 + 4.6 * Math.sin(a * Math.PI / 180)).toFixed(1) + '"/>';
          }).join("") + '</g>';
      case "MX":
        return '<rect width="20" height="40" fill="#006847"/><rect x="20" width="20" height="40" fill="#fff"/><rect x="40" width="20" height="40" fill="#ce1126"/>' +
          '<circle cx="30" cy="20" r="4.4" fill="#7a5a2a"/><circle cx="30" cy="20" r="2.2" fill="#3f8a4b"/>';
      case "IT":
        return '<rect width="20" height="40" fill="#009246"/><rect x="20" width="20" height="40" fill="#fff"/><rect x="40" width="20" height="40" fill="#ce2b37"/>';
      case "CN":
        return '<rect width="60" height="40" fill="#de2910"/>' +
          '<path d="M10 6 l1.6 3.4 3.6 .5 -2.6 2.6 .6 3.6 -3.2-1.8 -3.2 1.8 .6-3.6 -2.6-2.6 3.6-.5z" fill="#ffde00"/>' +
          '<circle cx="20" cy="5" r="1.2" fill="#ffde00"/><circle cx="24" cy="9" r="1.2" fill="#ffde00"/>' +
          '<circle cx="24" cy="15" r="1.2" fill="#ffde00"/><circle cx="20" cy="19" r="1.2" fill="#ffde00"/>';
      case "CH":
        return '<rect width="60" height="40" fill="#d52b1e"/><rect x="26" y="10" width="8" height="20" fill="#fff"/><rect x="20" y="16" width="20" height="8" fill="#fff"/>';
      case "BR":
        return '<rect width="60" height="40" fill="#009c3b"/><path d="M30 4 L55 20 L30 36 L5 20Z" fill="#ffdf00"/><circle cx="30" cy="20" r="8" fill="#002776"/>' +
          '<path d="M22 20 Q30 16.5 38 23" fill="none" stroke="#fff" stroke-width="1.6"/>';
      case "KE":
        return '<rect width="60" height="13.4" fill="#000"/><rect y="13.3" width="60" height="13.4" fill="#bb0000"/><rect y="26.6" width="60" height="13.4" fill="#006600"/>' +
          '<rect y="12.4" width="60" height="1" fill="#fff"/><rect y="26.6" width="60" height="1" fill="#fff"/>' +
          '<ellipse cx="30" cy="20" rx="5" ry="9" fill="#bb0000" stroke="#fff" stroke-width="1.4"/>' +
          '<ellipse cx="30" cy="20" rx="2" ry="5" fill="#000"/>' +
          '<path d="M22 10 L38 30 M38 10 L22 30" stroke="#fff" stroke-width="1.2"/>';
      case "EU":
        return '<rect width="60" height="40" fill="#003399"/>' +
          (function () {
            var s = "";
            for (var i = 0; i < 12; i++) {
              var a = i * Math.PI / 6;
              s += '<circle cx="' + (30 + 13 * Math.sin(a)).toFixed(2) + '" cy="' + (20 - 13 * Math.cos(a)).toFixed(2) + '" r="1.4" fill="#ffcc00"/>';
            }
            return s;
          })();
      default:
        return '<rect width="60" height="40" fill="#dbe8f4"/>';
    }
  }

  var FLAG_NAME = { KR: "대한민국", FR: "프랑스", GB: "영국", EG: "이집트", US: "미국", PE: "페루", AU: "호주",
    JP: "일본", CA: "캐나다", IN: "인도", MX: "멕시코", IT: "이탈리아", CN: "중국", CH: "스위스",
    BR: "브라질", KE: "케냐", EU: "유로" };

  function flagSvg(code, cls) {
    if (!code) return "";
    return '<span class="flag' + (cls ? " " + cls : "") + '" role="img" aria-label="' +
      esc((FLAG_NAME[code] || code) + " 국기") + '"><svg viewBox="0 0 60 40" aria-hidden="true" focusable="false">' +
      flagInner(code) + "</svg></span>";
  }

  /* ── 위치 그림: 주황색 점과 파란색 사각형 (Where Is It? 자료 그대로) ── */
  function posSvg(kind) {
    var dot = "#f08a3c", sq = "#62aee6";
    var inner = {
      near: '<circle cx="46" cy="60" r="9.5" fill="' + dot + '"/><circle cx="70" cy="60" r="9.5" fill="' + dot + '"/>',
      far: '<line x1="38" y1="60" x2="82" y2="60" stroke="#c9d8e6" stroke-width="2.5" stroke-dasharray="4 4" stroke-linecap="round"/>' +
           '<circle cx="28" cy="60" r="7.5" fill="' + dot + '"/><circle cx="92" cy="60" r="7.5" fill="' + dot + '"/>',
      huge: '<circle cx="60" cy="60" r="33" fill="' + dot + '"/>',
      small: '<circle cx="60" cy="60" r="11" fill="' + dot + '"/>',
      below: '<rect x="47" y="30" width="26" height="26" rx="5" fill="' + sq + '"/><circle cx="60" cy="82" r="10" fill="' + dot + '"/>',
      above: '<circle cx="60" cy="36" r="10" fill="' + dot + '"/><rect x="47" y="62" width="26" height="26" rx="5" fill="' + sq + '"/>',
      next: '<rect x="28" y="47" width="26" height="26" rx="5" fill="' + sq + '"/><circle cx="78" cy="60" r="10" fill="' + dot + '"/>',
      between: '<rect x="20" y="47" width="26" height="26" rx="5" fill="' + sq + '"/><circle cx="60" cy="60" r="8.5" fill="' + dot + '"/><rect x="74" y="47" width="26" height="26" rx="5" fill="' + sq + '"/>',
      "in": '<rect x="38" y="38" width="44" height="44" rx="7" fill="' + sq + '"/><circle cx="60" cy="60" r="10" fill="' + dot + '"/>'
    }[kind] || "";
    var label = { near: "가까이", far: "멀리", huge: "아주 큰", small: "작은", below: "아래에", above: "바로 위에",
      next: "옆에", between: "사이에", "in": "안에" }[kind] || "";
    return '<svg class="thumb-svg thumb-svg--icon" viewBox="0 0 120 120" role="img" aria-label="' + esc(label) + '">' +
      '<rect x="8" y="8" width="104" height="104" rx="18" fill="#fff" stroke="#dbe8f4" stroke-width="3"/>' + inner + "</svg>";
  }

  /* ── 환전소 단어 그림 ── */
  function placeSvg(kind, accent) {
    var w = '<rect x="8" y="8" width="104" height="104" rx="18" fill="#fff" stroke="#dbe8f4" stroke-width="3"/>';
    var n = "";
    if (kind === "bank") {
      n = '<path d="M60 18 L100 40 H20Z" fill="' + accent + '"/>' +
        '<rect x="28" y="47" width="9" height="34" rx="2" fill="' + accent + '" opacity=".75"/>' +
        '<rect x="45" y="47" width="9" height="34" rx="2" fill="' + accent + '" opacity=".75"/>' +
        '<rect x="66" y="47" width="9" height="34" rx="2" fill="' + accent + '" opacity=".75"/>' +
        '<rect x="83" y="47" width="9" height="34" rx="2" fill="' + accent + '" opacity=".75"/>' +
        '<rect x="20" y="86" width="80" height="10" rx="4" fill="' + accent + '"/>';
    } else if (kind === "atm") {
      n = '<rect x="27" y="16" width="66" height="88" rx="10" fill="#eaf3fb" stroke="' + accent + '" stroke-width="4"/>' +
        '<rect x="35" y="26" width="50" height="30" rx="5" fill="' + accent + '"/>' +
        '<rect x="41" y="36" width="26" height="3" rx="1.5" fill="#fff" opacity=".85"/>' +
        '<rect x="41" y="43" width="16" height="3" rx="1.5" fill="#fff" opacity=".6"/>' +
        '<g fill="#b9cde0"><rect x="37" y="64" width="10" height="8" rx="2"/><rect x="55" y="64" width="10" height="8" rx="2"/><rect x="73" y="64" width="10" height="8" rx="2"/>' +
        '<rect x="37" y="76" width="10" height="8" rx="2"/><rect x="55" y="76" width="10" height="8" rx="2"/><rect x="73" y="76" width="10" height="8" rx="2"/></g>' +
        '<rect x="37" y="89" width="46" height="7" rx="3" fill="' + accent + '" opacity=".75"/>';
    } else if (kind === "safe") {
      n = '<rect x="20" y="20" width="80" height="80" rx="12" fill="#eaf3fb" stroke="' + accent + '" stroke-width="4"/>' +
        '<circle cx="56" cy="60" r="22" fill="#fff" stroke="' + accent + '" stroke-width="4"/>' +
        '<circle cx="56" cy="60" r="9" fill="' + accent + '"/>' +
        '<path d="M56 40 v7 M56 73 v7 M36 60 h7 M69 60 h7" stroke="' + accent + '" stroke-width="4" stroke-linecap="round"/>' +
        '<rect x="86" y="50" width="7" height="20" rx="3.5" fill="' + accent + '"/>';
    } else if (kind === "piggy") {
      n = '<ellipse cx="57" cy="64" rx="33" ry="25" fill="#f7a8c4" stroke="#e07aa2" stroke-width="3"/>' +
        '<circle cx="85" cy="60" r="10" fill="#f7a8c4" stroke="#e07aa2" stroke-width="3"/>' +
        '<circle cx="85" cy="60" r="1.6" fill="#b9567a"/><circle cx="89" cy="63" r="1.6" fill="#b9567a"/>' +
        '<path d="M40 42 L48 30 L56 44Z" fill="#f7a8c4" stroke="#e07aa2" stroke-width="3"/>' +
        '<rect x="34" y="84" width="9" height="12" rx="4" fill="#e07aa2"/><rect x="70" y="84" width="9" height="12" rx="4" fill="#e07aa2"/>' +
        '<rect x="48" y="34" width="18" height="4" rx="2" fill="#c8557f"/>' +
        '<circle cx="44" cy="56" r="2.2" fill="#5a3346"/>' +
        '<circle cx="62" cy="24" r="8" fill="#f8d47a" stroke="#d9a520" stroke-width="2"/><text x="62" y="28" text-anchor="middle" font-size="10" font-weight="800" fill="#a9741a">$</text>';
    } else if (kind === "wallet") {
      n = '<rect x="18" y="34" width="84" height="56" rx="10" fill="#c98a55" stroke="#a66a38" stroke-width="3"/>' +
        '<rect x="24" y="22" width="54" height="22" rx="4" fill="#d9f0e0" stroke="#8fbf9f" stroke-width="2"/>' +
        '<circle cx="58" cy="33" r="6" fill="#8fbf9f" opacity=".6"/>' +
        '<rect x="18" y="50" width="84" height="22" rx="6" fill="#a66a38"/>' +
        '<circle cx="88" cy="61" r="6" fill="#f8d47a" stroke="#a9741a" stroke-width="2"/>';
    } else if (kind === "card") {
      n = '<rect x="14" y="30" width="92" height="60" rx="10" fill="' + accent + '" stroke="#1c5f96" stroke-width="3"/>' +
        '<rect x="24" y="42" width="18" height="14" rx="3" fill="#f8d47a"/>' +
        '<path d="M24 70 h52 M24 78 h36" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".8"/>' +
        '<circle cx="80" cy="72" r="9" fill="#e5533d" opacity=".85"/><circle cx="92" cy="72" r="9" fill="#f2b23a" opacity=".8"/>';
    } else if (kind === "exchange") {
      n = '<rect x="16" y="20" width="88" height="22" rx="7" fill="#e8f4ff" stroke="' + accent + '" stroke-width="3"/>' +
        '<path d="M30 36 Q46 24 64 32" fill="none" stroke="#12996b" stroke-width="4" stroke-linecap="round"/>' +
        '<path d="M90 26 Q74 38 56 30" fill="none" stroke="#e5533d" stroke-width="4" stroke-linecap="round"/>' +
        '<path d="M58 26 L66 31 L58 35" fill="none" stroke="#12996b" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>' +
        '<path d="M62 34 L54 29 L62 25" fill="none" stroke="#e5533d" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>' +
        '<rect x="22" y="50" width="76" height="50" rx="8" fill="#fff3df" stroke="' + accent + '" stroke-width="3"/>' +
        '<rect x="22" y="50" width="76" height="12" rx="6" fill="' + accent + '" opacity=".75"/>' +
        '<circle cx="46" cy="82" r="9" fill="#f3c9a2"/><path d="M34 100 Q46 88 58 100Z" fill="' + accent + '" opacity=".65"/>' +
        '<rect x="68" y="74" width="22" height="12" rx="3" fill="#dbe8f4" stroke="' + accent + '" stroke-width="2"/>';
    } else if (kind === "rate") {
      n = '<rect x="26" y="14" width="68" height="78" rx="8" fill="#fff8ea" stroke="#a66a38" stroke-width="5"/>' +
        '<rect x="34" y="22" width="52" height="62" rx="4" fill="#fff"/>' +
        '<text x="40" y="36" font-size="13" font-weight="800" fill="#1d2b3a">$</text><text x="82" y="36" text-anchor="end" font-size="12" font-weight="800" fill="#1d2b3a">1.00</text>' +
        '<text x="40" y="52" font-size="13" font-weight="800" fill="#1d2b3a">€</text><text x="82" y="52" text-anchor="end" font-size="12" font-weight="800" fill="#1d2b3a">0.92</text>' +
        '<text x="40" y="68" font-size="13" font-weight="800" fill="#1d2b3a">£</text><text x="82" y="68" text-anchor="end" font-size="12" font-weight="800" fill="#1d2b3a">0.79</text>' +
        '<text x="40" y="82" font-size="11" font-weight="800" fill="#1d2b3a">¥</text><text x="82" y="82" text-anchor="end" font-size="11" font-weight="800" fill="#1d2b3a">147.50</text>' +
        '<path d="M26 92 L20 106 M94 92 L100 106" stroke="#a66a38" stroke-width="5" stroke-linecap="round"/>';
    }
    return '<svg class="thumb-svg thumb-svg--icon" viewBox="0 0 120 120" role="img" aria-label="' + esc(kind) + '">' + w + n + "</svg>";
  }

  /* ── 나라·수도·언어 단어 그림 ── */
  function iconSvg(kind, accent) {
    var w = '<rect x="8" y="8" width="104" height="104" rx="18" fill="#fff" stroke="#dbe8f4" stroke-width="3"/>';
    var n = "";
    if (kind === "country") {
      n = '<circle cx="54" cy="66" r="28" fill="#dff1fb" stroke="' + accent + '" stroke-width="3"/>' +
        '<path d="M40 56 q14-10 30 2 q-6 10-16 8 q-4 8-12 4z" fill="#9fd3a8"/>' +
        '<path d="M54 38 v-14" stroke="#4a5c70" stroke-width="3" stroke-linecap="round"/>' +
        '<path d="M54 24 h18 l-5 5 5 5 h-18z" fill="#e5533d"/>' +
        '<circle cx="86" cy="78" r="7" fill="#fff" stroke="' + accent + '" stroke-width="3"/><circle cx="86" cy="78" r="2.5" fill="' + accent + '"/>';
    } else if (kind === "capital") {
      n = '<path d="M26 50 L60 26 L94 50Z" fill="' + accent + '"/>' +
        '<rect x="46" y="46" width="28" height="30" rx="4" fill="' + accent + '" opacity=".8"/>' +
        '<path d="M60 18 l2.4 5 5.4 .6 -4 3.8 1.1 5.4 -4.9-2.8 -4.9 2.8 1.1-5.4 -4-3.8 5.4-.6z" fill="#f8d47a" stroke="#d9a520" stroke-width="1.4"/>' +
        '<rect x="22" y="78" width="76" height="10" rx="4" fill="' + accent + '"/>' +
        '<rect x="28" y="90" width="64" height="7" rx="3" fill="' + accent + '" opacity=".7"/>';
    } else if (kind === "language") {
      n = '<rect x="16" y="24" width="54" height="42" rx="14" fill="' + accent + '"/>' +
        '<path d="M34 66 l-2 14 l16-14z" fill="' + accent + '"/>' +
        '<text x="43" y="53" text-anchor="middle" font-size="26" font-weight="800" fill="#fff">A</text>' +
        '<rect x="50" y="56" width="54" height="38" rx="12" fill="#fff" stroke="' + accent + '" stroke-width="3"/>' +
        '<text x="77" y="83" text-anchor="middle" font-size="22" font-weight="800" fill="' + accent + '">가</text>';
    }
    return '<svg class="thumb-svg thumb-svg--icon" viewBox="0 0 120 120" role="img" aria-label="' + esc(kind) + '">' + w + n + "</svg>";
  }

  /* ── Bills and Coins: 지폐·동전 그림 ── */
  var NOTE_TONES = {
    blue: ["#d7e9fb", "#1c5fa0"], violet: ["#e8def7", "#5b3a95"], amber: ["#fbe9c4", "#9a6410"],
    sky: ["#d6ecf7", "#1d6f96"], red: ["#fbdcd6", "#a83a2a"], green: ["#d8eedb", "#256c3b"],
    gold: ["#fbe6b8", "#8f6412"], gray: ["#e3e8ee", "#4b5a6b"], orange: ["#fbdfc4", "#a85a16"],
    copper: ["#f3d4c0", "#8a4a28"], silver: ["#e6ebf0", "#5a6b7c"], brass: ["#f1e2b4", "#7d651c"]
  };

  function commaNum(n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ","); }

  function banknoteSvg(sym, amount) {
    return '<svg class="money-svg" viewBox="0 0 120 64" role="img" aria-hidden="true">' +
      '<rect x="2" y="2" width="116" height="60" rx="9" fill="var(--n-bg)"/>' +
      '<rect x="8" y="8" width="104" height="48" rx="6" fill="none" stroke="var(--n-ink)" stroke-opacity=".45" stroke-width="1.6"/>' +
      '<circle cx="27" cy="32" r="13" fill="#fff" fill-opacity=".6" stroke="var(--n-ink)" stroke-opacity=".3"/>' +
      '<text x="27" y="37" text-anchor="middle" font-size="' + (sym.length > 1 ? 11 : 14) + '" font-weight="800" fill="var(--n-ink)">' + esc(sym) + '</text>' +
      '<text x="84" y="40" text-anchor="middle" font-size="' + (amount.length > 3 ? 17 : 22) + '" font-weight="800" fill="var(--n-ink)">' + esc(amount) + '</text>' +
      '</svg>';
  }

  function coinSvg(top, sub) {
    return '<svg class="money-svg money-svg--coin" viewBox="0 0 64 64" role="img" aria-hidden="true">' +
      '<circle cx="32" cy="32" r="28" fill="var(--n-bg)" stroke="var(--n-ink)" stroke-width="2.5"/>' +
      '<circle cx="32" cy="32" r="21" fill="none" stroke="var(--n-ink)" stroke-opacity=".4" stroke-width="1.5"/>' +
      '<text x="32" y="' + (sub ? 31 : 37) + '" text-anchor="middle" font-size="' + (top.length > 2 ? 11 : 14) + '" font-weight="800" fill="var(--n-ink)">' + esc(top) + '</text>' +
      (sub ? '<text x="32" y="44" text-anchor="middle" font-size="10" font-weight="800" fill="var(--n-ink)" opacity=".8">' + esc(sub) + '</text>' : "") +
      '</svg>';
  }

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
    if (o.region) h += '<use href="#geo-' + geoSlug(o.region) + '" class="hot"/>';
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
    symbol: { sym: "£$€", name: "symbol" },
    bill: { sym: "$", name: "bill", note: "10" },
    banknote: { sym: "₩", name: "banknote", note: "10,000" },
    coin: { sym: "€", name: "coin", note: "1" },
    cent: { sym: "¢", name: "cent", note: "1" },
    penny: { sym: "¢", name: "penny", note: "1" },
    exchange: { sym: "⇄", name: "exchange" },
    rate: { sym: "%", name: "exchange rate" },
    won: { sym: "₩", name: "won", note: "1,000" },
    dollar: { sym: "$", name: "dollar", note: "1" },
    euro: { sym: "€", name: "euro", note: "5" },
    pound: { sym: "£", name: "pound", note: "10" },
    yen: { sym: "¥", name: "yen", note: "1000" },
    yuan: { sym: "¥", name: "yuan", note: "5" },
    rupee: { sym: "₹", name: "rupee", note: "10" },
    change: { sym: "¢", name: "change" },
    gbp: { sym: "£", name: "British pound", code: "GBP", flag: "GB" },
    jpy: { sym: "¥", name: "Japanese yen", code: "JPY", flag: "JP" },
    cad: { sym: "$", name: "Canadian dollar", code: "CAD", flag: "CA" },
    aud: { sym: "$", name: "Australian dollar", code: "AUD", flag: "AU" },
    cny: { sym: "¥", name: "Chinese yuan", code: "CNY", flag: "CN" },
    inr: { sym: "₹", name: "Indian rupee", code: "INR", flag: "IN" },
    chf: { sym: "₣", name: "Swiss franc", code: "CHF", flag: "CH" },
    mxn: { sym: "$", name: "Mexican peso", code: "MXN", flag: "MX" },
    brl: { sym: "R$", name: "Brazilian real", code: "BRL", flag: "BR" },
    kes: { sym: "KSh", name: "Kenyan shilling", code: "KSh", flag: "KE" }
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
    } else if (c.code) {
      h += '<g transform="rotate(-6 60 60)"><rect x="14" y="34" width="92" height="48" rx="8" fill="#fff" stroke="' + accent + '" stroke-width="3"/>' +
        '<text x="60" y="68" text-anchor="middle" font-size="' + (c.sym.length > 2 ? 21 : 30) + '" font-weight="800" fill="' + accent + '">' + esc(c.sym) + "</text></g>" +
        '<rect x="34" y="88" width="52" height="18" rx="9" fill="' + accent + '" opacity=".14"/>' +
        '<text x="60" y="101" text-anchor="middle" font-size="12" font-weight="800" fill="' + accent + '">' + esc(c.code) + '</text>';
    } else {
      h += '<g transform="rotate(-6 60 60)"><rect x="18" y="34" width="84" height="50" rx="8" fill="#fff" stroke="' + accent + '" stroke-width="3"/>' +
        '<text x="60" y="70" text-anchor="middle" font-size="' + (c.sym.length > 2 ? 22 : 30) + '" font-weight="800" fill="' + accent + '">' + esc(c.sym) + "</text></g>" +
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
      var cur = CUR[p[1]] || {};
      var curFlag = cur.flag ? '<span class="thumb-flag">' + flagSvg(cur.flag) + "</span>" : "";
      return '<div class="thumb thumb--icon" style="--accent:' + accent + '">' + curFlag + currencySvg(p[1], accent) + "</div>";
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
    if (kind === "pos") return '<div class="thumb thumb--icon">' + posSvg(arg) + "</div>";
    if (kind === "place") return '<div class="thumb thumb--icon">' + placeSvg(arg, accent) + "</div>";
    if (kind === "icon") return '<div class="thumb thumb--icon">' + iconSvg(arg, accent) + "</div>";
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
    h += '<button type="button" class="korea-mark" data-word="world-01" style="left:85.6%;top:29.7%" aria-label="Korea 한국. 아시아 카드로 가기"><i></i>Korea</button>';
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

    // Korea 표시 → 아시아 카드로 이동
    var km = host.querySelector(".korea-mark");
    if (km) {
      km.addEventListener("click", function () { focusWord("world-01", km); });
      km.addEventListener("mouseenter", function () { setHot(hotElement("Asia"), true); });
      km.addEventListener("mouseleave", function () { setHot(hotElement("Asia"), false); });
    }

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
    var want = GEO_ALIAS[name] || name;
    GEO.continents.forEach(function (x) { if (x.id === want || x.name === name) c = x; });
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
    exchange: "assets/img/currency.jpg",
    where: "assets/img/world-map.jpg",
    countries: "assets/img/country.jpg",
    cultures: "assets/img/expo.jpg",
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
      if (d.note) html += '      <p class="dialog-note">💡 ' + esc(d.note) + "</p>";
      html += '      <button type="button" class="play-all" data-playall="d-' + esc(d.id) +
        '" data-label="▶ 대화 전체 듣기">▶ 대화 전체 듣기</button>';
      html += "    </div>";
      html += "  </div>";
      html += '  <div class="dlines">';

      var myLabel = d.meLabel ? esc(d.meLabel) : "나";
      d.lines.forEach(function (ln) {
        var key = d.id + "-" + ln.no;
        if (ln.answers && ln.answers.length) {
          CHOICE_SEL[key] = CHOICE_SEL[key] || 1;
          html += '<div class="choice" data-key="' + esc(key) + '" data-tint="' + esc(d.tint) + '">';
          html += '  <div class="choice-head"><span class="who">🙋 ' + myLabel + ' · 골라서 말해 보세요</span>' +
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
          ? '<span class="who">🙋 ' + myLabel + "</span>"
          : '<span class="who">🗣️ ' + esc(d.teacherLabel) + "</span>";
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

  /* ── 전체 듣기 공통 바인딩 (새 블록용) ── */
  function bindPlayAll(host, scopes) {
    host.querySelectorAll("[data-playall]").forEach(function (btn) {
      btn.addEventListener("click", function (e) {
        e.stopPropagation();
        var owner = btn.getAttribute("data-playall");
        var scope = scopes[owner];
        if (!scope) return;
        var items = Array.prototype.map.call(scope.querySelectorAll("[data-audio]"), function (el) {
          return { audio: el.getAttribute("data-audio"), el: el, text: el.getAttribute("data-text") };
        });
        playSequence(owner, items);
      });
    });
  }

  function bindSingle(host, prefix) {
    host.querySelectorAll("[data-audio]").forEach(function (el) {
      el.addEventListener("click", function (e) {
        e.stopPropagation();
        var path = el.getAttribute("data-audio");
        playOne(prefix + (path || "").split("/").pop(), path, el, el.getAttribute("data-text"));
      });
    });
  }

  /* ── 1/9 Bills and Coins ─────────────────────────────── */
  function buildBills() {
    var host = document.getElementById("billsBlock");
    var B = D.bills;
    if (!host || !B) return;
    var h = '<section class="bills" data-tint="' + esc(B.tint) + '" id="sec-bills">';
    h += '<div class="group-head">';
    h += '  <img src="assets/img/currency.jpg" alt="세계 지폐와 동전 삽화" loading="lazy" width="1200" height="800">';
    h += '  <div class="gh-body">';
    h += '    <p class="group-kicker">' + esc(B.emoji) + " " + esc(B.titleEn) + "</p>";
    h += "    <h2>" + esc(B.title) + " · " + esc(B.titleKo) + "</h2>";
    h += '    <p class="group-tip">' + esc(B.tip) + "</p>";
    h += "  </div>";
    h += "</div>";
    h += '<div class="group-bar">';
    h += '  <button type="button" class="play-all" data-playall="bills-all" data-label="▶ 지폐와 동전 전체 듣기">▶ 지폐와 동전 전체 듣기</button>';
    h += '  <span class="group-count">3개 화폐 · 지폐 12장 · 동전 6개</span>';
    h += "</div>";
    h += '<div class="bill-groups">';
    B.groups.forEach(function (g) {
      h += '<article class="bill-group" data-bgid="' + esc(g.id) + '">';
      h += '  <div class="bg-head">';
      h += '    <button type="button" class="bg-name" data-audio="' + esc(g.nameAudio) + '" data-text="' + esc(g.name) + '">' +
        flagSvg(g.flag, "flag--lg") + '<span class="bg-names"><b>' + esc(g.name) + '</b><i>' + esc(g.ko) + " · " + esc(g.symbol) + '</i></span>' +
        '<span class="spk" aria-hidden="true">🔊</span></button>';
      h += '    <button type="button" class="mini bg-play" data-playall="bills-' + esc(g.id) + '" data-label="▶ ' + esc(g.name) + ' 듣기">▶ ' + esc(g.name) + " 듣기</button>";
      h += "  </div>";
      h += '  <div class="notes">';
      g.bills.forEach(function (n) {
        var t = NOTE_TONES[n.tone] || NOTE_TONES.blue;
        h += '    <button type="button" class="note note--bill" data-audio="' + esc(n.audio) + '" data-text="' + esc(n.label) + '" style="--n-bg:' + t[0] + ";--n-ink:" + t[1] + '">' +
          '<span class="note-art">' + banknoteSvg(g.symbol, commaNum(n.amount)) + "</span>" +
          '<span class="note-en">' + esc(n.label) + '</span><span class="note-ko ko">' + esc(n.ko) + "</span></button>";
      });
      g.coins.forEach(function (n) {
        var t = NOTE_TONES[n.tone] || NOTE_TONES.gold;
        var top = n.amount + (g.id === "usd" ? "¢" : g.id === "eur" ? "€" : "");
        var sub = g.id === "krw" ? "won" : (g.id === "usd" ? (Number(n.amount) === 1 ? "penny" : "cents") : "");
        h += '    <button type="button" class="note note--coin" data-audio="' + esc(n.audio) + '" data-text="' + esc(n.label) + '" style="--n-bg:' + t[0] + ";--n-ink:" + t[1] + '">' +
          '<span class="note-art">' + coinSvg(top, sub) + "</span>" +
          '<span class="note-en">' + esc(n.label) + '</span><span class="note-ko ko">' + esc(n.ko) + "</span></button>";
      });
      h += "  </div>";
      h += "</article>";
    });
    h += "</div>";
    h += '<div class="bill-facts">';
    B.facts.forEach(function (f) {
      h += '<button type="button" class="fact" data-audio="' + esc(f.audio) + '" data-text="' + esc(f.en) + '">' +
        '<span class="fact-en"><b>' + esc(f.en) + '</b><span class="ko">' + esc(f.ko) + "</span></span>" +
        '<span class="spk" aria-hidden="true">🔊</span></button>';
    });
    h += '<button type="button" class="bill-note" data-audio="' + esc(B.note.audio) + '" data-text="' + esc(B.note.en) + '">' +
      "ℹ️ " + esc(B.note.en) + ' <span class="ko">' + esc(B.note.ko) + "</span> 🔊</button>";
    h += "</div>";
    h += "</section>";
    host.innerHTML = h;

    bindSingle(host, "bills-");
    var scopes = { "bills-all": host.querySelector("#sec-bills") };
    B.groups.forEach(function (g) {
      scopes["bills-" + g.id] = host.querySelector('.bill-group[data-bgid="' + g.id + '"]');
    });
    bindPlayAll(host, scopes);
  }

  /* ── 6/9 Where Are You From? ─────────────────────────── */
  function buildCountries() {
    var host = document.getElementById("countriesBlock");
    var C = D.countries;
    if (!host || !C) return;
    var h = '<section class="xsec" data-tint="' + esc(C.tint) + '" id="sec-countries">';
    h += '<div class="group-head">';
    h += '  <img src="' + esc(C.img) + '" alt="나라별 국기와 세계 지도 삽화" loading="lazy" width="1200" height="800">';
    h += '  <div class="gh-body">';
    h += '    <p class="group-kicker">' + esc(C.emoji) + " " + esc(C.titleEn) + "</p>";
    h += "    <h2>" + esc(C.title) + " · " + esc(C.titleKo) + "</h2>";
    h += '    <p class="group-tip">' + esc(C.tip) + "</p>";
    h += "  </div>";
    h += "</div>";
    h += '<div class="group-bar">';
    h += '  <button type="button" class="play-all" data-playall="countries-all" data-label="▶ 나라 전체 듣기">▶ 나라 전체 듣기</button>';
    h += '  <span class="group-count">' + C.items.length + "개국 · 나라 이름 · 수도 · 언어</span>";
    h += "</div>";
    h += '<div class="country-grid">';
    C.items.forEach(function (it) {
      h += '<article class="ccard" data-cid="' + esc(it.id) + '">';
      h += '  <div class="ccard-top">';
      h += '    <button type="button" class="ccard-name" data-audio="' + esc(it.audio.country) + '" data-text="' + esc(it.country) + '">' +
        flagSvg(it.flag, "flag--md") +
        '<span class="ccard-names"><b>' + esc(it.country) + '</b><span class="ko">' + esc(it.countryKo) + "</span></span>" +
        '<span class="spk" aria-hidden="true">🔊</span></button>';
      h += '    <p class="ccard-cont">' + esc(it.continent) + ' <span class="ko">· ' + esc(it.continentKo) + "</span></p>";
      h += "  </div>";
      h += '  <div class="ccard-img"><img src="' + esc(it.img) + '" alt="' + esc(it.country) + ' 풍경" loading="lazy" width="640" height="360"></div>';
      h += '  <dl class="ccard-rows">';
      h += '    <div class="crow"><dt>Capital <span class="ko">수도</span></dt>' +
        '<dd><button type="button" class="crow-btn" data-audio="' + esc(it.audio.capital) + '" data-text="' + esc(it.capital) + '">' +
        "<b>" + esc(it.capital) + '</b> <span class="ko">' + esc(it.capitalKo) + '</span> <span class="spk" aria-hidden="true">🔊</span></button></dd></div>';
      h += '    <div class="crow"><dt>Language <span class="ko">언어</span></dt>' +
        '<dd><button type="button" class="crow-btn" data-audio="' + esc(it.audio.language) + '" data-text="' + esc(it.language) + '">' +
        "<b>" + esc(it.language) + '</b> <span class="ko">' + esc(it.languageKo) + '</span> <span class="spk" aria-hidden="true">🔊</span></button></dd></div>';
      h += "  </dl>";
      h += "</article>";
    });
    h += "</div>";
    h += '<div class="ask-box">';
    h += '  <p class="ask-kicker">🤝 Ask a Partner · 짝과 묻고 답해요</p>';
    h += '  <button type="button" class="ask-line" data-audio="' + esc(C.ask.audioQ) + '" data-text="' + esc(C.ask.q) + '">' +
      '<span class="ask-tag">Q</span><span class="ask-txt"><b>“' + esc(C.ask.q) + '”</b><span class="ko">' + esc(C.ask.qKo) + '</span></span><span class="spk" aria-hidden="true">🔊</span></button>';
    h += '  <button type="button" class="ask-line ask-line--a" data-audio="' + esc(C.ask.audioA) + '" data-text="' + esc(C.ask.a) + '">' +
      '<span class="ask-tag">A</span><span class="ask-txt"><b>“' + esc(C.ask.a) + '”</b><span class="ko">' + esc(C.ask.aKo) + '</span></span><span class="spk" aria-hidden="true">🔊</span></button>';
    h += '  <button type="button" class="mini ask-play" data-playall="countries-ask" data-label="▶ 묻고 답하기 듣기">▶ 묻고 답하기 듣기</button>';
    h += "</div>";
    h += "</section>";
    host.innerHTML = h;

    bindSingle(host, "country-");
    bindPlayAll(host, {
      "countries-all": host.querySelector(".country-grid"),
      "countries-ask": host.querySelector(".ask-box")
    });
  }

  /* ── 7~9/9 Cultures Around the Globe ─────────────────── */
  function buildCultures() {
    var host = document.getElementById("culturesBlock");
    var C = D.cultures;
    if (!host || !C) return;
    var h = '<section class="xsec" data-tint="' + esc(C.tint) + '" id="sec-cultures">';
    h += '<div class="group-head">';
    h += '  <img src="' + esc(C.img) + '" alt="세계 여러 나라 문화 삽화" loading="lazy" width="1200" height="800">';
    h += '  <div class="gh-body">';
    h += '    <p class="group-kicker">' + esc(C.emoji) + " " + esc(C.titleEn) + "</p>";
    h += "    <h2>" + esc(C.title) + " · " + esc(C.titleKo) + "</h2>";
    h += '    <p class="group-tip">' + esc(C.tip) + "</p>";
    h += "  </div>";
    h += "</div>";
    h += '<div class="group-bar">';
    h += '  <button type="button" class="play-all" data-playall="cultures-all" data-label="▶ 문화 전체 듣기">▶ 문화 전체 듣기</button>';
    h += '  <span class="group-count">' + C.items.length + "개국 · 명소 12 · 음식·물건 12</span>";
    h += "</div>";
    h += '<div class="culture-grid">';
    C.items.forEach(function (it) {
      h += '<article class="culcard" data-culid="' + esc(it.id) + '">';
      h += '  <header class="cul-head">';
      h += '    <button type="button" class="cul-country" data-audio="' + esc(it.audio.country) + '" data-text="' + esc(it.country) + '">' +
        flagSvg(it.flag, "flag--sm") + '<span class="cul-cname"><b>' + esc(it.country) + '</b><span class="ko">' + esc(it.countryKo) + "</span></span>" +
        '<span class="spk" aria-hidden="true">🔊</span></button>';
      h += '    <button type="button" class="mini cul-play" data-playall="cul-' + esc(it.id) + '" data-label="▶ 이 나라 듣기">▶ 이 나라 듣기</button>';
      h += "  </header>";
      h += '  <div class="cul-pics">';
      h += '    <button type="button" class="cul-pic" data-audio="' + esc(it.audio.landmark) + '" data-text="' + esc(it.landmark) + '">' +
        '<img src="' + esc(it.landmarkImg) + '" alt="' + esc(it.landmark) + '" loading="lazy" width="640" height="360">' +
        '<span class="cul-cap"><b>' + esc(it.landmark) + '</b><span class="ko">' + esc(it.landmarkKo) + '</span><span class="spk" aria-hidden="true">🔊</span></span></button>';
      h += '    <button type="button" class="cul-pic" data-audio="' + esc(it.audio.item) + '" data-text="' + esc(it.item) + '">' +
        '<img src="' + esc(it.itemImg) + '" alt="' + esc(it.item) + '" loading="lazy" width="640" height="360">' +
        '<span class="cul-cap"><b>' + esc(it.item) + '</b><span class="ko">' + esc(it.itemKo) + '</span><span class="spk" aria-hidden="true">🔊</span></span></button>';
      h += "  </div>";
      h += '  <div class="cul-lines">';
      h += '    <button type="button" class="cul-line" data-audio="' + esc(it.audio.culture) + '" data-text="' + esc(it.culture) + '">' +
        '<span class="cul-tag">Culture</span><span class="cul-txt"><b>' + esc(it.culture) + '</b><span class="ko">' + esc(it.cultureKo) + '</span></span><span class="spk" aria-hidden="true">🔊</span></button>';
      h += '    <button type="button" class="cul-line cul-line--fact" data-audio="' + esc(it.audio.fact) + '" data-text="' + esc(it.fact) + '">' +
        '<span class="cul-tag cul-tag--fact">' + esc(it.factLabel) + '</span><span class="cul-txt"><b>' + esc(it.fact) + '</b><span class="ko">' + esc(it.factKo) + '</span></span><span class="spk" aria-hidden="true">🔊</span></button>';
      h += "  </div>";
      h += "</article>";
    });
    h += "</div>";
    h += "</section>";
    host.innerHTML = h;

    bindSingle(host, "culture-");
    var scopes = { "cultures-all": host.querySelector("#sec-cultures") };
    C.items.forEach(function (it) {
      scopes["cul-" + it.id] = host.querySelector('.culcard[data-culid="' + it.id + '"]');
    });
    bindPlayAll(host, scopes);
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
  buildBills();
  buildWords();
  buildDialogs();
  buildCountries();
  buildCultures();
  syncSeg();

  var nBills = D.bills ? D.bills.groups.reduce(function (a, g) { return a + g.bills.length + g.coins.length; }, 0) : 0;
  var nCountries = D.countries ? D.countries.items.length : 0;
  var nCultures = D.cultures ? D.cultures.items.length : 0;
  document.getElementById("wordCount").textContent = TOTAL_WORDS + "개";
  document.getElementById("dialogCount").textContent = TOTAL_LINES + "문장";
  document.getElementById("extraCount").textContent = nCountries + "개국 · " + nCultures + "개국";
  document.getElementById("footStat").textContent =
    "단어 " + TOTAL_WORDS + "개 · 대화 " + D.dialogs.length + "상황 " + TOTAL_LINES + "문장 · 지폐·동전 " + nBills +
    "개 · 나라 " + nCountries + "개국 · 문화 " + nCultures + "개국 · 지도 핀 " + (D.mapPins || []).length + "개";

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
