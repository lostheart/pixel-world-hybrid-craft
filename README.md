# Pixel World Hybrid Craft (`pixel-world-hybrid-craft`)

<p align="center">
  <strong>English</strong> | <a href="README.zh-CN.md">简体中文</a>
</p>

> **An Open-Source Hybrid Pixel-Art World Production Agent Skill & Reproducible CLI Toolchain**

[![License: MIT + CC0](https://img.shields.io/badge/License-MIT%20(Code)%20%2B%20CC0%20(Art)-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-green.svg)](https://www.python.org/)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md%20Ready-orange.svg)](SKILL.md)

**`pixel-world-hybrid-craft`** is a full-scene **Hybrid Pixel-Art World Pipeline** for 2D/2.5D games. It unifies **custom CC0 3D Z-buffer mannequins** (2:1 isometric buildings, 4-frame mounts + riders, combat slash IK, and 16:9 frontal-axial symmetrical interiors), a **7-tier 1:1 canonical character proportion standard**, a **zero-cost Whitebox Previs Gate**, **Pre-Baked Full-Body Variant Sheets with lossless virtual-grid extraction**, **zero-API HSV Palette-Swap-First crowd multiplication**, and **programmatic plaque surgery + procedural pixel VFX** — enabling indie developers, studios, and AI Agents to produce **1:1 scale-locked, alpha-clean, Godot / Unity / Phaser-ready pixel game worlds** at a fraction of pure-AI cost.

---

## Visual Showcase

### 1. High Tang Imperial Morning Court (16 Animated Characters = Only 3 NB3 Calls + Zero-API HSV Rank Swaps + Procedural VFX)

*Built with just **3 NB3 calls** (1 empty Taiji Hall interior + 1 standalone seated Emperor + 1 pure-blue bowing official strip). All 12 civil officials across 4 historical ranks (purple / crimson / green / blue) are generated for `$0` via `palette_swap.py`, the 4 armored generals & guards directly reuse existing `iso8` 8-dir sheets at `$0`, and the scene finishes with programmatic plaque calligraphy surgery (`太 极 殿`), 8-frame crane-censer incense smoke, breathing lantern halos, and dynamic Y-Sort.*

| Whitebox Previs Gate (`$0` Spatial & Scale Check) | Final Hybrid Scene (Animated Preview) |
| :---: | :---: |
| ![Whitebox Previs](samples/showcase_axial_court_previs.png) | ![Final Imperial Court GIF](samples/demo_axial_court_final.gif) |

### 2. Outdoor 2:1 Isometric World at Locked 1:1 Scale (Buildings + 8-Dir Characters + Cross-Species Mounts + Combat)

| 1:1 Isometric World Composition (Animated) | 8-Direction Isometric Walk (5 NB3 Calls + Auto-Mirror = 8 Dirs) |
| :---: | :---: |
| ![Grand World 1:1 GIF](samples/demo_grand_world_1to1.gif) | ![Iso8 8-Dir Compass GIF](samples/demo_iso8_8dir_compass.gif) |

| Cross-Species 4-Frame Mount Trot (Stag / Warhorse / Cavalry) | 2-Bone IK 4-Frame Combat Slash (`0.0%` Background Leak) |
| :---: | :---: |
| ![3-Dynasties Mounts GIF](samples/demo_3dynasties_mounts.gif) | ![Combat Slash GIF](samples/demo_combat_slash.gif) |

| 2:1 Isometric Multi-Era Buildings (1:1 Locked to `studio_64` Doorway Scale) |
| :---: |
| ![Buildings 1:1 Showcase](samples/showcase_buildings_1to1.png) |

| Canonical 7-Tier Body Archetypes (`1m ~ 32px` · Adult Skull `17–20px` · Stand / Seated / Crouch) |
| :---: |
| ![Canonical 7-Tier Body Archetypes 1:1](samples/showcase_body_archetypes_1to1.png) |

---

## Core Architecture: 4-Layer Hybrid Pipeline

Instead of forcing one tool to do everything, route every asset to the optimal balance of **AI (NB3)** and **deterministic code (Python / Game Engine)**:

```text
+-----------------------------------------------------------------------------+
| Layer 4: Engine & Scene Assembly (Godot 4 / Unity / Phaser 3 / Python)      |
|   -> Dynamic Y-Sort (foot_y), camera framing, instant seat/formation edits  |
+-----------------------------------------------------------------------------+
| Layer 3: Procedural Pixel VFX, Micro-Icons & Plaque Surgery ($0 API)        |
|   -> 8f incense smoke, breathing lantern halos, 32x32 UI, 3s plaque fix     |
+-----------------------------------------------------------------------------+
| Layer 2: Characters, Riders & Crowd Multiplication (NB3 + HSV Palette Swap) |
|   -> 8-dir walks, combat slashes, seated rulers, 1 blue base -> 4-8 ranks   |
+-----------------------------------------------------------------------------+
| Layer 1: Hero Buildings / Empty Interiors / Mounts + Seamless Terrain       |
|   -> Hero architecture & STRICTLY EMPTY halls via Custom CC0 Mannequin+NB3; |
|      generic repeating floor/road tiles via procedural tiling               |
+-----------------------------------------------------------------------------+
```

### 6 Hard-Earned Production Rules

1. **Golden Rule for Hero Interiors**: **Never draw hero palace/temple interiors with flat procedural polygons** — they clash immediately against rich `64×64` AI pixel characters. Instead, generate a **strictly empty** hero interior hall using a custom axial-symmetry CC0 mannequin + NB3, then Y-Sort independent sprites and procedural VFX on top.
2. **Mandatory Whitebox Previs Gate**: Before paying for NB3 hall or ruler textures, run `compose_axial_court.py --mode previs` to place real character sprites onto the flat CC0 architectural mannequin. In 2 seconds at `$0`, you catch seat-height mismatches, occlusion bugs, and framing issues.
3. **Palette-Swap-First Hue Isolation**: For any multi-rank or multi-faction crowd class (officials, troops, mages), deliberately generate the base outfit in **pure indigo-blue (`#356099`, HSV `H ∈ [0.52, 0.70]`)** — isolated from warm skin tones, black hats/hair, gold belts, and ivory props, while safely avoiding `#FF00FF` chroma-key collisions. Then run `tools/palette_swap.py` to multiply 1 base sprite into 4–8 ranks in 0.2 seconds at `$0`.
4. **Dual-Perspective Zero-Cost Reuse**: Use **2:1 Isometric 8-Dir (`iso8`)** for outdoor exploration and **Frontal-Axial Symmetry (`384×216` 16:9)** for ceremonial interiors — back-facing court attendees reuse the `N` row and front-facing guards reuse the `S` row straight from your existing `iso8` walk sheets with zero extra generation.
5. **Programmatic Plaque Surgery**: Never waste 10 NB3 re-rolls hoping AI renders legible tiny pixel text on architectural plaques. Keep the AI-painted carved gilded border and use code to cleanly stamp crisp pixel calligraphy (e.g., `太 极 殿` or `WAR ROOM`) in 3 seconds at `$0`.
6. **Pre-Baked Full-Body Variant Sheets + 7-Tier 1:1 Character Proportions**: Bake cohesive full-body sheets for core weapons/outfits, multiply factions/ranks at `$0` via `palette_swap.py`, and lock every humanoid to the **7-tier canonical body archetype standard** (`1m ≈ 32px`, adult skull **`17–20px`**, `SEAT_TOP_Z = 13px`, engine `scale = ±1.0`) enforced by `tools/body_archetypes.py` (see [references/character-proportion-standard.md](references/character-proportion-standard.md)).

---

## Quick Start: 1-Minute Local Reproduction

Requires only Python 3.10+ and `uv` (or `pillow` + `numpy`). **No API key required** to run the full CLI toolchain and reproduce the animated 16-character Imperial Morning Court locally:

```bash
# 1. Clone the repository
git clone https://github.com/lostheart/pixel-world-hybrid-craft.git
cd pixel-world-hybrid-craft

# 2. Verify canonical 7-tier character proportions (and optionally export a 3x lineup previs)
uv run --with pillow --with numpy python3 tools/body_archetypes.py --previs-out out_demo/body_archetypes_previs.png

# 3. Regenerate all 6 CC0 3D Z-buffer mannequins + MANNEQUIN_CATALOG.json
uv run --with pillow --with numpy python3 tools/build_mannequins.py

# 4. Verify lossless virtual-grid extraction (measured leak_pct = 0.0%)
uv run --with pillow --with numpy python3 tools/extract_pixel_asset.py \
  --input starters/tang_mingguang_64_nb3_card.png \
  --output out_demo/tang_extracted.png \
  --mode single --grid 64x64

# 5. Run zero-API HSV Palette-Swap-First multiplication (1 blue base -> 4 rank strips)
uv run --with pillow --with numpy python3 tools/palette_swap.py \
  --input samples/court_assets/civil_official_blue_N_4f.png \
  --preset tang_ranks \
  --out-dir out_demo/swaps

# 6. Reproduce both Whitebox Previs and the final 16-character animated court (PNG + GIF)
uv run --with pillow --with numpy python3 tools/compose_axial_court.py --mode previs --out-dir out_demo/previs
uv run --with pillow --with numpy python3 tools/compose_axial_court.py --mode final --plaque "太 极 殿" --out-dir out_demo/final
```

> Change `--plaque "太 极 殿"` to any custom hall title (e.g., `"奉 天 殿"`, `"GRAND HALL"`, `"WAR ROOM"`) to stamp your own crisp plaque instantaneously.

---

## Install as an Agent Skill

The repository root ships a standard [`SKILL.md`](SKILL.md) compatible with modern AI Coding / Creative Agents (Antigravity, Claude Code, Codex, OpenCode, etc.):

```bash
# Option A: Install to your global Agent Skills directory (e.g. Antigravity / Gemini CLI)
git clone https://github.com/lostheart/pixel-world-hybrid-craft.git \
  ~/.gemini/config/skills/pixel-world-hybrid-craft

# Option B: Install directly into your game project's .agents/skills/ directory
git clone https://github.com/lostheart/pixel-world-hybrid-craft.git \
  ./.agents/skills/pixel-world-hybrid-craft
```

Once installed, prompt your agent directly to trigger the Whitebox Previs → NB3 Stamping → Lossless Extraction → HSV Palette Swap → Scene Composition pipeline:
- *"Use pixel-world-hybrid-craft to build a 2:1 isometric medieval guild hall, a 4-frame griffin rider, and 4 palette-swapped council mages — show me the whitebox previs first."*
- *"使用 pixel-world-hybrid-craft 管线，先出白模预演，再做一套明代奉天殿早朝的像素场景和锦衣卫坐骑动画。"*

---

## Repository Structure

```text
pixel-world-hybrid-craft/
├── SKILL.md                            # Agent Skill protocol, 4 gates & CLI workflow
├── README.md                           # English documentation & quickstart (this file)
├── README.zh-CN.md                     # 简体中文完整文档与快速复刻指南
├── LICENSE                             # Dual license: MIT (code/docs) + CC0-1.0 (art/mannequins)
├── mannequins/                         # 6 custom CC0 3D Z-buffer pixel mannequins
│   ├── MANNEQUIN_CATALOG.json          # Metadata index (grids, scale anchors, aspects)
│   ├── building_iso_192/               # 2:1 iso building mannequin (1:1 studio_64 doorway lock)
│   ├── mount_rider_iso_2x2/            # Cross-species quadruped mount + rider 4-frame trot
│   ├── combat_slash_iso_1x4/           # 2-Bone IK 4-frame combat slash (cyan blade guide)
│   └── axial_court_384x216/            # Empty axial hall (384x216), seated ruler (64x64), bowing official (1x4)
├── starters/                           # 4 ready-to-use CC0 pixel starters (transparent + #FF00FF cards)
│   ├── STARTER_CATALOG.json
│   ├── shangzhou_fangshi_64*.png       # Shang-Zhou Taoist Scholar (64x64)
│   ├── tang_mingguang_64*.png          # High Tang Ming-Guang Armored General (64x64)
│   ├── ming_jinyiwei_64*.png           # Ming Dynasty Jinyiwei Guard (64x64)
│   └── bldg_shangzhou_temple_*.png     # Shang-Zhou 2:1 Iso Ancestral Shrine
├── tools/                              # 100% self-contained Python CLI toolchain
│   ├── pixel_zcanvas.py                # 3D Z-buffer + 2-Bone IK + 4-tone rendering kernel
│   ├── body_archetypes.py              # 7-tier canonical character proportion standard & lineup previs
│   ├── build_mannequins.py             # Generator for all 6 CC0 mannequins (template for custom rigs)
│   ├── extract_pixel_asset.py          # Generalized lossless extractor (single/2x2/1x4/2x4/scene)
│   ├── palette_swap.py                 # Zero-API HSV region-protected palette-swap multiplier
│   └── compose_axial_court.py          # 1-command Hybrid Court compositor (Previs/Final/Plaque/VFX/GIF)
├── references/                         # Deep-dive manuals & copy-paste NB3 prompt library
│   ├── hybrid-architecture.md          # 4-layer architecture, AI vs Procedural matrix & ROI benchmarks
│   ├── character-proportion-standard.md # Pre-baked full-body + HSV policy & 7-tier 1:1 scale spec
│   ├── production-sop.md               # 5-step industrial SOP, Previs checklist & cross-genre reuse
│   ├── prompt-cookbook.md              # Battle-tested NB3 prompts for all 7 asset classes + troubleshooting
│   └── engine-import-guide.md          # Godot 4, Unity & Phaser 3 pixel-perfect & Y-Sort import guide
└── samples/                            # All verified PNG showcases, animated GIFs & court reproduction assets
    ├── court_assets/                   # Transparent hall, seated emperor, blue official & 8-dir general
    └── showcase_* / demo_*.gif         # Complete visual benchmark gallery
```

---

## Core Pipeline Capabilities

| Dimension | Capability in `pixel-world-hybrid-craft` |
| :--- | :--- |
| **3D Mannequin Kernel** | Self-contained `tools/pixel_zcanvas.py` providing 3D Z-buffer 4-tone limb-coded rendering, isometric architectural projection, quadruped mount rigs, 2-Bone IK cyan weapon guide bars, and frontal-axial palace geometry |
| **Character Proportion Standard** | `tools/body_archetypes.py` enforcing 7-tier canonical body archetypes (`1m ≈ 32px`, `17–20px` adult skull band, `SEAT_TOP_Z = 13px`, upward anatomical head chain, `±1.0` integer scale lock) |
| **Grid & Extraction** | `>=10x` virtual-pixel block law, `#FF00FF` chroma key, sub-pixel phase search + 3×3 median extraction via `tools/extract_pixel_asset.py` (`single`, `2x2`, `1x4`, `2x4`, `scene`) |
| **Character Equipment & Crowds** | **Pre-Baked Full-Body Variant Sheets** for core handheld weapons/outfits + **Palette-Swap-First** zero-API HSV rank/faction multiplication (`tools/palette_swap.py`) |
| **Asset Coverage** | 2D / 2.5D 8-dir walk & idle sheets (5-dir auto-mirror), **2:1 iso buildings (1:1 doorway lock)**, **cross-species 4-frame mounts + riders**, **4-frame combat slashes**, **16:9 empty axial throne halls**, and **standalone seated rulers** |
| **Workflow & Scene Assembly** | **Whitebox Previs Gate**, **programmatic plaque calligraphy surgery**, procedural pixel VFX, and **4-layer hybrid scene composition** |

---

## License

- **Code, Scripts & Documentation** (`tools/`, `SKILL.md`, `references/`): [MIT License](LICENSE)
- **Art Assets, Mannequins, Starters & Samples** (`mannequins/`, `starters/`, `samples/`): [CC0 1.0 Universal (Public Domain)](LICENSE)
