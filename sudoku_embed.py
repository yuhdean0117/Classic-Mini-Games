"""經典數獨（Sudoku）— 自包含 HTML5/CSS/JS 前端元件產生器（供 Streamlit st.iframe 載入）。

特色：
- 自動生成合法解答並挖洞出題：初級（38提示）、中級（30提示）、高級（24提示）。
- 完整輔助體驗：✏️ 筆記草稿模式、同數字／同行同列同宮高亮、衝突紅字即時提醒、剩餘可填計數、↩️ 悔棋、💡 提示一格。
- 手機模式自動切換（自動展開大九宮格數字鍵盤＋震動回饋）、Web Audio API 音效與 localStorage 各難度最快破關秒數紀錄。
"""

from __future__ import annotations


def build_sudoku_iframe_html() -> str:
    """回傳自包含、無外部依賴的經典數獨完整 HTML 字串。"""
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
    width: min(100%, 520px);
    background: #f8fafc;
    border: 2px solid #94a3b8;
    border-radius: 16px;
    padding: 12px;
    color: #0f172a;
    box-shadow: 0 10px 26px rgba(15, 23, 42, 0.14);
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
  .btn-group { display: flex; flex-wrap: wrap; gap: 5px; align-items: center; }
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
  .pill.active {
    background: #1d4ed8;
    color: #ffffff;
    border-color: #1d4ed8;
  }
  .pill.notes-on {
    background: #0f766e;
    color: #ffffff;
    border-color: #0f766e;
  }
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
  .hud-val { font-size: 18px; font-weight: 900; color: #0f172a; font-variant-numeric: tabular-nums; }
  .hud-val.err { color: #dc2626; }

  .board-box {
    position: relative;
    margin: 0 auto;
    width: min(414px, calc(100vw - 44px));
    aspect-ratio: 1 / 1;
    background: #0f172a;
    border: 3px solid #0f172a;
    border-radius: 8px;
    display: grid;
    grid-template-columns: repeat(9, 1fr);
    grid-template-rows: repeat(9, 1fr);
    overflow: hidden;
  }
  .cell {
    background: #ffffff;
    border: 1px solid #cbd5e1;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: clamp(16px, 4.2vw, 22px);
    font-weight: 800;
    cursor: pointer;
    position: relative;
    touch-action: manipulation;
    color: #2563eb;
  }
  .cell.given { color: #0f172a; background: #f1f5f9; }
  .cell.peer { background: #eff6ff; }
  .cell.same-num { background: #bfdbfe; }
  .cell.selected { background: #fde68a !important; }
  .cell.conflict { background: #fecaca !important; color: #b91c1c !important; }
  .cell.br { border-right: 2.5px solid #0f172a; }
  .cell.bb { border-bottom: 2.5px solid #0f172a; }

  .notes-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    grid-template-rows: repeat(3, 1fr);
    width: 100%;
    height: 100%;
    padding: 1px;
    font-size: clamp(8px, 1.9vw, 10px);
    line-height: 1;
    color: #475569;
    font-weight: 700;
  }
  .notes-grid span {
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .tools-row {
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 6px;
  }
  .numpad {
    display: grid;
    grid-template-columns: repeat(9, 1fr);
    gap: 5px;
  }
  .shell.touch-ui .numpad {
    grid-template-columns: repeat(5, 1fr);
    gap: 7px;
  }
  .num-btn {
    min-height: 40px;
    background: #ffffff;
    color: #1e293b;
    border: 1.5px solid #94a3b8;
    border-radius: 8px;
    font-size: 17px;
    font-weight: 900;
    cursor: pointer;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    line-height: 1.05;
    padding: 3px 0;
    touch-action: manipulation;
  }
  .shell.touch-ui .num-btn {
    min-height: 48px;
    font-size: 20px;
  }
  .num-btn:active { background: #1d4ed8; color: #ffffff; }
  .num-btn.done { opacity: 0.35; }
  .num-rem { font-size: 10px; color: #64748b; font-weight: 700; }

  .overlay {
    position: absolute;
    inset: 0;
    background: rgba(248, 250, 252, 0.92);
    backdrop-filter: blur(3px);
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
  .overlay h2 { margin: 0; font-size: 24px; color: #1d4ed8; }
  .overlay p { margin: 0; font-size: 14px; color: #334155; }
  .primary-btn {
    background: #1d4ed8;
    color: #ffffff;
    border: none;
    border-radius: 9px;
    padding: 8px 18px;
    font-size: 14px;
    font-weight: 800;
    cursor: pointer;
    font-family: inherit;
  }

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
<div class="shell" id="shell" tabindex="0">
  <div class="top-row">
    <div class="btn-group">
      <button class="pill active" data-diff="easy">初級</button>
      <button class="pill" data-diff="medium">中級</button>
      <button class="pill" data-diff="hard">高級</button>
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
    <div class="hud-card">
      <div class="hud-lbl">經過時間</div>
      <div class="hud-val" id="valTime">00:00</div>
    </div>
    <div class="hud-card">
      <div class="hud-lbl">填錯次數</div>
      <div class="hud-val err" id="valMistakes">0</div>
    </div>
    <div class="hud-card">
      <div class="hud-lbl">剩餘空格</div>
      <div class="hud-val" id="valEmpty">0</div>
    </div>
  </div>

  <div class="board-box" id="boardBox">
    <div class="overlay" id="overlay">
      <h2>🎉 恭喜完成數獨！</h2>
      <p id="ovDesc"></p>
      <button class="primary-btn" id="btnOvNext">再挑戰一局</button>
    </div>
  </div>

  <div class="tools-row">
    <button class="pill" id="btnNotes">✏️ 筆記：關</button>
    <button class="pill" id="btnErase">🧹 清除</button>
    <button class="pill" id="btnUndo">↩️ 悔棋</button>
    <button class="pill" id="btnHint">💡 提示</button>
    <button class="pill" id="btnNew">🔄 新題目</button>
  </div>

  <div class="numpad" id="numpad"></div>

  <div class="footer">
    <span id="bestLine">🏆 最快紀錄：初級 --｜中級 --｜高級 --</span>
    <span id="ctrlHint">⌨️ 方向鍵選格｜1~9 填字｜N 筆記｜Backspace 清除</span>
  </div>
</div>

<script>
(() => {
  const STORAGE_KEY = "sudoku_records_v1";
  const SOUND_KEY = "sudoku_sound_v1";
  const CLUES = { easy: 38, medium: 30, hard: 24 };

  let diff = "easy";
  let solution = [];
  let board = [];
  let given = [];
  let notes = [];
  let history = [];
  let sel = { r: 0, c: 0 };
  let notesMode = false;
  let mistakes = 0;
  let startTs = null;
  let elapsed = 0;
  let timerId = null;
  let solved = false;
  let touchMode = false;
  let touchModeOverride = null;

  const shellEl = document.getElementById("shell");
  const boardBoxEl = document.getElementById("boardBox");
  const numpadEl = document.getElementById("numpad");
  const valTimeEl = document.getElementById("valTime");
  const valMistakesEl = document.getElementById("valMistakes");
  const valEmptyEl = document.getElementById("valEmpty");
  const btnNotesEl = document.getElementById("btnNotes");
  const overlayEl = document.getElementById("overlay");
  const ovDescEl = document.getElementById("ovDesc");
  const bestLineEl = document.getElementById("bestLine");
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
    shellEl.classList.toggle("touch-ui", touchMode);
    modeBadgeEl.classList.toggle("touch", touchMode);
    modeBadgeEl.textContent = `${source === "auto" ? "自動" : "手動"}：${touchMode ? "手機" : "桌機"}`;
    ctrlHintEl.textContent = touchMode
      ? "📱 手機模式：點選空格後點下方大數字鍵｜可切換 ✏️ 筆記草稿"
      : "⌨️ 方向鍵選格｜1~9 填字｜N 筆記｜Backspace 清除";
  }

  function fmtTime(sec) {
    const m = Math.floor(sec / 60);
    const s = sec % 60;
    return `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
  }
  function loadRec() {
    try { return JSON.parse(localStorage.getItem(STORAGE_KEY) || "{}"); } catch { return {}; }
  }
  function saveRec(d, sec) {
    const rec = loadRec();
    if (rec[d] == null || sec < rec[d]) {
      rec[d] = sec;
      try { localStorage.setItem(STORAGE_KEY, JSON.stringify(rec)); } catch {}
    }
    renderRec();
  }
  function renderRec() {
    const r = loadRec();
    const f = (v) => (v != null ? fmtTime(v) : "--");
    bestLineEl.textContent = `🏆 最快：初級 ${f(r.easy)}｜中級 ${f(r.medium)}｜高級 ${f(r.hard)}`;
  }

  // 數獨生成（隨機洗牌回溯產生完整合法盤面）
  function shuffle(arr) {
    for (let i = arr.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [arr[i], arr[j]] = [arr[j], arr[i]];
    }
    return arr;
  }
  function canPlace(g, r, c, v) {
    for (let i = 0; i < 9; i++) {
      if (g[r][i] === v || g[i][c] === v) return false;
    }
    const br = Math.floor(r / 3) * 3, bc = Math.floor(c / 3) * 3;
    for (let dr = 0; dr < 3; dr++) {
      for (let dc = 0; dc < 3; dc++) {
        if (g[br + dr][bc + dc] === v) return false;
      }
    }
    return true;
  }
  function solveFill(g) {
    for (let r = 0; r < 9; r++) {
      for (let c = 0; c < 9; c++) {
        if (g[r][c] === 0) {
          const nums = shuffle([1, 2, 3, 4, 5, 6, 7, 8, 9]);
          for (const n of nums) {
            if (canPlace(g, r, c, n)) {
              g[r][c] = n;
              if (solveFill(g)) return true;
              g[r][c] = 0;
            }
          }
          return false;
        }
      }
    }
    return true;
  }

  function countSolutions(g, limit = 2) {
    let bestR = -1, bestC = -1, bestCands = null;
    for (let r = 0; r < 9; r++) {
      for (let c = 0; c < 9; c++) {
        if (g[r][c] !== 0) continue;
        const cands = [];
        for (let n = 1; n <= 9; n++) {
          if (canPlace(g, r, c, n)) cands.push(n);
        }
        if (cands.length === 0) return 0;
        if (!bestCands || cands.length < bestCands.length) {
          bestR = r; bestC = c; bestCands = cands;
          if (cands.length === 1) break;
        }
      }
      if (bestCands && bestCands.length === 1) break;
    }
    if (!bestCands) return 1;
    let total = 0;
    for (const n of bestCands) {
      g[bestR][bestC] = n;
      total += countSolutions(g, limit - total);
      g[bestR][bestC] = 0;
      if (total >= limit) return total;
    }
    return total;
  }

  function generatePuzzle(d) {
    const full = Array.from({ length: 9 }, () => Array(9).fill(0));
    solveFill(full);
    solution = full.map((row) => [...row]);
    board = full.map((row) => [...row]);
    const coords = shuffle(Array.from({ length: 81 }, (_, i) => [Math.floor(i / 9), i % 9]));
    const targetRemovals = 81 - CLUES[d];
    let removed = 0;
    for (const [r, c] of coords) {
      if (removed >= targetRemovals) break;
      const backup = board[r][c];
      board[r][c] = 0;
      const testGrid = board.map((row) => [...row]);
      if (countSolutions(testGrid, 2) === 1) {
        removed++;
      } else {
        board[r][c] = backup;
      }
    }
    given = board.map((row) => row.map((v) => v !== 0));
    notes = Array.from({ length: 9 }, () => Array.from({ length: 9 }, () => new Set()));
  }

  function hasConflict(r, c, v) {
    if (v === 0) return false;
    for (let i = 0; i < 9; i++) {
      if (i !== c && board[r][i] === v) return true;
      if (i !== r && board[i][c] === v) return true;
    }
    const br = Math.floor(r / 3) * 3, bc = Math.floor(c / 3) * 3;
    for (let dr = 0; dr < 3; dr++) {
      for (let dc = 0; dc < 3; dc++) {
        const nr = br + dr, nc = bc + dc;
        if ((nr !== r || nc !== c) && board[nr][nc] === v) return true;
      }
    }
    return false;
  }

  function renderBoard() {
    // 保留 overlay 元素，重建 81 格
    const existingCells = boardBoxEl.querySelectorAll(".cell");
    existingCells.forEach((el) => el.remove());

    const selVal = board[sel.r][sel.c];
    let emptyCnt = 0;
    const counts = Array(10).fill(0);

    for (let r = 0; r < 9; r++) {
      for (let c = 0; c < 9; c++) {
        const v = board[r][c];
        if (v === 0) emptyCnt++;
        else counts[v]++;

        const div = document.createElement("div");
        let cls = "cell";
        if (given[r][c]) cls += " given";
        if (c === 2 || c === 5) cls += " br";
        if (r === 2 || r === 5) cls += " bb";
        const sameBox = Math.floor(r / 3) === Math.floor(sel.r / 3) && Math.floor(c / 3) === Math.floor(sel.c / 3);
        if (r === sel.r || c === sel.c || sameBox) cls += " peer";
        if (selVal > 0 && v === selVal) cls += " same-num";
        if (r === sel.r && c === sel.c) cls += " selected";
        if (v > 0 && !given[r][c] && (v !== solution[r][c] || hasConflict(r, c, v))) cls += " conflict";
        div.className = cls;

        if (v > 0) {
          div.textContent = String(v);
        } else if (notes[r][c].size > 0) {
          const ng = document.createElement("div");
          ng.className = "notes-grid";
          for (let n = 1; n <= 9; n++) {
            const sp = document.createElement("span");
            sp.textContent = notes[r][c].has(n) ? String(n) : "";
            ng.appendChild(sp);
          }
          div.appendChild(ng);
        }

        div.addEventListener("pointerdown", () => {
          sel = { r, c };
          renderBoard();
        });
        boardBoxEl.insertBefore(div, overlayEl);
      }
    }

    valEmptyEl.textContent = String(emptyCnt);
    valMistakesEl.textContent = String(mistakes);

    // 更新數字鍵盤剩餘數量
    numpadEl.innerHTML = "";
    for (let n = 1; n <= 9; n++) {
      const rem = Math.max(0, 9 - counts[n]);
      const btn = document.createElement("button");
      btn.className = "num-btn" + (rem === 0 ? " done" : "");
      btn.innerHTML = `<span>${n}</span><span class="num-rem">剩${rem}</span>`;
      btn.addEventListener("click", () => inputNumber(n));
      numpadEl.appendChild(btn);
    }
  }

  function clearPeerNotes(r, c, n) {
    for (let i = 0; i < 9; i++) {
      notes[r][i].delete(n);
      notes[i][c].delete(n);
    }
    const br = Math.floor(r / 3) * 3, bc = Math.floor(c / 3) * 3;
    for (let dr = 0; dr < 3; dr++) for (let dc = 0; dc < 3; dc++) notes[br + dr][bc + dc].delete(n);
  }

  function checkSolved() {
    for (let r = 0; r < 9; r++) {
      for (let c = 0; c < 9; c++) {
        if (board[r][c] === 0 || hasConflict(r, c, board[r][c])) return false;
      }
    }
    solved = true;
    if (timerId) clearInterval(timerId);
    saveRec(diff, elapsed);
    [523, 659, 784, 1046].forEach((f, i) => beep(f, 0.16, "triangle", 0.13, i * 0.08));
    if (touchMode && navigator.vibrate) try { navigator.vibrate([25, 30, 45]); } catch {}
    const nameMap = { easy: "初級", medium: "中級", hard: "高級" };
    ovDescEl.textContent = `難度：${nameMap[diff]}｜耗時：${fmtTime(elapsed)}｜失誤：${mistakes} 次`;
    overlayEl.classList.add("show");
    return true;
  }

  function inputNumber(n) {
    if (solved) return;
    const { r, c } = sel;
    if (given[r][c]) return;

    history.push({ r, c, prevVal: board[r][c], prevNotes: new Set(notes[r][c]) });
    if (history.length > 40) history.shift();

    if (notesMode) {
      if (board[r][c] !== 0) board[r][c] = 0;
      if (notes[r][c].has(n)) notes[r][c].delete(n);
      else notes[r][c].add(n);
      beep(660, 0.04, "sine", 0.06);
      renderBoard();
      return;
    }

    board[r][c] = n;
    notes[r][c].clear();
    if (n !== solution[r][c]) {
      mistakes++;
      beep(190, 0.14, "sawtooth", 0.1);
      if (touchMode && navigator.vibrate) try { navigator.vibrate(40); } catch {}
    } else {
      clearPeerNotes(r, c, n);
      beep(540 + n * 25, 0.07, "triangle", 0.09);
      if (touchMode && navigator.vibrate) try { navigator.vibrate(12); } catch {}
    }
    renderBoard();
    checkSolved();
  }

  function eraseCell() {
    if (solved) return;
    const { r, c } = sel;
    if (given[r][c]) return;
    history.push({ r, c, prevVal: board[r][c], prevNotes: new Set(notes[r][c]) });
    board[r][c] = 0;
    notes[r][c].clear();
    beep(320, 0.05, "sine", 0.07);
    renderBoard();
  }

  function undo() {
    if (solved || history.length === 0) return;
    const last = history.pop();
    board[last.r][last.c] = last.prevVal;
    notes[last.r][last.c] = last.prevNotes;
    sel = { r: last.r, c: last.c };
    beep(380, 0.05, "sine", 0.07);
    renderBoard();
  }

  function giveHint() {
    if (solved) return;
    let target = null;
    if (!given[sel.r][sel.c] && board[sel.r][sel.c] !== solution[sel.r][sel.c]) {
      target = [sel.r, sel.c];
    } else {
      const empties = [];
      for (let r = 0; r < 9; r++) {
        for (let c = 0; c < 9; c++) {
          if (board[r][c] !== solution[r][c]) empties.push([r, c]);
        }
      }
      if (empties.length) target = empties[Math.floor(Math.random() * empties.length)];
    }
    if (!target) return;
    const [r, c] = target;
    sel = { r, c };
    board[r][c] = solution[r][c];
    notes[r][c].clear();
    clearPeerNotes(r, c, board[r][c]);
    beep(880, 0.1, "sine", 0.1);
    renderBoard();
    checkSolved();
  }

  function startNewGame(newDiff = diff) {
    diff = newDiff;
    if (timerId) clearInterval(timerId);
    solved = false;
    mistakes = 0;
    history = [];
    elapsed = 0;
    startTs = performance.now();
    overlayEl.classList.remove("show");
    document.querySelectorAll(".pill[data-diff]").forEach((b) => {
      b.classList.toggle("active", b.dataset.diff === diff);
    });
    generatePuzzle(diff);
    sel = { r: 0, c: 0 };
    valTimeEl.textContent = "00:00";
    timerId = setInterval(() => {
      if (solved) return;
      elapsed = Math.floor((performance.now() - startTs) / 1000);
      valTimeEl.textContent = fmtTime(elapsed);
    }, 500);
    renderRec();
    renderBoard();
  }

  window.addEventListener("keydown", (e) => {
    if (solved) return;
    if (e.key >= "1" && e.key <= "9") { e.preventDefault(); inputNumber(Number(e.key)); }
    else if (e.key === "Backspace" || e.key === "Delete" || e.key === "0") { e.preventDefault(); eraseCell(); }
    else if (e.key === "ArrowUp") { e.preventDefault(); sel.r = (sel.r + 8) % 9; renderBoard(); }
    else if (e.key === "ArrowDown") { e.preventDefault(); sel.r = (sel.r + 1) % 9; renderBoard(); }
    else if (e.key === "ArrowLeft") { e.preventDefault(); sel.c = (sel.c + 8) % 9; renderBoard(); }
    else if (e.key === "ArrowRight") { e.preventDefault(); sel.c = (sel.c + 1) % 9; renderBoard(); }
    else if (e.key === "n" || e.key === "N") {
      notesMode = !notesMode;
      btnNotesEl.classList.toggle("notes-on", notesMode);
      btnNotesEl.textContent = `✏️ 筆記：${notesMode ? "開" : "關"}`;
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

  document.querySelectorAll(".pill[data-diff]").forEach((b) => {
    b.addEventListener("click", () => startNewGame(b.dataset.diff));
  });
  btnNotesEl.addEventListener("click", () => {
    notesMode = !notesMode;
    btnNotesEl.classList.toggle("notes-on", notesMode);
    btnNotesEl.textContent = `✏️ 筆記：${notesMode ? "開" : "關"}`;
  });
  document.getElementById("btnErase").addEventListener("click", eraseCell);
  document.getElementById("btnUndo").addEventListener("click", undo);
  document.getElementById("btnHint").addEventListener("click", giveHint);
  document.getElementById("btnNew").addEventListener("click", () => startNewGame(diff));
  document.getElementById("btnOvNext").addEventListener("click", () => startNewGame(diff));

  setTouchMode(detectTouchDevice(), "auto");
  startNewGame("easy");
})();
</script>
</body>
</html>
"""
