"""經典懷舊小遊戲網頁合輯（10 合 1 旗艦版 ＋ 總戰績與成就勳章牆｜Streamlit 1.69）。

透過 Streamlit 1.69 `st.iframe` 內嵌十款自包含零延遲遊戲引擎＋總戰績勳章牆：
1. 💣 經典掃地雷（微軟版）
2. 💎 璀璨寶石三消
3. 🔢 經典 2048
4. 🧱 俄羅斯方塊
5. 🐍 經典貪食蛇
6. 🧩 經典數獨
7. ⚫⚪ 五子棋（AI＋雙人）
8. 🏓 復古打磚塊
9. 🃏 3D 記憶翻牌
10. 🦕 恐龍無盡跑酷
11. 🏆 總戰績與成就勳章牆

全數遊戲皆內建 Web Audio API 復古音效、瀏覽器 localStorage 本機紀錄、以及 📱 手機模式自動切換。
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime
import os
from zoneinfo import ZoneInfo

import streamlit as st

from breakout_embed import build_breakout_iframe_html
from dino_embed import build_dino_iframe_html
from game_2048_embed import build_2048_iframe_html
from gem_match3_embed import build_gem_match3_iframe_html
from gomoku_embed import build_gomoku_iframe_html
from memory_embed import build_memory_iframe_html
from minesweeper_embed import build_minesweeper_iframe_html
from snake_embed import build_snake_iframe_html
from sudoku_embed import build_sudoku_iframe_html
from tetris_embed import build_tetris_iframe_html
from trophy_wall_embed import build_trophy_wall_iframe_html

TZ_TW = ZoneInfo("Asia/Taipei")

CORE_FILES = (
    "app.py",
    "minesweeper_embed.py",
    "gem_match3_embed.py",
    "game_2048_embed.py",
    "tetris_embed.py",
    "snake_embed.py",
    "sudoku_embed.py",
    "gomoku_embed.py",
    "breakout_embed.py",
    "memory_embed.py",
    "dino_embed.py",
    "trophy_wall_embed.py",
)

GAME_CATALOG: dict[str, dict[str, object]] = {
    "💣 掃地雷": {
        "builder": build_minesweeper_iframe_html,
        "height": 790,
        "alt": "微軟經典風格掃地雷內嵌互動遊戲棋盤，支援三難度與自訂大小、復古音效、左右中鍵與手機觸控自動切換",
        "guide": (
            "**💣 經典掃地雷（微軟版）**\n"
            "- **桌機**：左鍵翻開、右鍵直接插旗、中鍵／雙擊／左右齊按快速掃雷、`F2` 重開。\n"
            "- **手機（自動切換）**：棋盤下方大按鈕切換翻開／插旗、長按 0.38 秒免切換插旗（附震動）、輕點數字格快速掃雷。\n"
            "- **特色**：初／中／高級＋⚙️ 自訂棋盤（5～24 列 × 5～30 欄）。"
        ),
    },
    "💎 寶石三消": {
        "builder": build_gem_match3_iframe_html,
        "height": 770,
        "alt": "璀璨寶石三消互動遊戲棋盤，支援經典闖關、60秒極速與禪意無限三模式、特殊威力寶石與滑動交換",
        "guide": (
            "**💎 璀璨寶石三消**\n"
            "- **操作**：滑鼠拖曳／點選，或手機手指四方向滑動交換相鄰寶石。\n"
            "- **特殊寶石**：4 連消 `⚡` 3×3 炸彈、L/T 消 `✚` 十字閃電、5 連消 `🌈` 彩虹魔方（交換直接全盤同色消除）。\n"
            "- **模式**：🏆 經典闖關、⏱️ 60秒極速（4/5 消加秒）、🧘 禪意無限。"
        ),
    },
    "🔢 2048": {
        "builder": build_2048_iframe_html,
        "height": 790,
        "alt": "經典 2048 互動遊戲棋盤，支援 4×4 與 5×5 模式、5 步悔棋、手機模式自動切換與滑動操作",
        "guide": (
            "**🔢 經典 2048**\n"
            "- **桌機**：方向鍵 / `WASD` 移動、`Ctrl+Z` 悔棋（最多 5 步）。\n"
            "- **手機（自動切換）**：棋盤四方向滑動，或自動展開下方大方向鍵。\n"
            "- **模式**：支援 `4×4` 與 `5×5`，達成 2048 後可續玩無盡挑戰模式。"
        ),
    },
    "🧱 俄羅斯方塊": {
        "builder": build_tetris_iframe_html,
        "height": 820,
        "alt": "經典俄羅斯方塊互動遊戲，支援 7-Bag 發牌、幽靈落點預覽、暫存方塊、手機模式自動展開掌機大按鍵與手勢操作",
        "guide": (
            "**🧱 經典俄羅斯方塊**\n"
            "- **桌機**：`← →` 移動、`↑ / X` 旋轉、`↓` 軟降、`Space` 瞬落、`C` 暫存、`P` 暫停。\n"
            "- **手機（自動切換）**：展開雙排掌機大按鈕（支援長按連發）＋ 畫布左右滑動・輕點旋轉・下滑瞬落。\n"
            "- **規則**：7-Bag 公平發牌、幽靈落點預覽、Next 3 顆預覽與踢牆旋轉。"
        ),
    },
    "🐍 貪食蛇": {
        "builder": build_snake_iframe_html,
        "height": 840,
        "alt": "經典貪食蛇互動遊戲，支援撞牆、穿牆、加速與10道迷宮闖關模式、限時金星加分、手機模式自動展開大十字鍵與滑動操控",
        "guide": (
            "**🐍 經典貪食蛇**\n"
            "- **桌機**：方向鍵 / `WASD`、`Space` 暫停、`R` 重開。\n"
            "- **手機（自動切換）**：畫布四方向滑動或下方加大十字鍵操控。\n"
            "- **特色**：撞牆／穿牆／加速／**🏰 10 關障礙迷宮闖關（可自由選關）**、限時 `🌟` 金星 +50 分、2 步防自撞緩衝佇列。"
        ),
    },
    "🧩 經典數獨": {
        "builder": build_sudoku_iframe_html,
        "height": 820,
        "alt": "經典數獨互動遊戲，支援初級中級高級自動出題、鉛筆筆記草稿、衝突提醒與手機模式自動切換",
        "guide": (
            "**🧩 經典數獨（Sudoku）**\n"
            "- **桌機**：方向鍵選格、`1~9` 填字、`N` 切換筆記、`Backspace` 清除。\n"
            "- **手機（自動切換）**：自動放大為雙排好按大數字鍵盤＋剩餘可填計數。\n"
            "- **輔助**：同數字高亮、衝突紅字即時提醒、↩️ 悔棋與 💡 智慧提示。"
        ),
    },
    "⚫⚪ 五子棋": {
        "builder": build_gomoku_iframe_html,
        "height": 800,
        "alt": "15乘15經典五子棋互動遊戲，支援AI簡單困難與雙人對戰、悔棋與手機防誤觸確認落子",
        "guide": (
            "**⚫⚪ 五子棋（15×15）**\n"
            "- **對戰**：🤖 AI 困難（活四／活三攻防權重）、🤖 AI 簡單、👥 同機雙人 PK。\n"
            "- **手機防誤觸（自動切換）**：觸控模式下先輕點瞄準準星，再點同一格或按「✅ 確認落子」，不怕點偏！\n"
            "- **特色**：最後一手紅點標記、五連金光高亮與悔棋功能。"
        ),
    },
    "🏓 打磚塊": {
        "builder": build_breakout_iframe_html,
        "height": 790,
        "alt": "復古打磚塊互動遊戲，支援12種手工特色關卡與自由選關、多球加寬穿甲火球道具與手機專屬滑軌區",
        "guide": (
            "**🏓 復古打磚塊（Breakout）**\n"
            "- **桌機**：移動滑鼠或鍵盤 `← →` 控制反彈板、`Space` 發球／暫停。\n"
            "- **手機（自動切換）**：畫布下方展開「專屬拇指滑軌區」，左右滑動完全不遮擋畫面！\n"
            "- **關卡與道具**：**12 種手工特色關卡（含 3 血金磚＋自由選關）**、`M` 多球分裂、`W` 板子加寬、`🔥` 穿甲火球、`❤️` 補命。"
        ),
    },
    "🃏 記憶翻牌": {
        "builder": build_memory_iframe_html,
        "height": 790,
        "alt": "3D記憶翻牌配對互動遊戲，支援4乘4、6乘4與6乘6盤面、立體翻牌動畫與三星評等",
        "guide": (
            "**🃏 3D 記憶翻牌配對**\n"
            "- **盤面**：`4×4`（8 對）、`6×4`（12 對）、`6×6`（18 對）即時切換。\n"
            "- **特色**：CSS 3D 立體翻牌動畫、連對加乘音效與震動回饋、三星評等與最少步數榜。"
        ),
    },
    "🦕 恐龍跑酷": {
        "builder": build_dino_iframe_html,
        "height": 640,
        "alt": "像素恐龍無盡跑酷互動遊戲，支援跳躍蹲下、飛龍障礙、日夜交替與手機雙拇指大按鈕",
        "guide": (
            "**🦕 恐龍無盡跑酷**\n"
            "- **桌機**：`Space / ↑ / W` 跳躍、`↓ / S` 蹲下閃飛龍（空中按 ↓ 快速急降）。\n"
            "- **手機（自動切換）**：自動展開「🦆 蹲下／急降」與「⬆️ 跳躍」雙拇指鍵，輕點畫布也能跳！\n"
            "- **特色**：每 700 分日夜交替、350 分起飛龍出沒、速度隨距離遞增。"
        ),
    },
    "🏆 戰績與勳章": {
        "builder": build_trophy_wall_iframe_html,
        "height": 860,
        "alt": "10款經典遊戲個人總戰績與12枚成就勳章解鎖牆",
        "guide": (
            "**🏆 總戰績與成就勳章牆**\n"
            "- 即時讀取你在目前瀏覽器中 10 款遊戲的本機最高分與破關紀錄。\n"
            "- 內建 **12 枚可解鎖成就勳章** 與 4 階玩家稱號（新手 → 街機好手 → 全能高手 → 懷舊傳奇）。\n"
            "- 所有紀錄僅存在瀏覽器本機，不寫入伺服器硬碟。"
        ),
    },
}


def get_app_version() -> str:
    """以核心檔案最新修改日期作為版本標記（YYYY.MM.DD）。"""
    root_dir = os.path.dirname(os.path.abspath(__file__))
    mtimes: list[float] = []
    for fname in CORE_FILES:
        fpath = os.path.join(root_dir, fname)
        if os.path.isfile(fpath):
            mtimes.append(os.path.getmtime(fpath))
    if not mtimes:
        return datetime.now(TZ_TW).strftime("%Y.%m.%d")
    return datetime.fromtimestamp(max(mtimes), tz=TZ_TW).strftime("%Y.%m.%d")


APP_VERSION = get_app_version()

st.set_page_config(
    page_title=f"經典懷舊小遊戲合輯（10合1）｜v{APP_VERSION}",
    page_icon=":material/sports_esports:",
    layout="wide",
)

st.session_state.setdefault("arcade_last_game", "💣 掃地雷")

# =============================================================================
# 頁首標題與 10 合 1 遊戲快速切換列
# =============================================================================
with st.container(horizontal=True, vertical_alignment="center"):
    st.title("經典懷舊小遊戲網頁合輯", anchor=False)
    st.badge("10 合 1 旗艦版・手機模式自動切換", icon=":material/sports_esports:", color="primary")
    st.badge(f"最終修改版本 v{APP_VERSION}", icon=":material/verified:", color="gray")

picked = st.pills(
    "選擇遊戲",
    options=list(GAME_CATALOG.keys()),
    default=st.session_state["arcade_last_game"],
    selection_mode="single",
    label_visibility="collapsed",
    key="arcade_game_picker",
)
active_game = picked if picked in GAME_CATALOG else st.session_state["arcade_last_game"]
st.session_state["arcade_last_game"] = active_game
active_meta = GAME_CATALOG[active_game]


# =============================================================================
# 側邊欄：目前遊戲專屬速查說明
# =============================================================================
with st.sidebar:
    st.header("🎮 懷舊遊樂場說明", anchor=False)
    st.success(
        "10 款經典遊戲全數為 0 延遲純瀏覽器引擎，支援 **📱 手機模式自動切換**、**🔊 復古音效** 與 **🏆 成就勳章牆**！",
        title="✨ 10 合 1 旗艦版",
        icon=":material/bolt:",
    )
    st.markdown(str(active_meta["guide"]))
    st.divider()
    st.caption(
        "💡 用鍵盤玩 2048、俄羅斯方塊、貪食蛇、數獨、打磚塊、恐龍跑酷時，先點擊遊戲畫面一下即可聚焦鍵盤控制。"
    )
    st.caption(f"最終修改版本：v{APP_VERSION}")


# =============================================================================
# 載入目前選中的遊戲（單一懶載入 iframe，零效能浪費）
# =============================================================================
builder_fn: Callable[[], str] = active_meta["builder"]  # type: ignore[assignment]
st.iframe(
    builder_fn(),
    width="stretch",
    height=int(active_meta["height"]),  # type: ignore[arg-type]
    alt=str(active_meta["alt"]),
)
