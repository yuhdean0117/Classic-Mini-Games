"""經典俄羅斯方塊（Tetris）— 自包含 HTML5/CSS/JS 前端元件產生器（供 Streamlit st.iframe 載入）。

特色：
- 現代 Guideline 標準：10×20 棋盤、7-Bag 公平發牌、幽靈落點預覽（Ghost Piece）、Hold 暫存、Next 3 顆預覽、踢牆旋轉（Wall Kick）。
- 完整計分與加速：單/雙/三/四消（TETRIS!）與連消 Combo 加分、每消 10 行升級加速。
- 桌機鍵盤（方向鍵 / Z・X / 空白鍵硬降 / C・Shift 暫存 / P 暫停）＋ 手機掌機大按鈕雙操控。
- 8-bit Web Audio API 復古音效（可靜音）與 localStorage 最高分／最多消行紀錄。
"""

from __future__ import annotations


def build_tetris_iframe_html() -> str:
    """回傳自包含、無外部依賴的經典俄羅斯方塊完整 HTML 字串。"""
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

  .arcade {
    width: min(100%, 540px);
    background: linear-gradient(155deg, #0f172a 0%, #1e293b 100%);
    border: 2px solid #38bdf8;
    border-radius: 16px;
    padding: 12px;
    color: #f8fafc;
    box-shadow: 0 12px 30px rgba(15, 23, 42, 0.45);
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .top-bar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }
  .btn-row { display: flex; gap: 6px; flex-wrap: wrap; }
  .mini-btn {
    background: rgba(255,255,255,0.1);
    color: #f8fafc;
    border: 1px solid rgba(148,163,184,0.38);
    border-radius: 8px;
    padding: 5px 10px;
    font-size: 12.5px;
    font-weight: 700;
    cursor: pointer;
    font-family: inherit;
    touch-action: manipulation;
  }
  .mini-btn:hover { background: rgba(255,255,255,0.2); }
  .sound-chk {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-size: 12.5px;
    cursor: pointer;
    touch-action: manipulation;
  }
  .mode-badge {
    font-size: 11px;
    font-weight: 700;
    padding: 2px 7px;
    border-radius: 999px;
    background: rgba(148, 163, 184, 0.2);
    color: #cbd5e1;
    border: 1px solid rgba(148, 163, 184, 0.4);
    cursor: pointer;
    touch-action: manipulation;
  }
  .mode-badge.touch {
    background: rgba(56, 189, 248, 0.25);
    color: #7dd3fc;
    border-color: #38bdf8;
  }

  .main-stage {
    display: flex;
    justify-content: center;
    align-items: flex-start;
    gap: 12px;
    flex-wrap: wrap;
  }

  .canvas-box {
    position: relative;
    border: 3px solid #334155;
    border-radius: 10px;
    background: #020617;
    padding: 4px;
    box-shadow: inset 0 0 18px rgba(0,0,0,0.85);
  }
  canvas#board {
    display: block;
    background: #020617;
    border-radius: 6px;
    touch-action: none;
  }

  .side-col {
    display: flex;
    flex-direction: column;
    gap: 8px;
    width: 146px;
  }
  .panel {
    background: rgba(15, 23, 42, 0.78);
    border: 1px solid rgba(56, 189, 248, 0.35);
    border-radius: 10px;
    padding: 7px 9px;
    text-align: center;
  }
  .panel-title {
    font-size: 11px;
    color: #94a3b8;
    letter-spacing: 0.5px;
    margin-bottom: 4px;
    font-weight: 700;
  }
  .panel-val {
    font-size: 19px;
    font-weight: 900;
    color: #fde047;
    font-variant-numeric: tabular-nums;
  }
  .panel-val.cyan { color: #38bdf8; }
  .panel-val.pink { color: #f472b6; }
  canvas.mini-canvas {
    display: block;
    margin: 0 auto;
    background: rgba(2, 6, 23, 0.65);
    border-radius: 6px;
  }

  .overlay {
    position: absolute;
    inset: 0;
    border-radius: 8px;
    background: rgba(2, 6, 23, 0.86);
    backdrop-filter: blur(3px);
    display: none;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 10px;
    text-align: center;
    padding: 14px;
  }
  .overlay.show { display: flex; }
  .overlay h2 { margin: 0; font-size: 22px; color: #fde047; }
  .overlay p { margin: 0; font-size: 13px; color: #e2e8f0; line-height: 1.5; }
  .play-btn {
    background: linear-gradient(135deg, #0ea5e9, #6366f1);
    color: #ffffff;
    border: none;
    border-radius: 9px;
    padding: 8px 18px;
    font-size: 14px;
    font-weight: 800;
    cursor: pointer;
    font-family: inherit;
    touch-action: manipulation;
  }

  /* 手機模式自動展開的掌機按鍵列（桌機隱藏保持俐落） */
  .pad-bar {
    display: none;
    grid-template-columns: repeat(3, 1fr);
    gap: 7px;
  }
  .pad-bar.open {
    display: grid;
  }
  .pad-btn {
    min-height: 46px;
    background: #1e293b;
    color: #f8fafc;
    border: 1px solid #475569;
    border-radius: 10px;
    font-size: 15px;
    font-weight: 800;
    cursor: pointer;
    font-family: inherit;
    touch-action: manipulation;
  }
  .pad-btn:active { background: #0ea5e9; color: #020617; }
  .pad-btn.accent { background: #0369a1; border-color: #38bdf8; }
  .pad-btn.drop { background: #be123c; border-color: #fb7185; }

  .footer-bar {
    font-size: 11.5px;
    color: #cbd5e1;
    background: rgba(2, 6, 23, 0.55);
    border-radius: 8px;
    padding: 6px 10px;
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    gap: 6px;
  }
  @media (max-width: 480px) {
    .side-col {
      width: 100%;
      flex-direction: row;
      flex-wrap: wrap;
      justify-content: center;
    }
    .panel { flex: 1; min-width: 90px; }
  }
</style>
</head>
<body>
<div class="arcade" id="arcade" tabindex="0">
  <div class="top-bar">
    <div class="btn-row">
      <button class="mini-btn" id="btnPause">⏸️ 暫停 (P)</button>
      <button class="mini-btn" id="btnRestart">🔄 新開一局</button>
    </div>
    <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
      <label class="sound-chk">
        <input type="checkbox" id="chkSound" checked /> 🔊 復古音效
      </label>
      <label class="sound-chk" title="手機／平板會自動展開掌機大按鈕，桌機亦可手動預覽">
        <input type="checkbox" id="chkTouchMode" /> 📱 手機模式
      </label>
      <span class="mode-badge" id="modeBadge" title="點擊恢復自動偵測裝置">自動：桌機</span>
    </div>
  </div>

  <div class="main-stage">
    <div class="canvas-box">
      <canvas id="board" width="260" height="520"></canvas>
      <div class="overlay" id="overlay">
        <h2 id="ovTitle">🧱 俄羅斯方塊</h2>
        <p id="ovDesc">方向鍵移動旋轉｜空白鍵瞬落｜C 暫存</p>
        <button class="play-btn" id="btnOvAction">開始遊戲</button>
      </div>
    </div>

    <div class="side-col">
      <div class="panel">
        <div class="panel-title">HOLD 暫存 (C)</div>
        <canvas class="mini-canvas" id="holdCanvas" width="110" height="62"></canvas>
      </div>
      <div class="panel">
        <div class="panel-title">NEXT 下三個</div>
        <canvas class="mini-canvas" id="nextCanvas" width="110" height="170"></canvas>
      </div>
      <div class="panel">
        <div class="panel-title">分數 / 等級</div>
        <div class="panel-val" id="valScore">0</div>
        <div style="font-size:12px; color:#38bdf8; font-weight:700;" id="valLevel">Lv.1・消行 0</div>
      </div>
      <div class="panel">
        <div class="panel-title">🏆 個人最高分</div>
        <div class="panel-val pink" id="valBest">0</div>
      </div>
    </div>
  </div>

  <div class="pad-bar" id="padBar">
    <button class="pad-btn" data-act="left">◀ 左移</button>
    <button class="pad-btn accent" data-act="rotate">⤵ 旋轉</button>
    <button class="pad-btn" data-act="right">右移 ▶</button>
    <button class="pad-btn" data-act="hold">📦 暫存</button>
    <button class="pad-btn" data-act="down">▼ 軟降</button>
    <button class="pad-btn drop" data-act="drop">⬇ 瞬落</button>
  </div>

  <div class="footer-bar">
    <span id="ctrlHint">⌨️ ←→ 移動｜↑/X 旋轉｜↓ 軟降｜Space 瞬落｜C 暫存｜P 暫停</span>
    <span id="statusBanner">準備就緒！</span>
  </div>
</div>

<script>
(() => {
  const COLS = 10, ROWS = 20, CELL = 26;
  const STORAGE_KEY = "tetris_records_v1";
  const SOUND_KEY = "tetris_sound_v1";

  const COLORS = {
    I: "#06b6d4", O: "#eab308", T: "#a855f7",
    S: "#22c55e", Z: "#ef4444", J: "#3b82f6", L: "#f97316",
  };
  const SHAPES = {
    I: [[0,0,0,0],[1,1,1,1],[0,0,0,0],[0,0,0,0]],
    O: [[1,1],[1,1]],
    T: [[0,1,0],[1,1,1],[0,0,0]],
    S: [[0,1,1],[1,1,0],[0,0,0]],
    Z: [[1,1,0],[0,1,1],[0,0,0]],
    J: [[1,0,0],[1,1,1],[0,0,0]],
    L: [[0,0,1],[1,1,1],[0,0,0]],
  };
  const TYPES = Object.keys(SHAPES);

  const boardCanvas = document.getElementById("board");
  const ctx = boardCanvas.getContext("2d");
  const holdCtx = document.getElementById("holdCanvas").getContext("2d");
  const nextCtx = document.getElementById("nextCanvas").getContext("2d");
  const valScoreEl = document.getElementById("valScore");
  const valLevelEl = document.getElementById("valLevel");
  const valBestEl = document.getElementById("valBest");
  const overlayEl = document.getElementById("overlay");
  const ovTitleEl = document.getElementById("ovTitle");
  const ovDescEl = document.getElementById("ovDesc");
  const btnOvActionEl = document.getElementById("btnOvAction");
  const btnPauseEl = document.getElementById("btnPause");
  const statusBannerEl = document.getElementById("statusBanner");
  const chkSoundEl = document.getElementById("chkSound");
  const chkTouchModeEl = document.getElementById("chkTouchMode");
  const modeBadgeEl = document.getElementById("modeBadge");
  const padBarEl = document.getElementById("padBar");
  const ctrlHintEl = document.getElementById("ctrlHint");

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
    padBarEl.classList.toggle("open", touchMode);
    modeBadgeEl.classList.toggle("touch", touchMode);
    modeBadgeEl.textContent = `${source === "auto" ? "自動" : "手動"}：${touchMode ? "手機" : "桌機"}`;
    ctrlHintEl.textContent = touchMode
      ? "📱 手機模式：下方大按鈕（可長按連發）｜畫布左右滑動・輕點旋轉・下滑瞬落"
      : "⌨️ ←→ 移動｜↑/X 旋轉｜↓ 軟降｜Space 瞬落｜C 暫存｜P 暫停";
  }

  let grid = [];
  let bag = [];
  let queue = [];
  let current = null;
  let holdType = null;
  let holdLocked = false;
  let score = 0;
  let lines = 0;
  let level = 1;
  let combo = -1;
  let paused = false;
  let gameOver = false;
  let dropAcc = 0;
  let lastTime = 0;
  let rafId = null;

  // 8-bit 音效引擎
  let audioCtx = null;
  try { if (localStorage.getItem(SOUND_KEY) === "0") chkSoundEl.checked = false; } catch {}
  chkSoundEl.addEventListener("change", () => {
    try { localStorage.setItem(SOUND_KEY, chkSoundEl.checked ? "1" : "0"); } catch {}
  });
  function beep(freq, dur, type = "square", peak = 0.08, delay = 0, endF = null) {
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
      if (endF) osc.frequency.exponentialRampToValueAtTime(Math.max(40, endF), t0 + dur);
      g.gain.setValueAtTime(0.0001, t0);
      g.gain.linearRampToValueAtTime(peak, t0 + 0.006);
      g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
      osc.connect(g); g.connect(audioCtx.destination);
      osc.start(t0); osc.stop(t0 + dur + 0.02);
    } catch {}
  }

  function loadBest() {
    try { return JSON.parse(localStorage.getItem(STORAGE_KEY) || '{"best":0,"lines":0}'); }
    catch { return { best: 0, lines: 0 }; }
  }
  function saveBest() {
    const rec = loadBest();
    if (score > (rec.best || 0)) rec.best = score;
    if (lines > (rec.lines || 0)) rec.lines = lines;
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(rec)); } catch {}
    valBestEl.textContent = (rec.best || 0).toLocaleString();
  }

  function cloneMat(m) { return m.map((r) => [...r]); }
  function rotateMat(m, cw = true) {
    const n = m.length;
    const out = Array.from({ length: n }, () => Array(n).fill(0));
    for (let r = 0; r < n; r++) {
      for (let c = 0; c < n; c++) {
        if (cw) out[c][n - 1 - r] = m[r][c];
        else out[n - 1 - c][r] = m[r][c];
      }
    }
    return out;
  }

  function nextFromBag() {
    if (bag.length === 0) {
      bag = [...TYPES];
      for (let i = bag.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [bag[i], bag[j]] = [bag[j], bag[i]];
      }
    }
    return bag.pop();
  }
  function ensureQueue() {
    while (queue.length < 4) queue.push(nextFromBag());
  }

  function collides(mat, x, y) {
    for (let r = 0; r < mat.length; r++) {
      for (let c = 0; c < mat[r].length; c++) {
        if (!mat[r][c]) continue;
        const nx = x + c, ny = y + r;
        if (nx < 0 || nx >= COLS || ny >= ROWS) return true;
        if (ny >= 0 && grid[ny][nx]) return true;
      }
    }
    return false;
  }

  function spawnPiece(type = null) {
    ensureQueue();
    const t = type || queue.shift();
    ensureQueue();
    const mat = cloneMat(SHAPES[t]);
    const x = Math.floor((COLS - mat[0].length) / 2);
    const y = t === "I" ? -1 : 0;
    current = { type: t, mat, x, y };
    if (collides(mat, x, y)) {
      gameOver = true;
      beep(240, 0.35, "sawtooth", 0.12, 0, 75);
      saveBest();
      ovTitleEl.textContent = "💥 遊戲結束！";
      ovDescEl.textContent = `分數：${score.toLocaleString()}｜等級：Lv.${level}｜消行：${lines}`;
      btnOvActionEl.textContent = "再玩一局";
      overlayEl.classList.add("show");
    }
    drawSidePreviews();
  }

  function dropIntervalMs() {
    return Math.max(95, Math.round(780 * Math.pow(0.84, level - 1)));
  }

  function lockPiece() {
    const { mat, x, y, type } = current;
    for (let r = 0; r < mat.length; r++) {
      for (let c = 0; c < mat[r].length; c++) {
        if (mat[r][c] && y + r >= 0) {
          grid[y + r][x + c] = type;
        }
      }
    }
    let cleared = 0;
    for (let r = ROWS - 1; r >= 0; r--) {
      if (grid[r].every((cell) => cell !== null)) {
        grid.splice(r, 1);
        grid.unshift(Array(COLS).fill(null));
        cleared++;
        r++;
      }
    }
    if (cleared > 0) {
      if (touchMode && navigator.vibrate) {
        try { navigator.vibrate(cleared >= 4 ? [25, 30, 45] : 20); } catch {}
      }
      combo++;
      const pts = [0, 100, 300, 500, 800][cleared] * level + combo * 50 * level;
      score += pts;
      lines += cleared;
      const newLv = Math.min(15, Math.floor(lines / 10) + 1);
      if (newLv > level) {
        level = newLv;
        [523, 659, 784, 1046].forEach((f, i) => beep(f, 0.12, "triangle", 0.11, i * 0.06));
        statusBannerEl.textContent = `⚡ 升級 Lv.${level}！`;
      } else if (cleared === 4) {
        [587, 740, 880, 1175].forEach((f, i) => beep(f, 0.11, "square", 0.09, i * 0.05));
        statusBannerEl.textContent = `🔥 TETRIS 四連消！+${pts}`;
      } else {
        beep(520 + cleared * 90, 0.12, "triangle", 0.1, 0, 740 + cleared * 90);
        statusBannerEl.textContent = `✨ 消除 ${cleared} 行${combo >= 1 ? `・COMBO x${combo + 1}` : ""} +${pts}`;
      }
    } else {
      combo = -1;
      beep(150, 0.045, "triangle", 0.07, 0, 110);
    }
    holdLocked = false;
    updateHud();
    spawnPiece();
  }

  function tryMove(dx, dy) {
    if (!current || paused || gameOver) return false;
    if (!collides(current.mat, current.x + dx, current.y + dy)) {
      current.x += dx;
      current.y += dy;
      if (dx !== 0) beep(310, 0.03, "sine", 0.05);
      return true;
    }
    return false;
  }

  function tryRotate(cw = true) {
    if (!current || paused || gameOver) return;
    const rotated = rotateMat(current.mat, cw);
    const kicks = [0, -1, 1, -2, 2];
    for (const dx of kicks) {
      if (!collides(rotated, current.x + dx, current.y)) {
        current.mat = rotated;
        current.x += dx;
        beep(480, 0.045, "triangle", 0.07, 0, 620);
        return;
      }
    }
  }

  function hardDrop() {
    if (!current || paused || gameOver) return;
    let dist = 0;
    while (!collides(current.mat, current.x, current.y + 1)) {
      current.y++;
      dist++;
    }
    score += dist * 2;
    dropAcc = 0;
    lockPiece();
  }

  function holdCurrent() {
    if (!current || paused || gameOver || holdLocked) return;
    holdLocked = true;
    beep(420, 0.06, "sine", 0.08, 0, 560);
    const curType = current.type;
    if (holdType === null) {
      holdType = curType;
      spawnPiece();
    } else {
      const swap = holdType;
      holdType = curType;
      spawnPiece(swap);
    }
  }

  function updateHud() {
    valScoreEl.textContent = score.toLocaleString();
    valLevelEl.textContent = `Lv.${level}・消行 ${lines}`;
    saveBest();
  }

  function drawCell(targetCtx, x, y, size, color, alpha = 1) {
    targetCtx.save();
    targetCtx.globalAlpha = alpha;
    targetCtx.fillStyle = color;
    targetCtx.fillRect(x + 1, y + 1, size - 2, size - 2);
    targetCtx.fillStyle = "rgba(255,255,255,0.28)";
    targetCtx.fillRect(x + 2, y + 2, size - 4, 4);
    targetCtx.fillStyle = "rgba(0,0,0,0.26)";
    targetCtx.fillRect(x + 2, y + size - 5, size - 4, 3);
    targetCtx.restore();
  }

  function drawMiniPiece(targetCtx, type, boxW, offsetY, boxH) {
    if (!type) return;
    const mat = SHAPES[type];
    const sz = 17;
    let minR = 9, maxR = -1, minC = 9, maxC = -1;
    for (let r = 0; r < mat.length; r++) {
      for (let c = 0; c < mat[r].length; c++) {
        if (mat[r][c]) {
          minR = Math.min(minR, r); maxR = Math.max(maxR, r);
          minC = Math.min(minC, c); maxC = Math.max(maxC, c);
        }
      }
    }
    const pw = (maxC - minC + 1) * sz;
    const ph = (maxR - minR + 1) * sz;
    const sx = Math.floor((boxW - pw) / 2);
    const sy = offsetY + Math.floor((boxH - ph) / 2);
    for (let r = minR; r <= maxR; r++) {
      for (let c = minC; c <= maxC; c++) {
        if (mat[r][c]) drawCell(targetCtx, sx + (c - minC) * sz, sy + (r - minR) * sz, sz, COLORS[type], 1);
      }
    }
  }

  function drawSidePreviews() {
    holdCtx.clearRect(0, 0, 110, 62);
    if (holdType) drawMiniPiece(holdCtx, holdType, 110, 0, 62);
    nextCtx.clearRect(0, 0, 110, 170);
    for (let i = 0; i < 3; i++) {
      drawMiniPiece(nextCtx, queue[i], 110, i * 56, 54);
    }
  }

  function drawBoard() {
    ctx.clearRect(0, 0, COLS * CELL, ROWS * CELL);
    // 細緻背景格線
    ctx.strokeStyle = "rgba(148, 163, 184, 0.09)";
    ctx.lineWidth = 1;
    for (let x = 0; x <= COLS; x++) {
      ctx.beginPath(); ctx.moveTo(x * CELL, 0); ctx.lineTo(x * CELL, ROWS * CELL); ctx.stroke();
    }
    for (let y = 0; y <= ROWS; y++) {
      ctx.beginPath(); ctx.moveTo(0, y * CELL); ctx.lineTo(COLS * CELL, y * CELL); ctx.stroke();
    }

    for (let r = 0; r < ROWS; r++) {
      for (let c = 0; c < COLS; c++) {
        if (grid[r][c]) drawCell(ctx, c * CELL, r * CELL, CELL, COLORS[grid[r][c]], 1);
      }
    }

    if (current && !gameOver) {
      // 幽靈落點
      let gy = current.y;
      while (!collides(current.mat, current.x, gy + 1)) gy++;
      for (let r = 0; r < current.mat.length; r++) {
        for (let c = 0; c < current.mat[r].length; c++) {
          if (current.mat[r][c] && gy + r >= 0) {
            drawCell(ctx, (current.x + c) * CELL, (gy + r) * CELL, CELL, COLORS[current.type], 0.22);
          }
        }
      }
      // 目前落下方塊
      for (let r = 0; r < current.mat.length; r++) {
        for (let c = 0; c < current.mat[r].length; c++) {
          if (current.mat[r][c] && current.y + r >= 0) {
            drawCell(ctx, (current.x + c) * CELL, (current.y + r) * CELL, CELL, COLORS[current.type], 1);
          }
        }
      }
    }
  }

  function loop(ts) {
    if (!lastTime) lastTime = ts;
    const dt = Math.min(120, ts - lastTime);
    lastTime = ts;
    if (!paused && !gameOver && current) {
      dropAcc += dt;
      if (dropAcc >= dropIntervalMs()) {
        dropAcc = 0;
        if (!tryMove(0, 1)) lockPiece();
      }
    }
    drawBoard();
    rafId = requestAnimationFrame(loop);
  }

  function togglePause() {
    if (gameOver) return;
    paused = !paused;
    btnPauseEl.textContent = paused ? "▶️ 繼續 (P)" : "⏸️ 暫停 (P)";
    if (paused) {
      ovTitleEl.textContent = "⏸️ 遊戲暫停";
      ovDescEl.textContent = "按 P 鍵或點下方按鈕繼續";
      btnOvActionEl.textContent = "繼續遊戲";
      overlayEl.classList.add("show");
    } else {
      overlayEl.classList.remove("show");
    }
  }

  function startNewGame() {
    grid = Array.from({ length: ROWS }, () => Array(COLS).fill(null));
    bag = [];
    queue = [];
    holdType = null;
    holdLocked = false;
    score = 0;
    lines = 0;
    level = 1;
    combo = -1;
    paused = false;
    gameOver = false;
    dropAcc = 0;
    lastTime = 0;
    btnPauseEl.textContent = "⏸️ 暫停 (P)";
    statusBannerEl.textContent = "開局衝分！";
    overlayEl.classList.remove("show");
    updateHud();
    spawnPiece();
    if (!rafId) rafId = requestAnimationFrame(loop);
  }

  function doAction(act) {
    if (act === "left") tryMove(-1, 0);
    else if (act === "right") tryMove(1, 0);
    else if (act === "down") { if (tryMove(0, 1)) { score += 1; updateHud(); } }
    else if (act === "rotate") tryRotate(true);
    else if (act === "drop") hardDrop();
    else if (act === "hold") holdCurrent();
  }

  window.addEventListener("keydown", (e) => {
    if (["ArrowLeft","ArrowRight","ArrowUp","ArrowDown"," "].includes(e.key)) e.preventDefault();
    if (e.key === "p" || e.key === "P") { togglePause(); return; }
    if (paused || gameOver) return;
    if (e.key === "ArrowLeft" || e.key === "a" || e.key === "A") doAction("left");
    else if (e.key === "ArrowRight" || e.key === "d" || e.key === "D") doAction("right");
    else if (e.key === "ArrowDown" || e.key === "s" || e.key === "S") doAction("down");
    else if (e.key === "ArrowUp" || e.key === "x" || e.key === "X" || e.key === "w" || e.key === "W") tryRotate(true);
    else if (e.key === "z" || e.key === "Z") tryRotate(false);
    else if (e.key === " ") hardDrop();
    else if (e.key === "c" || e.key === "C" || e.key === "Shift") holdCurrent();
  });

  // 掌機按鈕支援點按＋長按連發（左、右、下）
  let repeatTimer = null;
  function stopRepeat() {
    if (repeatTimer !== null) { clearInterval(repeatTimer); repeatTimer = null; }
  }
  document.querySelectorAll(".pad-btn").forEach((btn) => {
    btn.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      stopRepeat();
      const act = btn.dataset.act;
      doAction(act);
      if (act === "left" || act === "right" || act === "down") {
        repeatTimer = setInterval(() => doAction(act), 110);
      }
    });
    btn.addEventListener("pointerup", stopRepeat);
    btn.addEventListener("pointercancel", stopRepeat);
    btn.addEventListener("pointerleave", stopRepeat);
  });
  window.addEventListener("pointerup", stopRepeat);

  // 畫布觸控手勢（手機滑動左右移動、輕點旋轉、向下快滑瞬落）
  let boardSwipe = null;
  boardCanvas.addEventListener("pointerdown", (e) => {
    if (e.pointerType !== "touch" && e.pointerType !== "pen") return;
    boardSwipe = { id: e.pointerId, x: e.clientX, y: e.clientY, lastX: e.clientX, moved: false };
  });
  boardCanvas.addEventListener("pointermove", (e) => {
    if (!boardSwipe || e.pointerId !== boardSwipe.id) return;
    const stepX = e.clientX - boardSwipe.lastX;
    if (Math.abs(stepX) >= 24) {
      boardSwipe.moved = true;
      doAction(stepX > 0 ? "right" : "left");
      boardSwipe.lastX = e.clientX;
    }
  });
  boardCanvas.addEventListener("pointerup", (e) => {
    if (!boardSwipe || e.pointerId !== boardSwipe.id) return;
    const dx = e.clientX - boardSwipe.x;
    const dy = e.clientY - boardSwipe.y;
    const moved = boardSwipe.moved;
    boardSwipe = null;
    if (!moved && Math.hypot(dx, dy) < 14) {
      doAction("rotate");
    } else if (dy > 52 && Math.abs(dy) > Math.abs(dx) * 1.4) {
      doAction("drop");
    }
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

  btnPauseEl.addEventListener("click", togglePause);
  document.getElementById("btnRestart").addEventListener("click", startNewGame);
  btnOvActionEl.addEventListener("click", () => {
    if (paused) togglePause();
    else startNewGame();
  });

  // 按鈕與勾選盒點擊後自動釋放焦點，避免 Space 硬降誤觸按鈕
  document.addEventListener("click", (e) => {
    const el = e.target && e.target.closest ? e.target.closest("button, input, select") : null;
    if (el && el.blur) el.blur();
  });

  setTouchMode(detectTouchDevice(), "auto");
  startNewGame();
})();
</script>
</body>
</html>
"""
