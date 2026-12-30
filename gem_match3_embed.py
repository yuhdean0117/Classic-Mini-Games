"""璀璨寶石三消（Match-3）— 自包含 HTML5/CSS/JS 前端元件產生器（供 Streamlit st.iframe 載入）。

特色：
- 零外部 CDN 與音檔依賴：7 種色弱友善立體切面 SVG 寶石、Web Audio API 遞升音階連消音效。
- 雙操控支援：桌機滑鼠拖曳／點選交換、手機手指四方向滑動（Swipe）／輕點交換，自動防頁面誤捲動。
- 三種遊玩模式：經典闖關（等級目標遞增）、60 秒極速挑戰（連消加秒）、禪意無限紓壓。
- 特殊威力寶石：4 連消「⚡ 3×3 爆裂寶石」、L/T 型「🌩️ 十字閃電寶石」、5 連消「🌈 彩虹魔方（全盤同色消除）」。
- 智慧提示（閒置自動微光提示＋手動提示鍵）、無解死局自動洗牌、瀏覽器 localStorage 最高分與最大連擊紀錄。
"""

from __future__ import annotations


def build_gem_match3_iframe_html() -> str:
    """回傳自包含、無外部依賴的璀璨寶石三消完整 HTML 字串。"""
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

  .arcade-shell {
    width: min(100%, 540px);
    background: linear-gradient(160deg, #1e1b4b 0%, #0f172a 55%, #172554 100%);
    border: 2px solid #4f46e5;
    border-radius: 16px;
    padding: 12px;
    color: #f8fafc;
    box-shadow: 0 12px 32px rgba(15, 23, 42, 0.42), inset 0 1px 0 rgba(255,255,255,0.14);
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  /* 頂部模式列 */
  .top-bar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }
  .mode-group {
    display: flex;
    flex-wrap: wrap;
    gap: 5px;
  }
  .mode-btn {
    background: rgba(255, 255, 255, 0.08);
    color: #cbd5e1;
    border: 1px solid rgba(148, 163, 184, 0.35);
    border-radius: 8px;
    padding: 5px 10px;
    font-size: 12.5px;
    font-weight: 700;
    cursor: pointer;
    font-family: inherit;
    transition: all 0.15s ease;
    touch-action: manipulation;
  }
  .mode-btn:hover { background: rgba(255, 255, 255, 0.16); color: #ffffff; }
  .mode-btn.active {
    background: linear-gradient(135deg, #6366f1, #ec4899);
    color: #ffffff;
    border-color: rgba(255, 255, 255, 0.5);
    box-shadow: 0 2px 10px rgba(236, 72, 153, 0.4);
  }
  .sound-toggle {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-size: 12.5px;
    color: #e2e8f0;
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
  .arcade-shell.touch-ui .ctrl-btn {
    min-height: 40px;
    padding: 8px 14px;
    font-size: 13.5px;
  }

  /* 儀表板分數列 */
  .hud-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
  }
  .hud-card {
    background: rgba(15, 23, 42, 0.72);
    border: 1px solid rgba(99, 102, 241, 0.38);
    border-radius: 10px;
    padding: 6px 10px;
    text-align: center;
  }
  .hud-label {
    font-size: 11px;
    color: #94a3b8;
    letter-spacing: 0.5px;
  }
  .hud-val {
    font-size: 20px;
    font-weight: 900;
    color: #fde047;
    font-variant-numeric: tabular-nums;
    line-height: 1.25;
  }
  .hud-val.accent-cyan { color: #38bdf8; }
  .hud-val.accent-pink { color: #f472b6; }
  .hud-val.danger { color: #fb7185; animation: pulseWarn 0.6s infinite alternate; }

  @keyframes pulseWarn {
    from { transform: scale(1); }
    to { transform: scale(1.09); }
  }

  /* 關卡／時間進度條 */
  .progress-wrap {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 11.5px;
    color: #cbd5e1;
  }
  .progress-track {
    flex: 1;
    height: 9px;
    background: rgba(15, 23, 42, 0.85);
    border-radius: 999px;
    overflow: hidden;
    border: 1px solid rgba(148, 163, 184, 0.3);
  }
  .progress-fill {
    height: 100%;
    width: 0%;
    background: linear-gradient(90deg, #38bdf8, #818cf8, #f472b6);
    border-radius: 999px;
    transition: width 0.28s ease;
  }

  /* 8x8 寶石棋盤舞台 */
  .stage-wrap {
    position: relative;
    margin: 0 auto;
    width: fit-content;
    padding: 8px;
    border-radius: 14px;
    background: radial-gradient(circle at 50% 30%, #1e293b 0%, #090d1f 100%);
    border: 2px solid rgba(129, 140, 248, 0.45);
    box-shadow: inset 0 4px 16px rgba(0, 0, 0, 0.65);
  }
  .board {
    --cell: min(54px, calc((100vw - 66px) / 8));
    position: relative;
    width: calc(var(--cell) * 8);
    height: calc(var(--cell) * 8);
    touch-action: none;
  }
  .bg-grid {
    position: absolute;
    inset: 0;
    display: grid;
    grid-template-columns: repeat(8, 1fr);
    grid-template-rows: repeat(8, 1fr);
    border-radius: 8px;
    overflow: hidden;
  }
  .bg-tile {
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(148, 163, 184, 0.08);
  }
  .bg-tile.alt {
    background: rgba(99, 102, 241, 0.07);
  }

  .gems-layer {
    position: absolute;
    inset: 0;
  }
  .gem {
    position: absolute;
    width: var(--cell);
    height: var(--cell);
    padding: 4px;
    cursor: pointer;
    transition: transform 0.19s cubic-bezier(0.22, 0.88, 0.36, 1), opacity 0.18s ease;
    will-change: transform, opacity;
    display: flex;
    align-items: center;
    justify-content: center;
    touch-action: none;
  }
  .gem svg {
    width: 100%;
    height: 100%;
    filter: drop-shadow(0 3px 4px rgba(0, 0, 0, 0.55));
    transition: transform 0.14s ease, filter 0.14s ease;
  }
  .gem.selected svg {
    transform: scale(1.13);
    filter: drop-shadow(0 0 10px rgba(253, 224, 71, 0.95));
  }
  .gem.selected::after {
    content: "";
    position: absolute;
    inset: 2px;
    border-radius: 10px;
    border: 2.5px solid #fde047;
    box-shadow: 0 0 12px rgba(253, 224, 71, 0.75);
    pointer-events: none;
  }
  .gem.hint::after {
    content: "";
    position: absolute;
    inset: 3px;
    border-radius: 10px;
    border: 2.5px dashed #38bdf8;
    animation: hintPulse 0.8s ease-in-out infinite;
    pointer-events: none;
  }
  @keyframes hintPulse {
    0%, 100% { transform: scale(0.94); opacity: 0.5; }
    50% { transform: scale(1.04); opacity: 1; }
  }
  .gem.clearing {
    opacity: 0;
    pointer-events: none;
  }
  .gem.clearing svg {
    transform: scale(1.38) rotate(14deg);
  }

  /* 特殊威力寶石光環徽記 */
  .gem.sp-bomb::before {
    content: "⚡";
    position: absolute;
    font-size: 15px;
    z-index: 3;
    text-shadow: 0 0 6px #000, 0 0 10px #fb923c;
    animation: floatBadge 0.85s ease-in-out infinite alternate;
    pointer-events: none;
  }
  .gem.sp-cross::before {
    content: "✚";
    position: absolute;
    font-size: 17px;
    font-weight: 900;
    color: #ffffff;
    z-index: 3;
    text-shadow: 0 0 8px #38bdf8, 0 0 14px #0284c7;
    animation: floatBadge 0.85s ease-in-out infinite alternate;
    pointer-events: none;
  }
  .gem.sp-bomb svg {
    filter: drop-shadow(0 0 8px rgba(251, 146, 60, 0.95));
  }
  .gem.sp-cross svg {
    filter: drop-shadow(0 0 9px rgba(56, 189, 248, 0.95));
  }
  .gem.sp-rainbow svg {
    animation: spinSlow 4s linear infinite;
    filter: drop-shadow(0 0 10px rgba(244, 114, 182, 0.95));
  }
  @keyframes floatBadge {
    from { transform: scale(0.92); }
    to { transform: scale(1.16); }
  }
  @keyframes spinSlow {
    from { transform: rotate(0deg); }
    to { transform: rotate(360deg); }
  }

  /* 飄字得分與特效層 */
  .fx-layer {
    position: absolute;
    inset: 0;
    pointer-events: none;
    overflow: hidden;
  }
  .float-txt {
    position: absolute;
    font-weight: 900;
    font-size: 16px;
    color: #fef08a;
    text-shadow: 0 2px 6px rgba(0, 0, 0, 0.85);
    transform: translate(-50%, -50%);
    animation: floatUp 0.78s ease-out forwards;
    white-space: nowrap;
  }
  .float-txt.combo {
    font-size: 19px;
    color: #f472b6;
  }
  @keyframes floatUp {
    0% { opacity: 1; transform: translate(-50%, -30%) scale(0.85); }
    30% { opacity: 1; transform: translate(-50%, -85%) scale(1.12); }
    100% { opacity: 0; transform: translate(-50%, -175%) scale(1); }
  }
  .spark {
    position: absolute;
    width: 7px;
    height: 7px;
    border-radius: 50%;
    animation: sparkFly 0.45s ease-out forwards;
  }
  @keyframes sparkFly {
    0% { opacity: 1; transform: translate(0, 0) scale(1); }
    100% { opacity: 0; transform: translate(var(--dx), var(--dy)) scale(0.15); }
  }

  /* 遊戲結束覆蓋層 */
  .overlay {
    position: absolute;
    inset: 0;
    border-radius: 12px;
    background: rgba(15, 23, 42, 0.86);
    backdrop-filter: blur(4px);
    display: none;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 10px;
    text-align: center;
    padding: 18px;
    z-index: 20;
  }
  .overlay.show { display: flex; }
  .overlay h2 { margin: 0; font-size: 24px; color: #fde047; }
  .overlay p { margin: 0; font-size: 14px; color: #e2e8f0; line-height: 1.5; }
  .primary-btn {
    background: linear-gradient(135deg, #6366f1, #ec4899);
    color: #ffffff;
    border: none;
    border-radius: 10px;
    padding: 9px 20px;
    font-size: 14px;
    font-weight: 800;
    cursor: pointer;
    font-family: inherit;
    box-shadow: 0 4px 14px rgba(236, 72, 153, 0.4);
    touch-action: manipulation;
  }
  .primary-btn:hover { filter: brightness(1.08); }

  /* 底部功能按鈕與最高紀錄列 */
  .action-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }
  .ctrl-btns {
    display: flex;
    gap: 6px;
    flex-wrap: wrap;
  }
  .ctrl-btn {
    background: rgba(255, 255, 255, 0.1);
    color: #f8fafc;
    border: 1px solid rgba(148, 163, 184, 0.35);
    border-radius: 8px;
    padding: 6px 11px;
    font-size: 12.5px;
    font-weight: 700;
    cursor: pointer;
    font-family: inherit;
    touch-action: manipulation;
  }
  .ctrl-btn:hover { background: rgba(255, 255, 255, 0.2); }
  .status-line {
    font-size: 12px;
    color: #cbd5e1;
    background: rgba(15, 23, 42, 0.6);
    border: 1px solid rgba(99, 102, 241, 0.28);
    border-radius: 8px;
    padding: 6px 10px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
  }
  .clear-rec-btn {
    background: transparent;
    border: 1px solid rgba(148, 163, 184, 0.4);
    color: #94a3b8;
    border-radius: 5px;
    font-size: 11px;
    padding: 2px 6px;
    cursor: pointer;
  }
  .clear-rec-btn:hover { color: #ffffff; border-color: #cbd5e1; }
</style>
</head>
<body>
<!-- 共用 SVG 漸層定義（避免多顆寶石重複 ID 導致消除時短暫失色） -->
<svg width="0" height="0" style="position:absolute;pointer-events:none;" aria-hidden="true">
  <defs>
    <linearGradient id="g0" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#ff8fa3"/><stop offset="45%" stop-color="#ef4444"/><stop offset="100%" stop-color="#991b1b"/></linearGradient>
    <linearGradient id="g1" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#93c5fd"/><stop offset="50%" stop-color="#2563eb"/><stop offset="100%" stop-color="#1e3a8a"/></linearGradient>
    <linearGradient id="g2" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#86efac"/><stop offset="50%" stop-color="#16a34a"/><stop offset="100%" stop-color="#14532d"/></linearGradient>
    <linearGradient id="g3" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#fef08a"/><stop offset="50%" stop-color="#eab308"/><stop offset="100%" stop-color="#a16207"/></linearGradient>
    <radialGradient id="g4" cx="35%" cy="30%" r="70%"><stop offset="0%" stop-color="#e9d5ff"/><stop offset="45%" stop-color="#9333ea"/><stop offset="100%" stop-color="#4c1d95"/></radialGradient>
    <linearGradient id="g5" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#fed7aa"/><stop offset="50%" stop-color="#ea580c"/><stop offset="100%" stop-color="#7c2d12"/></linearGradient>
    <radialGradient id="g6" cx="35%" cy="30%" r="70%"><stop offset="0%" stop-color="#ffffff"/><stop offset="50%" stop-color="#7dd3fc"/><stop offset="100%" stop-color="#0369a1"/></radialGradient>
    <linearGradient id="grb" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#ff4d6d"/><stop offset="25%" stop-color="#fde047"/><stop offset="50%" stop-color="#4ade80"/><stop offset="75%" stop-color="#38bdf8"/><stop offset="100%" stop-color="#c084fc"/></linearGradient>
  </defs>
</svg>
<div class="arcade-shell" id="arcadeShell">
  <div class="top-bar">
    <div class="mode-group">
      <button class="mode-btn active" data-mode="classic">🏆 經典闖關</button>
      <button class="mode-btn" data-mode="timed">⏱️ 60秒極速</button>
      <button class="mode-btn" data-mode="zen">🧘 禪意無限</button>
    </div>
    <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
      <label class="sound-toggle">
        <input type="checkbox" id="chkSound" checked /> 🔊 音效
      </label>
      <label class="sound-toggle" title="手機／平板會自動啟用，桌機亦可手動切換預覽">
        <input type="checkbox" id="chkTouchMode" /> 📱 手機模式
      </label>
      <span class="mode-badge" id="modeBadge" title="點擊恢復自動偵測裝置">自動：滑鼠</span>
    </div>
  </div>

  <div class="hud-grid">
    <div class="hud-card">
      <div class="hud-label">目前分數</div>
      <div class="hud-val" id="valScore">0</div>
    </div>
    <div class="hud-card">
      <div class="hud-label" id="lblMid">目前關卡</div>
      <div class="hud-val accent-cyan" id="valMid">Lv.1</div>
    </div>
    <div class="hud-card">
      <div class="hud-label">最高連擊</div>
      <div class="hud-val accent-pink" id="valCombo">x1</div>
    </div>
  </div>

  <div class="progress-wrap">
    <span id="progressLabel">升級目標：0 / 1,200</span>
    <div class="progress-track">
      <div class="progress-fill" id="progressFill"></div>
    </div>
  </div>

  <div class="stage-wrap">
    <div class="board" id="board">
      <div class="bg-grid" id="bgGrid"></div>
      <div class="gems-layer" id="gemsLayer"></div>
      <div class="fx-layer" id="fxLayer"></div>
      <div class="overlay" id="overlay">
        <h2 id="ovTitle">⏱️ 時間到！</h2>
        <p id="ovDesc"></p>
        <button class="primary-btn" id="btnOvRestart">再玩一局</button>
      </div>
    </div>
  </div>

  <div class="action-row">
    <div class="ctrl-btns">
      <button class="ctrl-btn" id="btnHint">💡 提示</button>
      <button class="ctrl-btn" id="btnShuffle">🔀 重新洗牌</button>
      <button class="ctrl-btn" id="btnRestart">🔄 重開本局</button>
    </div>
    <span style="font-size:11.5px; color:#94a3b8;" id="tipText">拖曳滑動或點選相鄰寶石交換｜4消⚡炸彈・5消🌈魔方</span>
  </div>

  <div class="status-line">
    <span id="bestBanner">🏆 最高分：經典 0｜60秒 0｜最大連擊 x1</span>
    <button class="clear-rec-btn" id="btnClearRec">清除紀錄</button>
  </div>
</div>

<script>
(() => {
  const N = 8;
  const STORAGE_KEY = "gem_match3_records_v1";
  const SOUND_KEY = "gem_match3_sound_v1";

  // 7 種色弱友善（顏色＋幾何形狀皆不同）立體切面寶石 SVG
  const GEM_COLORS = ["#ef4444", "#3b82f6", "#22c55e", "#eab308", "#a855f7", "#f97316", "#e0f2fe"];
  const GEM_SVGS = [
    // 0: 紅寶石（八角切面）
    `<svg viewBox="0 0 64 64"><polygon points="20,6 44,6 58,20 58,44 44,58 20,58 6,44 6,20" fill="url(#g0)" stroke="#fecdd3" stroke-width="2"/><polygon points="24,16 40,16 48,24 48,40 40,48 24,48 16,40 16,24" fill="rgba(255,255,255,0.22)"/><polygon points="20,6 44,6 40,16 24,16" fill="rgba(255,255,255,0.45)"/></svg>`,
    // 1: 藍寶石（祖母綠圓角方形）
    `<svg viewBox="0 0 64 64"><rect x="8" y="8" width="48" height="48" rx="9" fill="url(#g1)" stroke="#bfdbfe" stroke-width="2"/><rect x="17" y="17" width="30" height="30" rx="5" fill="rgba(255,255,255,0.2)"/><polygon points="10,10 54,10 46,18 18,18" fill="rgba(255,255,255,0.42)"/></svg>`,
    // 2: 祖母綠（六角長晶）
    `<svg viewBox="0 0 64 64"><polygon points="32,5 54,18 54,46 32,59 10,46 10,18" fill="url(#g2)" stroke="#bbf7d0" stroke-width="2"/><polygon points="32,15 44,23 44,41 32,49 20,41 20,23" fill="rgba(255,255,255,0.22)"/><polygon points="32,5 54,18 44,23 32,15 20,23 10,18" fill="rgba(255,255,255,0.36)"/></svg>`,
    // 3: 黃水晶（菱形尖鑽）
    `<svg viewBox="0 0 64 64"><polygon points="32,4 59,32 32,60 5,32" fill="url(#g3)" stroke="#fef9c3" stroke-width="2"/><polygon points="32,16 47,32 32,48 17,32" fill="rgba(255,255,255,0.26)"/><polygon points="32,4 47,32 32,16 17,32" fill="rgba(255,255,255,0.38)"/></svg>`,
    // 4: 紫水晶（圓形明亮切面）
    `<svg viewBox="0 0 64 64"><circle cx="32" cy="32" r="25" fill="url(#g4)" stroke="#e9d5ff" stroke-width="2"/><polygon points="32,12 46,24 42,44 22,44 18,24" fill="rgba(255,255,255,0.2)"/><ellipse cx="24" cy="21" rx="8" ry="4" transform="rotate(-25 24 21)" fill="rgba(255,255,255,0.45)"/></svg>`,
    // 5: 琥珀石（盾形三角切面）
    `<svg viewBox="0 0 64 64"><polygon points="32,6 57,51 32,58 7,51" fill="url(#g5)" stroke="#ffedd5" stroke-width="2"/><polygon points="32,18 46,45 32,49 18,45" fill="rgba(255,255,255,0.22)"/><polygon points="32,6 46,45 32,18" fill="rgba(255,255,255,0.32)"/></svg>`,
    // 6: 冰晶鑽（星芒切面，高難度登場）
    `<svg viewBox="0 0 64 64"><polygon points="32,4 40,22 59,24 45,37 49,56 32,47 15,56 19,37 5,24 24,22" fill="url(#g6)" stroke="#ffffff" stroke-width="1.8"/><circle cx="32" cy="32" r="9" fill="rgba(255,255,255,0.45)"/></svg>`,
  ];
  const RAINBOW_SVG = `<svg viewBox="0 0 64 64"><polygon points="32,3 41,20 60,23 46,36 50,55 32,46 14,55 18,36 4,23 23,20" fill="url(#grb)" stroke="#ffffff" stroke-width="2.2"/><circle cx="32" cy="32" r="10" fill="#ffffff" opacity="0.85"/></svg>`;

  // 遊戲狀態
  let mode = "classic"; // "classic" | "timed" | "zen"
  let grid = [];        // grid[r][c] = { id, color, special: null|"bomb"|"cross"|"rainbow", el }
  let nextGemId = 1;
  let numColors = 6;
  let score = 0;
  let level = 1;
  let levelTarget = 1200;
  let timeLeft = 60;
  let timerHandle = null;
  let maxCombo = 1;
  let busy = false;
  let gameEnded = false;
  let selected = null;  // { r, c }
  let hintPair = [];
  let idleHintTimer = null;
  let dragState = null;

  const arcadeShellEl = document.getElementById("arcadeShell");
  const boardEl = document.getElementById("board");
  const bgGridEl = document.getElementById("bgGrid");
  const gemsLayerEl = document.getElementById("gemsLayer");
  const fxLayerEl = document.getElementById("fxLayer");
  const valScoreEl = document.getElementById("valScore");
  const lblMidEl = document.getElementById("lblMid");
  const valMidEl = document.getElementById("valMid");
  const valComboEl = document.getElementById("valCombo");
  const progressLabelEl = document.getElementById("progressLabel");
  const progressFillEl = document.getElementById("progressFill");
  const overlayEl = document.getElementById("overlay");
  const ovTitleEl = document.getElementById("ovTitle");
  const ovDescEl = document.getElementById("ovDesc");
  const bestBannerEl = document.getElementById("bestBanner");
  const chkSoundEl = document.getElementById("chkSound");
  const chkTouchModeEl = document.getElementById("chkTouchMode");
  const modeBadgeEl = document.getElementById("modeBadge");
  const tipTextEl = document.getElementById("tipText");

  // 手機模式自動偵測與動態切換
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
    arcadeShellEl.classList.toggle("touch-ui", touchMode);
    modeBadgeEl.classList.toggle("touch", touchMode);
    modeBadgeEl.textContent = `${source === "auto" ? "自動" : "手動"}：${touchMode ? "手機" : "桌機"}`;
    tipTextEl.textContent = touchMode
      ? "📱 手機模式：手指四方向輕滑交換｜或輕點兩顆相鄰寶石（附震動回饋）"
      : "🖱️ 滑鼠拖曳或點選相鄰寶石交換｜4消⚡炸彈・5消🌈魔方";
  }
  function haptic(pattern) {
    if (touchMode && navigator.vibrate) {
      try { navigator.vibrate(pattern); } catch {}
    }
  }

  // 建立 8x8 棋盤底格
  for (let r = 0; r < N; r++) {
    for (let c = 0; c < N; c++) {
      const tile = document.createElement("div");
      tile.className = "bg-tile" + ((r + c) % 2 === 1 ? " alt" : "");
      bgGridEl.appendChild(tile);
    }
  }

  // =========================================================================
  // Web Audio API 水晶連消音效引擎
  // =========================================================================
  let audioCtx = null;
  try {
    if (localStorage.getItem(SOUND_KEY) === "0") chkSoundEl.checked = false;
  } catch {}
  chkSoundEl.addEventListener("change", () => {
    try { localStorage.setItem(SOUND_KEY, chkSoundEl.checked ? "1" : "0"); } catch {}
    if (chkSoundEl.checked) playTone(784, 0.08, "sine", 0.12);
  });

  function getCtx() {
    if (!chkSoundEl.checked) return null;
    try {
      const Ctx = window.AudioContext || window.webkitAudioContext;
      if (!Ctx) return null;
      if (!audioCtx) audioCtx = new Ctx();
      if (audioCtx.state === "suspended") audioCtx.resume();
      return audioCtx;
    } catch { return null; }
  }
  function playTone(freq, dur, type = "sine", peak = 0.13, delay = 0, endFreq = null) {
    const ctx = getCtx();
    if (!ctx) return;
    try {
      const t0 = ctx.currentTime + delay;
      const osc = ctx.createOscillator();
      const g = ctx.createGain();
      osc.type = type;
      osc.frequency.setValueAtTime(freq, t0);
      if (endFreq !== null) osc.frequency.exponentialRampToValueAtTime(Math.max(40, endFreq), t0 + dur);
      g.gain.setValueAtTime(0.0001, t0);
      g.gain.linearRampToValueAtTime(peak, t0 + 0.01);
      g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
      osc.connect(g);
      g.connect(ctx.destination);
      osc.start(t0);
      osc.stop(t0 + dur + 0.02);
    } catch {}
  }
  function playSwapSfx() { playTone(380, 0.06, "triangle", 0.09, 0, 560); }
  function playBadSwapSfx() { playTone(210, 0.09, "sawtooth", 0.08, 0, 140); }
  function playMatchSfx(combo, bigSpecial) {
    const scale = [523.25, 587.33, 659.25, 698.46, 783.99, 880.0, 987.77, 1046.5, 1174.66];
    const base = scale[Math.min(combo - 1, scale.length - 1)];
    playTone(base, 0.16, "sine", 0.14, 0, base * 1.25);
    playTone(base * 1.5, 0.14, "triangle", 0.08, 0.04);
    if (bigSpecial) {
      playTone(150, 0.28, "sawtooth", 0.15, 0, 55);
      playTone(base * 2, 0.22, "sine", 0.12, 0.05);
    }
  }
  function playLevelUpSfx() {
    [523.25, 659.25, 783.99, 1046.5].forEach((f, i) => playTone(f, 0.18, "triangle", 0.14, i * 0.075));
  }

  // =========================================================================
  // 本機紀錄存取
  // =========================================================================
  function loadRecords() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      return raw ? JSON.parse(raw) : { classic: 0, timed: 0, maxCombo: 1 };
    } catch { return { classic: 0, timed: 0, maxCombo: 1 }; }
  }
  function saveRecords() {
    const rec = loadRecords();
    let changed = false;
    if (mode === "classic" && score > (rec.classic || 0)) { rec.classic = score; changed = true; }
    if (mode === "timed" && score > (rec.timed || 0)) { rec.timed = score; changed = true; }
    if (maxCombo > (rec.maxCombo || 1)) { rec.maxCombo = maxCombo; changed = true; }
    if (changed) {
      try { localStorage.setItem(STORAGE_KEY, JSON.stringify(rec)); } catch {}
    }
    renderRecords();
  }
  function renderRecords() {
    const rec = loadRecords();
    bestBannerEl.textContent =
      `🏆 最高分：經典 ${(rec.classic || 0).toLocaleString()}｜60秒 ${(rec.timed || 0).toLocaleString()}｜最大連擊 x${rec.maxCombo || 1}`;
  }

  // =========================================================================
  // 座標、DOM 與視覺特效
  // =========================================================================
  const sleep = (ms) => new Promise((res) => setTimeout(res, ms));
  function cellPx() { return boardEl.clientWidth / N; }

  function setGemPos(gem, r, c, instant = false) {
    if (!gem || !gem.el) return;
    if (instant) {
      gem.el.style.transition = "none";
      gem.el.style.transform = `translate3d(${c * 100}%, ${r * 100}%, 0)`;
      gem.el.offsetHeight; // force reflow
      gem.el.style.transition = "";
    } else {
      gem.el.style.transform = `translate3d(${c * 100}%, ${r * 100}%, 0)`;
    }
  }

  function applyGemVisual(gem) {
    gem.el.className = "gem";
    if (gem.special === "rainbow") {
      gem.el.classList.add("sp-rainbow");
      gem.el.innerHTML = RAINBOW_SVG;
    } else {
      if (gem.special === "bomb") gem.el.classList.add("sp-bomb");
      if (gem.special === "cross") gem.el.classList.add("sp-cross");
      gem.el.innerHTML = GEM_SVGS[gem.color];
    }
  }

  function createGem(r, c, color, special = null, spawnRow = r) {
    const el = document.createElement("div");
    el.className = "gem";
    const gem = { id: nextGemId++, color, special, el };
    applyGemVisual(gem);
    gemsLayerEl.appendChild(el);
    setGemPos(gem, spawnRow, c, true);
    if (spawnRow !== r) {
      requestAnimationFrame(() => setGemPos(gem, r, c, false));
    }
    return gem;
  }

  function spawnFloatText(r, c, text, isCombo = false) {
    const px = cellPx();
    const div = document.createElement("div");
    div.className = "float-txt" + (isCombo ? " combo" : "");
    div.textContent = text;
    div.style.left = `${(c + 0.5) * px}px`;
    div.style.top = `${(r + 0.5) * px}px`;
    fxLayerEl.appendChild(div);
    setTimeout(() => div.remove(), 820);
  }

  function spawnSparks(r, c, colorIdx) {
    const px = cellPx();
    const cx = (c + 0.5) * px;
    const cy = (r + 0.5) * px;
    const col = colorIdx >= 0 ? GEM_COLORS[colorIdx] : "#fde047";
    for (let i = 0; i < 6; i++) {
      const ang = (Math.PI * 2 * i) / 6 + Math.random() * 0.4;
      const dist = 16 + Math.random() * 20;
      const sp = document.createElement("div");
      sp.className = "spark";
      sp.style.left = `${cx}px`;
      sp.style.top = `${cy}px`;
      sp.style.background = col;
      sp.style.setProperty("--dx", `${Math.cos(ang) * dist}px`);
      sp.style.setProperty("--dy", `${Math.sin(ang) * dist}px`);
      fxLayerEl.appendChild(sp);
      setTimeout(() => sp.remove(), 480);
    }
  }

  function clearSelection() {
    if (selected && grid[selected.r] && grid[selected.r][selected.c]) {
      grid[selected.r][selected.c].el.classList.remove("selected");
    }
    selected = null;
  }
  function clearHint() {
    for (const [r, c] of hintPair) {
      if (grid[r] && grid[r][c]) grid[r][c].el.classList.remove("hint");
    }
    hintPair = [];
  }
  function resetIdleHintTimer() {
    if (idleHintTimer !== null) clearTimeout(idleHintTimer);
    if (gameEnded) return;
    idleHintTimer = setTimeout(() => {
      if (!busy && !gameEnded) showHint(false);
    }, 6000);
  }

  function updateHud() {
    valScoreEl.textContent = score.toLocaleString();
    valComboEl.textContent = `x${maxCombo}`;

    if (mode === "classic") {
      lblMidEl.textContent = "目前關卡";
      valMidEl.className = "hud-val accent-cyan";
      valMidEl.textContent = `Lv.${level}`;
      const prevBase = level === 1 ? 0 : Math.floor(1200 * (level - 1) * (1 + (level - 2) * 0.18));
      const span = Math.max(1, levelTarget - prevBase);
      const pct = Math.max(0, Math.min(100, ((score - prevBase) / span) * 100));
      progressLabelEl.textContent = `升級目標：${score.toLocaleString()} / ${levelTarget.toLocaleString()}`;
      progressFillEl.style.width = `${pct}%`;
    } else if (mode === "timed") {
      lblMidEl.textContent = "剩餘秒數";
      valMidEl.className = "hud-val " + (timeLeft <= 10 ? "danger" : "accent-cyan");
      valMidEl.textContent = `${timeLeft}s`;
      progressLabelEl.textContent = `倒數計時：${timeLeft} 秒（4/5 連消額外加秒！）`;
      progressFillEl.style.width = `${Math.max(0, Math.min(100, (timeLeft / 60) * 100))}%`;
    } else {
      lblMidEl.textContent = "遊玩模式";
      valMidEl.className = "hud-val accent-cyan";
      valMidEl.textContent = "無限";
      progressLabelEl.textContent = `禪意紓壓模式・享受無限連消（6 色爽玩）`;
      progressFillEl.style.width = "100%";
    }
  }

  // =========================================================================
  // 三消核心演算法（偵測連線、特殊寶石生成、連鎖引爆、找可行步數）
  // =========================================================================
  function findMatchGroups() {
    const hRuns = [];
    const vRuns = [];
    for (let r = 0; r < N; r++) {
      let c = 0;
      while (c < N) {
        const g = grid[r][c];
        if (!g || g.special === "rainbow") { c++; continue; }
        let end = c + 1;
        while (end < N && grid[r][end] && grid[r][end].special !== "rainbow" && grid[r][end].color === g.color) {
          end++;
        }
        if (end - c >= 3) {
          const cells = [];
          for (let k = c; k < end; k++) cells.push([r, k]);
          hRuns.push({ color: g.color, cells, dir: "h" });
        }
        c = end;
      }
    }
    for (let c = 0; c < N; c++) {
      let r = 0;
      while (r < N) {
        const g = grid[r][c];
        if (!g || g.special === "rainbow") { r++; continue; }
        let end = r + 1;
        while (end < N && grid[end][c] && grid[end][c].special !== "rainbow" && grid[end][c].color === g.color) {
          end++;
        }
        if (end - r >= 3) {
          const cells = [];
          for (let k = r; k < end; k++) cells.push([k, c]);
          vRuns.push({ color: g.color, cells, dir: "v" });
        }
        r = end;
      }
    }

    // 合併同色且交錯的橫／直連線（判定 L/T 型 5+ 消）
    const allRuns = [...hRuns, ...vRuns];
    const used = Array(allRuns.length).fill(false);
    const groups = [];
    const key = (r, c) => `${r},${c}`;

    for (let i = 0; i < allRuns.length; i++) {
      if (used[i]) continue;
      used[i] = true;
      const color = allRuns[i].color;
      const cellMap = new Map();
      let hasH = allRuns[i].dir === "h";
      let hasV = allRuns[i].dir === "v";
      let maxLine = allRuns[i].cells.length;
      for (const [r, c] of allRuns[i].cells) cellMap.set(key(r, c), [r, c]);

      let merged = true;
      while (merged) {
        merged = false;
        for (let j = 0; j < allRuns.length; j++) {
          if (used[j] || allRuns[j].color !== color) continue;
          const overlaps = allRuns[j].cells.some(([r, c]) => cellMap.has(key(r, c)));
          if (overlaps) {
            used[j] = true;
            merged = true;
            if (allRuns[j].dir === "h") hasH = true;
            if (allRuns[j].dir === "v") hasV = true;
            maxLine = Math.max(maxLine, allRuns[j].cells.length);
            for (const [r, c] of allRuns[j].cells) cellMap.set(key(r, c), [r, c]);
          }
        }
      }

      let spawnSpecial = null;
      if (maxLine >= 5) spawnSpecial = "rainbow";
      else if (hasH && hasV) spawnSpecial = "cross";
      else if (maxLine === 4) spawnSpecial = "bomb";

      groups.push({ color, cells: Array.from(cellMap.values()), spawnSpecial });
    }
    return groups;
  }

  function findFirstValidMove() {
    for (let r = 0; r < N; r++) {
      for (let c = 0; c < N; c++) {
        const g1 = grid[r][c];
        if (!g1) continue;
        const dirs = [[0, 1], [1, 0]];
        for (const [dr, dc] of dirs) {
          const nr = r + dr, nc = c + dc;
          if (nr >= N || nc >= N) continue;
          const g2 = grid[nr][nc];
          if (!g2) continue;
          if (g1.special === "rainbow" || g2.special === "rainbow") {
            return [[r, c], [nr, nc]];
          }
          if (g1.color === g2.color) continue;
          grid[r][c] = g2;
          grid[nr][nc] = g1;
          const ok = findMatchGroups().length > 0;
          grid[r][c] = g1;
          grid[nr][nc] = g2;
          if (ok) return [[r, c], [nr, nc]];
        }
      }
    }
    return null;
  }

  function showHint(playBeep = true) {
    clearHint();
    const move = findFirstValidMove();
    if (!move) return;
    hintPair = move;
    for (const [r, c] of hintPair) {
      if (grid[r][c]) grid[r][c].el.classList.add("hint");
    }
    if (playBeep) playTone(880, 0.08, "sine", 0.08);
  }

  function fillFreshBoard() {
    gemsLayerEl.innerHTML = "";
    grid = Array.from({ length: N }, () => Array(N).fill(null));
    let attempts = 0;
    do {
      gemsLayerEl.innerHTML = "";
      for (let r = 0; r < N; r++) {
        for (let c = 0; c < N; c++) {
          let col;
          let guard = 0;
          do {
            col = Math.floor(Math.random() * numColors);
            guard++;
          } while (
            guard < 25 &&
            ((c >= 2 && grid[r][c - 1].color === col && grid[r][c - 2].color === col) ||
             (r >= 2 && grid[r - 1][c].color === col && grid[r - 2][c].color === col))
          );
          grid[r][c] = createGem(r, c, col, null, r);
        }
      }
      attempts++;
    } while (!findFirstValidMove() && attempts < 15);
  }

  async function shuffleBoard(announce = true) {
    if (busy || gameEnded) return;
    busy = true;
    clearSelection();
    clearHint();
    if (announce) spawnFloatText(3.5, 3.5, "🔀 重新洗牌！", true);
    playTone(440, 0.09, "triangle", 0.1, 0, 660);

    const flat = [];
    for (let r = 0; r < N; r++) for (let c = 0; c < N; c++) flat.push(grid[r][c]);
    let tries = 0;
    do {
      for (let i = flat.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [flat[i], flat[j]] = [flat[j], flat[i]];
      }
      for (let r = 0; r < N; r++) {
        for (let c = 0; c < N; c++) {
          grid[r][c] = flat[r * N + c];
        }
      }
      tries++;
    } while ((findMatchGroups().length > 0 || !findFirstValidMove()) && tries < 40);

    if (findMatchGroups().length > 0 || !findFirstValidMove()) {
      fillFreshBoard();
    } else {
      for (let r = 0; r < N; r++) {
        for (let c = 0; c < N; c++) {
          setGemPos(grid[r][c], r, c, false);
        }
      }
      await sleep(230);
    }
    busy = false;
    resetIdleHintTimer();
  }

  // 擴散展開特殊寶石連鎖爆炸
  function expandSpecialClears(initialSet) {
    const toClear = new Map(initialSet);
    const queue = Array.from(initialSet.values());
    let triggeredSpecial = false;

    while (queue.length > 0) {
      const [r, c] = queue.shift();
      const g = grid[r][c];
      if (!g || !g.special) continue;
      if (g.special === "bomb") {
        triggeredSpecial = true;
        for (let dr = -1; dr <= 1; dr++) {
          for (let dc = -1; dc <= 1; dc++) {
            const nr = r + dr, nc = c + dc;
            if (nr >= 0 && nr < N && nc >= 0 && nc < N && grid[nr][nc]) {
              const k = `${nr},${nc}`;
              if (!toClear.has(k)) { toClear.set(k, [nr, nc]); queue.push([nr, nc]); }
            }
          }
        }
      } else if (g.special === "cross") {
        triggeredSpecial = true;
        for (let k = 0; k < N; k++) {
          if (grid[r][k]) {
            const kk = `${r},${k}`;
            if (!toClear.has(kk)) { toClear.set(kk, [r, k]); queue.push([r, k]); }
          }
          if (grid[k][c]) {
            const kk = `${k},${c}`;
            if (!toClear.has(kk)) { toClear.set(kk, [k, c]); queue.push([k, c]); }
          }
        }
      } else if (g.special === "rainbow") {
        triggeredSpecial = true;
        const targetCol = Math.floor(Math.random() * numColors);
        for (let rr = 0; rr < N; rr++) {
          for (let cc = 0; cc < N; cc++) {
            if (grid[rr][cc] && grid[rr][cc].color === targetCol) {
              const kk = `${rr},${cc}`;
              if (!toClear.has(kk)) { toClear.set(kk, [rr, cc]); queue.push([rr, cc]); }
            }
          }
        }
      }
    }
    return { cells: Array.from(toClear.values()), triggeredSpecial };
  }

  async function collapseAndRefill() {
    for (let c = 0; c < N; c++) {
      let writeR = N - 1;
      for (let r = N - 1; r >= 0; r--) {
        if (grid[r][c] !== null) {
          if (writeR !== r) {
            grid[writeR][c] = grid[r][c];
            grid[r][c] = null;
            setGemPos(grid[writeR][c], writeR, c, false);
          }
          writeR--;
        }
      }
      let dropOffset = 1;
      for (let r = writeR; r >= 0; r--) {
        const col = Math.floor(Math.random() * numColors);
        grid[r][c] = createGem(r, c, col, null, -dropOffset);
        dropOffset++;
      }
    }
    await sleep(225);
  }

  function checkLevelProgress() {
    if (mode !== "classic") return;
    let leveled = false;
    while (score >= levelTarget) {
      level++;
      levelTarget = Math.floor(1200 * level * (1 + (level - 1) * 0.18));
      numColors = level >= 4 ? 7 : 6;
      leveled = true;
    }
    if (leveled) {
      playLevelUpSfx();
      spawnFloatText(3.5, 3.5, `🎉 晉級 Lv.${level}！`, true);
    }
  }

  async function resolveMatches(movedCoords = [], forcedClearMap = null) {
    let combo = 0;
    let firstPass = true;

    while (true) {
      let clearMap = new Map();
      const upgrades = []; // { r, c, color, special }
      let bigSpecial = false;
      let bonusSec = 0;

      if (firstPass && forcedClearMap) {
        clearMap = forcedClearMap;
        bigSpecial = true;
        bonusSec = 4;
      } else {
        const groups = findMatchGroups();
        if (groups.length === 0) break;

        for (const grp of groups) {
          for (const [r, c] of grp.cells) clearMap.set(`${r},${c}`, [r, c]);
          if (grp.spawnSpecial) {
            bigSpecial = true;
            bonusSec += grp.spawnSpecial === "rainbow" ? 4 : 2;
            // 優先將特殊寶石生成在使用者剛交換的位置
            let anchor = grp.cells[Math.floor(grp.cells.length / 2)];
            for (const [mr, mc] of movedCoords) {
              if (grp.cells.some(([gr, gc]) => gr === mr && gc === mc)) {
                anchor = [mr, mc];
                break;
              }
            }
            upgrades.push({ r: anchor[0], c: anchor[1], color: grp.color, special: grp.spawnSpecial });
          }
        }
      }
      firstPass = false;
      movedCoords = [];
      combo++;
      if (combo > maxCombo) maxCombo = combo;

      const expanded = expandSpecialClears(clearMap);
      if (expanded.triggeredSpecial) bigSpecial = true;

      // 保留要升級成特殊寶石的錨點不刪除
      const upgradeKeys = new Set(upgrades.map((u) => `${u.r},${u.c}`));
      const gain = expanded.cells.length * 30 * combo + (bigSpecial ? 80 : 0);
      score += gain;
      if (mode === "timed" && bonusSec > 0) {
        timeLeft = Math.min(99, timeLeft + bonusSec);
      }

      playMatchSfx(combo, bigSpecial);
      haptic(bigSpecial ? [20, 28, 35] : 14);

      // 計算飄字中心點
      let sumR = 0, sumC = 0;
      for (const [r, c] of expanded.cells) {
        sumR += r; sumC += c;
        const g = grid[r][c];
        if (!g) continue;
        spawnSparks(r, c, g.special === "rainbow" ? -1 : g.color);
        if (!upgradeKeys.has(`${r},${c}`)) {
          g.el.classList.add("clearing");
        }
      }
      const midR = sumR / expanded.cells.length;
      const midC = sumC / expanded.cells.length;
      const txt = combo >= 2 ? `COMBO x${combo}! +${gain}` : `+${gain}`;
      spawnFloatText(midR, midC, txt, combo >= 2);
      if (mode === "timed" && bonusSec > 0) {
        spawnFloatText(Math.max(0.5, midR - 0.7), midC, `⏱️ +${bonusSec}秒`, true);
      }

      checkLevelProgress();
      updateHud();
      saveRecords();

      await sleep(195);

      for (const [r, c] of expanded.cells) {
        if (upgradeKeys.has(`${r},${c}`)) continue;
        if (grid[r][c]) {
          grid[r][c].el.remove();
          grid[r][c] = null;
        }
      }
      for (const up of upgrades) {
        const g = grid[up.r][up.c];
        if (g) {
          g.color = up.special === "rainbow" ? -1 : up.color;
          g.special = up.special;
          applyGemVisual(g);
        } else {
          grid[up.r][up.c] = createGem(up.r, up.c, up.special === "rainbow" ? -1 : up.color, up.special, up.r);
        }
      }

      await collapseAndRefill();
    }

    if (!gameEnded && !findFirstValidMove()) {
      busy = false;
      await shuffleBoard(true);
    }
  }

  async function trySwap(r1, c1, r2, c2) {
    if (busy || gameEnded) return;
    if (Math.abs(r1 - r2) + Math.abs(c1 - c2) !== 1) return;
    busy = true;
    clearSelection();
    clearHint();
    if (idleHintTimer !== null) clearTimeout(idleHintTimer);

    const g1 = grid[r1][c1];
    const g2 = grid[r2][c2];
    if (!g1 || !g2) { busy = false; return; }

    playSwapSfx();
    grid[r1][c1] = g2;
    grid[r2][c2] = g1;
    setGemPos(g1, r2, c2, false);
    setGemPos(g2, r1, c1, false);
    await sleep(205);

    // 彩虹魔方特殊互動！
    if (g1.special === "rainbow" || g2.special === "rainbow") {
      const clearMap = new Map();
      clearMap.set(`${r1},${c1}`, [r1, c1]);
      clearMap.set(`${r2},${c2}`, [r2, c2]);
      if (g1.special === "rainbow" && g2.special === "rainbow") {
        // 雙彩虹交換：全盤清空大爆發！
        for (let r = 0; r < N; r++) for (let c = 0; c < N; c++) clearMap.set(`${r},${c}`, [r, c]);
      } else {
        const other = g1.special === "rainbow" ? g2 : g1;
        for (let r = 0; r < N; r++) {
          for (let c = 0; c < N; c++) {
            if (grid[r][c] && grid[r][c].color === other.color) {
              clearMap.set(`${r},${c}`, [r, c]);
            }
          }
        }
      }
      await resolveMatches([[r1, c1], [r2, c2]], clearMap);
      busy = false;
      resetIdleHintTimer();
      return;
    }

    const groups = findMatchGroups();
    if (groups.length === 0) {
      // 無效交換：彈回原位
      playBadSwapSfx();
      grid[r1][c1] = g1;
      grid[r2][c2] = g2;
      setGemPos(g1, r1, c1, false);
      setGemPos(g2, r2, c2, false);
      await sleep(200);
      busy = false;
      resetIdleHintTimer();
      return;
    }

    await resolveMatches([[r1, c1], [r2, c2]], null);
    busy = false;
    resetIdleHintTimer();
  }

  // =========================================================================
  // 統一指標事件（滑鼠拖曳／點選 ＋ 手機滑動／輕點）
  // =========================================================================
  function getCoordFromEvent(e) {
    const rect = boardEl.getBoundingClientRect();
    const px = rect.width / N;
    const c = Math.floor((e.clientX - rect.left) / px);
    const r = Math.floor((e.clientY - rect.top) / px);
    if (r < 0 || r >= N || c < 0 || c >= N) return null;
    return { r, c };
  }

  boardEl.addEventListener("pointerdown", (e) => {
    if (busy || gameEnded) return;
    if (e.pointerType === "mouse" && e.button !== 0) return;
    const pos = getCoordFromEvent(e);
    if (!pos) return;
    dragState = {
      pointerId: e.pointerId,
      r: pos.r,
      c: pos.c,
      startX: e.clientX,
      startY: e.clientY,
      swiped: false,
    };
    try { boardEl.setPointerCapture(e.pointerId); } catch {}
  });

  boardEl.addEventListener("pointermove", (e) => {
    if (!dragState || dragState.swiped || e.pointerId !== dragState.pointerId) return;
    const dx = e.clientX - dragState.startX;
    const dy = e.clientY - dragState.startY;
    const threshold = Math.max(16, cellPx() * 0.34);
    if (Math.hypot(dx, dy) >= threshold) {
      dragState.swiped = true;
      let tr = dragState.r, tc = dragState.c;
      if (Math.abs(dx) > Math.abs(dy)) tc += dx > 0 ? 1 : -1;
      else tr += dy > 0 ? 1 : -1;
      if (tr >= 0 && tr < N && tc >= 0 && tc < N) {
        trySwap(dragState.r, dragState.c, tr, tc);
      }
    }
  });

  boardEl.addEventListener("pointerup", (e) => {
    if (!dragState || e.pointerId !== dragState.pointerId) return;
    const st = dragState;
    dragState = null;
    if (st.swiped || busy || gameEnded) return;

    const { r, c } = st;
    if (!selected) {
      selected = { r, c };
      if (grid[r][c]) grid[r][c].el.classList.add("selected");
      playTone(620, 0.04, "sine", 0.07);
      return;
    }
    if (selected.r === r && selected.c === c) {
      clearSelection();
      return;
    }
    if (Math.abs(selected.r - r) + Math.abs(selected.c - c) === 1) {
      const sr = selected.r, sc = selected.c;
      trySwap(sr, sc, r, c);
    } else {
      clearSelection();
      selected = { r, c };
      if (grid[r][c]) grid[r][c].el.classList.add("selected");
      playTone(620, 0.04, "sine", 0.07);
    }
  });

  boardEl.addEventListener("pointercancel", () => { dragState = null; });

  // =========================================================================
  // 開局與計時管理
  // =========================================================================
  function stopTimer() {
    if (timerHandle !== null) {
      clearInterval(timerHandle);
      timerHandle = null;
    }
  }

  function startGame(newMode = mode) {
    mode = newMode;
    stopTimer();
    if (idleHintTimer !== null) clearTimeout(idleHintTimer);
    overlayEl.classList.remove("show");
    clearSelection();
    clearHint();

    busy = false;
    gameEnded = false;
    score = 0;
    level = 1;
    levelTarget = 1200;
    timeLeft = 60;
    maxCombo = 1;
    numColors = 6;

    document.querySelectorAll(".mode-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.mode === mode);
    });

    fillFreshBoard();
    updateHud();
    renderRecords();
    resetIdleHintTimer();

    if (mode === "timed") {
      timerHandle = setInterval(() => {
        if (gameEnded) { stopTimer(); return; }
        timeLeft--;
        updateHud();
        if (timeLeft <= 0) {
          timeLeft = 0;
          gameEnded = true;
          stopTimer();
          saveRecords();
          playLevelUpSfx();
          ovTitleEl.textContent = "⏱️ 60 秒挑戰結束！";
          ovDescEl.innerHTML = `本局總分：<strong>${score.toLocaleString()}</strong> 分<br/>最高連擊：<strong>x${maxCombo}</strong>`;
          overlayEl.classList.add("show");
        }
      }, 1000);
    }
  }

  document.querySelectorAll(".mode-btn").forEach((btn) => {
    btn.addEventListener("click", () => startGame(btn.dataset.mode));
  });
  document.getElementById("btnHint").addEventListener("click", () => {
    if (!busy && !gameEnded) showHint(true);
  });
  document.getElementById("btnShuffle").addEventListener("click", () => shuffleBoard(true));
  document.getElementById("btnRestart").addEventListener("click", () => startGame(mode));
  document.getElementById("btnOvRestart").addEventListener("click", () => startGame(mode));
  document.getElementById("btnClearRec").addEventListener("click", () => {
    try { localStorage.removeItem(STORAGE_KEY); } catch {}
    renderRecords();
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
  startGame("classic");
})();
</script>
</body>
</html>
"""
