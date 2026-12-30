"""經典 2048 — 自包含 HTML5/CSS/JS 前端元件產生器（供 Streamlit st.iframe 載入）。

特色：
- 零外部依賴、0ms 響應：支援經典 4×4 與進階 5×5 雙模式即時切換。
- 桌機鍵盤（方向鍵 / WASD，自動攔截網頁捲動）＋ 手機四方向滑動（Swipe）＋ 選配螢幕方向鍵。
- 支援最多 5 步悔棋（Undo）、達成 2048 後可選擇繼續挑戰無盡模式（4096 / 8192+）。
- Web Audio API 遞升音階合併音效（可靜音）與 localStorage 各模式最高分紀錄。
"""

from __future__ import annotations


def build_2048_iframe_html() -> str:
    """回傳自包含、無外部依賴的 2048 遊戲完整 HTML 字串。"""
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
    width: min(100%, 490px);
    background: #faf8ef;
    border: 2px solid #d6cdc4;
    border-radius: 16px;
    padding: 14px;
    color: #776e65;
    box-shadow: 0 10px 28px rgba(119, 110, 101, 0.18);
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .top-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }
  .size-group {
    display: flex;
    gap: 6px;
    flex-wrap: wrap;
  }
  .pill-btn {
    background: #e7dfd5;
    color: #5c534a;
    border: 1px solid #cfc4b7;
    border-radius: 8px;
    padding: 5px 11px;
    font-size: 13px;
    font-weight: 800;
    cursor: pointer;
    font-family: inherit;
    touch-action: manipulation;
  }
  .pill-btn:hover { background: #dcd2c5; }
  .pill-btn.active {
    background: #8f7a66;
    color: #ffffff;
    border-color: #8f7a66;
  }
  .sound-label {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-size: 12.5px;
    font-weight: 700;
    cursor: pointer;
    touch-action: manipulation;
  }
  .mode-badge {
    font-size: 11px;
    font-weight: 700;
    padding: 2px 7px;
    border-radius: 999px;
    background: #e7dfd5;
    color: #5c534a;
    border: 1px solid #cfc4b7;
    cursor: pointer;
    touch-action: manipulation;
  }
  .mode-badge.touch {
    background: #dbeafe;
    color: #1d4ed8;
    border-color: #60a5fa;
  }

  .hud-row {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
  }
  .score-box {
    background: #bbada0;
    border-radius: 10px;
    padding: 6px 8px;
    text-align: center;
    color: #ffffff;
    position: relative;
  }
  .score-title {
    font-size: 11px;
    color: #eee4da;
    font-weight: 700;
  }
  .score-val {
    font-size: 21px;
    font-weight: 900;
    line-height: 1.25;
    font-variant-numeric: tabular-nums;
  }
  .score-delta {
    position: absolute;
    right: 8px;
    top: 4px;
    font-size: 13px;
    font-weight: 900;
    color: #fef08a;
    animation: fadeDelta 0.65s ease-out forwards;
    pointer-events: none;
  }
  @keyframes fadeDelta {
    0% { opacity: 1; transform: translateY(0); }
    100% { opacity: 0; transform: translateY(-20px); }
  }

  .board-wrap {
    position: relative;
    width: 100%;
    aspect-ratio: 1 / 1;
    max-width: 440px;
    margin: 0 auto;
    background: #bbada0;
    border-radius: 12px;
    padding: 10px;
    touch-action: none;
  }
  .grid {
    width: 100%;
    height: 100%;
    display: grid;
    gap: 9px;
  }
  .tile {
    border-radius: 8px;
    background: rgba(238, 228, 218, 0.35);
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 900;
    line-height: 1;
    transition: background-color 0.12s ease, transform 0.12s ease;
  }
  .tile.new-spawn { animation: spawnPop 0.18s ease-out; }
  .tile.merged { animation: mergePop 0.2s ease-out; }
  @keyframes spawnPop {
    0% { transform: scale(0.35); opacity: 0.4; }
    100% { transform: scale(1); opacity: 1; }
  }
  @keyframes mergePop {
    0% { transform: scale(0.88); }
    50% { transform: scale(1.14); }
    100% { transform: scale(1); }
  }

  /* 經典 2048 暖色調方塊 */
  .v-2    { background: #eee4da; color: #776e65; }
  .v-4    { background: #ede0c8; color: #776e65; }
  .v-8    { background: #f2b179; color: #f9f6f2; }
  .v-16   { background: #f59563; color: #f9f6f2; }
  .v-32   { background: #f67c5f; color: #f9f6f2; }
  .v-64   { background: #f65e3b; color: #f9f6f2; }
  .v-128  { background: #edcf72; color: #f9f6f2; box-shadow: 0 0 12px rgba(243, 215, 116, 0.45); }
  .v-256  { background: #edcc61; color: #f9f6f2; box-shadow: 0 0 14px rgba(243, 215, 116, 0.55); }
  .v-512  { background: #edc850; color: #f9f6f2; box-shadow: 0 0 16px rgba(243, 215, 116, 0.65); }
  .v-1024 { background: #edc53f; color: #f9f6f2; box-shadow: 0 0 18px rgba(243, 215, 116, 0.78); }
  .v-2048 { background: #edc22e; color: #f9f6f2; box-shadow: 0 0 22px rgba(243, 215, 116, 0.95); }
  .v-super{ background: #3c3a32; color: #f9f6f2; box-shadow: 0 0 18px rgba(60, 58, 50, 0.6); }

  .overlay {
    position: absolute;
    inset: 0;
    border-radius: 12px;
    background: rgba(250, 248, 239, 0.88);
    backdrop-filter: blur(3px);
    display: none;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 10px;
    padding: 16px;
    text-align: center;
    z-index: 10;
  }
  .overlay.show { display: flex; }
  .overlay h2 { margin: 0; font-size: 26px; color: #776e65; }
  .overlay p { margin: 0; font-size: 14px; color: #5c534a; }
  .ov-btns { display: flex; gap: 8px; flex-wrap: wrap; justify-content: center; }
  .primary-btn {
    background: #8f7a66;
    color: #ffffff;
    border: none;
    border-radius: 8px;
    padding: 8px 16px;
    font-size: 14px;
    font-weight: 800;
    cursor: pointer;
    font-family: inherit;
    touch-action: manipulation;
  }
  .primary-btn.gold { background: #d97706; }
  .primary-btn:hover { filter: brightness(1.07); }

  .ctrl-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }
  .btn-pack { display: flex; gap: 6px; flex-wrap: wrap; }
  .dpad-inline {
    display: none;
    gap: 8px;
    width: 100%;
    justify-content: center;
  }
  .dpad-inline.open {
    display: flex;
  }
  .dir-btn {
    flex: 1;
    max-width: 82px;
    height: 44px;
    border-radius: 9px;
    border: 1px solid #cfc4b7;
    background: #e7dfd5;
    color: #5c534a;
    font-size: 18px;
    font-weight: 900;
    cursor: pointer;
    touch-action: manipulation;
  }
  .dir-btn:active { background: #8f7a66; color: #ffffff; }
  .shell.touch-ui .pill-btn {
    min-height: 38px;
    padding: 7px 13px;
  }

  .tip-bar {
    font-size: 12px;
    color: #776e65;
    background: #efe9df;
    border-radius: 8px;
    padding: 6px 10px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
  }
</style>
</head>
<body>
<div class="shell" id="shell" tabindex="0">
  <div class="top-row">
    <div class="size-group">
      <button class="pill-btn active" data-size="4">經典 4×4</button>
      <button class="pill-btn" data-size="5">進階 5×5</button>
    </div>
    <div style="display:flex; align-items:center; gap:7px; flex-wrap:wrap;">
      <label class="sound-label">
        <input type="checkbox" id="chkSound" checked /> 🔊 音效
      </label>
      <label class="sound-label" title="手機／平板會自動展開大方向鍵，桌機亦可手動預覽">
        <input type="checkbox" id="chkTouchMode" /> 📱 手機模式
      </label>
      <span class="mode-badge" id="modeBadge" title="點擊恢復自動偵測裝置">自動：桌機</span>
    </div>
  </div>

  <div class="hud-row">
    <div class="score-box" id="boxScore">
      <div class="score-title">目前分數</div>
      <div class="score-val" id="valScore">0</div>
    </div>
    <div class="score-box">
      <div class="score-title">本機最高分</div>
      <div class="score-val" id="valBest">0</div>
    </div>
    <div class="score-box">
      <div class="score-title">最大方塊</div>
      <div class="score-val" id="valMaxTile">2</div>
    </div>
  </div>

  <div class="board-wrap" id="boardWrap">
    <div class="grid" id="grid"></div>
    <div class="overlay" id="overlay">
      <h2 id="ovTitle">🎉 達成 2048！</h2>
      <p id="ovDesc"></p>
      <div class="ov-btns">
        <button class="primary-btn gold" id="btnContinue" style="display:none;">繼續挑戰無盡模式</button>
        <button class="primary-btn" id="btnOvRestart">重新開始</button>
      </div>
    </div>
  </div>

  <div class="ctrl-row">
    <div class="btn-pack">
      <button class="pill-btn" id="btnUndo">↩️ 悔棋 (0)</button>
      <button class="pill-btn" id="btnRestart">🔄 新開一局</button>
    </div>
    <div class="dpad-inline" id="dpadInline">
      <button class="dir-btn" data-dir="left" title="左">◀</button>
      <button class="dir-btn" data-dir="up" title="上">▲</button>
      <button class="dir-btn" data-dir="down" title="下">▼</button>
      <button class="dir-btn" data-dir="right" title="右">▶</button>
    </div>
  </div>

  <div class="tip-bar">
    <span id="tipMsg">⌨️ 鍵盤方向鍵 / WASD 操作｜Ctrl+Z 悔棋（最多 5 步）</span>
    <span id="recSummary">🏆 4×4：0｜5×5：0</span>
  </div>
</div>

<script>
(() => {
  const STORAGE_KEY = "game_2048_best_v1";
  const SOUND_KEY = "game_2048_sound_v1";
  const MAX_UNDO = 5;

  let size = 4;
  let board = [];
  let score = 0;
  let history = [];
  let won2048 = false;
  let endlessMode = false;
  let gameOver = false;
  let lastSpawn = null;
  let lastMerged = new Set();

  const shellEl = document.getElementById("shell");
  const gridEl = document.getElementById("grid");
  const boardWrapEl = document.getElementById("boardWrap");
  const boxScoreEl = document.getElementById("boxScore");
  const valScoreEl = document.getElementById("valScore");
  const valBestEl = document.getElementById("valBest");
  const valMaxTileEl = document.getElementById("valMaxTile");
  const btnUndoEl = document.getElementById("btnUndo");
  const overlayEl = document.getElementById("overlay");
  const ovTitleEl = document.getElementById("ovTitle");
  const ovDescEl = document.getElementById("ovDesc");
  const btnContinueEl = document.getElementById("btnContinue");
  const recSummaryEl = document.getElementById("recSummary");
  const chkSoundEl = document.getElementById("chkSound");
  const chkTouchModeEl = document.getElementById("chkTouchMode");
  const modeBadgeEl = document.getElementById("modeBadge");
  const dpadInlineEl = document.getElementById("dpadInline");
  const tipMsgEl = document.getElementById("tipMsg");

  // 手機模式自動偵測與切換
  let touchMode = false;
  let touchModeOverride = null;
  function detectTouchDevice() {
    const coarse = window.matchMedia && window.matchMedia("(pointer: coarse)").matches;
    const smallTouch = (navigator.maxTouchPoints > 0) && window.innerWidth <= 900;
    return Boolean(coarse || smallTouch);
  }
  function setTouchMode(enabled, source = "auto") {
    touchMode = Boolean(enabled);
    chkTouchModeEl.checked = touchMode;
    shellEl.classList.toggle("touch-ui", touchMode);
    dpadInlineEl.classList.toggle("open", touchMode);
    modeBadgeEl.classList.toggle("touch", touchMode);
    modeBadgeEl.textContent = `${source === "auto" ? "自動" : "手動"}：${touchMode ? "手機" : "桌機"}`;
    tipMsgEl.textContent = touchMode
      ? "📱 手機模式：棋盤四方向滑動或點下方方向鍵｜支援 5 步悔棋"
      : "⌨️ 鍵盤方向鍵 / WASD 操作｜Ctrl+Z 悔棋（最多 5 步）";
  }

  // Web Audio API 音效
  let audioCtx = null;
  try { if (localStorage.getItem(SOUND_KEY) === "0") chkSoundEl.checked = false; } catch {}
  chkSoundEl.addEventListener("change", () => {
    try { localStorage.setItem(SOUND_KEY, chkSoundEl.checked ? "1" : "0"); } catch {}
  });
  function tone(freq, dur, type = "triangle", gain = 0.1, delay = 0, endF = null) {
    if (!chkSoundEl.checked) return;
    try {
      const Ctx = window.AudioContext || window.webkitAudioContext;
      if (!Ctx) return;
      if (!audioCtx) audioCtx = new Ctx();
      if (audioCtx.state === "suspended") audioCtx.resume();
      const t0 = audioCtx.currentTime + delay;
      const osc = audioCtx.createOscillator();
      const g = audioCtx.createGain();
      osc.type = type;
      osc.frequency.setValueAtTime(freq, t0);
      if (endF) osc.frequency.exponentialRampToValueAtTime(endF, t0 + dur);
      g.gain.setValueAtTime(0.0001, t0);
      g.gain.linearRampToValueAtTime(gain, t0 + 0.008);
      g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
      osc.connect(g); g.connect(audioCtx.destination);
      osc.start(t0); osc.stop(t0 + dur + 0.02);
    } catch {}
  }

  function loadBest() {
    try { return JSON.parse(localStorage.getItem(STORAGE_KEY) || '{"4":0,"5":0}'); }
    catch { return { "4": 0, "5": 0 }; }
  }
  function saveBest() {
    const rec = loadBest();
    const k = String(size);
    if (score > (rec[k] || 0)) {
      rec[k] = score;
      try { localStorage.setItem(STORAGE_KEY, JSON.stringify(rec)); } catch {}
    }
    valBestEl.textContent = (rec[k] || 0).toLocaleString();
    recSummaryEl.textContent = `🏆 4×4：${(rec["4"] || 0).toLocaleString()}｜5×5：${(rec["5"] || 0).toLocaleString()}`;
  }

  function spawnRandomTile() {
    const empty = [];
    for (let r = 0; r < size; r++) {
      for (let c = 0; c < size; c++) {
        if (board[r][c] === 0) empty.push([r, c]);
      }
    }
    if (empty.length === 0) return false;
    const [r, c] = empty[Math.floor(Math.random() * empty.length)];
    board[r][c] = Math.random() < 0.9 ? 2 : 4;
    lastSpawn = `${r},${c}`;
    return true;
  }

  function fontSizeFor(val) {
    const base = size === 4 ? 36 : 28;
    const digits = String(val).length;
    if (digits <= 2) return `${base}px`;
    if (digits === 3) return `${Math.round(base * 0.82)}px`;
    if (digits === 4) return `${Math.round(base * 0.66)}px`;
    return `${Math.round(base * 0.54)}px`;
  }

  function render() {
    gridEl.style.gridTemplateColumns = `repeat(${size}, 1fr)`;
    gridEl.style.gridTemplateRows = `repeat(${size}, 1fr)`;
    gridEl.innerHTML = "";
    let maxVal = 0;
    for (let r = 0; r < size; r++) {
      for (let c = 0; c < size; c++) {
        const v = board[r][c];
        if (v > maxVal) maxVal = v;
        const div = document.createElement("div");
        const k = `${r},${c}`;
        let cls = "tile";
        if (v > 0) {
          cls += v <= 2048 ? ` v-${v}` : " v-super";
          if (k === lastSpawn) cls += " new-spawn";
          else if (lastMerged.has(k)) cls += " merged";
          div.textContent = String(v);
          div.style.fontSize = fontSizeFor(v);
        }
        div.className = cls;
        gridEl.appendChild(div);
      }
    }
    valScoreEl.textContent = score.toLocaleString();
    valMaxTileEl.textContent = String(maxVal);
    btnUndoEl.textContent = `↩️ 悔棋 (${history.length})`;
    btnUndoEl.disabled = history.length === 0;
    saveBest();
  }

  function showScoreDelta(delta) {
    if (delta <= 0) return;
    const el = document.createElement("span");
    el.className = "score-delta";
    el.textContent = `+${delta}`;
    boxScoreEl.appendChild(el);
    setTimeout(() => el.remove(), 680);
  }

  function canMove() {
    for (let r = 0; r < size; r++) {
      for (let c = 0; c < size; c++) {
        if (board[r][c] === 0) return true;
        if (c + 1 < size && board[r][c] === board[r][c + 1]) return true;
        if (r + 1 < size && board[r][c] === board[r + 1][c]) return true;
      }
    }
    return false;
  }

  function slideLine(line) {
    const vals = line.filter((v) => v !== 0);
    const out = [];
    const mergedIdx = [];
    let gained = 0;
    for (let i = 0; i < vals.length; i++) {
      if (i + 1 < vals.length && vals[i] === vals[i + 1]) {
        const nv = vals[i] * 2;
        out.push(nv);
        mergedIdx.push(out.length - 1);
        gained += nv;
        i++;
      } else {
        out.push(vals[i]);
      }
    }
    while (out.length < size) out.push(0);
    return { out, mergedIdx, gained };
  }

  function move(dir) {
    if (gameOver) return;
    const prevBoard = board.map((row) => [...row]);
    const prevScore = score;

    let moved = false;
    let totalGain = 0;
    let maxMergedVal = 0;
    lastMerged = new Set();
    lastSpawn = null;

    for (let i = 0; i < size; i++) {
      let line = [];
      for (let j = 0; j < size; j++) {
        if (dir === "left") line.push(board[i][j]);
        else if (dir === "right") line.push(board[i][size - 1 - j]);
        else if (dir === "up") line.push(board[j][i]);
        else line.push(board[size - 1 - j][i]);
      }
      const { out, mergedIdx, gained } = slideLine(line);
      totalGain += gained;
      for (let j = 0; j < size; j++) {
        let r, c;
        if (dir === "left") { r = i; c = j; }
        else if (dir === "right") { r = i; c = size - 1 - j; }
        else if (dir === "up") { r = j; c = i; }
        else { r = size - 1 - j; c = i; }
        if (board[r][c] !== out[j]) moved = true;
        board[r][c] = out[j];
        if (mergedIdx.includes(j)) {
          lastMerged.add(`${r},${c}`);
          if (out[j] > maxMergedVal) maxMergedVal = out[j];
        }
      }
    }

    if (!moved) return;

    history.push({ board: prevBoard, score: prevScore });
    if (history.length > MAX_UNDO) history.shift();

    score += totalGain;
    showScoreDelta(totalGain);

    if (maxMergedVal > 0) {
      const step = Math.min(12, Math.log2(maxMergedVal));
      tone(260 + step * 55, 0.11, "triangle", 0.12, 0, 340 + step * 65);
      if (touchMode && maxMergedVal >= 32 && navigator.vibrate) {
        try { navigator.vibrate(15); } catch {}
      }
    } else {
      tone(220, 0.045, "sine", 0.06, 0, 180);
    }

    spawnRandomTile();
    render();

    if (!won2048 && !endlessMode && board.some((row) => row.includes(2048))) {
      won2048 = true;
      [523.25, 659.25, 783.99, 1046.5].forEach((f, idx) => tone(f, 0.18, "triangle", 0.14, idx * 0.08));
      ovTitleEl.textContent = "🎉 恭喜合成 2048！";
      ovDescEl.textContent = `目前總分：${score.toLocaleString()} 分，要繼續挑戰 4096 嗎？`;
      btnContinueEl.style.display = "inline-block";
      overlayEl.classList.add("show");
      return;
    }

    if (!canMove()) {
      gameOver = true;
      tone(190, 0.25, "sawtooth", 0.11, 0, 95);
      ovTitleEl.textContent = "遊戲結束！";
      ovDescEl.textContent = `本局總分：${score.toLocaleString()} 分（可點悔棋或重新開始）`;
      btnContinueEl.style.display = "none";
      overlayEl.classList.add("show");
    }
  }

  function undo() {
    if (history.length === 0) return;
    const prev = history.pop();
    board = prev.board;
    score = prev.score;
    gameOver = false;
    lastSpawn = null;
    lastMerged = new Set();
    overlayEl.classList.remove("show");
    tone(330, 0.06, "sine", 0.08, 0, 260);
    render();
  }

  function startNewGame(newSize = size) {
    size = newSize;
    board = Array.from({ length: size }, () => Array(size).fill(0));
    score = 0;
    history = [];
    won2048 = false;
    endlessMode = false;
    gameOver = false;
    lastSpawn = null;
    lastMerged = new Set();
    overlayEl.classList.remove("show");
    document.querySelectorAll(".pill-btn[data-size]").forEach((b) => {
      b.classList.toggle("active", Number(b.dataset.size) === size);
    });
    spawnRandomTile();
    spawnRandomTile();
    render();
  }

  // 鍵盤操作
  window.addEventListener("keydown", (e) => {
    const map = {
      ArrowLeft: "left", a: "left", A: "left",
      ArrowRight: "right", d: "right", D: "right",
      ArrowUp: "up", w: "up", W: "up",
      ArrowDown: "down", s: "down", S: "down",
    };
    if (map[e.key]) {
      e.preventDefault();
      move(map[e.key]);
    } else if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "z") {
      e.preventDefault();
      undo();
    }
  });

  // 滑動操作（支援觸控與滑鼠拖曳）
  let swStart = null;
  boardWrapEl.addEventListener("pointerdown", (e) => {
    shellEl.focus();
    swStart = { id: e.pointerId, x: e.clientX, y: e.clientY };
  });
  boardWrapEl.addEventListener("pointerup", (e) => {
    if (!swStart || e.pointerId !== swStart.id) return;
    const dx = e.clientX - swStart.x;
    const dy = e.clientY - swStart.y;
    swStart = null;
    if (Math.hypot(dx, dy) < 24) return;
    if (Math.abs(dx) > Math.abs(dy)) move(dx > 0 ? "right" : "left");
    else move(dy > 0 ? "down" : "up");
  });
  boardWrapEl.addEventListener("pointercancel", () => { swStart = null; });

  document.querySelectorAll(".pill-btn[data-size]").forEach((b) => {
    b.addEventListener("click", () => startNewGame(Number(b.dataset.size)));
  });
  document.querySelectorAll(".dir-btn").forEach((b) => {
    b.addEventListener("click", () => move(b.dataset.dir));
  });
  btnUndoEl.addEventListener("click", undo);
  document.getElementById("btnRestart").addEventListener("click", () => startNewGame(size));
  document.getElementById("btnOvRestart").addEventListener("click", () => startNewGame(size));
  btnContinueEl.addEventListener("click", () => {
    endlessMode = true;
    overlayEl.classList.remove("show");
  });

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

  setTouchMode(detectTouchDevice(), "auto");
  startNewGame(4);
})();
</script>
</body>
</html>
"""
