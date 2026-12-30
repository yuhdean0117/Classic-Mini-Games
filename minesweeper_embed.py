"""微軟經典風格掃地雷 — 內嵌前端 HTML5/CSS/JS 元件產生器（供 Streamlit st.iframe 載入）。

特色：
- 零延遲純瀏覽器端運算：原生滑鼠左鍵翻開、右鍵插旗（攔截預設右鍵選單）、中鍵／雙擊／左右鍵齊按快速掃雷（Chording）。
- 完整三難度：初級（9x9・10雷）、中級（16x16・40雷）、高級（30x16・99雷）即時切換。
- 經典 Windows 95/XP 灰階立體浮雕外觀、紅字黑底 LED 計數器、互動笑臉、1～8 原版配色、以及 localStorage 最佳破關秒數紀錄。
"""

from __future__ import annotations


def build_minesweeper_iframe_html() -> str:
    """回傳自包含、無外部 CDN 依賴的微軟經典掃地雷完整 HTML 字串。"""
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
    background: transparent;
    font-family: "Microsoft JhengHei UI", "Segoe UI", system-ui, sans-serif;
    display: flex;
    flex-direction: column;
    align-items: center;
    width: 100%;
  }

  .win-frame {
    background: #c0c0c0;
    border: 3px solid #808080;
    border-top-color: #ffffff;
    border-left-color: #ffffff;
    padding: 8px;
    box-shadow: 2px 2px 10px rgba(0, 0, 0, 0.16);
    display: inline-flex;
    flex-direction: column;
    gap: 8px;
    max-width: 100%;
  }

  /* 頂部經典選單與快捷設定列 */
  .toolbar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    background: #d4d4d4;
    border: 2px solid #808080;
    border-top-color: #ffffff;
    border-left-color: #ffffff;
    padding: 5px 8px;
    font-size: 13px;
  }
  .btn-group {
    display: flex;
    align-items: center;
    gap: 4px;
    flex-wrap: wrap;
  }
  .diff-btn {
    background: #c0c0c0;
    color: #111;
    border: 2px outset #ffffff;
    padding: 3px 9px;
    font-size: 12.5px;
    font-weight: 700;
    cursor: pointer;
    font-family: inherit;
  }
  .diff-btn:hover { background: #d6d6d6; }
  .diff-btn.active {
    background: #0f172a;
    color: #ffffff;
    border: 2px inset #64748b;
  }
  .opt-toggle {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    font-size: 12px;
    color: #1e293b;
    cursor: pointer;
    padding: 2px 4px;
    touch-action: manipulation;
  }
  .mode-badge {
    font-size: 11px;
    font-weight: 700;
    padding: 2px 6px;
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

  /* 手機觸控專用大按鈕操作列（觸控裝置自動展開） */
  .mobile-bar {
    display: none;
    flex-direction: column;
    gap: 5px;
    background: #d9e2ec;
    border: 2px inset #ffffff;
    padding: 6px 8px;
  }
  .mobile-bar.open {
    display: flex;
  }
  .mobile-mode-btns {
    display: flex;
    gap: 8px;
    width: 100%;
  }
  .mobile-mode-btn {
    flex: 1;
    min-height: 40px;
    font-size: 14px;
    font-weight: 800;
    font-family: inherit;
    background: #c0c0c0;
    color: #1e293b;
    border: 3px outset #ffffff;
    cursor: pointer;
    touch-action: manipulation;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
  }
  .mobile-mode-btn.active-dig {
    background: #0f172a;
    color: #ffffff;
    border: 3px inset #64748b;
  }
  .mobile-mode-btn.active-flag {
    background: #b91c1c;
    color: #ffffff;
    border: 3px inset #fca5a5;
  }
  .mobile-tip {
    font-size: 11.5px;
    color: #334155;
    text-align: center;
  }

  /* 自訂棋盤設定列 */
  .custom-panel {
    display: none;
    flex-wrap: wrap;
    align-items: center;
    justify-content: center;
    gap: 10px;
    background: #e2e8f0;
    border: 2px inset #ffffff;
    padding: 6px 10px;
    font-size: 12.5px;
    color: #0f172a;
  }
  .custom-panel.open {
    display: flex;
  }
  .custom-field {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    font-weight: 600;
  }
  .custom-field input {
    width: 56px;
    padding: 2px 5px;
    font-size: 12.5px;
    font-family: inherit;
    border: 2px inset #ffffff;
    background: #ffffff;
    color: #0f172a;
    text-align: center;
  }
  .density-tag {
    font-size: 11.5px;
    color: #475569;
    background: #f1f5f9;
    border: 1px solid #cbd5e1;
    border-radius: 3px;
    padding: 2px 6px;
  }
  .apply-btn {
    background: #0f172a;
    color: #ffffff;
    border: 2px outset #94a3b8;
    padding: 3px 10px;
    font-size: 12.5px;
    font-weight: 700;
    cursor: pointer;
    font-family: inherit;
  }
  .apply-btn:hover { background: #1e293b; }

  /* 經典凹陷儀表板（剩餘雷數・笑臉・計時器） */
  .hud {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #c0c0c0;
    border: 3px inset #ffffff;
    padding: 6px 10px;
  }
  .led {
    background: #000000;
    color: #ff1e1e;
    font-family: "Consolas", "Courier New", monospace;
    font-size: 26px;
    font-weight: 900;
    letter-spacing: 2px;
    padding: 2px 7px;
    min-width: 68px;
    text-align: center;
    border: 2px inset #808080;
    line-height: 1.1;
  }
  .face-btn {
    width: 42px;
    height: 42px;
    font-size: 22px;
    background: #c0c0c0;
    border: 3px outset #ffffff;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    padding: 0;
  }
  .face-btn:active {
    border: 3px inset #808080;
  }

  /* 棋盤格區（支援大棋盤水平流暢捲動） */
  .board-scroll {
    max-width: 100%;
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
    display: flex;
    justify-content: safe center;
    padding-bottom: 2px;
  }
  .board-wrap {
    border: 3px inset #ffffff;
    background: #808080;
    display: inline-grid;
    gap: 0;
    flex-shrink: 0;
  }
  .cell {
    width: var(--cell-size, 32px);
    height: var(--cell-size, 32px);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-family: "Segoe UI", "Arial Black", sans-serif;
    font-size: var(--cell-font, 16px);
    font-weight: 900;
    cursor: pointer;
    background: #c0c0c0;
    border: 3px outset #ffffff;
    line-height: 1;
    touch-action: pan-x pan-y;
  }
  .cell.depressed {
    border: 1px solid #808080;
    background: #bdbdbd;
  }
  .cell.revealed {
    background: #bdbdbd;
    border: 1px solid #808080;
    cursor: default;
  }
  .cell.mine-hit {
    background: #ff2424;
    border: 1px solid #800000;
  }
  .cell.flag-wrong {
    background: #ffd6d6;
    border: 1px solid #b91c1c;
  }

  /* 微軟經典 1~8 數字色 */
  .n1 { color: #0000ff; }
  .n2 { color: #008000; }
  .n3 { color: #ff0000; }
  .n4 { color: #000080; }
  .n5 { color: #800000; }
  .n6 { color: #008080; }
  .n7 { color: #000000; }
  .n8 { color: #666666; }
  .q-mark { color: #1e293b; }

  /* 狀態訊息與最佳紀錄列 */
  .status-bar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    font-size: 12.5px;
    padding: 5px 8px;
    background: #e5e7eb;
    border: 2px inset #ffffff;
    color: #1f2937;
  }
  .status-bar.win { background: #dcfce7; color: #166534; font-weight: 700; }
  .status-bar.lose { background: #fee2e2; color: #991b1b; font-weight: 700; }
  .records {
    font-size: 12px;
    color: #334155;
    display: flex;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
  }
  .reset-rec-btn {
    background: transparent;
    border: 1px solid #94a3b8;
    border-radius: 3px;
    font-size: 11px;
    color: #475569;
    cursor: pointer;
    padding: 1px 6px;
  }
  .reset-rec-btn:hover { background: #cbd5e1; }
</style>
</head>
<body>
<div class="win-frame" id="gameRoot">
  <div class="toolbar">
    <div class="btn-group">
      <button class="diff-btn active" data-diff="beginner">初級 (9×9・10雷)</button>
      <button class="diff-btn" data-diff="intermediate">中級 (16×16・40雷)</button>
      <button class="diff-btn" data-diff="expert">高級 (30×16・99雷)</button>
      <button class="diff-btn" data-diff="custom">⚙️ 自訂</button>
    </div>
    <div class="btn-group">
      <label class="opt-toggle" title="開啟或關閉復古開格、插旗、爆炸與過關音效">
        <input type="checkbox" id="chkSound" checked /> 🔊 音效
      </label>
      <label class="opt-toggle" title="開啟後右鍵循環：插旗 → 問號 → 清除">
        <input type="checkbox" id="chkQuestion" /> 問號標記(?)
      </label>
      <label class="opt-toggle" title="手機／平板會自動啟用；桌機亦可手動勾選預覽觸控介面">
        <input type="checkbox" id="chkTouchMode" /> 📱 觸控模式
      </label>
      <span class="mode-badge" id="modeBadge" title="點擊可恢復自動偵測裝置">自動：滑鼠</span>
    </div>
  </div>

  <div class="custom-panel" id="customPanel">
    <label class="custom-field">列數 (5~24)
      <input type="number" id="inpRows" min="5" max="24" value="12" />
    </label>
    <label class="custom-field">欄數 (5~30)
      <input type="number" id="inpCols" min="5" max="30" value="16" />
    </label>
    <label class="custom-field">地雷數
      <input type="number" id="inpMines" min="1" max="183" value="30" />
    </label>
    <span class="density-tag" id="densityTag">雷密度：15.6%</span>
    <button class="apply-btn" id="btnApplyCustom">套用並開局</button>
  </div>

  <div class="hud">
    <div class="led" id="ledMines">010</div>
    <button class="face-btn" id="btnFace" title="重新開局 (F2)">🙂</button>
    <div class="led" id="ledTimer">000</div>
  </div>

  <div class="board-scroll" id="boardScroll">
    <div class="board-wrap" id="board"></div>
  </div>

  <div class="mobile-bar" id="mobileBar">
    <div class="mobile-mode-btns">
      <button class="mobile-mode-btn active-dig" id="btnModeDig">⛏️ 翻開模式</button>
      <button class="mobile-mode-btn" id="btnModeFlag">🚩 插旗模式</button>
    </div>
    <div class="mobile-tip">💡 翻開模式下「長按 0.4 秒」直接插旗｜輕點已翻開數字格＝快速掃雷｜滑動可捲動大棋盤</div>
  </div>

  <div class="status-bar" id="statusBar">
    <span id="statusMsg">💡 左鍵翻開｜右鍵插旗｜中鍵・雙擊・左右齊按快速掃雷｜F2重開</span>
    <div class="records">
      <span id="bestRecord">🏆 最佳紀錄：初級 --｜中級 --｜高級 --</span>
      <button class="reset-rec-btn" id="btnClearRec" title="清空本機最佳紀錄">清除紀錄</button>
    </div>
  </div>
</div>

<script>
(() => {
  const PRESETS = {
    beginner:     { name: "初級", rows: 9,  cols: 9,  mines: 10, cellSize: 34, fontSize: 17 },
    intermediate: { name: "中級", rows: 16, cols: 16, mines: 40, cellSize: 30, fontSize: 15 },
    expert:       { name: "高級", rows: 16, cols: 30, mines: 99, cellSize: 27, fontSize: 14 },
  };
  const STORAGE_KEY = "ms_embed_best_records_v1";
  const SOUND_KEY = "ms_embed_sound_v1";

  let customCfg = { rows: 12, cols: 16, mines: 30 };
  let currentDiff = "beginner";
  let rows = 9, cols = 9, totalMines = 10;
  let minesPlaced = false;
  let gameOver = false;
  let won = false;
  let explodedKey = null;

  let mines = new Set();
  let revealed = new Set();
  let flagged = new Set();
  let questioned = new Set();
  let adj = [];
  let cellEls = [];

  let timerHandle = null;
  let startPerf = null;
  let elapsedSec = 0;

  let chordPreviewCells = [];
  let leftDownCell = null;
  let chordActive = false;

  // 手機觸控模式自動偵測與手勢狀態
  let touchMode = false;
  let touchModeOverride = null; // null = 自動偵測, true/false = 手動覆寫
  let mobileAction = "dig";     // "dig" | "flag"
  let activeTouch = null;
  const LONG_PRESS_MS = 380;
  const DRAG_THRESHOLD_PX = 10;

  const boardEl = document.getElementById("board");
  const ledMinesEl = document.getElementById("ledMines");
  const ledTimerEl = document.getElementById("ledTimer");
  const btnFaceEl = document.getElementById("btnFace");
  const statusBarEl = document.getElementById("statusBar");
  const statusMsgEl = document.getElementById("statusMsg");
  const bestRecordEl = document.getElementById("bestRecord");
  const chkSoundEl = document.getElementById("chkSound");
  const chkQuestionEl = document.getElementById("chkQuestion");
  const chkTouchModeEl = document.getElementById("chkTouchMode");
  const modeBadgeEl = document.getElementById("modeBadge");
  const mobileBarEl = document.getElementById("mobileBar");
  const btnModeDigEl = document.getElementById("btnModeDig");
  const btnModeFlagEl = document.getElementById("btnModeFlag");
  const customPanelEl = document.getElementById("customPanel");
  const inpRowsEl = document.getElementById("inpRows");
  const inpColsEl = document.getElementById("inpCols");
  const inpMinesEl = document.getElementById("inpMines");
  const densityTagEl = document.getElementById("densityTag");

  function defaultStatusHint() {
    return touchMode
      ? "📱 觸控模式：輕點翻開｜長按0.4秒直接插旗｜輕點數字格快速掃雷"
      : "💡 左鍵翻開｜右鍵插旗｜中鍵・雙擊・左右齊按快速掃雷｜F2重開";
  }

  function detectTouchDevice() {
    const coarse = window.matchMedia && window.matchMedia("(pointer: coarse)").matches;
    const smallTouch = (navigator.maxTouchPoints > 0) && window.innerWidth <= 900;
    return Boolean(coarse || smallTouch);
  }

  function setMobileAction(act) {
    mobileAction = act === "flag" ? "flag" : "dig";
    btnModeDigEl.classList.toggle("active-dig", mobileAction === "dig");
    btnModeFlagEl.classList.toggle("active-flag", mobileAction === "flag");
  }

  function setTouchMode(enabled, source = "auto") {
    touchMode = Boolean(enabled);
    chkTouchModeEl.checked = touchMode;
    mobileBarEl.classList.toggle("open", touchMode);
    modeBadgeEl.classList.toggle("touch", touchMode);
    const prefix = source === "auto" ? "自動" : "手動";
    modeBadgeEl.textContent = `${prefix}：${touchMode ? "觸控" : "滑鼠"}`;
    if (!gameOver) {
      statusMsgEl.textContent = defaultStatusHint();
    }
  }

  function cancelActiveTouch() {
    if (activeTouch && activeTouch.timer !== null) {
      clearTimeout(activeTouch.timer);
    }
    activeTouch = null;
  }

  // =========================================================================
  // Web Audio API 復古音效引擎（無外部音檔，純瀏覽器即時合成）
  // =========================================================================
  let audioCtx = null;
  try {
    const savedSound = localStorage.getItem(SOUND_KEY);
    if (savedSound === "0") chkSoundEl.checked = false;
  } catch {}
  chkSoundEl.addEventListener("change", () => {
    try { localStorage.setItem(SOUND_KEY, chkSoundEl.checked ? "1" : "0"); } catch {}
    if (chkSoundEl.checked) playTone(660, 0.055, "triangle", 0.12);
  });

  function getAudioCtx() {
    if (!chkSoundEl.checked) return null;
    try {
      const Ctx = window.AudioContext || window.webkitAudioContext;
      if (!Ctx) return null;
      if (!audioCtx) audioCtx = new Ctx();
      if (audioCtx.state === "suspended") audioCtx.resume();
      return audioCtx;
    } catch { return null; }
  }

  function playTone(freq, duration, type = "triangle", gainPeak = 0.14, delaySec = 0, endFreq = null) {
    const ctx = getAudioCtx();
    if (!ctx) return;
    try {
      const now = ctx.currentTime + delaySec;
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = type;
      osc.frequency.setValueAtTime(freq, now);
      if (endFreq !== null) {
        osc.frequency.exponentialRampToValueAtTime(Math.max(30, endFreq), now + duration);
      }
      gain.gain.setValueAtTime(0.0001, now);
      gain.gain.linearRampToValueAtTime(gainPeak, now + 0.008);
      gain.gain.exponentialRampToValueAtTime(0.0001, now + duration);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start(now);
      osc.stop(now + duration + 0.015);
    } catch {}
  }

  function playRevealSound(openedCount) {
    if (openedCount >= 5) {
      playTone(480, 0.06, "triangle", 0.11, 0.0, 620);
      playTone(680, 0.075, "triangle", 0.11, 0.045, 860);
    } else {
      playTone(540, 0.045, "triangle", 0.10, 0.0, 660);
    }
  }

  function playFlagSound(isPlant) {
    if (isPlant) {
      playTone(760, 0.055, "square", 0.075, 0.0, 920);
    } else {
      playTone(440, 0.055, "square", 0.065, 0.0, 320);
    }
  }

  function playWinSound() {
    const notes = [523.25, 659.25, 783.99, 1046.5];
    notes.forEach((f, idx) => {
      playTone(f, idx === 3 ? 0.28 : 0.11, "triangle", 0.15, idx * 0.085);
    });
  }

  function playLoseSound() {
    const ctx = getAudioCtx();
    if (!ctx) return;
    playTone(150, 0.34, "sawtooth", 0.18, 0.0, 38);
    try {
      const len = Math.floor(ctx.sampleRate * 0.26);
      const buf = ctx.createBuffer(1, len, ctx.sampleRate);
      const data = buf.getChannelData(0);
      for (let i = 0; i < len; i++) {
        data[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, 1.8);
      }
      const noise = ctx.createBufferSource();
      noise.buffer = buf;
      const filter = ctx.createBiquadFilter();
      filter.type = "lowpass";
      filter.frequency.setValueAtTime(750, ctx.currentTime);
      filter.frequency.exponentialRampToValueAtTime(110, ctx.currentTime + 0.26);
      const g = ctx.createGain();
      g.gain.setValueAtTime(0.22, ctx.currentTime);
      g.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.26);
      noise.connect(filter);
      filter.connect(g);
      g.connect(ctx.destination);
      noise.start();
    } catch {}
  }

  // =========================================================================
  // 自訂棋盤大小防呆與參數同步
  // =========================================================================
  function clampCustomInputs() {
    const r = Math.max(5, Math.min(24, parseInt(inpRowsEl.value, 10) || 12));
    const c = Math.max(5, Math.min(30, parseInt(inpColsEl.value, 10) || 16));
    const maxM = Math.max(1, r * c - 9);
    const m = Math.max(1, Math.min(maxM, parseInt(inpMinesEl.value, 10) || 30));
    inpRowsEl.value = String(r);
    inpColsEl.value = String(c);
    inpMinesEl.max = String(maxM);
    inpMinesEl.value = String(m);
    const pct = ((m / (r * c)) * 100).toFixed(1);
    densityTagEl.textContent = `雷密度：${pct}%（上限 ${maxM}）`;
    return { rows: r, cols: c, mines: m };
  }

  function calcCustomCellMetrics(r, c) {
    if (c >= 26 || r >= 22) return { cellSize: 22, fontSize: 12 };
    if (c >= 20 || r >= 18) return { cellSize: 25, fontSize: 13 };
    if (c >= 14 || r >= 14) return { cellSize: 29, fontSize: 15 };
    return { cellSize: 34, fontSize: 17 };
  }

  const keyOf = (r, c) => `${r},${c}`;
  const fmtLed = (v) => {
    const n = Math.max(-99, Math.min(999, Math.trunc(v)));
    return n < 0 ? `-${String(Math.abs(n)).padStart(2, "0")}` : String(n).padStart(3, "0");
  };

  function loadRecords() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      return raw ? JSON.parse(raw) : {};
    } catch { return {}; }
  }
  function saveRecord(diffKey, sec) {
    const rec = loadRecords();
    if (rec[diffKey] == null || sec < rec[diffKey]) {
      rec[diffKey] = sec;
      try { localStorage.setItem(STORAGE_KEY, JSON.stringify(rec)); } catch {}
      renderRecords();
      return true;
    }
    return false;
  }
  function renderRecords() {
    const rec = loadRecords();
    const b = rec.beginner != null ? `${rec.beginner}秒` : "--";
    const m = rec.intermediate != null ? `${rec.intermediate}秒` : "--";
    const e = rec.expert != null ? `${rec.expert}秒` : "--";
    bestRecordEl.textContent = `🏆 最佳：初級 ${b}｜中級 ${m}｜高級 ${e}`;
  }

  function neighbors(r, c) {
    const res = [];
    for (let dr = -1; dr <= 1; dr++) {
      for (let dc = -1; dc <= 1; dc++) {
        if (dr === 0 && dc === 0) continue;
        const nr = r + dr, nc = c + dc;
        if (nr >= 0 && nr < rows && nc >= 0 && nc < cols) res.push([nr, nc]);
      }
    }
    return res;
  }

  function stopTimer() {
    if (timerHandle !== null) {
      clearInterval(timerHandle);
      timerHandle = null;
    }
  }
  function startTimer() {
    if (timerHandle !== null) return;
    startPerf = performance.now();
    elapsedSec = 0;
    timerHandle = setInterval(() => {
      if (gameOver || startPerf === null) { stopTimer(); return; }
      const s = Math.min(999, Math.floor((performance.now() - startPerf) / 1000));
      if (s !== elapsedSec) {
        elapsedSec = s;
        ledTimerEl.textContent = fmtLed(elapsedSec);
      }
    }, 200);
  }

  function updateMinesLed() {
    ledMinesEl.textContent = fmtLed(totalMines - flagged.size);
  }

  function clearPreview() {
    for (const el of chordPreviewCells) el.classList.remove("depressed");
    chordPreviewCells = [];
  }

  function placeMines(safeR, safeC) {
    const safeSet = new Set([keyOf(safeR, safeC)]);
    if (rows * cols - 9 >= totalMines) {
      for (const [nr, nc] of neighbors(safeR, safeC)) safeSet.add(keyOf(nr, nc));
    }
    const pool = [];
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        if (!safeSet.has(keyOf(r, c))) pool.push([r, c]);
      }
    }
    // Fisher-Yates shuffle
    for (let i = pool.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [pool[i], pool[j]] = [pool[j], pool[i]];
    }
    mines = new Set();
    adj = Array.from({ length: rows }, () => Array(cols).fill(0));
    for (let i = 0; i < totalMines; i++) {
      const [mr, mc] = pool[i];
      mines.add(keyOf(mr, mc));
      for (const [nr, nc] of neighbors(mr, mc)) adj[nr][nc]++;
    }
    minesPlaced = true;
  }

  function renderCell(r, c) {
    const el = cellEls[r][c];
    const k = keyOf(r, c);
    el.className = "cell";
    el.textContent = "";

    if (gameOver && !won) {
      if (k === explodedKey) {
        el.classList.add("mine-hit");
        el.textContent = "💣";
        return;
      }
      if (mines.has(k) && !flagged.has(k)) {
        el.classList.add("revealed");
        el.textContent = "💣";
        return;
      }
      if (flagged.has(k) && !mines.has(k)) {
        el.classList.add("flag-wrong");
        el.textContent = "❌";
        return;
      }
    }

    if (revealed.has(k)) {
      el.classList.add("revealed");
      const n = adj[r][c];
      if (n > 0) {
        el.textContent = String(n);
        el.classList.add(`n${n}`);
      }
      return;
    }
    if (flagged.has(k)) {
      el.textContent = "🚩";
    } else if (questioned.has(k)) {
      el.textContent = "?";
      el.classList.add("q-mark");
    }
  }

  function finishGame(isWin) {
    gameOver = true;
    won = isWin;
    stopTimer();
    clearPreview();

    if (isWin) {
      btnFaceEl.textContent = "😎";
      playWinSound();
      for (const mk of mines) {
        flagged.add(mk);
        questioned.delete(mk);
      }
      updateMinesLed();
      for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) renderCell(r, c);
      statusBarEl.className = "status-bar win";
      if (currentDiff === "custom") {
        statusMsgEl.textContent = `🎉 恭喜完成【自訂 ${rows}×${cols}・${totalMines}雷】！耗時 ${elapsedSec} 秒`;
      } else {
        const isNewBest = saveRecord(currentDiff, elapsedSec);
        statusMsgEl.textContent = `🎉 恭喜完成【${PRESETS[currentDiff].name}】！耗時 ${elapsedSec} 秒${isNewBest ? "（🏆 刷新個人最佳紀錄！）" : ""}`;
      }
    } else {
      btnFaceEl.textContent = "😵";
      playLoseSound();
      for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) renderCell(r, c);
      statusBarEl.className = "status-bar lose";
      statusMsgEl.textContent = "💥 踩到地雷了！（❌ 代表插錯旗的格子）點笑臉或按 F2 再來一局！";
    }
  }

  function revealCell(r, c) {
    const k = keyOf(r, c);
    if (gameOver || revealed.has(k) || flagged.has(k)) return;

    if (!minesPlaced) {
      placeMines(r, c);
      startTimer();
    }

    if (mines.has(k)) {
      explodedKey = k;
      revealed.add(k);
      finishGame(false);
      return;
    }

    const q = [[r, c]];
    let qi = 0;
    let openedNow = 0;
    while (qi < q.length) {
      const [cr, cc] = q[qi++];
      const ck = keyOf(cr, cc);
      if (revealed.has(ck) || flagged.has(ck)) continue;
      revealed.add(ck);
      questioned.delete(ck);
      openedNow++;
      renderCell(cr, cc);
      if (adj[cr][cc] === 0) {
        for (const [nr, nc] of neighbors(cr, cc)) {
          const nk = keyOf(nr, nc);
          if (!revealed.has(nk) && !flagged.has(nk) && !mines.has(nk)) {
            q.push([nr, nc]);
          }
        }
      }
    }

    if (revealed.size >= rows * cols - totalMines) {
      finishGame(true);
    } else if (openedNow > 0) {
      playRevealSound(openedNow);
    }
  }

  function toggleFlag(r, c) {
    const k = keyOf(r, c);
    if (gameOver || revealed.has(k)) return;
    let planted = false;
    if (flagged.has(k)) {
      flagged.delete(k);
      if (chkQuestionEl.checked) questioned.add(k);
    } else if (questioned.has(k)) {
      questioned.delete(k);
    } else {
      flagged.add(k);
      questioned.delete(k);
      planted = true;
    }
    playFlagSound(planted);
    renderCell(r, c);
    updateMinesLed();
  }

  function chordCell(r, c) {
    const k = keyOf(r, c);
    if (gameOver || !revealed.has(k)) return;
    const target = adj[r][c];
    if (target <= 0) return;

    const nbrs = neighbors(r, c);
    const fCount = nbrs.reduce((acc, [nr, nc]) => acc + (flagged.has(keyOf(nr, nc)) ? 1 : 0), 0);
    if (fCount !== target) return;

    for (const [nr, nc] of nbrs) {
      if (gameOver) break;
      const nk = keyOf(nr, nc);
      if (!revealed.has(nk) && !flagged.has(nk)) {
        revealCell(nr, nc);
      }
    }
  }

  function showChordPreview(r, c) {
    clearPreview();
    if (gameOver) return;
    const k = keyOf(r, c);
    if (!revealed.has(k) || adj[r][c] <= 0) return;
    btnFaceEl.textContent = "😮";
    for (const [nr, nc] of neighbors(r, c)) {
      const nk = keyOf(nr, nc);
      if (!revealed.has(nk) && !flagged.has(nk)) {
        const el = cellEls[nr][nc];
        el.classList.add("depressed");
        chordPreviewCells.push(el);
      }
    }
  }

  function startNewGame(diffKey = currentDiff) {
    currentDiff = diffKey;
    let cfg;
    if (diffKey === "custom") {
      customCfg = clampCustomInputs();
      const metrics = calcCustomCellMetrics(customCfg.rows, customCfg.cols);
      cfg = { ...customCfg, ...metrics };
      customPanelEl.classList.add("open");
    } else {
      cfg = PRESETS[diffKey];
      customPanelEl.classList.remove("open");
    }
    rows = cfg.rows;
    cols = cfg.cols;
    totalMines = cfg.mines;

    stopTimer();
    minesPlaced = false;
    gameOver = false;
    won = false;
    explodedKey = null;
    elapsedSec = 0;
    startPerf = null;
    mines = new Set();
    revealed = new Set();
    flagged = new Set();
    questioned = new Set();
    adj = Array.from({ length: rows }, () => Array(cols).fill(0));
    clearPreview();

    btnFaceEl.textContent = "🙂";
    ledTimerEl.textContent = "000";
    updateMinesLed();
    statusBarEl.className = "status-bar";
    statusMsgEl.textContent = defaultStatusHint();

    document.querySelectorAll(".diff-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.diff === diffKey);
    });

    const cellPx = (touchMode && cols <= 9) ? Math.max(cfg.cellSize, 36) : cfg.cellSize;
    boardEl.style.setProperty("--cell-size", `${cellPx}px`);
    boardEl.style.setProperty("--cell-font", `${cfg.fontSize}px`);
    boardEl.style.gridTemplateColumns = `repeat(${cols}, ${cellPx}px)`;
    boardEl.innerHTML = "";

    cellEls = Array.from({ length: rows }, () => Array(cols));
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        const el = document.createElement("div");
        el.className = "cell";
        el.dataset.r = String(r);
        el.dataset.c = String(c);

        el.addEventListener("contextmenu", (e) => e.preventDefault());

        el.addEventListener("pointerdown", (e) => {
          if (gameOver) return;
          const k = keyOf(r, c);

          // 觸控 / 觸控筆流程（支援滑動捲動防誤觸、長按 0.38 秒直接插旗、單指輕點數字格快速掃雷）
          if (e.pointerType === "touch" || e.pointerType === "pen") {
            if (touchModeOverride === null && !touchMode) {
              setTouchMode(true, "auto");
            }
            cancelActiveTouch();
            const touchState = {
              pointerId: e.pointerId,
              r,
              c,
              startX: e.clientX,
              startY: e.clientY,
              moved: false,
              longPressFired: false,
              timer: null,
            };
            if (!revealed.has(k) && !flagged.has(k) && mobileAction === "dig") {
              el.classList.add("depressed");
              chordPreviewCells.push(el);
              btnFaceEl.textContent = "😮";
            } else if (revealed.has(k) && adj[r][c] > 0) {
              showChordPreview(r, c);
            }
            if (!revealed.has(k)) {
              touchState.timer = setTimeout(() => {
                if (!activeTouch || activeTouch !== touchState || touchState.moved || gameOver) return;
                touchState.longPressFired = true;
                clearPreview();
                btnFaceEl.textContent = "🙂";
                toggleFlag(r, c);
                if (navigator.vibrate) {
                  try { navigator.vibrate(25); } catch {}
                }
              }, LONG_PRESS_MS);
            }
            activeTouch = touchState;
            return;
          }

          // 滑鼠流程（完整保留微軟經典左右中鍵＋雙擊＋左右齊按）
          if (touchModeOverride === null && touchMode) {
            setTouchMode(false, "auto");
          }
          if (e.button === 1 || e.buttons === 3) {
            e.preventDefault();
            chordActive = true;
            showChordPreview(r, c);
            return;
          }
          if (e.button === 2) {
            e.preventDefault();
            toggleFlag(r, c);
            return;
          }
          if (e.button === 0) {
            if (touchMode && mobileAction === "flag" && !revealed.has(k)) {
              toggleFlag(r, c);
              return;
            }
            if (touchMode && revealed.has(k) && adj[r][c] > 0) {
              chordActive = true;
              showChordPreview(r, c);
              return;
            }
            if (!revealed.has(k) && !flagged.has(k)) {
              leftDownCell = [r, c];
              el.classList.add("depressed");
              chordPreviewCells.push(el);
              btnFaceEl.textContent = "😮";
            }
          }
        });

        el.addEventListener("pointermove", (e) => {
          if (!activeTouch || e.pointerId !== activeTouch.pointerId) return;
          const dist = Math.hypot(e.clientX - activeTouch.startX, e.clientY - activeTouch.startY);
          if (dist > DRAG_THRESHOLD_PX) {
            activeTouch.moved = true;
            if (activeTouch.timer !== null) {
              clearTimeout(activeTouch.timer);
              activeTouch.timer = null;
            }
            clearPreview();
            if (!gameOver) btnFaceEl.textContent = "🙂";
          }
        });

        el.addEventListener("pointerup", (e) => {
          if (e.pointerType === "touch" || e.pointerType === "pen") {
            const st = activeTouch;
            cancelActiveTouch();
            clearPreview();
            if (!gameOver) btnFaceEl.textContent = "🙂";
            if (!st || gameOver || st.moved || st.longPressFired) return;
            if (st.r !== r || st.c !== c) return;
            const k = keyOf(r, c);
            if (revealed.has(k)) {
              chordCell(r, c);
            } else if (mobileAction === "flag") {
              toggleFlag(r, c);
            } else {
              revealCell(r, c);
            }
            return;
          }

          if (gameOver) return;
          clearPreview();
          btnFaceEl.textContent = "🙂";
          if (chordActive) {
            chordActive = false;
            leftDownCell = null;
            chordCell(r, c);
            return;
          }
          if (e.button === 0 && leftDownCell && leftDownCell[0] === r && leftDownCell[1] === c) {
            leftDownCell = null;
            revealCell(r, c);
          } else {
            leftDownCell = null;
          }
        });

        el.addEventListener("pointercancel", () => {
          cancelActiveTouch();
          clearPreview();
          if (!gameOver) btnFaceEl.textContent = "🙂";
        });

        el.addEventListener("dblclick", (e) => {
          e.preventDefault();
          if (gameOver || (touchMode && mobileAction === "flag")) return;
          chordCell(r, c);
        });

        boardEl.appendChild(el);
        cellEls[r][c] = el;
      }
    }
  }

  window.addEventListener("pointerdown", (e) => {
    if (touchModeOverride !== null) return;
    if ((e.pointerType === "touch" || e.pointerType === "pen") && !touchMode) {
      setTouchMode(true, "auto");
    } else if (e.pointerType === "mouse" && touchMode) {
      setTouchMode(false, "auto");
    }
  }, { capture: true });

  window.addEventListener("pointerup", () => {
    cancelActiveTouch();
    clearPreview();
    leftDownCell = null;
    chordActive = false;
    if (!gameOver) btnFaceEl.textContent = "🙂";
  });

  if (window.matchMedia) {
    const mq = window.matchMedia("(pointer: coarse)");
    const onMqChange = () => {
      if (touchModeOverride === null) setTouchMode(detectTouchDevice(), "auto");
    };
    if (mq.addEventListener) mq.addEventListener("change", onMqChange);
    else if (mq.addListener) mq.addListener(onMqChange);
  }

  chkTouchModeEl.addEventListener("change", () => {
    touchModeOverride = chkTouchModeEl.checked;
    setTouchMode(chkTouchModeEl.checked, "manual");
  });
  modeBadgeEl.addEventListener("click", () => {
    touchModeOverride = null;
    setTouchMode(detectTouchDevice(), "auto");
  });
  btnModeDigEl.addEventListener("click", () => setMobileAction("dig"));
  btnModeFlagEl.addEventListener("click", () => setMobileAction("flag"));

  window.addEventListener("keydown", (e) => {
    if (e.key === "F2") {
      e.preventDefault();
      startNewGame(currentDiff);
    }
  });

  boardEl.addEventListener("contextmenu", (e) => e.preventDefault());
  btnFaceEl.addEventListener("click", () => startNewGame(currentDiff));
  document.querySelectorAll(".diff-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      if (btn.dataset.diff === "custom") {
        customPanelEl.classList.add("open");
        clampCustomInputs();
        startNewGame("custom");
      } else {
        startNewGame(btn.dataset.diff);
      }
    });
  });
  [inpRowsEl, inpColsEl, inpMinesEl].forEach((inp) => {
    inp.addEventListener("input", () => {
      const r = Math.max(5, Math.min(24, parseInt(inpRowsEl.value, 10) || 12));
      const c = Math.max(5, Math.min(30, parseInt(inpColsEl.value, 10) || 16));
      const maxM = Math.max(1, r * c - 9);
      const m = Math.max(1, Math.min(maxM, parseInt(inpMinesEl.value, 10) || 1));
      inpMinesEl.max = String(maxM);
      densityTagEl.textContent = `雷密度：${((m / (r * c)) * 100).toFixed(1)}%（上限 ${maxM}）`;
    });
    inp.addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        startNewGame("custom");
      }
    });
  });
  document.getElementById("btnApplyCustom").addEventListener("click", () => {
    startNewGame("custom");
  });
  document.getElementById("btnClearRec").addEventListener("click", () => {
    try { localStorage.removeItem(STORAGE_KEY); } catch {}
    renderRecords();
  });

  renderRecords();
  setMobileAction("dig");
  setTouchMode(detectTouchDevice(), "auto");
  startNewGame("beginner");
})();
</script>
</body>
</html>
"""
