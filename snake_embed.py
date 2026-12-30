"""經典貪食蛇（Snake）— 自包含 HTML5/CSS/JS 前端元件產生器（供 Streamlit st.iframe 載入）。

特色：
- 三種模式：🧱 經典撞牆、🌀 穿牆無界、⚡ 加速挑戰；搭配三段起始速度（悠閒／標準／極速）。
- 特殊限時金色星星獎勵（+50 分）＋ 2 步方向緩衝佇列（高速連按轉彎絕不原地 180° 自撞）。
- 桌機鍵盤（方向鍵 / WASD / Space 暫停 / R 重開）＋ 手機畫布四方向滑動（Swipe）＋ 下方十字鍵（D-Pad）。
- Web Audio API 復古音效（可靜音）與 localStorage 三模式最高分／最長蛇身紀錄。
"""

from __future__ import annotations


def build_snake_iframe_html() -> str:
    """回傳自包含、無外部依賴的經典貪食蛇完整 HTML 字串。"""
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
    width: min(100%, 500px);
    background: linear-gradient(155deg, #064e3b 0%, #022c22 100%);
    border: 2px solid #34d399;
    border-radius: 16px;
    padding: 12px;
    color: #ecfdf5;
    box-shadow: 0 12px 30px rgba(2, 44, 34, 0.45);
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
  .btn-group { display: flex; flex-wrap: wrap; gap: 5px; }
  .pill {
    background: rgba(255,255,255,0.1);
    color: #d1fae5;
    border: 1px solid rgba(110, 231, 183, 0.35);
    border-radius: 8px;
    padding: 4px 9px;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
    font-family: inherit;
    touch-action: manipulation;
  }
  .pill:hover { background: rgba(255,255,255,0.2); }
  .pill.active {
    background: #10b981;
    color: #022c22;
    border-color: #a7f3d0;
  }

  .hud-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
  }
  .hud-card {
    background: rgba(2, 44, 34, 0.72);
    border: 1px solid rgba(52, 211, 153, 0.35);
    border-radius: 10px;
    padding: 5px 8px;
    text-align: center;
  }
  .hud-lbl { font-size: 11px; color: #a7f3d0; }
  .hud-val {
    font-size: 20px;
    font-weight: 900;
    color: #fde047;
    font-variant-numeric: tabular-nums;
  }
  .hud-val.mint { color: #6ee7b7; }

  .stage-box {
    position: relative;
    margin: 0 auto;
    width: fit-content;
    border: 3px solid #10b981;
    border-radius: 12px;
    background: #041d15;
    padding: 4px;
    box-shadow: inset 0 0 18px rgba(0, 0, 0, 0.7);
  }
  canvas#board {
    display: block;
    border-radius: 8px;
    width: min(396px, calc(100vw - 56px));
    height: min(396px, calc(100vw - 56px));
    touch-action: none;
  }

  .overlay {
    position: absolute;
    inset: 0;
    border-radius: 10px;
    background: rgba(2, 44, 34, 0.86);
    backdrop-filter: blur(3px);
    display: none;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 10px;
    text-align: center;
    padding: 16px;
  }
  .overlay.show { display: flex; }
  .overlay h2 { margin: 0; font-size: 23px; color: #fde047; }
  .overlay p { margin: 0; font-size: 13.5px; color: #d1fae5; line-height: 1.5; }
  .start-btn {
    background: linear-gradient(135deg, #10b981, #eab308);
    color: #022c22;
    border: none;
    border-radius: 9px;
    padding: 8px 20px;
    font-size: 14px;
    font-weight: 900;
    cursor: pointer;
    font-family: inherit;
    touch-action: manipulation;
  }

  .controls-bar {
    display: none;
    flex-wrap: wrap;
    align-items: center;
    justify-content: center;
    gap: 8px;
  }
  .controls-bar.open {
    display: flex;
  }
  .dpad {
    display: grid;
    grid-template-columns: repeat(3, 56px);
    grid-template-rows: repeat(2, 44px);
    gap: 7px;
    margin: 0 auto;
  }
  .dpad-btn {
    background: rgba(16, 185, 129, 0.24);
    color: #ecfdf5;
    border: 1px solid #34d399;
    border-radius: 10px;
    font-size: 19px;
    font-weight: 900;
    cursor: pointer;
    touch-action: manipulation;
  }
  .dpad-btn:active { background: #34d399; color: #022c22; }
  .mode-badge {
    font-size: 11px;
    font-weight: 700;
    padding: 2px 7px;
    border-radius: 999px;
    background: rgba(167, 243, 208, 0.16);
    color: #d1fae5;
    border: 1px solid rgba(110, 231, 183, 0.4);
    cursor: pointer;
    touch-action: manipulation;
  }
  .mode-badge.touch {
    background: #10b981;
    color: #022c22;
    border-color: #a7f3d0;
  }
  .maze-bar {
    display: none;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    background: rgba(2, 44, 34, 0.72);
    border: 1px solid rgba(52, 211, 153, 0.45);
    border-radius: 9px;
    padding: 5px 9px;
    font-size: 12px;
    flex-wrap: wrap;
  }
  .maze-bar.open { display: flex; }
  .maze-sel {
    background: #022c22;
    color: #fde047;
    border: 1px solid #34d399;
    border-radius: 7px;
    padding: 3px 8px;
    font-size: 12px;
    font-weight: 700;
    font-family: inherit;
    cursor: pointer;
  }

  .footer {
    font-size: 11.5px;
    color: #a7f3d0;
    background: rgba(2, 44, 34, 0.6);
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
<div class="shell" id="shell" tabindex="0">
  <div class="top-row">
    <div class="btn-group">
      <button class="pill active" data-mode="classic">🧱 撞牆</button>
      <button class="pill" data-mode="wrap">🌀 穿牆</button>
      <button class="pill" data-mode="rush">⚡ 加速</button>
      <button class="pill" data-mode="maze">🏰 迷宮闖關</button>
    </div>
    <div style="display:flex; align-items:center; gap:7px; flex-wrap:wrap;">
      <label style="font-size:12px; cursor:pointer; display:inline-flex; align-items:center; gap:4px;">
        <input type="checkbox" id="chkSound" checked /> 🔊 音效
      </label>
      <label style="font-size:12px; cursor:pointer; display:inline-flex; align-items:center; gap:4px;" title="手機／平板會自動展開大十字鍵，桌機亦可手動預覽">
        <input type="checkbox" id="chkTouchMode" /> 📱 手機模式
      </label>
      <span class="mode-badge" id="modeBadge" title="點擊恢復自動偵測裝置">自動：桌機</span>
    </div>
  </div>

  <div class="top-row">
    <div class="btn-group">
      <span style="font-size:12px; color:#a7f3d0; align-self:center;">速度：</span>
      <button class="pill" data-speed="slow">🐢 悠閒</button>
      <button class="pill active" data-speed="normal">🐇 標準</button>
      <button class="pill" data-speed="fast">🚀 極速</button>
    </div>
    <div class="btn-group">
      <button class="pill" id="btnPause">⏸️ 暫停</button>
      <button class="pill" id="btnRestart">🔄 重開</button>
    </div>
  </div>

  <div class="maze-bar" id="mazeBar">
    <select class="maze-sel" id="selMaze" title="自由選擇迷宮 1~10 關"></select>
    <span id="mazeGoalText" style="color:#fde047; font-weight:800;">本關目標：0 / 6 🍎</span>
  </div>

  <div class="hud-grid">
    <div class="hud-card">
      <div class="hud-lbl">目前分數</div>
      <div class="hud-val" id="valScore">0</div>
    </div>
    <div class="hud-card">
      <div class="hud-lbl">蛇身長度</div>
      <div class="hud-val mint" id="valLen">3</div>
    </div>
    <div class="hud-card">
      <div class="hud-lbl">模式最高分</div>
      <div class="hud-val" id="valBest">0</div>
    </div>
  </div>

  <div class="stage-box">
    <canvas id="board" width="396" height="396"></canvas>
    <div class="overlay show" id="overlay">
      <h2 id="ovTitle">🐍 經典貪食蛇</h2>
      <p id="ovDesc">方向鍵 / WASD 或在畫布四方向滑動<br/>吃到限時 🌟 金星可額外獲得 +50 分！</p>
      <button class="start-btn" id="btnOvStart">開始遊玩</button>
    </div>
  </div>

  <div class="controls-bar" id="controlsBar">
    <div class="dpad">
      <div></div>
      <button class="dpad-btn" data-dir="up">▲</button>
      <div></div>
      <button class="dpad-btn" data-dir="left">◀</button>
      <button class="dpad-btn" data-dir="down">▼</button>
      <button class="dpad-btn" data-dir="right">▶</button>
    </div>
  </div>

  <div class="footer">
    <span id="bestSummary">🏆 最高分：撞牆 0｜穿牆 0｜加速 0</span>
    <span id="ctrlHint">⌨️ 方向鍵 / WASD｜Space 暫停｜R 重開</span>
  </div>
</div>

<script>
(() => {
  const GRID = 18;
  const CELL = 22; // 18 * 22 = 396
  const STORAGE_KEY = "snake_records_v1";
  const SOUND_KEY = "snake_sound_v1";
  const BASE_MS = { slow: 165, normal: 120, fast: 82 };

  let mode = "classic"; // classic | wrap | rush | maze
  let speedKey = "normal";
  let mazeStage = 1;    // 1..10
  let mazeApples = 0;
  let walls = new Set(); // "x,y"
  let snake = [];
  let dir = { x: 1, y: 0 };
  let dirQueue = [];
  let food = null;
  let bonus = null; // { x, y, expiresAt }
  let applesEaten = 0;
  let score = 0;
  let running = false;
  let paused = false;
  let gameOver = false;
  let tickTimer = null;

  const canvas = document.getElementById("board");
  const ctx = canvas.getContext("2d");
  const valScoreEl = document.getElementById("valScore");
  const valLenEl = document.getElementById("valLen");
  const valBestEl = document.getElementById("valBest");
  const overlayEl = document.getElementById("overlay");
  const ovTitleEl = document.getElementById("ovTitle");
  const ovDescEl = document.getElementById("ovDesc");
  const btnOvStartEl = document.getElementById("btnOvStart");
  const btnPauseEl = document.getElementById("btnPause");
  const bestSummaryEl = document.getElementById("bestSummary");
  const chkSoundEl = document.getElementById("chkSound");
  const chkTouchModeEl = document.getElementById("chkTouchMode");
  const modeBadgeEl = document.getElementById("modeBadge");
  const controlsBarEl = document.getElementById("controlsBar");
  const ctrlHintEl = document.getElementById("ctrlHint");
  const mazeBarEl = document.getElementById("mazeBar");
  const selMazeEl = document.getElementById("selMaze");
  const mazeGoalTextEl = document.getElementById("mazeGoalText");

  // 10 道手工障礙迷宮（皆保留 y=9, x=3..14 安全出生通道，且全區連通無死角）
  const MAZE_STAGES = [
    { name: "雙柱試煉", target: 6, build: (w) => {
      for (let y = 3; y <= 6; y++) { w.add(`5,${y}`); w.add(`12,${y}`); }
      for (let y = 11; y <= 14; y++) { w.add(`5,${y}`); w.add(`12,${y}`); }
    }},
    { name: "對角城門", target: 7, build: (w) => {
      for (let i = 3; i <= 7; i++) { w.add(`${i},3`); w.add(`3,${i}`); }
      for (let i = 10; i <= 14; i++) { w.add(`${i},14`); w.add(`14,${i}`); }
    }},
    { name: "上下雙橋", target: 7, build: (w) => {
      for (let x = 4; x <= 13; x++) { w.add(`${x},5`); w.add(`${x},12`); }
    }},
    { name: "四角哨塔", target: 8, build: (w) => {
      for (const [bx, by] of [[3,3],[13,3],[3,13],[13,13]]) {
        w.add(`${bx},${by}`); w.add(`${bx+1},${by}`); w.add(`${bx},${by+1}`); w.add(`${bx+1},${by+1}`);
      }
      for (let x = 7; x <= 10; x++) { w.add(`${x},6`); w.add(`${x},12`); }
    }},
    { name: "中庭回廊", target: 8, build: (w) => {
      for (let x = 4; x <= 13; x++) {
        if (x !== 8 && x !== 9) { w.add(`${x},4`); w.add(`${x},13`); }
      }
      for (let y = 4; y <= 7; y++) { w.add(`4,${y}`); w.add(`13,${y}`); }
      for (let y = 11; y <= 13; y++) { w.add(`4,${y}`); w.add(`13,${y}`); }
    }},
    { name: "三道橫柵", target: 9, build: (w) => {
      for (let x = 2; x <= 10; x++) w.add(`${x},4`);
      for (let x = 7; x <= 15; x++) w.add(`${x},12`);
      for (let x = 3; x <= 14; x++) { if (x !== 8 && x !== 9) w.add(`${x},15`); }
    }},
    { name: "十字分流", target: 9, build: (w) => {
      for (let y = 2; y <= 6; y++) w.add(`8,${y}`);
      for (let y = 11; y <= 15; y++) w.add(`9,${y}`);
      for (let x = 2; x <= 5; x++) w.add(`${x},6`);
      for (let x = 12; x <= 15; x++) w.add(`${x},12`);
    }},
    { name: "交錯齒輪", target: 10, build: (w) => {
      for (let x = 3; x <= 6; x++) { w.add(`${x},3`); w.add(`${x},14`); }
      for (let x = 11; x <= 14; x++) { w.add(`${x},3`); w.add(`${x},14`); }
      for (let y = 5; y <= 7; y++) { w.add(`6,${y}`); w.add(`11,${y}`); }
      for (let y = 11; y <= 13; y++) { w.add(`6,${y}`); w.add(`11,${y}`); }
      w.add("8,6"); w.add("9,6"); w.add("8,12"); w.add("9,12");
    }},
    { name: "雙層要塞", target: 10, build: (w) => {
      for (let x = 2; x <= 15; x++) {
        if (x < 7 || x > 10) { w.add(`${x},2`); w.add(`${x},15`); }
      }
      for (let y = 2; y <= 6; y++) { w.add(`2,${y}`); w.add(`15,${y}`); }
      for (let y = 11; y <= 15; y++) { w.add(`2,${y}`); w.add(`15,${y}`); }
      for (let x = 6; x <= 11; x++) { w.add(`${x},6`); w.add(`${x},12`); }
    }},
    { name: "終極石陣", target: 12, build: (w) => {
      for (const [bx, by] of [[3,3],[8,3],[13,3],[3,6],[13,6],[3,12],[13,12],[3,14],[8,14],[13,14]]) {
        w.add(`${bx},${by}`); w.add(`${bx+1},${by}`);
      }
      for (let y = 4; y <= 6; y++) { w.add(`6,${y}`); w.add(`11,${y}`); }
      for (let y = 11; y <= 13; y++) { w.add(`6,${y}`); w.add(`11,${y}`); }
    }},
  ];
  MAZE_STAGES.forEach((m, idx) => {
    const opt = document.createElement("option");
    opt.value = String(idx + 1);
    opt.textContent = `🏰 第${idx + 1}關：${m.name}`;
    selMazeEl.appendChild(opt);
  });

  function buildMazeWalls(st) {
    walls = new Set();
    if (mode !== "maze") return;
    const def = MAZE_STAGES[(st - 1) % MAZE_STAGES.length];
    def.build(walls);
    // 雙重保險：確保出生安全走廊絕無牆壁
    for (let x = 4; x <= 12; x++) walls.delete(`${x},9`);
  }
  function updateMazeHud() {
    mazeBarEl.classList.toggle("open", mode === "maze");
    if (mode === "maze") {
      const def = MAZE_STAGES[(mazeStage - 1) % MAZE_STAGES.length];
      selMazeEl.value = String(mazeStage);
      mazeGoalTextEl.textContent = `第 ${mazeStage}/10 關目標：${mazeApples} / ${def.target} 🍎`;
    }
  }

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
    controlsBarEl.classList.toggle("open", touchMode);
    modeBadgeEl.classList.toggle("touch", touchMode);
    modeBadgeEl.textContent = `${source === "auto" ? "自動" : "手動"}：${touchMode ? "手機" : "桌機"}`;
    ctrlHintEl.textContent = touchMode
      ? "📱 手機模式：畫布四方向滑動或點下方大十字鍵操控"
      : "⌨️ 方向鍵 / WASD｜Space 暫停｜R 重開";
  }

  // Web Audio API 音效
  let audioCtx = null;
  try { if (localStorage.getItem(SOUND_KEY) === "0") chkSoundEl.checked = false; } catch {}
  chkSoundEl.addEventListener("change", () => {
    try { localStorage.setItem(SOUND_KEY, chkSoundEl.checked ? "1" : "0"); } catch {}
  });
  function beep(freq, dur, type = "triangle", peak = 0.1, delay = 0, endF = null) {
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
      g.gain.linearRampToValueAtTime(peak, t0 + 0.008);
      g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
      osc.connect(g); g.connect(audioCtx.destination);
      osc.start(t0); osc.stop(t0 + dur + 0.02);
    } catch {}
  }

  function loadRec() {
    try { return JSON.parse(localStorage.getItem(STORAGE_KEY) || '{"classic":0,"wrap":0,"rush":0,"maze":0,"mazeStage":0}'); }
    catch { return { classic: 0, wrap: 0, rush: 0, maze: 0, mazeStage: 0 }; }
  }
  function saveRec() {
    const rec = loadRec();
    if (score > (rec[mode] || 0)) rec[mode] = score;
    if (mode === "maze" && mazeStage > (rec.mazeStage || 0)) rec.mazeStage = mazeStage;
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(rec)); } catch {}
    valBestEl.textContent = String(rec[mode] || 0);
    bestSummaryEl.textContent = `🏆 撞牆 ${rec.classic || 0}｜穿牆 ${rec.wrap || 0}｜加速 ${rec.rush || 0}｜迷宮 ${rec.maze || 0}(第${rec.mazeStage || 0}關)`;
  }

  function randomFreeCell() {
    const occ = new Set(snake.map((s) => `${s.x},${s.y}`));
    walls.forEach((wk) => occ.add(wk));
    if (food) occ.add(`${food.x},${food.y}`);
    if (bonus) occ.add(`${bonus.x},${bonus.y}`);
    const free = [];
    for (let x = 0; x < GRID; x++) {
      for (let y = 0; y < GRID; y++) {
        if (!occ.has(`${x},${y}`)) free.push({ x, y });
      }
    }
    return free.length ? free[Math.floor(Math.random() * free.length)] : null;
  }

  function currentTickMs() {
    let ms = BASE_MS[speedKey];
    if (mode === "rush") {
      ms = Math.max(52, ms - Math.floor(applesEaten / 2) * 5);
    }
    return ms;
  }

  function scheduleTick() {
    if (tickTimer !== null) clearTimeout(tickTimer);
    if (!running || paused || gameOver) return;
    tickTimer = setTimeout(() => {
      step();
      scheduleTick();
    }, currentTickMs());
  }

  function queueDir(name) {
    const map = {
      up: { x: 0, y: -1 }, down: { x: 0, y: 1 },
      left: { x: -1, y: 0 }, right: { x: 1, y: 0 },
    };
    const nd = map[name];
    if (!nd) return;
    if (!running && !gameOver) {
      startPlay();
    }
    const last = dirQueue.length ? dirQueue[dirQueue.length - 1] : dir;
    if (last.x + nd.x === 0 && last.y + nd.y === 0) return; // 禁止 180° 反向
    if (last.x === nd.x && last.y === nd.y) return;
    if (dirQueue.length < 2) dirQueue.push(nd);
  }

  function endGame(won = false) {
    gameOver = true;
    running = false;
    if (tickTimer !== null) clearTimeout(tickTimer);
    saveRec();
    if (won) {
      [523, 659, 784, 1046].forEach((f, i) => beep(f, 0.16, "triangle", 0.13, i * 0.08));
      ovTitleEl.textContent = "👑 完美通關！";
    } else {
      beep(200, 0.3, "sawtooth", 0.12, 0, 70);
      ovTitleEl.textContent = "💥 遊戲結束！";
    }
    ovDescEl.innerHTML = `本局總分：<strong>${score}</strong> 分｜蛇身長度：<strong>${snake.length}</strong>`;
    btnOvStartEl.textContent = "再玩一局";
    overlayEl.classList.add("show");
  }

  function step() {
    if (dirQueue.length > 0) dir = dirQueue.shift();

    let nx = snake[0].x + dir.x;
    let ny = snake[0].y + dir.y;

    if (mode === "wrap") {
      nx = (nx + GRID) % GRID;
      ny = (ny + GRID) % GRID;
    } else if (nx < 0 || nx >= GRID || ny < 0 || ny >= GRID) {
      endGame(false);
      return;
    }
    if (walls.has(`${nx},${ny}`)) {
      endGame(false);
      return;
    }

    const ateFood = food && nx === food.x && ny === food.y;
    const ateBonus = bonus && nx === bonus.x && ny === bonus.y;

    // 檢查自撞（未吃到食物時尾巴會移開，不算撞尾）
    const bodyCheckLen = ateFood ? snake.length : snake.length - 1;
    for (let i = 0; i < bodyCheckLen; i++) {
      if (snake[i].x === nx && snake[i].y === ny) {
        endGame(false);
        return;
      }
    }

    snake.unshift({ x: nx, y: ny });

    if (ateFood) {
      applesEaten++;
      score += 10;
      beep(580, 0.09, "triangle", 0.11, 0, 860);
      if (touchMode && navigator.vibrate) { try { navigator.vibrate(14); } catch {} }

      if (mode === "maze") {
        mazeApples++;
        const def = MAZE_STAGES[(mazeStage - 1) % MAZE_STAGES.length];
        updateMazeHud();
        if (mazeApples >= def.target) {
          score += 100;
          [523, 659, 784, 1046].forEach((f, i) => beep(f, 0.14, "triangle", 0.12, i * 0.07));
          if (mazeStage >= MAZE_STAGES.length) {
            saveRec();
            endGame(true);
            return;
          }
          const clearedStage = mazeStage;
          mazeStage++;
          mazeApples = 0;
          buildMazeWalls(mazeStage);
          snake = [{ x: 7, y: 9 }, { x: 6, y: 9 }, { x: 5, y: 9 }];
          dir = { x: 1, y: 0 };
          dirQueue = [];
          bonus = null;
          food = randomFreeCell();
          running = false;
          if (tickTimer !== null) clearTimeout(tickTimer);
          updateMazeHud();
          valScoreEl.textContent = String(score);
          valLenEl.textContent = String(snake.length);
          saveRec();
          draw();
          const nextDef = MAZE_STAGES[mazeStage - 1];
          ovTitleEl.textContent = `🎉 第 ${clearedStage} 關過關！（+100 分）`;
          ovDescEl.innerHTML = `下一關：<strong>🏰 第 ${mazeStage} 關「${nextDef.name}」</strong>（目標 ${nextDef.target} 顆 🍎）<br/>看清楚新迷宮後，按任意方向鍵或點下方按鈕出發！`;
          btnOvStartEl.textContent = `進入第 ${mazeStage} 關`;
          overlayEl.classList.add("show");
          return;
        }
      }

      food = randomFreeCell();
      if (!food) { endGame(true); return; }
      if (applesEaten % 5 === 0 && !bonus) {
        const b = randomFreeCell();
        if (b) bonus = { ...b, expiresAt: performance.now() + 6500 };
      }
    } else {
      snake.pop();
    }

    if (ateBonus) {
      score += 50;
      bonus = null;
      [660, 880, 1175].forEach((f, i) => beep(f, 0.12, "sine", 0.12, i * 0.05));
      if (touchMode && navigator.vibrate) { try { navigator.vibrate([20, 25, 30]); } catch {} }
    }
    if (bonus && performance.now() > bonus.expiresAt) {
      bonus = null;
    }

    valScoreEl.textContent = String(score);
    valLenEl.textContent = String(snake.length);
    saveRec();
    draw();
  }

  function draw() {
    ctx.fillStyle = "#041d15";
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    // 棋盤微格
    for (let x = 0; x < GRID; x++) {
      for (let y = 0; y < GRID; y++) {
        if ((x + y) % 2 === 1) {
          ctx.fillStyle = "rgba(16, 185, 129, 0.06)";
          ctx.fillRect(x * CELL, y * CELL, CELL, CELL);
        }
      }
    }

    // 迷宮石磚障礙牆
    if (walls.size > 0) {
      walls.forEach((wk) => {
        const [wx, wy] = wk.split(",").map(Number);
        ctx.fillStyle = "#64748b";
        ctx.fillRect(wx * CELL + 1, wy * CELL + 1, CELL - 2, CELL - 2);
        ctx.fillStyle = "#94a3b8";
        ctx.fillRect(wx * CELL + 2, wy * CELL + 2, CELL - 4, 4);
        ctx.strokeStyle = "#334155";
        ctx.lineWidth = 1.5;
        ctx.strokeRect(wx * CELL + 1.5, wy * CELL + 1.5, CELL - 3, CELL - 3);
      });
    }

    // 紅蘋果
    if (food) {
      const fx = (food.x + 0.5) * CELL, fy = (food.y + 0.5) * CELL;
      ctx.fillStyle = "#ef4444";
      ctx.beginPath(); ctx.arc(fx, fy, CELL * 0.39, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = "#fca5a5";
      ctx.beginPath(); ctx.arc(fx - 3, fy - 3, 2.6, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = "#4ade80";
      ctx.fillRect(fx - 1, fy - CELL * 0.44, 3, 4);
    }

    // 限時金星
    if (bonus) {
      const bx = (bonus.x + 0.5) * CELL, by = (bonus.y + 0.5) * CELL;
      const pulse = 0.86 + 0.16 * Math.sin(performance.now() / 120);
      ctx.save();
      ctx.translate(bx, by);
      ctx.scale(pulse, pulse);
      ctx.fillStyle = "#fde047";
      ctx.beginPath();
      for (let i = 0; i < 5; i++) {
        const a1 = (i * 4 * Math.PI) / 5 - Math.PI / 2;
        const r = CELL * 0.44;
        if (i === 0) ctx.moveTo(Math.cos(a1) * r, Math.sin(a1) * r);
        else ctx.lineTo(Math.cos(a1) * r, Math.sin(a1) * r);
      }
      ctx.closePath(); ctx.fill();
      ctx.restore();
    }

    // 蛇身（漸層翡翠綠）
    for (let i = snake.length - 1; i >= 0; i--) {
      const s = snake[i];
      const isHead = i === 0;
      const pad = isHead ? 1.5 : 2.5;
      const ratio = i / Math.max(1, snake.length - 1);
      ctx.fillStyle = isHead ? "#34d399" : `hsl(${156 - ratio * 18}, 74%, ${46 - ratio * 14}%)`;
      ctx.beginPath();
      ctx.roundRect(s.x * CELL + pad, s.y * CELL + pad, CELL - pad * 2, CELL - pad * 2, isHead ? 7 : 5);
      ctx.fill();

      if (isHead) {
        // 可愛眼睛
        ctx.fillStyle = "#022c22";
        const ex1 = s.x * CELL + (dir.x === -1 ? 6 : dir.x === 1 ? 15 : 7);
        const ey1 = s.y * CELL + (dir.y === -1 ? 6 : dir.y === 1 ? 15 : 7);
        const ex2 = s.x * CELL + (dir.x === -1 ? 6 : dir.x === 1 ? 15 : 15);
        const ey2 = s.y * CELL + (dir.y === -1 ? 6 : dir.y === 1 ? 15 : 15);
        ctx.beginPath(); ctx.arc(ex1, ey1, 2.3, 0, Math.PI * 2); ctx.fill();
        ctx.beginPath(); ctx.arc(ex2, ey2, 2.3, 0, Math.PI * 2); ctx.fill();
      }
    }
  }

  function resetBoard(autoStart = false, targetMazeStage = null) {
    if (tickTimer !== null) clearTimeout(tickTimer);
    if (mode === "maze") {
      mazeStage = targetMazeStage || Number(selMazeEl.value) || 1;
      mazeApples = 0;
    }
    buildMazeWalls(mazeStage);
    snake = [{ x: 7, y: 9 }, { x: 6, y: 9 }, { x: 5, y: 9 }];
    dir = { x: 1, y: 0 };
    dirQueue = [];
    applesEaten = 0;
    score = 0;
    bonus = null;
    food = randomFreeCell();
    gameOver = false;
    paused = false;
    running = autoStart;
    btnPauseEl.textContent = "⏸️ 暫停";
    valScoreEl.textContent = "0";
    valLenEl.textContent = "3";
    updateMazeHud();
    saveRec();
    draw();
    if (autoStart) {
      overlayEl.classList.remove("show");
      scheduleTick();
    } else {
      ovTitleEl.textContent = mode === "maze" ? `🏰 迷宮第 ${mazeStage} 關：${MAZE_STAGES[mazeStage - 1].name}` : "🐍 經典貪食蛇";
      ovDescEl.innerHTML = mode === "maze"
        ? `吃滿 <strong>${MAZE_STAGES[mazeStage - 1].target} 顆蘋果</strong> 晉級下一關（過關 +100 分）！<br/>小心避開灰色石磚迷宮牆！`
        : "方向鍵 / WASD 或在畫布四方向滑動<br/>吃到限時 🌟 金星可額外獲得 +50 分！";
      btnOvStartEl.textContent = "開始遊玩";
      overlayEl.classList.add("show");
    }
  }

  function startPlay() {
    if (gameOver) { resetBoard(true); return; }
    running = true;
    paused = false;
    overlayEl.classList.remove("show");
    scheduleTick();
  }

  function togglePause() {
    if (!running || gameOver) return;
    paused = !paused;
    btnPauseEl.textContent = paused ? "▶️ 繼續" : "⏸️ 暫停";
    if (paused) {
      if (tickTimer !== null) clearTimeout(tickTimer);
      ovTitleEl.textContent = "⏸️ 已暫停";
      ovDescEl.textContent = "按空白鍵或點擊按鈕繼續";
      btnOvStartEl.textContent = "繼續遊戲";
      overlayEl.classList.add("show");
    } else {
      overlayEl.classList.remove("show");
      scheduleTick();
    }
  }

  window.addEventListener("keydown", (e) => {
    const map = {
      ArrowUp: "up", w: "up", W: "up",
      ArrowDown: "down", s: "down", S: "down",
      ArrowLeft: "left", a: "left", A: "left",
      ArrowRight: "right", d: "right", D: "right",
    };
    if (map[e.key]) {
      e.preventDefault();
      queueDir(map[e.key]);
    } else if (e.key === " ") {
      e.preventDefault();
      if (!running || gameOver) startPlay();
      else togglePause();
    } else if (e.key === "r" || e.key === "R") {
      resetBoard(true);
    }
  });

  // 畫布四方向滑動（手機）
  let sw = null;
  canvas.addEventListener("pointerdown", (e) => { sw = { id: e.pointerId, x: e.clientX, y: e.clientY }; });
  canvas.addEventListener("pointerup", (e) => {
    if (!sw || e.pointerId !== sw.id) return;
    const dx = e.clientX - sw.x, dy = e.clientY - sw.y;
    sw = null;
    if (Math.hypot(dx, dy) < 20) return;
    if (Math.abs(dx) > Math.abs(dy)) queueDir(dx > 0 ? "right" : "left");
    else queueDir(dy > 0 ? "down" : "up");
  });

  document.querySelectorAll(".dpad-btn").forEach((b) => {
    b.addEventListener("pointerdown", (e) => { e.preventDefault(); queueDir(b.dataset.dir); });
  });
  selMazeEl.addEventListener("change", () => {
    mode = "maze";
    document.querySelectorAll(".pill[data-mode]").forEach((x) => x.classList.toggle("active", x.dataset.mode === "maze"));
    resetBoard(false, Number(selMazeEl.value));
  });
  document.querySelectorAll(".pill[data-mode]").forEach((b) => {
    b.addEventListener("click", () => {
      mode = b.dataset.mode;
      document.querySelectorAll(".pill[data-mode]").forEach((x) => x.classList.toggle("active", x === b));
      resetBoard(false);
    });
  });
  document.querySelectorAll(".pill[data-speed]").forEach((b) => {
    b.addEventListener("click", () => {
      speedKey = b.dataset.speed;
      document.querySelectorAll(".pill[data-speed]").forEach((x) => x.classList.toggle("active", x === b));
      if (running && !paused) scheduleTick();
    });
  });
  btnPauseEl.addEventListener("click", togglePause);
  document.getElementById("btnRestart").addEventListener("click", () => resetBoard(true));
  btnOvStartEl.addEventListener("click", () => {
    if (paused) togglePause();
    else startPlay();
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

  // 按鈕／選單操作後自動釋放焦點，避免空白鍵暫停誤觸重開
  document.addEventListener("click", (e) => {
    const el = e.target && e.target.closest ? e.target.closest("button, input") : null;
    if (el && el.blur) el.blur();
  });
  selMazeEl.addEventListener("change", () => selMazeEl.blur());

  setTouchMode(detectTouchDevice(), "auto");
  resetBoard(false);
})();
</script>
</body>
</html>
"""
