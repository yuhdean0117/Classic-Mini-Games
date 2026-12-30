"""總戰績與成就勳章牆（Trophy Wall）— 彙整 10 款遊戲瀏覽器 localStorage 個人紀錄與 12 枚成就勳章。"""

from __future__ import annotations


def build_trophy_wall_iframe_html() -> str:
    """回傳自包含的總戰績與成就勳章牆 HTML 字串。"""
    return """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<style>
  * { box-sizing: border-box; }
  html, body {
    margin: 0;
    padding: 6px;
    width: 100%;
    background: transparent;
    font-family: "Microsoft JhengHei UI", "Segoe UI", system-ui, sans-serif;
    color: #f8fafc;
  }

  .wrap {
    max-width: 960px;
    margin: 0 auto;
    background: linear-gradient(150deg, #0f172a 0%, #1e1b4b 60%, #172554 100%);
    border: 2px solid #6366f1;
    border-radius: 16px;
    padding: 16px;
    box-shadow: 0 12px 32px rgba(15, 23, 42, 0.4);
    display: flex;
    flex-direction: column;
    gap: 14px;
  }

  .header {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
  }
  .title-box h2 { margin: 0; font-size: 21px; color: #fde047; }
  .title-box p { margin: 3px 0 0; font-size: 12.5px; color: #cbd5e1; }
  .actions { display: flex; gap: 8px; flex-wrap: wrap; }
  .btn {
    background: rgba(255, 255, 255, 0.12);
    color: #f8fafc;
    border: 1px solid rgba(148, 163, 184, 0.45);
    border-radius: 8px;
    padding: 6px 12px;
    font-size: 12.5px;
    font-weight: 700;
    cursor: pointer;
    font-family: inherit;
  }
  .btn:hover { background: rgba(255, 255, 255, 0.22); }
  .btn.danger { border-color: #fb7185; color: #fecdd3; }
  .btn.danger:hover { background: rgba(225, 29, 72, 0.35); }

  .summary-row {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 10px;
  }
  .kpi {
    background: rgba(15, 23, 42, 0.72);
    border: 1px solid rgba(129, 140, 248, 0.4);
    border-radius: 12px;
    padding: 10px 14px;
  }
  .kpi-lbl { font-size: 11.5px; color: #94a3b8; }
  .kpi-val { font-size: 24px; font-weight: 900; color: #fde047; margin-top: 2px; }
  .bar-track {
    height: 8px;
    background: rgba(148, 163, 184, 0.25);
    border-radius: 999px;
    overflow: hidden;
    margin-top: 6px;
  }
  .bar-fill {
    height: 100%;
    background: linear-gradient(90deg, #38bdf8, #818cf8, #f472b6);
    border-radius: 999px;
    transition: width 0.35s ease;
  }

  .sec-title {
    margin: 4px 0 0;
    font-size: 15px;
    font-weight: 800;
    color: #93c5fd;
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .badges-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(210px, 1fr));
    gap: 9px;
  }
  .badge-card {
    background: rgba(15, 23, 42, 0.55);
    border: 1px solid rgba(148, 163, 184, 0.25);
    border-radius: 11px;
    padding: 9px 11px;
    display: flex;
    align-items: center;
    gap: 10px;
    opacity: 0.52;
    filter: grayscale(0.7);
  }
  .badge-card.unlocked {
    opacity: 1;
    filter: none;
    background: linear-gradient(135deg, rgba(99, 102, 241, 0.28), rgba(236, 72, 153, 0.2));
    border-color: #fde047;
    box-shadow: 0 4px 14px rgba(253, 224, 71, 0.16);
  }
  .badge-ico { font-size: 26px; flex-shrink: 0; }
  .badge-name { font-size: 13px; font-weight: 800; color: #f8fafc; }
  .badge-desc { font-size: 11px; color: #cbd5e1; margin-top: 2px; }

  .records-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
    gap: 9px;
  }
  .rec-card {
    background: rgba(15, 23, 42, 0.72);
    border: 1px solid rgba(99, 102, 241, 0.35);
    border-radius: 11px;
    padding: 10px 12px;
  }
  .rec-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 13.5px;
    font-weight: 800;
    color: #e0e7ff;
    margin-bottom: 4px;
  }
  .rec-tag {
    font-size: 10.5px;
    padding: 2px 6px;
    border-radius: 999px;
    background: rgba(148, 163, 184, 0.2);
    color: #94a3b8;
  }
  .rec-tag.played {
    background: rgba(34, 197, 94, 0.22);
    color: #86efac;
  }
  .rec-body { font-size: 12px; color: #cbd5e1; line-height: 1.5; }
</style>
</head>
<body>
<div class="wrap">
  <div class="header">
    <div class="title-box">
      <h2>🏆 懷舊遊樂場・總戰績與成就勳章牆</h2>
      <p>自動讀取你目前瀏覽器中 10 款遊戲的本機紀錄（不寫入伺服器硬碟）</p>
    </div>
    <div class="actions">
      <button class="btn" id="btnRefresh">🔄 重新讀取紀錄</button>
      <button class="btn danger" id="btnClearAll">🗑️ 重設全部紀錄</button>
    </div>
  </div>

  <div class="summary-row">
    <div class="kpi">
      <div class="kpi-lbl">已解鎖成就勳章</div>
      <div class="kpi-val" id="kpiBadges">0 / 12</div>
      <div class="bar-track"><div class="bar-fill" id="barBadges" style="width:0%"></div></div>
    </div>
    <div class="kpi">
      <div class="kpi-lbl">已留下紀錄遊戲</div>
      <div class="kpi-val" id="kpiGames" style="color:#38bdf8;">0 / 10</div>
      <div class="bar-track"><div class="bar-fill" id="barGames" style="width:0%"></div></div>
    </div>
    <div class="kpi">
      <div class="kpi-lbl">玩家稱號</div>
      <div class="kpi-val" id="kpiRank" style="color:#f472b6; font-size:20px;">🎮 遊樂場新手</div>
      <div style="font-size:11px; color:#94a3b8; margin-top:4px;" id="kpiNext">多玩幾款遊戲即可晉升稱號！</div>
    </div>
  </div>

  <div class="sec-title">🏅 成就勳章（12 枚）</div>
  <div class="badges-grid" id="badgesGrid"></div>

  <div class="sec-title">📊 10 款遊戲個人最佳紀錄</div>
  <div class="records-grid" id="recordsGrid"></div>
</div>

<script>
(() => {
  const KEYS = {
    ms: "ms_embed_best_records_v1",
    gem: "gem_match3_records_v1",
    g2048: "game_2048_best_v1",
    tetris: "tetris_records_v1",
    snake: "snake_records_v1",
    sudoku: "sudoku_records_v1",
    gomoku: "gomoku_records_v1",
    breakout: "breakout_records_v1",
    memory: "memory_records_v1",
    dino: "dino_records_v1",
  };

  function readJson(key, fallback) {
    try {
      const raw = localStorage.getItem(key);
      return raw ? JSON.parse(raw) : fallback;
    } catch { return fallback; }
  }
  const fmtSec = (v) => (v != null ? `${v}秒` : "--");
  const fmtMin = (v) => (v != null ? `${String(Math.floor(v / 60)).padStart(2, "0")}:${String(v % 60).padStart(2, "0")}` : "--");

  let clearConfirmPending = false;
  const btnClearEl = document.getElementById("btnClearAll");

  function renderAll() {
    const ms = readJson(KEYS.ms, {});
    const gem = readJson(KEYS.gem, {});
    const g2048 = readJson(KEYS.g2048, {});
    const tetris = readJson(KEYS.tetris, {});
    const snake = readJson(KEYS.snake, {});
    const sudoku = readJson(KEYS.sudoku, {});
    const gomoku = readJson(KEYS.gomoku, {});
    const breakout = readJson(KEYS.breakout, {});
    const memory = readJson(KEYS.memory, {});
    const dino = readJson(KEYS.dino, {});

    const games = [
      {
        name: "💣 經典掃地雷",
        played: ms.beginner != null || ms.intermediate != null || ms.expert != null,
        body: `初級：${fmtSec(ms.beginner)}｜中級：${fmtSec(ms.intermediate)}｜高級：${fmtSec(ms.expert)}`,
      },
      {
        name: "💎 璀璨寶石三消",
        played: (gem.classic || 0) > 0 || (gem.timed || 0) > 0,
        body: `經典：${(gem.classic || 0).toLocaleString()}｜60秒：${(gem.timed || 0).toLocaleString()}｜最大連擊 x${gem.maxCombo || 1}`,
      },
      {
        name: "🔢 經典 2048",
        played: (g2048["4"] || 0) > 0 || (g2048["5"] || 0) > 0,
        body: `4×4 最高：${(g2048["4"] || 0).toLocaleString()}｜5×5 最高：${(g2048["5"] || 0).toLocaleString()}`,
      },
      {
        name: "🧱 俄羅斯方塊",
        played: (tetris.best || 0) > 0,
        body: `最高分：${(tetris.best || 0).toLocaleString()}｜最多消行：${tetris.lines || 0} 行`,
      },
      {
        name: "🐍 經典貪食蛇",
        played: (snake.classic || 0) > 0 || (snake.wrap || 0) > 0 || (snake.rush || 0) > 0 || (snake.maze || 0) > 0,
        body: `撞牆：${snake.classic || 0}｜穿牆：${snake.wrap || 0}｜加速：${snake.rush || 0}｜迷宮：${snake.maze || 0}（第${snake.mazeStage || 0}關）`,
      },
      {
        name: "🧩 經典數獨",
        played: sudoku.easy != null || sudoku.medium != null || sudoku.hard != null,
        body: `初級：${fmtMin(sudoku.easy)}｜中級：${fmtMin(sudoku.medium)}｜高級：${fmtMin(sudoku.hard)}`,
      },
      {
        name: "⚫⚪ 五子棋",
        played: (gomoku.aiWin || 0) > 0 || (gomoku.aiLose || 0) > 0 || (gomoku.pvp || 0) > 0,
        body: `勝 AI：${gomoku.aiWin || 0} 場｜敗：${gomoku.aiLose || 0} 場｜雙人：${gomoku.pvp || 0} 場`,
      },
      {
        name: "🏓 復古打磚塊",
        played: (breakout.best || 0) > 0,
        body: `最高分：${(breakout.best || 0).toLocaleString()}｜最高關卡：第 ${breakout.stage || 1} 關`,
      },
      {
        name: "🃏 3D 記憶翻牌",
        played: Boolean(memory["4x4"] || memory["6x4"] || memory["6x6"]),
        body: `4×4：${memory["4x4"] ? memory["4x4"].moves + "步" : "--"}｜6×4：${memory["6x4"] ? memory["6x4"].moves + "步" : "--"}｜6×6：${memory["6x6"] ? memory["6x6"].moves + "步" : "--"}`,
      },
      {
        name: "🦕 恐龍無盡跑酷",
        played: (dino.best || 0) > 0,
        body: `最遠距離：${(dino.best || 0).toLocaleString()} 分`,
      },
    ];

    const playedCount = games.filter((g) => g.played).length;

    const badges = [
      { ico: "💣", name: "排雷新秀", desc: "任一難度掃地雷破關", ok: ms.beginner != null || ms.intermediate != null || ms.expert != null },
      { ico: "🎖️", name: "拆彈大師", desc: "掃地雷中級或高級破關", ok: ms.intermediate != null || ms.expert != null },
      { ico: "💎", name: "寶石連擊王", desc: "寶石三消達成 4 連擊或 3,000 分", ok: (gem.maxCombo || 1) >= 4 || (gem.classic || 0) >= 3000 || (gem.timed || 0) >= 3000 },
      { ico: "🔢", name: "數字合成家", desc: "2048 單局突破 4,000 分", ok: (g2048["4"] || 0) >= 4000 || (g2048["5"] || 0) >= 4000 },
      { ico: "🧱", name: "方塊建築師", desc: "俄羅斯方塊累計單局消滿 15 行", ok: (tetris.lines || 0) >= 15 || (tetris.best || 0) >= 2500 },
      { ico: "🐍", name: "貪食長龍", desc: "貪食蛇任一模式突破 120 分或迷宮達第 3 關", ok: Math.max(snake.classic || 0, snake.wrap || 0, snake.rush || 0, snake.maze || 0) >= 120 || (snake.mazeStage || 0) >= 3 },
      { ico: "🧩", name: "數獨解謎者", desc: "完成任一難度數獨", ok: sudoku.easy != null || sudoku.medium != null || sudoku.hard != null },
      { ico: "⚫", name: "棋盤勝手", desc: "在五子棋擊敗電腦 AI", ok: (gomoku.aiWin || 0) >= 1 },
      { ico: "🏓", name: "破磚達人", desc: "打磚塊突破第 2 關或達 800 分", ok: (breakout.stage || 1) >= 2 || (breakout.best || 0) >= 800 },
      { ico: "🃏", name: "過目不忘", desc: "完成任一盤面記憶翻牌", ok: Boolean(memory["4x4"] || memory["6x4"] || memory["6x6"]) },
      { ico: "🦕", name: "沙漠飛毛腿", desc: "恐龍跑酷突破 500 分", ok: (dino.best || 0) >= 500 },
      { ico: "👑", name: "全能遊樂場霸主", desc: "至少 6 款遊戲都留下紀錄", ok: playedCount >= 6 },
    ];

    const unlockedCount = badges.filter((b) => b.ok).length;
    document.getElementById("kpiBadges").textContent = `${unlockedCount} / ${badges.length}`;
    document.getElementById("barBadges").style.width = `${(unlockedCount / badges.length) * 100}%`;
    document.getElementById("kpiGames").textContent = `${playedCount} / ${games.length}`;
    document.getElementById("barGames").style.width = `${(playedCount / games.length) * 100}%`;

    let rank = "🎮 遊樂場新手", next = "解鎖 3 枚勳章晉升「街機好手」";
    if (unlockedCount >= 10) { rank = "👑 懷舊遊戲傳奇"; next = "太強了！你幾乎制霸整座遊樂場！"; }
    else if (unlockedCount >= 6) { rank = "🔥 全能電玩高手"; next = `再解鎖 ${10 - unlockedCount} 枚晉升「懷舊遊戲傳奇」`; }
    else if (unlockedCount >= 3) { rank = "⭐ 街機好手"; next = `再解鎖 ${6 - unlockedCount} 枚晉升「全能電玩高手」`; }
    document.getElementById("kpiRank").textContent = rank;
    document.getElementById("kpiNext").textContent = next;

    const bg = document.getElementById("badgesGrid");
    bg.innerHTML = "";
    for (const b of badges) {
      const card = document.createElement("div");
      card.className = "badge-card" + (b.ok ? " unlocked" : "");
      card.innerHTML = `<div class="badge-ico">${b.ico}</div><div><div class="badge-name">${b.name} ${b.ok ? "✅" : "🔒"}</div><div class="badge-desc">${b.desc}</div></div>`;
      bg.appendChild(card);
    }

    const rg = document.getElementById("recordsGrid");
    rg.innerHTML = "";
    for (const g of games) {
      const card = document.createElement("div");
      card.className = "rec-card";
      card.innerHTML = `<div class="rec-head"><span>${g.name}</span><span class="rec-tag ${g.played ? "played" : ""}">${g.played ? "已有紀錄" : "尚未挑戰"}</span></div><div class="rec-body">${g.body}</div>`;
      rg.appendChild(card);
    }
  }

  document.getElementById("btnRefresh").addEventListener("click", renderAll);
  btnClearEl.addEventListener("click", () => {
    if (!clearConfirmPending) {
      clearConfirmPending = true;
      btnClearEl.textContent = "⚠️ 確定清除？再點一次確認";
      setTimeout(() => {
        clearConfirmPending = false;
        btnClearEl.textContent = "🗑️ 重設全部紀錄";
      }, 4000);
      return;
    }
    clearConfirmPending = false;
    btnClearEl.textContent = "🗑️ 重設全部紀錄";
    Object.values(KEYS).forEach((k) => { try { localStorage.removeItem(k); } catch {} });
    renderAll();
  });

  renderAll();
})();
</script>
</body>
</html>
"""
