"""復古打磚塊（Breakout）— 自包含 HTML5/CSS/JS 前端元件產生器（供 Streamlit st.iframe 載入）。

特色：
- 60fps 霓虹街機畫布、4 種手工關卡版型循環（過關加速）、3 條命。
- 隨機掉落四大道具膠囊：🔵 M 多球分裂、🟢 W 反彈板加寬、🔥 F 穿甲火球（穿透磚塊不反彈！）、❤️ +1 生命。
- 📱 手機模式自動切換：畫布下方自動展開寬版「手指滑軌區」，拇指左右滑動操控板子完全不遮擋遊戲畫面！
- Web Audio API 街機碰撞／破磚／道具音效與 localStorage 最高分＆最高關卡紀錄。
"""

from __future__ import annotations


def build_breakout_iframe_html() -> str:
    """回傳自包含、無外部依賴的復古打磚塊完整 HTML 字串。"""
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
    background: linear-gradient(155deg, #17153b 0%, #09091a 100%);
    border: 2px solid #c084fc;
    border-radius: 16px;
    padding: 12px;
    color: #f8fafc;
    box-shadow: 0 12px 30px rgba(9, 9, 26, 0.5);
    display: flex;
    flex-direction: column;
    gap: 9px;
  }

  .top-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
  }
  .btn-group { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
  .pill {
    background: rgba(192, 132, 252, 0.16);
    color: #f3e8ff;
    border: 1px solid rgba(192, 132, 252, 0.45);
    border-radius: 8px;
    padding: 5px 10px;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
    font-family: inherit;
    touch-action: manipulation;
  }
  .pill:hover { background: rgba(192, 132, 252, 0.28); }
  .stage-sel {
    background: #1e1b4b;
    color: #fde047;
    border: 1px solid rgba(192, 132, 252, 0.55);
    border-radius: 8px;
    padding: 4px 8px;
    font-size: 12px;
    font-weight: 700;
    font-family: inherit;
    cursor: pointer;
  }
  .mode-badge {
    font-size: 11px;
    font-weight: 700;
    padding: 2px 7px;
    border-radius: 999px;
    background: rgba(148, 163, 184, 0.2);
    color: #e2e8f0;
    border: 1px solid rgba(148, 163, 184, 0.4);
    cursor: pointer;
    touch-action: manipulation;
  }
  .mode-badge.touch {
    background: rgba(56, 189, 248, 0.25);
    color: #7dd3fc;
    border-color: #38bdf8;
  }

  .hud-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 6px;
  }
  .hud-card {
    background: rgba(15, 23, 42, 0.72);
    border: 1px solid rgba(192, 132, 252, 0.35);
    border-radius: 9px;
    padding: 5px 6px;
    text-align: center;
  }
  .hud-lbl { font-size: 10.5px; color: #c4b5fd; }
  .hud-val { font-size: 17px; font-weight: 900; color: #fde047; font-variant-numeric: tabular-nums; }

  .stage-box {
    position: relative;
    margin: 0 auto;
    width: 100%;
    border: 2px solid #7e22ce;
    border-radius: 12px;
    background: #050511;
    overflow: hidden;
  }
  canvas#board {
    display: block;
    width: 100%;
    height: auto;
    touch-action: none;
  }

  .overlay {
    position: absolute;
    inset: 0;
    background: rgba(5, 5, 17, 0.84);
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
  .overlay h2 { margin: 0; font-size: 24px; color: #fde047; }
  .overlay p { margin: 0; font-size: 13.5px; color: #e2e8f0; line-height: 1.5; }
  .play-btn {
    background: linear-gradient(135deg, #a855f7, #ec4899);
    color: #ffffff;
    border: none;
    border-radius: 9px;
    padding: 9px 22px;
    font-size: 14px;
    font-weight: 800;
    cursor: pointer;
    font-family: inherit;
    touch-action: manipulation;
  }

  /* 手機模式自動展開的拇指專屬滑軌區（不遮擋畫面） */
  .touch-rail {
    display: none;
    height: 56px;
    border-radius: 12px;
    background: linear-gradient(90deg, rgba(168, 85, 247, 0.18), rgba(236, 72, 153, 0.25), rgba(168, 85, 247, 0.18));
    border: 2px dashed rgba(192, 132, 252, 0.65);
    align-items: center;
    justify-content: center;
    color: #e9d5ff;
    font-size: 13.5px;
    font-weight: 800;
    touch-action: none;
  }
  .touch-rail.open { display: flex; }

  .footer {
    font-size: 11.5px;
    color: #d8b4fe;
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
      <select class="stage-sel" id="selStage" title="自由選擇 1~12 關"></select>
      <button class="pill" id="btnPause">⏸️ 暫停</button>
      <button class="pill" id="btnRestart">🔄 重開</button>
    </div>
    <div class="btn-group">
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
    <div class="hud-card"><div class="hud-lbl">目前分數</div><div class="hud-val" id="valScore">0</div></div>
    <div class="hud-card"><div class="hud-lbl">目前關卡</div><div class="hud-val" id="valStage" style="color:#38bdf8;">1</div></div>
    <div class="hud-card"><div class="hud-lbl">剩餘生命</div><div class="hud-val" id="valLives" style="color:#fb7185;">❤️❤️❤️</div></div>
    <div class="hud-card"><div class="hud-lbl">最高分</div><div class="hud-val" id="valBest" style="color:#4ade80;">0</div></div>
  </div>

  <div class="stage-box">
    <canvas id="board" width="500" height="420"></canvas>
    <div class="overlay show" id="overlay">
      <h2 id="ovTitle">🏓 復古打磚塊</h2>
      <p id="ovDesc">打碎磚塊蒐集道具：🔵 M 多球・🟢 W 加寬・🔥 F 穿甲火球・❤️ 補命</p>
      <button class="play-btn" id="btnStart">開始發球</button>
    </div>
  </div>

  <div class="touch-rail" id="touchRail">👈 在此滑動拇指控制反彈板（完全不擋畫面）👉</div>

  <div class="footer">
    <span id="ctrlHint">🖱️ 移動滑鼠或鍵盤 ← → 控制板子｜空白鍵發球／暫停</span>
    <span id="stageNameTag">🎯 第 1 關：經典彩虹牆</span>
  </div>
</div>

<script>
(() => {
  const W = 500, H = 420;
  const STORAGE_KEY = "breakout_records_v1";
  const SOUND_KEY = "breakout_sound_v1";
  const ROW_COLORS = ["#ef4444", "#f97316", "#eab308", "#22c55e", "#06b6d4", "#8b5cf6"];

  const canvas = document.getElementById("board");
  const ctx = canvas.getContext("2d");
  const valScoreEl = document.getElementById("valScore");
  const valStageEl = document.getElementById("valStage");
  const valLivesEl = document.getElementById("valLives");
  const valBestEl = document.getElementById("valBest");
  const overlayEl = document.getElementById("overlay");
  const ovTitleEl = document.getElementById("ovTitle");
  const ovDescEl = document.getElementById("ovDesc");
  const btnStartEl = document.getElementById("btnStart");
  const btnPauseEl = document.getElementById("btnPause");
  const touchRailEl = document.getElementById("touchRail");
  const ctrlHintEl = document.getElementById("ctrlHint");
  const selStageEl = document.getElementById("selStage");
  const stageNameTagEl = document.getElementById("stageNameTag");
  const chkSoundEl = document.getElementById("chkSound");

  // 12 種手工特色磚塊關卡陣型（. 空位 / 1 普磚 / 2 雙血銀框磚 / 3 三血金框硬磚）
  const STAGE_MAPS = [
    { name: "經典彩虹牆", rows: [
      "111111111",
      "111111111",
      "111111111",
      "111111111",
      "111111111",
      ".........",
    ]},
    { name: "棋盤迷陣", rows: [
      "212121212",
      "1.1.1.1.1",
      ".1.1.1.1.",
      "1.1.1.1.1",
      ".1.1.1.1.",
      "111111111",
    ]},
    { name: "鑽石堡壘", rows: [
      "....2....",
      "...212...",
      "..21112..",
      ".2113112.",
      "..21112..",
      "...212...",
      "....1....",
    ]},
    { name: "雙塔通道", rows: [
      "222...222",
      "112...211",
      "111.3.111",
      "112...211",
      "222.1.222",
      "1111.1111",
    ]},
    { name: "愛心甜心", rows: [
      ".11...11.",
      "1221.1221",
      "121111121",
      ".1112111.",
      "..11111..",
      "...111...",
      "....1....",
    ]},
    { name: "微笑挑戰", rows: [
      "..11111..",
      ".1.....1.",
      "1.2...2.1",
      "1.......1",
      "1.1...1.1",
      ".1.111.1.",
      "..11111..",
    ]},
    { name: "金字塔神殿", rows: [
      "....3....",
      "...222...",
      "..11211..",
      ".1111111.",
      "211212112",
      "221111122",
    ]},
    { name: "十字防線", rows: [
      "...232...",
      "...121...",
      "211222112",
      "211232112",
      "...121...",
      "...222...",
      ".11...11.",
    ]},
    { name: "蜂巢星陣", rows: [
      "1.2.3.2.1",
      ".1.2.2.1.",
      "2.1.3.1.2",
      ".2.1.1.2.",
      "1.2.2.2.1",
      ".1.1.1.1.",
    ]},
    { name: "蝴蝶雙翼", rows: [
      "21.....12",
      "221...122",
      "122131221",
      "112121211",
      "221...122",
      "21.....12",
    ]},
    { name: "鋼鐵要塞", rows: [
      "322232223",
      "211222112",
      "213111312",
      "211222112",
      "222131222",
      "111121111",
    ]},
    { name: "終極魔王殿", rows: [
      "333.3.333",
      "322232223",
      "223131322",
      "212232212",
      "321222123",
      "222111222",
      ".33...33.",
    ]},
  ];
  STAGE_MAPS.forEach((m, idx) => {
    const opt = document.createElement("option");
    opt.value = String(idx + 1);
    opt.textContent = `🎯 第${idx + 1}關：${m.name}`;
    selStageEl.appendChild(opt);
  });
  const chkTouchModeEl = document.getElementById("chkTouchMode");
  const modeBadgeEl = document.getElementById("modeBadge");

  let paddle = { x: W / 2 - 48, w: 96, h: 13, wideUntil: 0 };
  let balls = [];
  let bricks = [];
  let powerups = [];
  let score = 0;
  let stage = 1;
  let lives = 3;
  let running = false;
  let paused = false;
  let gameOver = false;
  let fireUntil = 0;
  let keys = { left: false, right: false };
  let rafId = null;
  let touchMode = false;
  let touchModeOverride = null;

  // 音效
  let audioCtx = null;
  try { if (localStorage.getItem(SOUND_KEY) === "0") chkSoundEl.checked = false; } catch {}
  chkSoundEl.addEventListener("change", () => {
    try { localStorage.setItem(SOUND_KEY, chkSoundEl.checked ? "1" : "0"); } catch {}
  });
  function beep(freq, dur, type = "triangle", peak = 0.09, delay = 0, endF = null) {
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
      if (endF) osc.frequency.exponentialRampToValueAtTime(Math.max(40, endF), t0 + dur);
      g.gain.setValueAtTime(0.0001, t0);
      g.gain.linearRampToValueAtTime(peak, t0 + 0.006);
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
    touchRailEl.classList.toggle("open", touchMode);
    modeBadgeEl.classList.toggle("touch", touchMode);
    modeBadgeEl.textContent = `${source === "auto" ? "自動" : "手動"}：${touchMode ? "手機" : "桌機"}`;
    ctrlHintEl.textContent = touchMode
      ? "📱 手機模式：滑動下方專屬滑軌（或畫布）控制反彈板"
      : "🖱️ 移動滑鼠或鍵盤 ← → 控制板子｜空白鍵發球／暫停";
  }

  function loadRec() {
    try { return JSON.parse(localStorage.getItem(STORAGE_KEY) || '{"best":0,"stage":1}'); }
    catch { return { best: 0, stage: 1 }; }
  }
  function saveRec() {
    const rec = loadRec();
    if (score > (rec.best || 0)) rec.best = score;
    if (stage > (rec.stage || 1)) rec.stage = stage;
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(rec)); } catch {}
    valBestEl.textContent = (rec.best || 0).toLocaleString();
  }

  function buildStage(st) {
    bricks = [];
    powerups = [];
    const mapIdx = (st - 1) % STAGE_MAPS.length;
    const loopTier = Math.floor((st - 1) / STAGE_MAPS.length);
    const stageDef = STAGE_MAPS[mapIdx];
    const cols = 9;
    const bw = 48, bh = 17, gap = 5;
    const startX = (W - (cols * bw + (cols - 1) * gap)) / 2;
    const startY = 38;

    for (let r = 0; r < stageDef.rows.length; r++) {
      const rowStr = stageDef.rows[r];
      for (let c = 0; c < cols; c++) {
        const ch = rowStr[c];
        if (!ch || ch === ".") continue;
        const baseHp = parseInt(ch, 10) || 1;
        const hp = Math.min(3, baseHp + (loopTier > 0 && baseHp < 3 ? 1 : 0));
        bricks.push({
          x: startX + c * (bw + gap),
          y: startY + r * (bh + gap),
          w: bw,
          h: bh,
          hp,
          maxHp: hp,
          color: hp === 3 ? "#f59e0b" : ROW_COLORS[r % ROW_COLORS.length],
        });
      }
    }
    selStageEl.value = String(mapIdx + 1);
    stageNameTagEl.textContent = `🎯 第 ${st} 關：${stageDef.name}${loopTier > 0 ? ` (進階+${loopTier})` : ""}`;
  }

  function resetBallOnPaddle() {
    const spd = Math.min(6.8, 4.3 + (stage - 1) * 0.22);
    const angle = -Math.PI / 2 + (Math.random() * 0.7 - 0.35);
    balls = [{
      x: paddle.x + paddle.w / 2,
      y: H - 36,
      vx: Math.cos(angle) * spd,
      vy: Math.sin(angle) * spd,
      r: 7,
    }];
  }

  function updateHud() {
    valScoreEl.textContent = score.toLocaleString();
    valStageEl.textContent = String(stage);
    valLivesEl.textContent = "❤️".repeat(Math.max(0, lives)) || "💀";
    saveRec();
  }

  function maybeDropPowerup(bx, by) {
    if (Math.random() > 0.24) return;
    const pool = [
      { kind: "M", label: "M", color: "#38bdf8" },
      { kind: "W", label: "W", color: "#4ade80" },
      { kind: "F", label: "🔥", color: "#f97316" },
      { kind: "L", label: "❤", color: "#fb7185" },
    ];
    const pick = pool[Math.floor(Math.random() * pool.length)];
    powerups.push({ x: bx, y: by, vy: 2.3, ...pick });
  }

  function applyPowerup(p) {
    beep(740, 0.14, "sine", 0.11, 0, 1080);
    if (touchMode && navigator.vibrate) try { navigator.vibrate(20); } catch {}
    const now = performance.now();
    if (p.kind === "W") {
      paddle.w = 136;
      paddle.wideUntil = now + 10000;
      paddle.x = Math.min(W - paddle.w, Math.max(0, paddle.x));
    } else if (p.kind === "F") {
      fireUntil = now + 8000;
    } else if (p.kind === "L") {
      lives = Math.min(5, lives + 1);
      updateHud();
    } else if (p.kind === "M" && balls.length > 0 && balls.length < 6) {
      const b = balls[0];
      balls.push({ ...b, vx: -b.vx * 0.95, vy: -Math.abs(b.vy) });
      balls.push({ ...b, vx: b.vx * 0.8 + 1.1, vy: -Math.abs(b.vy) });
    }
  }

  function enforceMinVy(b) {
    const minVy = 1.35;
    if (Math.abs(b.vy) < minVy) {
      const spd = Math.hypot(b.vx, b.vy) || 4.5;
      const signY = b.vy < 0 ? -1 : 1;
      const signX = b.vx < 0 ? -1 : 1;
      b.vy = signY * minVy;
      b.vx = signX * Math.sqrt(Math.max(1.0, spd * spd - minVy * minVy));
    }
  }

  function step() {
    const now = performance.now();
    if (paddle.wideUntil > 0 && now > paddle.wideUntil) {
      paddle.w = 96;
      paddle.wideUntil = 0;
    }
    if (keys.left) paddle.x = Math.max(0, paddle.x - 6.8);
    if (keys.right) paddle.x = Math.min(W - paddle.w, paddle.x + 6.8);

    const isFire = now < fireUntil;

    for (let i = balls.length - 1; i >= 0; i--) {
      const b = balls[i];
      b.x += b.vx;
      b.y += b.vy;

      if (b.x - b.r < 0) { b.x = b.r; b.vx = Math.abs(b.vx); beep(320, 0.04); }
      if (b.x + b.r > W) { b.x = W - b.r; b.vx = -Math.abs(b.vx); beep(320, 0.04); }
      if (b.y - b.r < 0) { b.y = b.r; b.vy = Math.abs(b.vy); beep(360, 0.04); }

      // 反彈板碰撞
      const py = H - 24;
      if (b.vy > 0 && b.y + b.r >= py && b.y - b.r <= py + paddle.h && b.x >= paddle.x - 4 && b.x <= paddle.x + paddle.w + 4) {
        const rel = (b.x - (paddle.x + paddle.w / 2)) / (paddle.w / 2);
        const speed = Math.hypot(b.vx, b.vy);
        const ang = rel * (Math.PI / 3);
        b.vx = Math.sin(ang) * speed;
        b.vy = -Math.cos(ang) * speed;
        b.y = py - b.r;
        beep(440, 0.06, "triangle", 0.1, 0, 560);
      }

      // 磚塊碰撞
      for (let j = bricks.length - 1; j >= 0; j--) {
        const br = bricks[j];
        if (b.x + b.r > br.x && b.x - b.r < br.x + br.w && b.y + b.r > br.y && b.y - b.r < br.y + br.h) {
          if (!isFire) {
            const overlapX = Math.min(b.x + b.r - br.x, br.x + br.w - (b.x - b.r));
            const overlapY = Math.min(b.y + b.r - br.y, br.y + br.h - (b.y - b.r));
            if (overlapX < overlapY) b.vx = -b.vx;
            else b.vy = -b.vy;
            enforceMinVy(b);
          }
          br.hp -= isFire ? 2 : 1;
          if (br.hp <= 0) {
            score += br.maxHp * 20;
            maybeDropPowerup(br.x + br.w / 2, br.y + br.h / 2);
            bricks.splice(j, 1);
            beep(560 + (6 - Math.min(5, Math.floor(br.y / 30))) * 45, 0.06, "square", 0.06);
          } else {
            beep(280, 0.05, "triangle", 0.07);
          }
          updateHud();
          break;
        }
      }

      if (b.y - b.r > H) {
        balls.splice(i, 1);
      }
    }

    // 道具掉落
    for (let i = powerups.length - 1; i >= 0; i--) {
      const p = powerups[i];
      p.y += p.vy;
      if (p.y + 10 >= H - 24 && p.y - 10 <= H - 10 && p.x >= paddle.x && p.x <= paddle.x + paddle.w) {
        applyPowerup(p);
        powerups.splice(i, 1);
      } else if (p.y > H + 12) {
        powerups.splice(i, 1);
      }
    }

    // 全清過關
    if (bricks.length === 0) {
      stage++;
      score += 200;
      [523, 659, 784, 1046].forEach((f, i) => beep(f, 0.14, "triangle", 0.11, i * 0.07));
      buildStage(stage);
      resetBallOnPaddle();
      updateHud();
      return;
    }

    // 掉球扣命
    if (balls.length === 0) {
      lives--;
      updateHud();
      beep(180, 0.24, "sawtooth", 0.11, 0, 70);
      if (lives <= 0) {
        gameOver = true;
        running = false;
        ovTitleEl.textContent = "💥 遊戲結束！";
        ovDescEl.textContent = `最終分數：${score.toLocaleString()}｜抵達關卡：第 ${stage} 關`;
        btnStartEl.textContent = "再玩一局";
        overlayEl.classList.add("show");
      } else {
        paddle.w = 96;
        paddle.wideUntil = 0;
        fireUntil = 0;
        resetBallOnPaddle();
      }
    }
  }

  function draw() {
    ctx.fillStyle = "#050511";
    ctx.fillRect(0, 0, W, H);
    const now = performance.now();
    const isFire = now < fireUntil;

    // 磚塊（3血金框・2血銀框・1血標準）
    for (const br of bricks) {
      ctx.fillStyle = br.color;
      ctx.fillRect(br.x, br.y, br.w, br.h);
      ctx.fillStyle = "rgba(255,255,255,0.28)";
      ctx.fillRect(br.x, br.y, br.w, 4);
      if (br.hp === 3) {
        ctx.strokeStyle = "#fef08a";
        ctx.lineWidth = 2.4;
        ctx.strokeRect(br.x + 1, br.y + 1, br.w - 2, br.h - 2);
      } else if (br.hp === 2) {
        ctx.strokeStyle = "#ffffff";
        ctx.lineWidth = 2;
        ctx.strokeRect(br.x + 1, br.y + 1, br.w - 2, br.h - 2);
      }
    }

    // 道具膠囊
    for (const p of powerups) {
      ctx.fillStyle = p.color;
      ctx.beginPath(); ctx.roundRect(p.x - 14, p.y - 9, 28, 18, 9); ctx.fill();
      ctx.fillStyle = "#0f172a";
      ctx.font = "bold 11px sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(p.label, p.x, p.y + 0.5);
    }

    // 反彈板
    ctx.fillStyle = paddle.wideUntil > now ? "#4ade80" : "#e879f9";
    ctx.beginPath(); ctx.roundRect(paddle.x, H - 24, paddle.w, paddle.h, 6); ctx.fill();

    // 球
    for (const b of balls) {
      ctx.fillStyle = isFire ? "#fb923c" : "#ffffff";
      ctx.beginPath(); ctx.arc(b.x, b.y, b.r, 0, Math.PI * 2); ctx.fill();
      if (isFire) {
        ctx.strokeStyle = "#fde047";
        ctx.lineWidth = 2;
        ctx.stroke();
      }
    }
  }

  function loop() {
    if (running && !paused && !gameOver) step();
    draw();
    rafId = requestAnimationFrame(loop);
  }

  function movePaddleByClientX(clientX, targetEl) {
    const rect = targetEl.getBoundingClientRect();
    const ratio = (clientX - rect.left) / rect.width;
    paddle.x = Math.max(0, Math.min(W - paddle.w, ratio * W - paddle.w / 2));
  }

  function startNewGame(startStage = 1) {
    score = 0;
    stage = Math.max(1, Number(startStage) || 1);
    lives = 3;
    paddle = { x: W / 2 - 48, w: 96, h: 13, wideUntil: 0 };
    fireUntil = 0;
    gameOver = false;
    paused = false;
    running = true;
    btnPauseEl.textContent = "⏸️ 暫停";
    buildStage(stage);
    resetBallOnPaddle();
    updateHud();
    overlayEl.classList.remove("show");
    if (!rafId) rafId = requestAnimationFrame(loop);
  }

  function togglePause() {
    if (!running || gameOver) return;
    paused = !paused;
    btnPauseEl.textContent = paused ? "▶️ 繼續" : "⏸️ 暫停";
    if (paused) {
      ovTitleEl.textContent = "⏸️ 遊戲暫停";
      ovDescEl.textContent = "按空白鍵或點擊按鈕繼續";
      btnStartEl.textContent = "繼續遊戲";
      overlayEl.classList.add("show");
    } else {
      overlayEl.classList.remove("show");
    }
  }

  canvas.addEventListener("pointermove", (e) => movePaddleByClientX(e.clientX, canvas));
  canvas.addEventListener("pointerdown", (e) => movePaddleByClientX(e.clientX, canvas));
  touchRailEl.addEventListener("pointermove", (e) => movePaddleByClientX(e.clientX, touchRailEl));
  touchRailEl.addEventListener("pointerdown", (e) => movePaddleByClientX(e.clientX, touchRailEl));

  window.addEventListener("keydown", (e) => {
    if (e.key === "ArrowLeft" || e.key === "a" || e.key === "A") { e.preventDefault(); keys.left = true; }
    else if (e.key === "ArrowRight" || e.key === "d" || e.key === "D") { e.preventDefault(); keys.right = true; }
    else if (e.key === " ") {
      e.preventDefault();
      if (!running || gameOver) startNewGame();
      else togglePause();
    }
  });
  window.addEventListener("keyup", (e) => {
    if (e.key === "ArrowLeft" || e.key === "a" || e.key === "A") keys.left = false;
    else if (e.key === "ArrowRight" || e.key === "d" || e.key === "D") keys.right = false;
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

  selStageEl.addEventListener("change", () => {
    startNewGame(Number(selStageEl.value));
  });
  btnStartEl.addEventListener("click", () => {
    if (paused) togglePause();
    else startNewGame(Number(selStageEl.value));
  });
  btnPauseEl.addEventListener("click", togglePause);
  document.getElementById("btnRestart").addEventListener("click", () => startNewGame(Number(selStageEl.value)));

  // 按鈕／下拉選單操作後自動釋放焦點，避免 Space 發球／暫停誤觸
  document.addEventListener("click", (e) => {
    const el = e.target && e.target.closest ? e.target.closest("button, input") : null;
    if (el && el.blur) el.blur();
  });
  selStageEl.addEventListener("change", () => selStageEl.blur());

  setTouchMode(detectTouchDevice(), "auto");
  buildStage(1);
  resetBallOnPaddle();
  updateHud();
  draw();
})();
</script>
</body>
</html>
"""
