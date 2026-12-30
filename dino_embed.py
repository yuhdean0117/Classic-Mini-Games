"""恐龍無盡跑酷（Dino Runner）— 自包含 HTML5/CSS/JS 前端元件產生器（供 Streamlit st.iframe 載入）。

特色：
- 60fps 像素風格沙漠跑酷：小恐龍跑步／低頭蹲跑／撞牆驚訝表情、單／雙／高仙人掌、350 分起登場的飛龍、每 700 分日夜平滑交替。
- 桌機操作：空白鍵 / ↑ / W 跳躍、↓ / S 蹲下（空中按 ↓ 可快速急降！）。
- 📱 手機模式自動切換：畫布下方自動展開大顆「🦆 蹲下 / 急降」與「⬆️ 跳躍」雙拇指鍵，同時支援輕點畫布直接跳躍！
- Web Audio API 8-bit 跳躍／百分解鎖／撞擊音效與 localStorage 最高分紀錄。
"""

from __future__ import annotations


def build_dino_iframe_html() -> str:
    """回傳自包含、無外部依賴的恐龍無盡跑酷完整 HTML 字串。"""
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
    width: min(100%, 660px);
    background: #f8fafc;
    border: 2px solid #64748b;
    border-radius: 16px;
    padding: 12px;
    color: #0f172a;
    box-shadow: 0 10px 26px rgba(15, 23, 42, 0.16);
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
  .btn-group { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
  .pill {
    background: #e2e8f0;
    color: #1e293b;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 5px 10px;
    font-size: 12.5px;
    font-weight: 700;
    cursor: pointer;
    font-family: inherit;
    touch-action: manipulation;
  }
  .pill:hover { background: #cbd5e1; }
  .mode-badge {
    font-size: 11px;
    font-weight: 700;
    padding: 2px 7px;
    border-radius: 999px;
    background: #e2e8f0;
    color: #334155;
    border: 1px solid #94a3b8;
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
  .hud-card {
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 9px;
    padding: 5px 8px;
    text-align: center;
  }
  .hud-lbl { font-size: 11px; color: #64748b; }
  .hud-val { font-size: 20px; font-weight: 900; color: #0f172a; font-variant-numeric: tabular-nums; }

  .stage-box {
    position: relative;
    width: 100%;
    border: 2px solid #334155;
    border-radius: 12px;
    overflow: hidden;
    background: #f1f5f9;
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
    background: rgba(15, 23, 42, 0.72);
    backdrop-filter: blur(2px);
    display: none;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 8px;
    text-align: center;
    padding: 14px;
    color: #f8fafc;
  }
  .overlay.show { display: flex; }
  .overlay h2 { margin: 0; font-size: 22px; color: #fde047; }
  .overlay p { margin: 0; font-size: 13px; color: #e2e8f0; }
  .play-btn {
    background: #10b981;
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

  /* 手機模式自動展開的雙拇指大按鈕 */
  .mobile-pad {
    display: none;
    grid-template-columns: 1fr 1.35fr;
    gap: 10px;
  }
  .mobile-pad.open { display: grid; }
  .thumb-btn {
    min-height: 54px;
    border-radius: 12px;
    border: 2px solid #334155;
    font-size: 16px;
    font-weight: 900;
    cursor: pointer;
    font-family: inherit;
    touch-action: manipulation;
  }
  .thumb-btn.duck { background: #e2e8f0; color: #0f172a; }
  .thumb-btn.jump { background: #0f172a; color: #fde047; }
  .thumb-btn:active { filter: brightness(1.15); transform: scale(0.98); }

  .footer {
    font-size: 11.5px;
    color: #475569;
    background: #e2e8f0;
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
      <button class="pill" id="btnRestart">🔄 重新起跑</button>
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

  <div class="hud-row">
    <div class="hud-card"><div class="hud-lbl">目前距離</div><div class="hud-val" id="valScore">00000</div></div>
    <div class="hud-card"><div class="hud-lbl">目前速度</div><div class="hud-val" id="valSpeed" style="color:#0284c7;">1.0x</div></div>
    <div class="hud-card"><div class="hud-lbl">🏆 最高紀錄</div><div class="hud-val" id="valBest" style="color:#d97706;">00000</div></div>
  </div>

  <div class="stage-box">
    <canvas id="board" width="620" height="240"></canvas>
    <div class="overlay show" id="overlay">
      <h2 id="ovTitle">🦕 恐龍無盡跑酷</h2>
      <p id="ovDesc">按空白鍵 / ↑ 跳躍｜↓ 蹲下閃飛龍與空中急降</p>
      <button class="play-btn" id="btnStart">開始奔跑</button>
    </div>
  </div>

  <div class="mobile-pad" id="mobilePad">
    <button class="thumb-btn duck" id="btnDuck">🦆 蹲下 / 急降</button>
    <button class="thumb-btn jump" id="btnJump">⬆️ 跳躍</button>
  </div>

  <div class="footer">
    <span id="ctrlHint">⌨️ Space / ↑ / W 跳躍｜↓ / S 蹲下（空中急降）</span>
    <span>☀️ 每 700 分日夜交替・350 分飛龍出沒</span>
  </div>
</div>

<script>
(() => {
  const W = 620, H = 240, GROUND_Y = 196;
  const STORAGE_KEY = "dino_records_v1";
  const SOUND_KEY = "dino_sound_v1";

  const canvas = document.getElementById("board");
  const ctx = canvas.getContext("2d");
  const valScoreEl = document.getElementById("valScore");
  const valSpeedEl = document.getElementById("valSpeed");
  const valBestEl = document.getElementById("valBest");
  const overlayEl = document.getElementById("overlay");
  const ovTitleEl = document.getElementById("ovTitle");
  const ovDescEl = document.getElementById("ovDesc");
  const btnStartEl = document.getElementById("btnStart");
  const mobilePadEl = document.getElementById("mobilePad");
  const ctrlHintEl = document.getElementById("ctrlHint");
  const chkSoundEl = document.getElementById("chkSound");
  const chkTouchModeEl = document.getElementById("chkTouchMode");
  const modeBadgeEl = document.getElementById("modeBadge");

  let dino = { x: 64, y: GROUND_Y - 44, w: 36, h: 44, vy: 0, ducking: false, onGround: true };
  let obstacles = [];
  let clouds = [{ x: 140, y: 48 }, { x: 370, y: 34 }, { x: 540, y: 62 }];
  let groundOffset = 0;
  let score = 0;
  let lastMilestone = 0;
  let speed = 6.0;
  let spawnCd = 50;
  let frame = 0;
  let running = false;
  let gameOver = false;
  let rafId = null;
  let touchMode = false;
  let touchModeOverride = null;

  // 音效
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
    mobilePadEl.classList.toggle("open", touchMode);
    modeBadgeEl.classList.toggle("touch", touchMode);
    modeBadgeEl.textContent = `${source === "auto" ? "自動" : "手動"}：${touchMode ? "手機" : "桌機"}`;
    ctrlHintEl.textContent = touchMode
      ? "📱 手機模式：點擊下方「跳躍／蹲下」大按鈕，或輕點畫布直接跳躍！"
      : "⌨️ Space / ↑ / W 跳躍｜↓ / S 蹲下（空中急降）";
  }

  function loadBest() {
    try { return Number(JSON.parse(localStorage.getItem(STORAGE_KEY) || '{"best":0}').best || 0); }
    catch { return 0; }
  }
  function saveBest(s) {
    const best = Math.max(loadBest(), s);
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify({ best })); } catch {}
    valBestEl.textContent = String(best).padStart(5, "0");
  }

  function jump() {
    if (!running || gameOver) { startGame(); return; }
    if (dino.onGround) {
      dino.vy = -12.6;
      dino.onGround = false;
      beep(520, 0.09, "square", 0.07, 0, 760);
    }
  }
  function setDuck(state) {
    dino.ducking = state;
    if (state && !dino.onGround && dino.vy < 8) {
      dino.vy = 9.5; // 空中急降
    }
  }

  function spawnObstacle() {
    const pts = Math.floor(score);
    if (pts >= 350 && Math.random() < 0.28) {
      // 飛龍（低空或高空）
      const high = Math.random() < 0.55;
      obstacles.push({
        kind: "bird",
        x: W + 20,
        y: high ? GROUND_Y - 56 : GROUND_Y - 30,
        w: 38,
        h: 24,
      });
    } else {
      const tall = Math.random() < 0.45;
      const count = Math.random() < 0.42 ? 2 : 1;
      const h = tall ? 46 : 32;
      const w = count === 2 ? 36 : 20;
      obstacles.push({
        kind: "cactus",
        count,
        x: W + 20,
        y: GROUND_Y - h,
        w,
        h,
      });
    }
  }

  function step() {
    frame++;
    speed = Math.min(13.2, 6.0 + score * 0.0028);
    score += speed * 0.032;
    const intScore = Math.floor(score);

    if (intScore > 0 && Math.floor(intScore / 100) > lastMilestone) {
      lastMilestone = Math.floor(intScore / 100);
      beep(880, 0.09, "square", 0.07, 0);
      beep(1175, 0.14, "square", 0.07, 0.09);
    }

    // 恐龍物理
    const targetH = dino.ducking && dino.onGround ? 26 : 44;
    const targetW = dino.ducking && dino.onGround ? 48 : 34;
    dino.h = targetH;
    dino.w = targetW;

    dino.vy += 0.68;
    dino.y += dino.vy;
    if (dino.y + dino.h >= GROUND_Y) {
      dino.y = GROUND_Y - dino.h;
      dino.vy = 0;
      dino.onGround = true;
    }

    groundOffset = (groundOffset + speed) % 32;
    for (const cl of clouds) {
      cl.x -= speed * 0.22;
      if (cl.x < -60) { cl.x = W + 40; cl.y = 26 + Math.random() * 54; }
    }

    spawnCd--;
    if (spawnCd <= 0) {
      spawnObstacle();
      spawnCd = Math.max(36, Math.floor(78 - speed * 2.8 + Math.random() * 34));
    }

    // 碰撞箱（略微內縮讓手感公平爽快）
    const dx1 = dino.x + 6, dy1 = dino.y + 5;
    const dx2 = dino.x + dino.w - 6, dy2 = dino.y + dino.h - 4;

    for (let i = obstacles.length - 1; i >= 0; i--) {
      const ob = obstacles[i];
      ob.x -= speed * (ob.kind === "bird" ? 1.08 : 1.0);
      if (ob.x + ob.w < -20) { obstacles.splice(i, 1); continue; }

      const ox1 = ob.x + 4, oy1 = ob.y + 4;
      const ox2 = ob.x + ob.w - 4, oy2 = ob.y + ob.h - 4;
      if (dx1 < ox2 && dx2 > ox1 && dy1 < oy2 && dy2 > oy1) {
        gameOver = true;
        running = false;
        saveBest(intScore);
        beep(170, 0.24, "sawtooth", 0.12, 0, 65);
        if (touchMode && navigator.vibrate) try { navigator.vibrate(50); } catch {}
        ovTitleEl.textContent = "💥 撞到障礙物！";
        ovDescEl.textContent = `本次成績：${intScore} 分｜最高紀錄：${loadBest()} 分`;
        btnStartEl.textContent = "再跑一次";
        overlayEl.classList.add("show");
        return;
      }
    }

    valScoreEl.textContent = String(intScore).padStart(5, "0");
    valSpeedEl.textContent = `${(speed / 6.0).toFixed(1)}x`;
    if (intScore > loadBest()) saveBest(intScore);
  }

  function draw() {
    const isNight = Math.floor(score / 700) % 2 === 1;
    ctx.fillStyle = isNight ? "#0f172a" : "#f8fafc";
    ctx.fillRect(0, 0, W, H);

    const fg = isNight ? "#e2e8f0" : "#334155";
    const accent = isNight ? "#38bdf8" : "#16a34a";

    // 雲朵與夜星
    ctx.fillStyle = isNight ? "rgba(253, 224, 71, 0.7)" : "#cbd5e1";
    for (const cl of clouds) {
      if (isNight) {
        ctx.fillRect(cl.x, cl.y, 4, 4);
      } else {
        ctx.beginPath(); ctx.roundRect(cl.x, cl.y, 42, 13, 6); ctx.fill();
      }
    }

    // 地面
    ctx.strokeStyle = fg;
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(0, GROUND_Y); ctx.lineTo(W, GROUND_Y); ctx.stroke();
    ctx.fillStyle = isNight ? "#475569" : "#94a3b8";
    for (let x = -groundOffset; x < W; x += 32) {
      ctx.fillRect(x, GROUND_Y + 6, 10, 2);
      ctx.fillRect(x + 16, GROUND_Y + 13, 5, 2);
    }

    // 障礙物
    for (const ob of obstacles) {
      if (ob.kind === "cactus") {
        ctx.fillStyle = accent;
        const unit = ob.count === 2 ? 2 : 1;
        for (let k = 0; k < unit; k++) {
          const cx = ob.x + k * 18;
          ctx.fillRect(cx + 6, ob.y, 8, ob.h);
          ctx.fillRect(cx, ob.y + 10, 6, 10);
          ctx.fillRect(cx + 14, ob.y + 7, 6, 10);
        }
      } else {
        ctx.fillStyle = isNight ? "#f472b6" : "#dc2626";
        const wingUp = Math.floor(frame / 8) % 2 === 0;
        ctx.fillRect(ob.x + 4, ob.y + 9, 28, 8);
        ctx.fillRect(ob.x, ob.y + 11, 8, 5); // 嘴
        ctx.fillRect(ob.x + 14, wingUp ? ob.y : ob.y + 15, 10, 9); // 翅膀
      }
    }

    // 像素小恐龍
    ctx.fillStyle = isNight ? "#4ade80" : "#1e293b";
    if (dino.ducking && dino.onGround) {
      ctx.fillRect(dino.x, dino.y + 6, 36, 14);
      ctx.fillRect(dino.x + 30, dino.y + 2, 18, 12);
    } else {
      ctx.fillRect(dino.x + 12, dino.y, 22, 16);     // 頭
      ctx.fillRect(dino.x + 4, dino.y + 14, 22, 20); // 身體
      ctx.fillRect(dino.x, dino.y + 20, 6, 8);       // 尾巴
    }
    // 眼睛
    ctx.fillStyle = isNight ? "#0f172a" : "#ffffff";
    ctx.fillRect(dino.x + (dino.ducking && dino.onGround ? 38 : 25), dino.y + 4, 4, 4);
    // 跑步雙腳動畫
    ctx.fillStyle = isNight ? "#4ade80" : "#1e293b";
    const legA = !dino.onGround || Math.floor(frame / 6) % 2 === 0;
    ctx.fillRect(dino.x + 8, dino.y + dino.h - (legA ? 10 : 6), 6, legA ? 10 : 6);
    ctx.fillRect(dino.x + 19, dino.y + dino.h - (legA ? 6 : 10), 6, legA ? 6 : 10);
  }

  function loop() {
    if (running && !gameOver) step();
    draw();
    rafId = requestAnimationFrame(loop);
  }

  function startGame() {
    dino = { x: 64, y: GROUND_Y - 44, w: 34, h: 44, vy: 0, ducking: false, onGround: true };
    obstacles = [];
    score = 0;
    lastMilestone = 0;
    speed = 6.0;
    spawnCd = 45;
    frame = 0;
    gameOver = false;
    running = true;
    overlayEl.classList.remove("show");
    valScoreEl.textContent = "00000";
    valSpeedEl.textContent = "1.0x";
    saveBest(0);
    if (!rafId) rafId = requestAnimationFrame(loop);
  }

  window.addEventListener("keydown", (e) => {
    if (e.key === " " || e.key === "ArrowUp" || e.key === "w" || e.key === "W") {
      e.preventDefault();
      jump();
    } else if (e.key === "ArrowDown" || e.key === "s" || e.key === "S") {
      e.preventDefault();
      setDuck(true);
    }
  });
  window.addEventListener("keyup", (e) => {
    if (e.key === "ArrowDown" || e.key === "s" || e.key === "S") setDuck(false);
  });

  canvas.addEventListener("pointerdown", (e) => {
    e.preventDefault();
    jump();
  });
  document.getElementById("btnJump").addEventListener("pointerdown", (e) => { e.preventDefault(); jump(); });
  const btnDuckEl = document.getElementById("btnDuck");
  btnDuckEl.addEventListener("pointerdown", (e) => { e.preventDefault(); setDuck(true); });
  btnDuckEl.addEventListener("pointerup", () => setDuck(false));
  btnDuckEl.addEventListener("pointercancel", () => setDuck(false));
  btnDuckEl.addEventListener("pointerleave", () => setDuck(false));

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

  btnStartEl.addEventListener("click", startGame);
  document.getElementById("btnRestart").addEventListener("click", startGame);

  // 按鈕與勾選盒點擊後自動釋放焦點，避免 Space 跳躍誤觸重開或音效開關
  document.addEventListener("click", (e) => {
    const el = e.target && e.target.closest ? e.target.closest("button, input, select") : null;
    if (el && el.blur) el.blur();
  });

  setTouchMode(detectTouchDevice(), "auto");
  saveBest(0);
  draw();
})();
</script>
</body>
</html>
"""
