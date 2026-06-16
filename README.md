# 🎮 连连看 | Lianliankan

> 🇨🇳 **中文说明**  |  🇺🇸 **English Version below**

---

## 📖 简介 | Introduction

基于 Pygame 的**连连看游戏**，经典休闲玩法。8×8 棋盘，16 种图案，每种 4 个，通过不超过两个拐点的路径连接相同图案即可消除。

A **Lianliankan (Match-Connect) game** built with Pygame. Classic casual gameplay on an 8×8 board with 16 tile types (4 copies each). Match identical tiles by connecting them with a path of at most 2 turns.

## 🎮 游戏画面 | Screenshot

![游戏画面](game.png)

---

## 🚀 使用方法 | How to Use

1. 📦 安装依赖：`pip install pygame`
2. ▶️ 运行游戏：`python llk.py`
3. 🖱️ 鼠标点击选择两个相同图案，若可通过不超过两个拐点的路径连通则消除
4. 🔄 洗牌按钮可重新排列剩余图案（共 3 次机会）
5. ⏱️ 初始时间 120 秒，每次成功消除 +2 秒

1. 📦 Install dependency: `pip install pygame`
2. ▶️ Run the game: `python llk.py`
3. 🖱️ Click two matching tiles — they are removed if connectable by a path with ≤ 2 turns
4. 🔄 Shuffle button rearranges remaining tiles (3 uses)
5. ⏱️ Start with 120s; each successful match adds +2s