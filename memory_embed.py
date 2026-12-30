"""3D 記憶翻牌配對（Memory Match）— 自包含 HTML5/CSS/JS 前端元件產生器（供 Streamlit st.iframe 載入）。

特色：
- 真實 CSS 3D 立體翻牌動畫（preserve-3d + rotateY）、三種盤面（4×4・8對、6×4・12對、6×6・18對）。
- 連對 Combo 加成、三星評等、計時與步數紀錄、📱 手機模式自動切換（自適應放大好點＋震動回饋）。
- Web Audio API 翻牌／配對遞升音階音效與 localStorage 各難度最少步數＆最快時間紀錄。
"""

from __future__ import annotations


def build_memory_iframe_html() -> str:
    """回傳自包含、無外部依賴的 3D 記憶翻牌完整 HTML 字串。"""
    return """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<style>
  * {
    box-sizing: border-box;
    user-select: none;
    -webkit-user-select: none;
    -webkit-touch-callout: none;
    -webkit-tap-highlight-color: transparent;
  }
  html, body {
    margin: 0;
    padding: 6px;
    width: 100%;
    background: transparent;
    font-family: "Microsoft JhengHei UI", "Segoe UI", system-ui, sans-serif;
    display: flex;
    flex-direction: column;
    align-items: center;
  }

  .shell {
    width: min(100%, 540px);
    background: linear-gradient(155deg, #1e1b4b 0%, #312e81 100%);
    border: 2px solid #818cf8;
    border-radius: 16px;
    padding: 12px;
    color: #eef2ff;
    box-shadow: 0 12px 30px rgba(30, 27, 75, 0.45);
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .top-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
  }
  .btn-group { display: flex; flex-wrap: wrap; gap: 5px; align-items: center; }
  .pill {
    background: rgba(255, 255, 255, 0.12);
    color: #e0e7ff;
    border: 1px solid rgba(165, 180, 252, 0.4);
    border-radius: 8px;
    padding: 5px 10px;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
    font-family: inherit;
    touch-action: manipulation;
  }
  .pill:hover { background: rgba(255, 255, 255, 0.22); }
  .pill.active {
    background: #fbbf24;
    color: #1e1b4b;
    border-color: #fef3c7;
  }
  .mode-badge {
    font-size: 11px;
    font-weight: 700;
    padding: 2px 7px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.16);
    color: #e0e7ff;
    border: 1px solid rgba(165, 180, 252, 0.4);
    cursor: pointer;
    touch-action: manipulation;
  }
  .mode-badge.touch {
    background: #38bdf8;
    color: #082f49;
    border-color: #bae6fd;
  }

  .hud-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 6px;
  }
  .hud-card {
    background: rgba(15, 23, 42, 0.55);
    border: 1px solid rgba(165, 180, 252, 0.35);
    border-radius: 9px;
    padding: 5px 6px;
    text-align: center;
  }
  .hud-lbl { font-size: 10.5px; color: #c7d2fe; }
  .hud-val { font-size: 18px; font-weight: 900; color: #fde047; font-variant-numeric: tabular-nums; }

  .stage-box {
    position: relative;
    width: 100%;
  }
  .card-grid {
    display: grid;
    gap: 8px;
    width: 100%;
    perspective: 900px;
  }
  .card {
    position: relative;
    aspect-ratio: 1 / 1;
    cursor: pointer;
    touch-action: manipulation;
  }
  .card-inner {
    position: relative;
    width: 100%;
    height: 100%;
    transition: transform 0.36s cubic-bezier(0.22, 0.85, 0.36, 1);
    transform-style: preserve-3d;
  }
  .card.flipped .card-inner,
  .card.matched .card-inner {
    transform: rotateY(180deg);
  }
  .card-face {
    position: absolute;
    inset: 0;
    border-radius: 11px;
    backface-visibility: hidden;
    -webkit-backface-visibility: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .card-back {
    background: linear-gradient(135deg, #4f46e5, #7c3aed);
    border: 2px solid #a5b4fc;
    font-size: 22px;
    color: rgba(255, 255, 255, 0.72);
    box-shadow: 0 4px 10px rgba(0, 0, 0, 0.3);
  }
  .card-front {
    background: #ffffff;
    border: 2px solid #fde047;
    transform: rotateY(180deg);
    font-size: var(--icon-size, 34px);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.28);
  }
  .card.matched .card-front {
    background: #dcfce7;
    border-color: #22c55e;
    animation: matchPulse 0.35s ease;
  }
  @keyframes matchPulse {
    0% { transform: rotateY(180deg) scale(1); }
    50% { transform: rotateY(180deg) scale(1.09); }
    100% { transform: rotateY(180deg) scale(1); }
  }

  .overlay {
    position: absolute;
    inset: 0;
    border-radius: 12px;
    background: rgba(15, 23, 42, 0.88);
    backdrop-filter: blur(4px);
    display: none;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 10px;
    text-align: center;
    padding: 16px;
    z-index: 10;
  }
  .overlay.show { display: flex; }
  .overlay h2 { margin: 0; font-size: 24px; color: #fde047; }
  .overlay p { margin: 0; font-size: 14px; color: #e2e8f0; line-height: 1.5; }
  .play-btn {
    background: linear-gradient(135deg, #f59e0b, #ec4899);
    color: #ffffff;
    border: none;
    border-radius: 9px;
    padding: 9px 20px;
    font-size: 14px;
    font-weight: 800;
    cursor: pointer;
    font-family: inherit;
  }

  .footer {
    font-size: 11.5px;
    color: #c7d2fe;
    background: rgba(15, 23, 42, 0.55);
    border-radius: 8px;
    padding: 6px 10px;
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    gap: 6px;
  }
</style>
</head>
<body>
<div class="shell">
  <div class="top-row">
    <div class="btn-group">
      <button class="pill active" data-preset="4x4">4×4 (8對)</button>
      <button class="pill" data-preset="6x4">6×4 (12對)</button>
      <button class="pill" data-preset="6x6">6×6 (18對)</button>
    </div>
    <div class="btn-group">
      <button class="pill" id="btnRestart">🔄 重洗</button>
      <label style="font-size:12px; cursor:pointer; display:inline-flex; align-items:center; gap:4px;">
        <input type="checkbox" id="chkSound" checked /> 🔊 音效
      </label>
      <label style="font-size:12px; cursor:pointer; display:inline-flex; align-items:center; gap:4px;">
        <input type="checkbox" id="chkTouchMode" /> 📱 手機模式
      </label>
      <span class="mode-badge" id="modeBadge" title="點擊恢復自動偵測">自動：桌機</span>
    </div>
  </div>

  <div class="hud-grid">
    <div class="hud-card"><div class="hud-lbl">翻牌步數</div><div class="hud-val" id="valMoves">0</div></div>
    <div class="hud-card"><div class="hud-lbl">已配對</div><div class="hud-val" id="valPairs" style="color:#4ade80;">0/8</div></div>
    <div class="hud-card"><div class="hud-lbl">連對加乘</div><div class="hud-val" id="valStreak" style="color:#f472b6;">x0</div></div>
    <div class="hud-card"><div class="hud-lbl">經過時間</div><div class="hud-val" id="valTime" style="color:#38bdf8;">00:00</div></div>
  </div>

  <div class="stage-box">
    <div class="card-grid" id="cardGrid"></div>
    <div class="overlay" id="overlay">
      <h2 id="ovTitle">🎉 全部配對成功！</h2>
      <p id="ovDesc"></p>
      <button class="play-btn" id="btnOvRestart">再玩一局</button>
    </div>
  </div>

  <div class="footer">
    <span id="bestBanner">🏆 最佳步數：4×4 --｜6×4 --｜6×6 --</span>
    <span id="ctrlHint">🃏 翻開兩張相同圖案即可配對消除</span>
  </div>
</div>

<script>
(() => {
  const STORAGE_KEY = "memory_records_v1";
  const SOUND_KEY = "memory_sound_v1";
  const ICONS = [
    "🦊", "🐼", "🦄", "🐙", "🦋", "🐳", "🍓", "🍉", "🥑",
    "🍕", "🍩", "🚀", "🎸", "⚽", "🌈", "💎", "👑", "🎯",
  ];
  const PRESETS = {
    "4x4": { cols: 4, pairs: 8,  iconSize: "34px" },
    "6x4": { cols: 6, pairs: 12, iconSize: "28px" },
    "6x6": { cols: 6, pairs: 18, iconSize: "24px" },
  };

  let presetKey = "4x4";
  let cards = [];
  let flippedIdx = [];
  let matchedCount = 0;
  let moves = 0;
  let streak = 0;
  let locked = false;
  let startTs = null;
  let elapsed = 0;
  let timerId = null;
  let touchMode = false;
  let touchModeOverride = null;

  const gridEl = document.getElementById("cardGrid");
  const valMovesEl = document.getElementById("valMoves");
  const valPairsEl = document.getElementById("valPairs");
  const valStreakEl = document.getElementById("valStreak");
  const valTimeEl = document.getElementById("valTime");
  const overlayEl = document.getElementById("overlay");
  const ovTitleEl = document.getElementById("ovTitle");
  const ovDescEl = document.getElementById("ovDesc");
  const bestBannerEl = document.getElementById("bestBanner");
  const ctrlHintEl = document.getElementById("ctrlHint");
  const chkSoundEl = document.getElementById("chkSound");
  const chkTouchModeEl = document.getElementById("chkTouchMode");
  const modeBadgeEl = document.getElementById("modeBadge");

  // 音效
  let audioCtx = null;
  try { if (localStorage.getItem(SOUND_KEY) === "0") chkSoundEl.checked = false; } catch {}
  chkSoundEl.addEventListener("change", () => {
    try { localStorage.setItem(SOUND_KEY, chkSoundEl.checked ? "1" : "0"); } catch {}
  });
  function beep(freq, dur, type = "sine", peak = 0.1, delay = 0) {
    if (!chkSoundEl.checked) return;
    try {
      const Ctx = window.AudioContext || window.webkitAudioContext;
      if (!Ctx) return;
      if (!audioCtx) audioCtx = new Ctx();
      if (audioCtx.state === "suspended") audioCtx.resume();
      const t0 = audioCtx.currentTime + delay;
      const osc = audioCtx.createOscillator();
      const g = audioCtx.createGain();
      osc.type = type; osc.frequency.setValueAtTime(freq, t0);
      g.gain.setValueAtTime(0.0001, t0);
      g.gain.linearRampToValueAtTime(peak, t0 + 0.008);
      g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
      osc.connect(g); g.connect(audioCtx.destination);
      osc.start(t0); osc.stop(t0 + dur + 0.02);
    } catch {}
  }

  function detectTouchDevice() {
    const coarse = window.matchMedia && window.matchMedia("(pointer: coarse)").matches;
    const smallTouch = (navigator.maxTouchPoints > 0) && window.innerWidth <= 900;
    return Boolean(coarse || smallTouch);
  }
  function setTouchMode(enabled, source = "auto") {
    touchMode = Boolean(enabled);
    chkTouchModeEl.checked = touchMode;
    modeBadgeEl.classList.toggle("touch", touchMode);
    modeBadgeEl.textContent = `${source === "auto" ? "自動" : "手動"}：${touchMode ? "手機" : "桌機"}`;
    ctrlHintEl.textContent = touchMode
      ? "📱 手機模式：單指輕點翻牌，連對成功附震動回饋！"
      : "🃏 翻開兩張相同圖案即可配對消除";
  }

  function fmtTime(sec) {
    return `${String(Math.floor(sec / 60)).padStart(2, "0")}:${String(sec % 60).padStart(2, "0")}`;
  }
  function loadRec() {
    try { return JSON.parse(localStorage.getItem(STORAGE_KEY) || "{}"); } catch { return {}; }
  }
  function saveRec(pk, mv, sec) {
    const rec = loadRec();
    if (!rec[pk] || mv < rec[pk].moves || (mv === rec[pk].moves && sec < rec[pk].sec)) {
      rec[pk] = { moves: mv, sec };
      try { localStorage.setItem(STORAGE_KEY, JSON.stringify(rec)); } catch {}
    }
    renderRec();
  }
  function renderRec() {
    const r = loadRec();
    const f = (k) => (r[k] ? `${r[k].moves}步(${r[k].sec}s)` : "--");
    bestBannerEl.textContent = `🏆 最佳：4×4 ${f("4x4")}｜6×4 ${f("6x4")}｜6×6 ${f("6x6")}`;
  }

  function startTimerIfNeeded() {
    if (startTs !== null) return;
    startTs = performance.now();
    timerId = setInterval(() => {
      elapsed = Math.floor((performance.now() - startTs) / 1000);
      valTimeEl.textContent = fmtTime(elapsed);
    }, 500);
  }

  function onCardClick(idx) {
    if (locked) return;
    const card = cards[idx];
    if (card.matched || card.flipped) return;

    startTimerIfNeeded();
    card.flipped = true;
    card.el.classList.add("flipped");
    flippedIdx.push(idx);
    beep(520, 0.055, "triangle", 0.08);

    if (flippedIdx.length === 2) {
      moves++;
      valMovesEl.textContent = String(moves);
      const [i1, i2] = flippedIdx;
      const c1 = cards[i1], c2 = cards[i2];
      if (c1.icon === c2.icon) {
        c1.matched = c2.matched = true;
        c1.el.classList.add("matched");
        c2.el.classList.add("matched");
        flippedIdx = [];
        matchedCount++;
        streak++;
        valPairsEl.textContent = `${matchedCount}/${PRESETS[presetKey].pairs}`;
        valStreakEl.textContent = `x${streak}`;
        beep(580 + Math.min(8, streak) * 60, 0.13, "sine", 0.12);
        if (touchMode && navigator.vibrate) try { navigator.vibrate(18); } catch {}

        if (matchedCount === PRESETS[presetKey].pairs) {
          if (timerId) clearInterval(timerId);
          saveRec(presetKey, moves, elapsed);
          [523, 659, 784, 1046].forEach((f, i) => beep(f, 0.16, "triangle", 0.13, i * 0.08));
          const ideal = PRESETS[presetKey].pairs * 1.45;
          const stars = moves <= ideal ? "⭐⭐⭐" : (moves <= ideal * 1.4 ? "⭐⭐" : "⭐");
          ovTitleEl.textContent = `${stars} 過關完成！`;
          ovDescEl.innerHTML = `模式：<strong>${presetKey}</strong>｜總步數：<strong>${moves}</strong> 步｜耗時：<strong>${fmtTime(elapsed)}</strong>`;
          overlayEl.classList.add("show");
        }
      } else {
        streak = 0;
        valStreakEl.textContent = "x0";
        locked = true;
        setTimeout(() => {
          c1.flipped = c2.flipped = false;
          c1.el.classList.remove("flipped");
          c2.el.classList.remove("flipped");
          flippedIdx = [];
          locked = false;
        }, 620);
      }
    }
  }

  function startNewGame(pk = presetKey) {
    presetKey = pk;
    if (timerId) clearInterval(timerId);
    timerId = null;
    startTs = null;
    elapsed = 0;
    moves = 0;
    streak = 0;
    matchedCount = 0;
    flippedIdx = [];
    locked = false;
    overlayEl.classList.remove("show");

    const cfg = PRESETS[pk];
    document.querySelectorAll(".pill[data-preset]").forEach((b) => {
      b.classList.toggle("active", b.dataset.preset === pk);
    });
    valMovesEl.textContent = "0";
    valPairsEl.textContent = `0/${cfg.pairs}`;
    valStreakEl.textContent = "x0";
    valTimeEl.textContent = "00:00";

    const chosen = ICONS.slice(0, cfg.pairs);
    const deck = [...chosen, ...chosen];
    for (let i = deck.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [deck[i], deck[j]] = [deck[j], deck[i]];
    }

    gridEl.style.gridTemplateColumns = `repeat(${cfg.cols}, 1fr)`;
    gridEl.style.setProperty("--icon-size", cfg.iconSize);
    gridEl.innerHTML = "";
    cards = deck.map((icon, idx) => {
      const el = document.createElement("div");
      el.className = "card";
      el.innerHTML = `<div class="card-inner"><div class="card-face card-back">✦</div><div class="card-face card-front">${icon}</div></div>`;
      el.addEventListener("pointerdown", (e) => {
        if (e.pointerType === "mouse" && e.button !== 0) return;
        onCardClick(idx);
      });
      gridEl.appendChild(el);
      return { icon, flipped: false, matched: false, el };
    });
    renderRec();
  }

  window.addEventListener("pointerdown", (e) => {
    if (touchModeOverride !== null) return;
    if ((e.pointerType === "touch" || e.pointerType === "pen") && !touchMode) setTouchMode(true, "auto");
    else if (e.pointerType === "mouse" && touchMode) setTouchMode(false, "auto");
  }, { capture: true });
  if (window.matchMedia) {
    const mq = window.matchMedia("(pointer: coarse)");
    const onMq = () => { if (touchModeOverride === null) setTouchMode(detectTouchDevice(), "auto"); };
    if (mq.addEventListener) mq.addEventListener("change", onMq);
    else if (mq.addListener) mq.addListener(onMq);
  }
  chkTouchModeEl.addEventListener("change", () => {
    touchModeOverride = chkTouchModeEl.checked;
    setTouchMode(chkTouchModeEl.checked, "manual");
  });
  modeBadgeEl.addEventListener("click", () => {
    touchModeOverride = null;
    setTouchMode(detectTouchDevice(), "auto");
  });

  document.querySelectorAll(".pill[data-preset]").forEach((b) => {
    b.addEventListener("click", () => startNewGame(b.dataset.preset));
  });
  document.getElementById("btnRestart").addEventListener("click", () => startNewGame(presetKey));
  document.getElementById("btnOvRestart").addEventListener("click", () => startNewGame(presetKey));

  setTouchMode(detectTouchDevice(), "auto");
  startNewGame("4x4");
})();
</script>
</body>
</html>
"""
