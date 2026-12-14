/* 찾아오는 영어마을 사전 연습 — 오디오 재생과 화면 구성 */
(function () {
  "use strict";

  var D = window.EV_DATA;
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
  var cardEls = {};        // 오디오 경로 → 화면 요소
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
    var stopAll = document.getElementById("stopAll");
    stopAll.hidden = !seq;
    document.querySelectorAll("[data-playall]").forEach(function (b) {
      var id = b.getAttribute("data-playall");
      if (seq && seq.owner === id) {
        b.classList.add("stop");
        b.innerHTML = "⏹ 멈추기 <span class='group-count'>" + Math.min(seq.i + 1, seq.items.length) + "/" + seq.items.length + "</span>";
      } else {
        b.classList.remove("stop");
        b.innerHTML = b.getAttribute("data-label");
      }
    });
  }

  function stopAll() {
    if (!seq) return;
    seq = null;
    audio.pause();
    if ("speechSynthesis" in window) window.speechSynthesis.cancel();
    clearPlaying();
    updateSeqButtons();
  }

  function playSequence(owner, items, label) {
    if (!items.length) return;
    // 같은 버튼을 다시 누르면 멈춤
    if (seq && seq.owner === owner) { stopAll(); return; }
    audio.pause();
    if ("speechSynthesis" in window) window.speechSynthesis.cancel();
    seq = { owner: owner, items: items, i: 0, left: state.repeat, gap: items.length > 1 ? 520 : 420, label: label };
    updateSeqButtons();
    step();
  }

  function step() {
    if (!seq) return;
    if (seq.i >= seq.items.length) {
      var done = seq.owner;
      seq = null;
      clearPlaying();
      updateSeqButtons();
      return done;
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
    playSequence(owner, [{ audio: path, el: el, text: text }], text);
  }

  /* ── 화면 만들기 ────────────────────────────────────── */
  var GROUP_IMG = {
    globe: "assets/img/world-map.jpg",
    money: "assets/img/currency.jpg",
    expo: "assets/img/expo.jpg",
  };
  var DIALOG_IMG = {
    globe: "assets/img/world-map.jpg",
    money: "assets/img/currency.jpg",
    booth: "assets/img/expo.jpg",
    selling: "assets/img/landmarks.jpg",
  };
  var TOTAL_WORDS = 0;
  var TOTAL_LINES = 0;

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function buildWords() {
    var host = document.getElementById("wordGroups");
    var html = "";
    D.wordGroups.forEach(function (g) {
      TOTAL_WORDS += g.words.length;
      Array.prototype.forEach.call(g.words, function (w) { texts[w.audio] = w.en; texts[w.exAudio] = w.ex; });
      html += '<section class="group" data-tint="' + esc(g.tint) + '" id="g-' + esc(g.id) + '">';
      html += '  <div class="group-head">';
      html += '    <img src="' + GROUP_IMG[g.id] + '" alt="' + esc(g.title) + ' 삽화" loading="lazy" width="1200" height="800">';
      html += '    <div>';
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
        html += '<div class="wcard" data-owner="' + esc(g.id) + '-' + w.no + '" data-audio="' + esc(w.audio) + '" data-text="' + esc(w.en) + '" role="group" aria-label="' + esc(w.en) + '">';
        html += '  <span class="no">' + w.no + "</span>";
        html += '  <p class="w-en">' + esc(w.en) + "</p>";
        html += '  <p class="w-ipa">' + esc(w.ipa) + "</p>";
        html += '  <p class="w-ko ko">' + esc(w.ko) + "</p>";
        html += '  <div class="w-ex">';
        html += '    <p class="ex-en">' + esc(w.ex) + "</p>";
        html += '    <p class="ex-ko ko">' + esc(w.exKo) + "</p>";
        html += "  </div>";
        html += '  <div class="w-actions">';
        html += '    <button type="button" class="mini word-btn" aria-label="' + esc(w.en) + ' 발음 듣기">🔊 단어</button>';
        html += '    <button type="button" class="mini ex ex-btn" aria-label="예문 듣기" data-ex-audio="' + esc(w.exAudio) + '" data-ex-text="' + esc(w.ex) + '">▶ 문장 듣기</button>';
        html += "  </div>";
        html += "</div>";
      });

      html += "  </div>";
      html += "</section>";
    });
    host.innerHTML = html;

    host.querySelectorAll(".wcard").forEach(function (card) {
      var id = card.getAttribute("data-owner");
      cardEls[card.getAttribute("data-audio")] = card;
      var wordBtn = card.querySelector(".word-btn");
      var exBtn = card.querySelector(".ex-btn");

      function playWord() {
        playOne(id + "-w", card.getAttribute("data-audio"), card, card.getAttribute("data-text"));
      }
      function playEx(e) {
        if (e) e.stopPropagation();
        playOne(id + "-e", exBtn.getAttribute("data-ex-audio"), card, exBtn.getAttribute("data-ex-text"));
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
        var group = D.wordGroups.filter(function (g) { return g.id === gid; })[0];
        var items = group.words.map(function (w) {
          return { audio: w.audio, el: cardEls[w.audio], text: w.en };
        });
        playSequence("w-" + gid, items, gid);
      });
    });
  }

  function buildDialogs() {
    var host = document.getElementById("dialogs");
    var html = "";
    D.dialogs.forEach(function (d) {
      TOTAL_LINES += d.lines.length;
      html += '<article class="dialog" data-tint="' + esc(d.tint) + '" id="d-' + esc(d.id) + '">';
      html += '  <div class="dialog-head">';
      html += '    <img src="' + DIALOG_IMG[d.id] + '" alt="' + esc(d.title) + ' 상황 그림" loading="lazy" width="1200" height="800">';
      html += '    <div class="dh-body">';
      html += '      <p class="dialog-kicker">' + esc(d.emoji) + " " + esc(d.titleEn) + "</p>";
      html += "      <h3>" + esc(d.title) + "</h3>";
      html += '      <p class="dialog-scene ko">' + esc(d.scene) + "</p>";
      html += '      <button type="button" class="play-all" data-playall="d-' + esc(d.id) + '" data-label="▶ 대화 전체 듣기">▶ 대화 전체 듣기</button>';
      html += "    </div>";
      html += "  </div>";
      html += '  <div class="dlines">';
      d.lines.forEach(function (ln) {
        texts[ln.audio] = ln.en;
        var who = ln.who === "me" ? '<span class="who">🙋 ' + esc("나") + "</span>" : '<span class="who">👩‍🏫 ' + esc(d.teacherLabel) + "</span>";
        html += '<div class="dline ' + (ln.who === "me" ? "me" : "teacher") + '" data-owner="' + esc(d.id) + "-" + ln.no + '" data-audio="' + esc(ln.audio) + '" data-text="' + esc(ln.en) + '" role="group">';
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
      cardEls[line.getAttribute("data-audio")] = line;
      line.addEventListener("click", function () {
        playOne(owner, line.getAttribute("data-audio"), line, line.getAttribute("data-text"));
      });
    });

    host.querySelectorAll("[data-playall]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var did = btn.getAttribute("data-playall").replace(/^d-/, "");
        var dialog = D.dialogs.filter(function (d) { return d.id === did; })[0];
        var items = dialog.lines.map(function (ln) {
          return { audio: ln.audio, el: cardEls[ln.audio], text: ln.en };
        });
        playSequence("d-" + did, items, did);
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
  document.querySelectorAll(".tab").forEach(function (tab) {
    tab.addEventListener("click", function () {
      var name = tab.getAttribute("data-tab");
      document.querySelectorAll(".tab").forEach(function (t) {
        var on = t === tab;
        t.classList.toggle("on", on);
        t.setAttribute("aria-selected", on ? "true" : "false");
      });
      document.querySelectorAll(".panel").forEach(function (p) {
        p.classList.toggle("on", p.id === "panel-" + name);
      });
      stopAll();
      window.scrollTo({ top: document.querySelector(".tabs").offsetTop - 4, behavior: "smooth" });
    });
  });

  /* ── 시작 ───────────────────────────────────────────── */
  buildWords();
  buildDialogs();
  syncSeg();

  document.getElementById("wordCount").textContent = TOTAL_WORDS + "개";
  document.getElementById("dialogCount").textContent = TOTAL_LINES + "문장";
  document.getElementById("footStat").textContent =
    "단어 " + TOTAL_WORDS + "개 · 대화 " + D.dialogs.length + "상황 " + TOTAL_LINES + "문장";

  // 화면을 떠날 때 소리 끄기
  document.addEventListener("visibilitychange", function () {
    if (document.hidden) stopAll();
  });

  // 점검용 상태 읽기(화면에는 아무 영향 없음)
  window.__evDebug = function () {
    return { paused: audio.paused, time: audio.currentTime, rate: audio.playbackRate, seq: !!seq };
  };
})();
