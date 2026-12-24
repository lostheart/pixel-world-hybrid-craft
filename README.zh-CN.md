# Pixel World Hybrid Craft (`pixel-world-hybrid-craft`)

<p align="center">
  <a href="README.md">English</a> | <strong>简体中文</strong>
</p>

> **高阶混合像素游戏美术管线 · 开源 Agent Skill & 可复刻工具链**

[![License: MIT + CC0](https://img.shields.io/badge/License-MIT%20(Code)%20%2B%20CC0%20(Art)-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-green.svg)](https://www.python.org/)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md%20Ready-orange.svg)](SKILL.md)

**`pixel-world-hybrid-craft`** 是一套面向 2D/2.5D 像素游戏的**全场景高阶混合像素美术生产管线**。它将 **自研 CC0 3D Z-Buffer 母版（建筑 / 坐骑 / 战斗挥砍 / 中轴大殿内景）**、**七档 1:1 标准人物比例规范**、**零成本白模预演门禁（Whitebox Previs Gate）**、**整身预烘焙精灵表与无损虚拟网格抽帧**、**零 API 成本 HSV 分色倍增（Palette-Swap-First）**、**程序化匾额手术与像素 VFX** 深度融合，让独立开发者、工作室与 AI Agent 能用**极低 API 成本**批量生产**比例 1:1 锁死、无损透明、可直接导入 Godot / Unity / Phaser 的像素游戏世界**。

---

## 实测效果一览

### 1. 盛唐·太极殿早朝议政（16 人动态合图 = 仅 3 次 NB3 贴皮 + 零成本 HSV 四品官服分色 + 程序化特效）

*仅调用 **3 次** NB3（空太极殿内景 1 张 + 独立端坐皇帝 1 张 + 1 条纯蓝基础文官鞠躬条），其余 12 名紫/绯/绿/青四品文官全部由 `palette_swap.py` 零 API 生成，4 名武将侍卫直接零成本复用 `iso8` 8 向表，并叠加程序化匾额精修（`太 极 殿`）、8 帧鹤炉袅烟、宫灯呼吸光晕与动态 Y-Sort。*

| 白模预演门禁（Whitebox Previs · `$0` 验空间） | 最终混合实装（Final Hybrid Scene · 动态预览） |
| :---: | :---: |
| ![Whitebox Previs](samples/showcase_axial_court_previs.png) | ![Final Imperial Court GIF](samples/demo_axial_court_final.gif) |

### 2. 户外 2:1 等距大世界 1:1 比例同框（建筑 + 8 向角色 + 跨物种 4 帧坐骑 + 战斗挥砍）

| 1:1 等距大世界实景同框（动态） | 8 向等距巡航（5 次 NB3 自动镜像 = 8 向） |
| :---: | :---: |
| ![Grand World 1:1 GIF](samples/demo_grand_world_1to1.gif) | ![Iso8 8-Dir Compass GIF](samples/demo_iso8_8dir_compass.gif) |

| 三朝跨物种坐骑 4 帧小跑（白鹿 / 战马 / 边骑） | 2-Bone IK 4 帧拔刀挥砍（`0.0%` 漏色） |
| :---: | :---: |
| ![3-Dynasties Mounts GIF](samples/demo_3dynasties_mounts.gif) | ![Combat Slash GIF](samples/demo_combat_slash.gif) |

| 2:1 等距跨朝代建筑（1:1 锁定 `studio_64` 门洞比例） |
| :---: |
| ![Buildings 1:1 Showcase](samples/showcase_buildings_1to1.png) |

| 七档 1:1 标准人物比例预演（`1m ~ 32px` · 成年头宽 `17–20px` · 站/坐/蹲三态齐平） |
| :---: |
| ![七档 1:1 标准人物比例预演](samples/showcase_body_archetypes_1to1.png) |

---

## 四层高阶混合管线架构

不让单一技术硬抗所有环节，而是让 **AI（NB3）** 与 **确定性代码（Python / Engine）** 各司其职：

```text
+-----------------------------------------------------------------------------+
| Layer 4: 引擎与场景装配层 (Godot 4 / Unity / Phaser 3 / Python Compositor)   |
|   -> 动态 Y-Sort (foot_y 排序)、镜头构图、任意调座/阵型、像素 RPG 对话框       |
+-----------------------------------------------------------------------------+
| Layer 3: 程序化像素 VFX、微图标与匾额精修手术 (100% 确定性代码 · $0 API)      |
|   -> 8 帧袅烟、宫灯呼吸光晕、32×32 UI 图标、3 秒修复 AI 像素汉字乱码匾额       |
+-----------------------------------------------------------------------------+
| Layer 2: 角色、坐骑与群像倍增层 (NB3 锚点 + Palette-Swap-First HSV 换色)      |
|   -> 8 向行走、战斗挥砍、独立端坐君主、纯蓝基础文官 -> 零 API 一变四/一变八    |
+-----------------------------------------------------------------------------+
| Layer 1: 英雄建筑 / 空大殿内景 / 大坐骑 + 无缝底图 (自定义 CC0 母版 + NB3)     |
|   -> 建筑与宏大内景【严格空景】交给 NB3 贴皮；通用重复地砖/道路交给程序无缝平铺 |
+-----------------------------------------------------------------------------+
```

### 实战踩坑总结出的 6 条核心铁律

1. **内景分工黄金法则**：**绝不用纯程序扁平几何色块画英雄大殿/宫殿内景**（会与精细的 `64×64` AI 像素人物产生强烈画风割裂）。正确做法是用自研 CC0 轴对称母版让 NB3 贴出**严格无人的空殿背景**，再在引擎/合成层把独立人物与动态特效 Y-Sort 叠上去。
2. **白模预演门禁（Whitebox Previs Gate）**：调用 NB3 给大殿/君主贴皮之前，先用 `compose_axial_court.py --mode previs` 把现有像素小人放进 CC0 白模殿堂里验一遍。只需 2 秒、`$0` 成本，即可提前抓出座椅高度差、人物遮挡、视距比例问题。
3. **分色优先设计（Palette-Swap-First）**：凡是有多官阶/多阵营变体的群像角色，刻意把母本主袍色调定在**纯靛蓝色（`#356099`，HSV `H ∈ [0.52, 0.70]`）**——既与肤色/黑帽/金带/白笏板色相完全隔离，又避开 `#FF00FF` 绿幕冲突；抽帧后用 `tools/palette_swap.py` 0.2 秒零成本裂变为紫/绯/绿/青四品官服。
4. **双视角零成本复用**：户外探索用 **2:1 等距 8 向（`iso8`）**，朝堂/神庙仪式用 **正中轴对称（`384×216` 16:9）**——正中轴里的背向朝拜人物直接复用 `iso8` 的 `N`（正北）行，面向镜头的侍卫直接复用 `S`（正南）行，无需重画！
5. **程序化匾额手术**：不要死磕重抽 10 次 NB3 指望 AI 画出清晰的像素汉字。直接保留 AI 绘制的金龙雕花匾框，用代码 3 秒抹除内芯乱码并印上高清点阵金字（如 `太 极 殿`）。
6. **整身预烘焙 + HSV 分色 & 七档 1:1 人物比例标准**：核心武器/重点外观统一走 **3D 白模整身预烘焙精灵表**，阵营/品阶变体统一走 **`palette_swap.py` 零费 HSV 分色**；全角色比例严格锁死在 `tools/body_archetypes.py` 的 **七档标准体型**（`1m ≈ 32px`、成年头宽 **`17–20px`**、`SEAT_TOP_Z = 13px`、引擎 `scale` 仅允许 `±1.0`），详见 [references/character-proportion-standard.md](references/character-proportion-standard.md)。

---

## 1 分钟本地完整复刻

只需 Python 3.10+ 与 `uv`（或已安装 `pillow` + `numpy`），无需任何 API Key 即可立即在本地跑通整套工具链并复现太极殿早朝动态场景：

```bash
# 1. 克隆仓库
git clone https://github.com/lostheart/pixel-world-hybrid-craft.git
cd pixel-world-hybrid-craft

# 2. 校验七档 1:1 标准人物比例（可选导出 3x 最近邻体型排布预演图）
uv run --with pillow --with numpy python3 tools/body_archetypes.py --previs-out out_demo/body_archetypes_previs.png

# 3. 一键重新生成全部 6 套 CC0 3D Z-Buffer 母版 + MANNEQUIN_CATALOG.json
uv run --with pillow --with numpy python3 tools/build_mannequins.py

# 4. 测试无损虚拟网格抽帧（实测 leak_pct = 0.0%）
uv run --with pillow --with numpy python3 tools/extract_pixel_asset.py \
  --input starters/tang_mingguang_64_nb3_card.png \
  --output out_demo/tang_extracted.png \
  --mode single --grid 64x64

# 5. 测试零 API HSV 四品官服分色倍增（1 张纯蓝文官 -> 4 品官服序列帧）
uv run --with pillow --with numpy python3 tools/palette_swap.py \
  --input samples/court_assets/civil_official_blue_N_4f.png \
  --preset tang_ranks \
  --out-dir out_demo/swaps

# 6. 一键复现白模预演门禁（Previs）与最终 16 人盛唐太极殿早朝动态场景（PNG + GIF）
uv run --with pillow --with numpy python3 tools/compose_axial_court.py --mode previs --out-dir out_demo/previs
uv run --with pillow --with numpy python3 tools/compose_axial_court.py --mode final --plaque "太 极 殿" --out-dir out_demo/final
```

> 你可以把 `--plaque "太 极 殿"` 改成任意匾额文字（如 `"奉 天 殿"`、`"大 宗 庙"`、`"WAR ROOM"`），立即生成属于你的定制版本！

---

## 作为 AI Agent Skill 安装

本仓库根目录包含标准规范的 [`SKILL.md`](SKILL.md)，支持主流 AI Coding / Creative Agent（Antigravity / Claude Code / Codex / OpenCode 等）：

```bash
# 方式 A：安装到全局 Agent Skills 目录（以 Antigravity / Gemini CLI 为例）
git clone https://github.com/lostheart/pixel-world-hybrid-craft.git \
  ~/.gemini/config/skills/pixel-world-hybrid-craft

# 方式 B：安装到当前游戏项目的 .agents/skills/ 目录
git clone https://github.com/lostheart/pixel-world-hybrid-craft.git \
  ./.agents/skills/pixel-world-hybrid-craft
```

安装后，直接对 Agent 下达指令即可自动触发整套白模预演 + NB3 贴皮 + 无损抽帧 + HSV 分色 + 场景合成流程，例如：
- *“使用 pixel-world-hybrid-craft 管线，先出白模预演，再做一套明代奉天殿早朝的像素场景和锦衣卫坐骑动画。”*
- *“Use pixel-world-hybrid-craft to build a 2:1 isometric medieval guild hall, a 4-frame griffin rider, and 4 palette-swapped council mages.”*

---

## 仓库目录结构

```text
pixel-world-hybrid-craft/
├── SKILL.md                            # Agent Skill 核心协议与执行门禁定义
├── README.md                           # 英文完整文档（GitHub 默认首页）
├── README.zh-CN.md                     # 简体中文完整文档（本文件）
├── LICENSE                             # 双协议：代码/文档 MIT + 美术/母版/样例 CC0-1.0
├── mannequins/                         # 6 套自研 CC0 3D Z-Buffer 像素母版
│   ├── MANNEQUIN_CATALOG.json          # 母版元数据索引（网格/比例/用途）
│   ├── building_iso_192/               # 2:1 等距建筑母版（锁定 1:1 门洞与台阶）
│   ├── mount_rider_iso_2x2/            # 2:1 等距跨物种四足坐骑 + 骑手 4 帧小跑母版
│   ├── combat_slash_iso_1x4/           # 2-Bone IK 4 帧战斗挥砍母版（青色刀轨引导）
│   └── axial_court_384x216/            # 正中轴空殿 (384×216) + 端坐君主 (64×64) + 背向文官 (1×4)
├── starters/                           # 4 套开箱即用的 CC0 像素起手资产（透明图 + #FF00FF 卡片）
│   ├── STARTER_CATALOG.json
│   ├── shangzhou_fangshi_64*.png       # 商周方士 (64×64)
│   ├── tang_mingguang_64*.png          # 盛唐明光铠武将 (64×64)
│   ├── ming_jinyiwei_64*.png           # 明代锦衣卫飞鱼服 (64×64)
│   └── bldg_shangzhou_temple_*.png     # 商周宗庙 2:1 等距建筑
├── tools/                              # 100% 独立可运行的 Python CLI 工具链
│   ├── pixel_zcanvas.py                # 3D Z-Buffer + 2-Bone IK + 4 色阶渲染内核
│   ├── body_archetypes.py              # 七档标准人物比例生成器与 1:1 校验工具
│   ├── build_mannequins.py             # 全套 6 种 CC0 母版生成器（二次定制模板）
│   ├── extract_pixel_asset.py          # 通用无损虚拟网格抽帧器（single/2x2/1x4/2x4/scene）
│   ├── palette_swap.py                 # 零 API HSV 色域保护换色倍增器
│   └── compose_axial_court.py          # 一键可复现朝堂混合合成器（Previs/Final/匾额/VFX/GIF）
├── references/                         # 深度实战文档与可直接复制的提示词库
│   ├── hybrid-architecture.md          # 四层混合架构、AI/程序分工边界与 ROI 实测对比
│   ├── character-proportion-standard.md # 整身预烘焙+HSV 标准与七档 1:1 人物比例规范
│   ├── production-sop.md               # 5 步工业化 SOP、白模门禁清单与跨题材复用蓝图
│   ├── prompt-cookbook.md              # 7 大类资产的 NB3 实战 Prompt 模板与排错手册
│   └── engine-import-guide.md          # Godot 4 / Unity / Phaser 3 像素导入与 Y-Sort 指南
└── samples/                            # 全部实测静态图、动态 GIF 与朝堂本地复现素材包
    ├── court_assets/                   # 太极殿空殿、端坐皇帝、纯蓝文官、8向武将透明素材
    └── showcase_* / demo_*.gif         # 完整实测展示集
```

---

## 核心技术能力总览

| 维度 | `pixel-world-hybrid-craft` 核心能力 |
| :--- | :--- |
| **3D 母版渲染内核** | 独立 `tools/pixel_zcanvas.py`：3D Z-Buffer 4 色阶肢体分色、2:1 等距建筑体块投影、四足坐骑骨骼、2-Bone IK 武器青色引导杆、正中轴透视殿堂生成 |
| **人物比例标准** | `tools/body_archetypes.py`：七档标准体型（`1m ≈ 32px`、成年头宽 `17–20px`、`SEAT_TOP_Z = 13px`、自下而上解剖链、引擎 `±1.0` 整数缩放锁死） |
| **虚拟网格与无损抽帧** | `>=10x` 虚拟像素块规律、`#FF00FF` 色键、亚像素相位搜索 + 3×3 中值无损抽帧（`tools/extract_pixel_asset.py`，支持 `single`、`2x2`、`1x4`、`2x4`、`scene`） |
| **角色换装与群像倍增** | 核心武器/重点外观走 **整身预烘焙精灵表**；阵营/品阶走 **`palette_swap.py` 零 API HSV 分色倍增** |
| **资产覆盖范围** | 8 向行走与待机（5 规范向自动镜像）、**2:1 等距建筑（1:1 门洞锁定）**、**跨物种 4 帧坐骑+骑手**、**4 帧战斗挥砍**、**16:9 正中轴宏大空殿**、**独立端坐君主** |
| **生产流程与降本** | **白模预演门禁（Whitebox Previs Gate）**、**程序化匾额手术**、程序化像素 VFX 与 **4 层混合场景合图** |

---

## License

- **代码、脚本与文档** (`tools/`, `SKILL.md`, `references/`): [MIT License](LICENSE)
- **美术资产、母版、起手素材与展示图** (`mannequins/`, `starters/`, `samples/`): [CC0 1.0 Universal (Public Domain)](LICENSE)
