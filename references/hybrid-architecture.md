# Hybrid Pixel World Architecture & Division of Labor

> **Architecture Overview**: This document specifies the complete, scalable **4-Layer Hybrid Pixel World Pipeline** — combining self-contained 3D Z-buffer mannequins, a 7-tier 1:1 character proportion standard, Pre-Baked Full-Body Variant Sheets + zero-API HSV Palette-Swap, lossless virtual-grid extraction, grand ceremonial interiors, and procedural VFX.

---

## 1. Why a Hybrid Pipeline Beats Pure-AI and Pure-Procedural

Both extremes break down in real game production:
- **Pure AI Image Generation (full-scene or every variant via API)**:
  - Characters baked into scenes cannot move, re-seat, or Y-Sort dynamically.
  - Pixel text on plaques/banners almost always renders as unreadable gibberish.
  - Generating 8 official ranks or 20 faction troops separately multiplies cost and breaks silhouette consistency.
- **Pure Procedural Drawing (Python/Canvas polygons for hero architecture)**:
  - Flat programmatic polygons lack hand-painted relief carving, wood grain, tile highlights, and warm atmospheric depth, causing a jarring quality mismatch when `64×64` NB3 pixel characters stand on top of them.

The **Hybrid Pixel World Pipeline** solves both by assigning each layer to its optimal engine.

---

## 2. The 4-Layer Architecture

```text
+-----------------------------------------------------------------------------+
| Layer 4: Engine Scene & HUD Assembly (Godot 4 / Unity / Phaser 3 / Python)  |
|   - Real-time Y-Sort (foot_y depth ordering), Camera Framing, RPG Dialogue  |
+-----------------------------------------------------------------------------+
| Layer 3: Procedural Pixel VFX, Micro-Icons & Programmatic Text Surgery      |
|   - Incense smoke (8f), lantern breathing glow, magic sparks, 32x32 UI      |
|   - Plaque calligraphy surgery (fixes AI gibberish text in 3s at $0)        |
+-----------------------------------------------------------------------------+
| Layer 2: Characters, Riders & Crowds (NB3 Base Anchor + Zero-API HSV Swap)  |
|   - Hero 8-dir walk/idle, combat slashes, seated rulers, bowing officials   |
|   - Palette-Swap-First: 1 pure-blue NB3 sprite -> 4 to 8 ranks for $0       |
+-----------------------------------------------------------------------------+
| Layer 1: Hero Architecture, Empty Interiors & Mounts + Seamless Terrain     |
|   - Hero 2:1 Iso Buildings, Empty Axial Halls, Mounts -> Custom CC0         |
|     Mannequin + NB3 (1-2 calls each, strictly empty interiors!)             |
|   - Generic repeating tiles (cobblestone, grass, carpets) -> Procedural     |
+-----------------------------------------------------------------------------+
```

### Decision Matrix: NB3 vs. Procedural Code

| Asset Type | Recommended Engine | Target Grid | Cost / Calls | Key Rule |
| :--- | :--- | :--- | :--- | :--- |
| **Hero 2:1 Iso Buildings** (temples, towers, shops) | Custom CC0 Mannequin + NB3 | `192×192` | 1 call | Lock 2:1 terrace + 1:1 `studio_64` doorway height via `building_iso_192` |
| **Hero Ceremonial Interiors** (throne halls, guilds) | Custom CC0 Axial Mannequin + NB3 | `384×216` (16:9) | 1 call | **STRICTLY EMPTY** (no people baked in); characters Y-Sort on top |
| **Mounts + Riders** (horses, stags, beasts) | Custom CC0 Quadruped Mannequin + NB3 | `2×2` (`192×192`, `96×96`/f) | 1 call / dir | Cross-species quadruped 4-frame diagonal trot |
| **Combat Actions** (slash, cast, thrust) | Custom CC0 2-Bone IK Mannequin + NB3 | `1×4` (`160×90`) | 1 call / dir | Cyan weapon guide bar (`#00D8FF`) locks blade arc safely away from `#FF00FF` |
| **Hero Characters & Rulers** | NB3 Starter / 8-Dir Mannequin | `64×64` / `2×4` | 1–5 calls | Mirror `E->W`, `SE->SW`, `NE->NW` automatically (5 calls = 8 full directions) |
| **Multi-Rank Crowds / Factions** (officials, guards) | NB3 Base Anchor + `palette_swap.py` | `1×4` (`160×90`) | **1 call -> N variants** | Generate base robe in pure indigo-blue (`#356099`), swap HSV for `$0` |
| **Generic Repeating Tiles** (roads, grass, water) | Procedural Tile Generator | `64×32` iso / `32×32` | `$0` | 100% seamless tile edges |
| **Dynamic VFX & Micro-Props** (smoke, glow, sparkles) | Procedural Pixel Canvas | Dynamic | `$0` | Clean additive/alpha animations, zero chroma fringe |
| **Architectural Plaques & Banners** (e.g., `太 极 殿`) | Programmatic Plaque Surgery | Exact bbox | `$0` | Overpaint AI gibberish with crisp gilded pixel typography |

---

## 3. Unified Pixel Constitution & 1:1 Scale Lock

All assets share a single visual contract anchored to the **`studio_64` standing character (`54–59px` tall inside a `64×64` cell)**:

| Entity | Virtual Grid / Cell | Visible Height | Proportion Anchor |
| :--- | :--- | :--- | :--- |
| Standing Character (`studio_64`, 7-tier archetypes) | `64×64` (`72×72` boss) | `38–61 px` (`63–68 px` boss) | `1m ≈ 32px` baseline; 4 adult tiers share **`17–20px`** skull width (`tools/body_archetypes.py`) |
| Seated Ruler (`emperor_seated_S_64`) | `64×64` | `42–46 px` | `0.78x` standing height (no chair baked in) |
| Mounted Rider (`mount_rider_iso_2x2`) | `96×96` / frame | `78–86 px` | `1.45x` standing height (matches real horse + rider) |
| Combat Slash (`combat_slash_iso_1x4`) | `64×64` / frame (`160×90` strip) | `54–60 px` | `1.0x` standing height + extended blade reach |
| 2:1 Iso Hero Building (`building_iso_192`) | `192×192` | `160–185 px` | Compact `192×192` doorway `~52–60 px` (full-headroom standard: `64–68 px`) |
| Axial Interior Hall (`axial_court_384x216`) | `384×216` (16:9) | `216 px` full screen | Seat-to-screen ratio validated via Whitebox Previs Gate |

### Visual Cohesion Rules
- **Outline**: `1px` soft dark warm-plum (`#2A1F2D`). Avoid harsh `#000000`.
- **Lighting**: Consistent **top-left directional key light** across buildings, interiors, mounts, and characters.
- **Scaling**: Always **Nearest-Neighbor (`NEAREST`)** at integer display scales (`1×`, `2×`, `3×`, `4×`).
- **Resolution & Block Law**: Maintain `rendered_width / virtual_grid_width >= 10` (e.g. `64×64` rendered at `>= 1024px` gives `16px/virtual-pixel`, achieving `0.0%` extraction leak even on 1K models; dense `2×4` sheets benefit from native 2K rendering to stay under `0.3%` leak).
- **Engine Scale Lock**: Keep character sprite `scale` strictly at `±1.0` (horizontal mirroring only). Never apply non-integer scaling to compensate for proportion drift.

### Character Equipment Standard: Pre-Baked Full-Body Variant Sheets + Zero-API HSV Palette-Swap
Keep character equipment cohesive and animation-stable across all directions and frames:
- Bake **3–5 core handheld weapon / outfit variants** as complete, cohesive full-body sprite sheets via `PixelZCanvas` 3D Z-buffer + 2-Bone IK + `COL_WEAPON` cyan guide bars → NB3 → `extract_pixel_asset.py`.
- Multiply ranks, factions, and recolors at `$0` via `tools/palette_swap.py`.
- See [character-proportion-standard.md](character-proportion-standard.md) for the complete 7-tier archetype table (`CHILD` through `BOSS_TOWERING`), `SEAT_TOP_Z = 13px` furniture datum, and anatomical invariants.

---

## 4. Dual-Perspective Synergy (Outdoor + Ceremonial Interior)

Instead of rebuilding a separate character pipeline for interior cutscenes:
1. **Outdoor Exploration / Tactics**: Use **2:1 Isometric (`iso8`)** with `S, SE, E, NE, N` (+ mirrored `SW, W, NW`).
2. **Ceremonial Interiors (Imperial Court, Council Chambers, Temples)**: Use **Frontal-Axial Symmetry (`坐北朝南`, `384×216`)**.
   - Characters facing the ruler (back view) reuse the **exact `N` row** from your existing `iso8` walk/idle sheet!
   - Guards/advisors facing the camera reuse the **exact `S` row** from your existing `iso8` sheet!
   - Result: An animated 16-character Tang Imperial Morning Court scene requires only **3 new NB3 image calls** (`empty hall` + `seated emperor S` + `1 base blue bowing official N`), plus existing `iso8` guards and zero-API HSV palette swaps.

---

## 5. Production ROI Benchmark (Validated on a 16-Character Animated Scene)

| Metric | Naive Pure-AI Approach | Hybrid Pixel World Pipeline |
| :--- | :--- | :--- |
| NB3 calls for 16-character Imperial Morning Court | 12–20+ calls (per rank, re-rolls for bad plaques/seats) | **3 NB3 calls total** (Empty Hall + Seated Emperor + 1 Blue Official) |
| Adding 4 official ranks (`紫/绯/绿/青`) | 4× NB3 calls + risk of silhouette drift | **`$0` / 0.2s** via `tools/palette_swap.py` |
| Moving an NPC seat or changing court formation | Re-generate entire scene | **`$0` / 1s** coordinate edit in engine / compositor |
| Fixing AI gibberish plaque text | 5–10 re-rolls hoping for legible Chinese/English pixels | **`$0` / 3s** via programmatic plaque surgery |
| Reusing the pipeline for a new dynasty / sci-fi / fantasy era | Rebuild workflow from scratch | Swap prompt keywords only; **100% mannequin & script reuse** |
