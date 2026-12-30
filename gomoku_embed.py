"""經典五子棋（Gomoku）— 自包含 HTML5/CSS/JS 前端元件產生器（供 Streamlit st.iframe 載入）。

特色：
- 15×15 原木質感棋盤（含天元與四星位）、立體漸層黑白棋子、最後一手紅點標記、五連勝出金光高亮。
- 三種對戰模式：🤖 AI 簡單、🤖 AI 困難（活四／沖四／活三／雙三攻防權重評估）、👥 同機雙人對戰。
- 📱 手機模式自動切換：觸控模式下啟用「先點預覽準星 → 再按落子（或點確認鈕）」防誤觸機制，15×15 細格也能精準落子！
- Web Audio API 擬真落子清脆音效與 localStorage 勝場戰績紀錄。
"""

from __future__ import annotations


def build_gomoku_iframe_html() -> str:
    """回傳自包含、無外部依賴的五子棋完整 HTML 字串。"""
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
    background: linear-gradient(160deg, #451a03 0%, #291002 100%);
    border: 2px solid #d97706;
    border-radius: 16px;
    padding: 12px;
    color: #fef3c7;
    box-shadow: 0 12px 30px rgba(41, 16, 2, 0.45);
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
    background: rgba(254, 243, 199, 0.12);
    color: #fde68a;
    border: 1px solid rgba(245, 158, 11, 0.45);
    border-radius: 8px;
    padding: 5px 9px;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
    font-family: inherit;
    touch-action: manipulation;
  }
  .pill:hover { background: rgba(254, 243, 199, 0.22); }
  .pill.active {
    background: #f59e0b;
    color: #291002;
    border-color: #fef3c7;
  }
  .mode-badge {
    font-size: 11px;
    font-weight: 700;
    padding: 2px 7px;
    border-radius: 999px;
    background: rgba(254, 243, 199, 0.16);
    color: #fde68a;
    border: 1px solid rgba(245, 158, 11, 0.45);
    cursor: pointer;
    touch-action: manipulation;
  }
  .mode-badge.touch {
    background: #38bdf8;
    color: #082f49;
    border-color: #bae6fd;
  }

  .status-banner {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 6px;
    background: rgba(0, 0, 0, 0.32);
    border: 1px solid rgba(245, 158, 11, 0.35);
    border-radius: 10px;
    padding: 7px 12px;
    font-size: 13.5px;
    font-weight: 800;
  }

  .board-wrap {
    margin: 0 auto;
    padding: 6px;
    border-radius: 10px;
    background: linear-gradient(135deg, #eab676, #d49a52);
    border: 3px solid #92400e;
    box-shadow: inset 0 0 14px rgba(120, 53, 15, 0.45);
  }
  canvas#board {
    display: block;
    width: min(440px, calc(100vw - 52px));
    height: min(440px, calc(100vw - 52px));
    cursor: pointer;
    touch-action: manipulation;
  }

  .mobile-confirm {
    display: none;
    align-items: center;
    justify-content: center;
    gap: 8px;
    background: rgba(0, 0, 0, 0.32);
    border: 1px solid rgba(56, 189, 248, 0.45);
    border-radius: 10px;
    padding: 7px 10px;
  }
  .mobile-confirm.open { display: flex; }
  .confirm-btn {
    flex: 1;
    min-height: 42px;
    border-radius: 9px;
    border: none;
    font-size: 14px;
    font-weight: 900;
    cursor: pointer;
    font-family: inherit;
    background: #f59e0b;
    color: #291002;
    touch-action: manipulation;
  }
  .confirm-btn:disabled { opacity: 0.45; cursor: default; }

  .footer {
    font-size: 11.5px;
    color: #fde68a;
    background: rgba(0, 0, 0, 0.28);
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
      <button class="pill active" data-mode="ai_hard">🤖 AI 困難</button>
      <button class="pill" data-mode="ai_easy">🤖 AI 簡單</button>
      <button class="pill" data-mode="pvp">👥 雙人對戰</button>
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

  <div class="status-banner">
    <span id="turnLabel">⚫ 黑棋回合（請落子）</span>
    <div class="btn-group">
      <button class="pill" id="btnUndo">↩️ 悔棋</button>
      <button class="pill" id="btnRestart">🔄 開新局</button>
    </div>
  </div>

  <div class="board-wrap">
    <canvas id="board" width="450" height="450"></canvas>
  </div>

  <div class="mobile-confirm" id="mobileConfirm">
    <span style="font-size:12px; color:#bae6fd;" id="previewTip">📱 先輕點棋盤預覽落點，再按確認落子</span>
    <button class="confirm-btn" id="btnConfirmMove" disabled>✅ 確認落子</button>
  </div>

  <div class="footer">
    <span id="recBanner">🏆 戰績：勝 AI 0 場｜敗 0 場｜雙人對局 0 場</span>
    <span id="hintLine">💡 黑棋先手，率先連成五子獲勝</span>
  </div>
</div>

<script>
(() => {
  const N = 15;
  const PAD = 22;
  const STORAGE_KEY = "gomoku_records_v1";
  const SOUND_KEY = "gomoku_sound_v1";

  let mode = "ai_hard"; // ai_hard | ai_easy | pvp
  let board = [];       // 0 empty, 1 black, 2 white
  let history = [];     // [{r, c, p}]
  let turn = 1;         // 1 black, 2 white
  let gameOver = false;
  let winLine = [];
  let hoverCell = null;
  let pendingCell = null; // 手機防誤觸預覽格
  let aiThinking = false;
  let aiTimerId = null;
  let touchMode = false;
  let touchModeOverride = null;

  const canvas = document.getElementById("board");
  const ctx = canvas.getContext("2d");
  const turnLabelEl = document.getElementById("turnLabel");
  const recBannerEl = document.getElementById("recBanner");
  const hintLineEl = document.getElementById("hintLine");
  const mobileConfirmEl = document.getElementById("mobileConfirm");
  const btnConfirmMoveEl = document.getElementById("btnConfirmMove");
  const previewTipEl = document.getElementById("previewTip");
  const chkSoundEl = document.getElementById("chkSound");
  const chkTouchModeEl = document.getElementById("chkTouchMode");
  const modeBadgeEl = document.getElementById("modeBadge");

  // 落子音效
  let audioCtx = null;
  try { if (localStorage.getItem(SOUND_KEY) === "0") chkSoundEl.checked = false; } catch {}
  chkSoundEl.addEventListener("change", () => {
    try { localStorage.setItem(SOUND_KEY, chkSoundEl.checked ? "1" : "0"); } catch {}
  });
  function playStone(pitch = 320) {
    if (!chkSoundEl.checked) return;
    try {
      const Ctx = window.AudioContext || window.webkitAudioContext;
      if (!Ctx) return;
      if (!audioCtx) audioCtx = new Ctx();
      if (audioCtx.state === "suspended") audioCtx.resume();
      const t0 = audioCtx.currentTime;
      const osc = audioCtx.createOscillator();
      const g = audioCtx.createGain();
      osc.type = "triangle";
      osc.frequency.setValueAtTime(pitch, t0);
      osc.frequency.exponentialRampToValueAtTime(110, t0 + 0.055);
      g.gain.setValueAtTime(0.16, t0);
      g.gain.exponentialRampToValueAtTime(0.001, t0 + 0.06);
      osc.connect(g); g.connect(audioCtx.destination);
      osc.start(t0); osc.stop(t0 + 0.07);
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
    mobileConfirmEl.classList.toggle("open", touchMode);
    modeBadgeEl.classList.toggle("touch", touchMode);
    modeBadgeEl.textContent = `${source === "auto" ? "自動" : "手動"}：${touchMode ? "手機" : "桌機"}`;
    if (!touchMode) {
      pendingCell = null;
      btnConfirmMoveEl.disabled = true;
    }
    hintLineEl.textContent = touchMode
      ? "📱 手機防誤觸：先點棋盤瞄準，再點同一格或按「確認落子」"
      : "🖱️ 滑鼠直接點擊交叉點落子｜黑棋先手五連獲勝";
    draw();
  }

  function loadRec() {
    try { return JSON.parse(localStorage.getItem(STORAGE_KEY) || '{"aiWin":0,"aiLose":0,"pvp":0}'); }
    catch { return { aiWin: 0, aiLose: 0, pvp: 0 }; }
  }
  function saveRec(result) {
    const rec = loadRec();
    if (result === "aiWin") rec.aiWin = (rec.aiWin || 0) + 1;
    else if (result === "aiLose") rec.aiLose = (rec.aiLose || 0) + 1;
    else if (result === "pvp") rec.pvp = (rec.pvp || 0) + 1;
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(rec)); } catch {}
    renderRec();
  }
  function renderRec() {
    const r = loadRec();
    recBannerEl.textContent = `🏆 戰績：勝 AI ${r.aiWin || 0} 場｜敗 ${r.aiLose || 0} 場｜雙人對局 ${r.pvp || 0} 場`;
  }

  function checkWinFrom(r, c, p) {
    const dirs = [[1, 0], [0, 1], [1, 1], [1, -1]];
    for (const [dr, dc] of dirs) {
      const cells = [[r, c]];
      for (const s of [1, -1]) {
        let nr = r + dr * s, nc = c + dc * s;
        while (nr >= 0 && nr < N && nc >= 0 && nc < N && board[nr][nc] === p) {
          cells.push([nr, nc]);
          nr += dr * s; nc += dc * s;
        }
      }
      if (cells.length >= 5) return cells;
    }
    return null;
  }

  // 五子棋啟發式 AI 評分
  function evalLine(r, c, dr, dc, p) {
    let count = 1, open = 0;
    for (const s of [1, -1]) {
      let nr = r + dr * s, nc = c + dc * s;
      while (nr >= 0 && nr < N && nc >= 0 && nc < N && board[nr][nc] === p) {
        count++; nr += dr * s; nc += dc * s;
      }
      if (nr >= 0 && nr < N && nc >= 0 && nc < N && board[nr][nc] === 0) open++;
    }
    if (count >= 5) return 1000000;
    if (count === 4 && open === 2) return 120000;
    if (count === 4 && open === 1) return 18000;
    if (count === 3 && open === 2) return 14000;
    if (count === 3 && open === 1) return 1200;
    if (count === 2 && open === 2) return 900;
    if (count === 2 && open === 1) return 120;
    return open * 12;
  }

  function scorePoint(r, c, p) {
    const dirs = [[1, 0], [0, 1], [1, 1], [1, -1]];
    let total = 0;
    for (const [dr, dc] of dirs) total += evalLine(r, c, dr, dc, p);
    return total;
  }

  function chooseAiMove() {
    const cands = [];
    for (let r = 0; r < N; r++) {
      for (let c = 0; c < N; c++) {
        if (board[r][c] !== 0) continue;
        let near = false;
        for (let dr = -2; dr <= 2 && !near; dr++) {
          for (let dc = -2; dc <= 2 && !near; dc++) {
            const nr = r + dr, nc = c + dc;
            if (nr >= 0 && nr < N && nc >= 0 && nc < N && board[nr][nc] !== 0) near = true;
          }
        }
        if (near) cands.push([r, c]);
      }
    }
    if (cands.length === 0) return [7, 7];

    const scored = cands.map(([r, c]) => {
      const atk = scorePoint(r, c, 2);
      const def = scorePoint(r, c, 1);
      const centerBonus = 14 - (Math.abs(r - 7) + Math.abs(c - 7));
      const val = atk >= 1000000 ? 9000000 : (def >= 1000000 ? 8000000 : atk * 1.12 + def * 1.0 + centerBonus);
      return { r, c, val };
    });
    scored.sort((a, b) => b.val - a.val);

    if (mode === "ai_easy") {
      const pool = scored.slice(0, Math.min(4, scored.length));
      const pick = pool[Math.floor(Math.random() * pool.length)];
      return [pick.r, pick.c];
    }
    const topVal = scored[0].val;
    const ties = scored.filter((s) => s.val >= topVal * 0.96);
    const pick = ties[Math.floor(Math.random() * ties.length)];
    return [pick.r, pick.c];
  }

  function placeStone(r, c) {
    if (gameOver || board[r][c] !== 0) return;
    board[r][c] = turn;
    history.push({ r, c, p: turn });
    pendingCell = null;
    btnConfirmMoveEl.disabled = true;
    playStone(turn === 1 ? 300 : 390);
    if (touchMode && navigator.vibrate) try { navigator.vibrate(14); } catch {}

    const win = checkWinFrom(r, c, turn);
    if (win) {
      gameOver = true;
      winLine = win;
      if (mode === "pvp") {
        turnLabelEl.textContent = turn === 1 ? "🎉 黑棋獲勝！" : "🎉 白棋獲勝！";
        saveRec("pvp");
      } else if (turn === 1) {
        turnLabelEl.textContent = "🎉 恭喜！你擊敗了電腦 AI！";
        saveRec("aiWin");
      } else {
        turnLabelEl.textContent = "🤖 電腦 AI 獲勝！再戰一局吧";
        saveRec("aiLose");
      }
      draw();
      return;
    }

    if (history.length >= N * N) {
      gameOver = true;
      turnLabelEl.textContent = "🤝 平局！棋盤已滿";
      draw();
      return;
    }

    turn = turn === 1 ? 2 : 1;
    updateTurnText();
    draw();

    if (mode !== "pvp" && turn === 2 && !gameOver) {
      aiThinking = true;
      turnLabelEl.textContent = "🤖 電腦思考中...";
      if (aiTimerId !== null) clearTimeout(aiTimerId);
      aiTimerId = setTimeout(() => {
        aiTimerId = null;
        aiThinking = false;
        if (gameOver) return;
        const [ar, ac] = chooseAiMove();
        placeStone(ar, ac);
      }, 260);
    }
  }

  function updateTurnText() {
    if (gameOver) return;
    if (mode === "pvp") {
      turnLabelEl.textContent = turn === 1 ? "⚫ 黑棋回合" : "⚪ 白棋回合";
    } else {
      turnLabelEl.textContent = turn === 1 ? "⚫ 輪到你（黑棋）" : "⚪ 電腦回合（白棋）";
    }
  }

  function draw() {
    const step = (canvas.width - PAD * 2) / (N - 1);
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // 格線
    ctx.strokeStyle = "#5c2d0c";
    ctx.lineWidth = 1.2;
    for (let i = 0; i < N; i++) {
      const p = PAD + i * step;
      ctx.beginPath(); ctx.moveTo(PAD, p); ctx.lineTo(canvas.width - PAD, p); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(p, PAD); ctx.lineTo(p, canvas.height - PAD); ctx.stroke();
    }
    // 星位
    ctx.fillStyle = "#5c2d0c";
    for (const [sr, sc] of [[3,3],[3,11],[7,7],[11,3],[11,11]]) {
      ctx.beginPath(); ctx.arc(PAD + sc * step, PAD + sr * step, 3.6, 0, Math.PI * 2); ctx.fill();
    }

    // 預覽準星（桌機 hover 或 手機待確認落點）
    const preview = pendingCell || (!touchMode ? hoverCell : null);
    if (preview && !gameOver && !aiThinking && board[preview.r][preview.c] === 0) {
      const px = PAD + preview.c * step, py = PAD + preview.r * step;
      ctx.save();
      ctx.strokeStyle = pendingCell ? "#0284c7" : "rgba(15, 23, 42, 0.55)";
      ctx.lineWidth = pendingCell ? 2.5 : 1.6;
      ctx.beginPath(); ctx.arc(px, py, step * 0.44, 0, Math.PI * 2); ctx.stroke();
      ctx.fillStyle = turn === 1 ? "rgba(15, 23, 42, 0.35)" : "rgba(255, 255, 255, 0.55)";
      ctx.beginPath(); ctx.arc(px, py, step * 0.36, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
    }

    // 棋子
    const winSet = new Set(winLine.map(([r, c]) => `${r},${c}`));
    const last = history.length ? history[history.length - 1] : null;
    for (let r = 0; r < N; r++) {
      for (let c = 0; c < N; c++) {
        const p = board[r][c];
        if (p === 0) continue;
        const cx = PAD + c * step, cy = PAD + r * step;
        const rad = step * 0.44;
        const grad = ctx.createRadialGradient(cx - rad * 0.32, cy - rad * 0.32, rad * 0.1, cx, cy, rad);
        if (p === 1) {
          grad.addColorStop(0, "#64748b");
          grad.addColorStop(0.35, "#1e293b");
          grad.addColorStop(1, "#020617");
        } else {
          grad.addColorStop(0, "#ffffff");
          grad.addColorStop(0.7, "#e2e8f0");
          grad.addColorStop(1, "#94a3b8");
        }
        ctx.fillStyle = grad;
        ctx.beginPath(); ctx.arc(cx, cy, rad, 0, Math.PI * 2); ctx.fill();

        if (winSet.has(`${r},${c}`)) {
          ctx.strokeStyle = "#fde047";
          ctx.lineWidth = 3;
          ctx.beginPath(); ctx.arc(cx, cy, rad + 1, 0, Math.PI * 2); ctx.stroke();
        } else if (last && last.r === r && last.c === c) {
          ctx.fillStyle = "#ef4444";
          ctx.beginPath(); ctx.arc(cx, cy, 3.6, 0, Math.PI * 2); ctx.fill();
        }
      }
    }
  }

  function cellFromEvent(e) {
    const rect = canvas.getBoundingClientRect();
    const scale = canvas.width / rect.width;
    const x = (e.clientX - rect.left) * scale;
    const y = (e.clientY - rect.top) * scale;
    const step = (canvas.width - PAD * 2) / (N - 1);
    const c = Math.round((x - PAD) / step);
    const r = Math.round((y - PAD) / step);
    if (r < 0 || r >= N || c < 0 || c >= N) return null;
    return { r, c };
  }

  canvas.addEventListener("pointermove", (e) => {
    if (e.pointerType !== "mouse") return;
    hoverCell = cellFromEvent(e);
    draw();
  });
  canvas.addEventListener("pointerleave", () => { hoverCell = null; draw(); });

  canvas.addEventListener("pointerdown", (e) => {
    if (gameOver || aiThinking) return;
    const pos = cellFromEvent(e);
    if (!pos || board[pos.r][pos.c] !== 0) return;

    if (touchMode) {
      if (pendingCell && pendingCell.r === pos.r && pendingCell.c === pos.c) {
        placeStone(pos.r, pos.c);
      } else {
        pendingCell = pos;
        btnConfirmMoveEl.disabled = false;
        previewTipEl.textContent = `已瞄準第 ${pos.r + 1} 列、第 ${pos.c + 1} 欄`;
        draw();
      }
    } else {
      placeStone(pos.r, pos.c);
    }
  });

  btnConfirmMoveEl.addEventListener("click", () => {
    if (pendingCell && !gameOver && !aiThinking) {
      placeStone(pendingCell.r, pendingCell.c);
    }
  });

  function undo() {
    if (aiTimerId !== null) {
      clearTimeout(aiTimerId);
      aiTimerId = null;
      aiThinking = false;
    }
    if (history.length === 0) return;
    const steps = (mode !== "pvp" && history.length >= 2 && !gameOver && turn === 1) ? 2 : 1;
    for (let i = 0; i < steps && history.length > 0; i++) {
      const last = history.pop();
      board[last.r][last.c] = 0;
      turn = last.p;
    }
    gameOver = false;
    winLine = [];
    pendingCell = null;
    btnConfirmMoveEl.disabled = true;
    updateTurnText();
    draw();
  }

  function startNewGame(newMode = mode) {
    if (aiTimerId !== null) {
      clearTimeout(aiTimerId);
      aiTimerId = null;
    }
    mode = newMode;
    board = Array.from({ length: N }, () => Array(N).fill(0));
    history = [];
    turn = 1;
    gameOver = false;
    winLine = [];
    pendingCell = null;
    aiThinking = false;
    btnConfirmMoveEl.disabled = true;
    document.querySelectorAll(".pill[data-mode]").forEach((b) => {
      b.classList.toggle("active", b.dataset.mode === mode);
    });
    updateTurnText();
    renderRec();
    draw();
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

  document.querySelectorAll(".pill[data-mode]").forEach((b) => {
    b.addEventListener("click", () => startNewGame(b.dataset.mode));
  });
  document.getElementById("btnUndo").addEventListener("click", undo);
  document.getElementById("btnRestart").addEventListener("click", () => startNewGame(mode));

  setTouchMode(detectTouchDevice(), "auto");
  startNewGame("ai_hard");
})();
</script>
</body>
</html>
"""
