---
name: pixel-world-hybrid-craft
description: >-
  Hybrid pixel-art world production pipeline for 2D/2.5D games. Combines custom
  CC0 3D Z-buffer mannequins (2:1 isometric buildings, 4-frame mounts+riders,
  combat slash IK, and 16:9 frontal-axial symmetrical interiors), a zero-cost
  Whitebox Previs Gate, NB3 (Nano Banana 2) lossless virtual-grid extraction,
  zero-API HSV Palette-Swap-First sprite multiplication, programmatic plaque
  calligraphy surgery, and procedural pixel VFX/scene composition. Delivers complete,
  1:1 scale-locked, engine-ready 2D/2.5D pixel game worlds using Pre-Baked Full-Body
  Variant Sheets and a 7-tier canonical character proportion standard.
---

# Pixel World Hybrid Craft (`pixel-world-hybrid-craft`)

Production-ready **Hybrid Pixel World Pipeline** for AI Agents and indie/studio game teams.

> **Core Pipeline**: Self-contained 3D Z-buffer 4-tone limb-coded mannequins, `>=10x` virtual-pixel block sizing, `#FF00FF` chroma keying, sub-pixel phase + 3×3 median lossless extraction, Pre-Baked Full-Body Variant Sheets with HSV crowd multiplication, and a 7-tier 1:1 canonical character proportion standard — extended across buildings, mounts, combat actions, grand symmetrical interiors, and procedural VFX/HUD assembly.

---

## 1. Core Architecture: 4-Layer Hybrid Division of Labor

Never force a single technique to do everything. Route every asset to the layer with the highest visual fidelity per dollar:

| Layer | Asset Class | Production Method | Why |
| :--- | :--- | :--- | :--- |
| **Layer 1: World & Hero Architecture** | 2:1 Iso hero buildings, empty grand interiors (palaces, temples, guilds), large mounts | **Custom CC0 Mannequin + NB3 (1–2 calls)** | Hand-painted architectural textures, carved reliefs, and lighting depth that flat code cannot match |
| **Layer 1B: Seamless Generic Terrain** | Cobblestone roads, grass tiles, carpet strips, courtyard paving | **Procedural Python / Tilemap** | 100% seamless tiling, zero API cost, infinite variations |
| **Layer 2: Characters, Riders & Crowds** | Base heroes, seated rulers, bowing officials, 8-dir walk cycles, combat slashes, weapon variants | **Pre-Baked Full-Body Variant Sheets + Zero-API HSV Palette-Swap** | Generates cohesive full-body sheets (3–5 core weapons/outfits) via 3D Z-buffer mannequins, and multiplies ranks/factions for `$0` from an isolated hue (e.g. `#356099`). |
| **Layer 3: Dynamic VFX & Precision Text** | Incense smoke, lantern breathing glow, aura particles, 32×32 UI icons, **plaque calligraphy surgery** | **Procedural Python / Engine Shaders** | 100% alpha-clean animations; fixes AI pixel-text gibberish (e.g. hall plaques) in 3 seconds at `$0` |
| **Layer 4: Scene & Engine Assembly** | Y-Sort depth ordering, camera framing, NPC formations, RPG dialogue HUD | **Python Compositor / Godot 4 / Unity / Phaser 3** | Any seat, formation, or dialogue change takes 1 second without re-rolling AI images |

### The Golden Rule for Hero Interiors
**NEVER draw hero palace/temple interiors with flat procedural polygons** — doing so creates an immediate quality clash against rich `64×64` AI pixel characters. Instead, generate a **strictly empty** hero interior hall using an axial-symmetry CC0 blockout mannequin (`mannequins/axial_court_384x216/ref2_axial_court_hall_384x216.png`) + NB3, and composite independent characters, seated rulers, and procedural VFX on top via Y-Sort.

---

## 2. Mandatory Agent Operating Protocol

Follow these 4 gates in order whenever a user asks you to build a pixel-art world, scene, building, mount, or character set:

### Gate 1: Workspace Isolation
Never pollute the skill's own directory (`mannequins/`, `starters/`, `tools/`). Always write user project outputs to a dedicated project folder inside the user's current working directory:
```text
./pixel_worlds/<project_slug>/
  ├── mannequins/     # Project-specific custom mannequins (if extended)
  ├── raw_nb3/        # Raw NB3 generated outputs
  ├── extracted/      # Losslessly extracted transparent PNGs
  ├── swapped/        # HSV palette-swapped rank/faction variants
  └── scenes/         # Previs & final composed PNGs / GIFs
```

### Gate 2: Dual-Perspective Routing
Choose the camera projection before generating any mannequin:
- **Outdoor World / Exploration / Tactics** → **2:1 Isometric (`iso8` / `iso2to1`)**:
  - Characters: `64×64` cell (`studio_64`, standing height `54–59px`, 1:1 scale anchor).
  - Buildings: `192×192` virtual grid (`mannequins/building_iso_192/ref2_building_iso_192.png`).
  - Mounts + Riders: `2×2` grid of `96×96` cells (`192×192`, `mannequins/mount_rider_iso_2x2/ref2_mount_rider_SE_2x2.png`).
  - Combat Actions: `1×4` strip on `160×90` virtual grid (`mannequins/combat_slash_iso_1x4/ref2_combat_slash_SE_1x4.png`).
- **Grand Ceremonial Interiors (Throne Halls, Temples, Councils)** → **Frontal-Axial Symmetry (`坐北朝南`, `384×216` 16:9)**:
  - Hall: strictly empty hall mannequin (`ref2_axial_court_hall_384x216.png`).
  - Seated Ruler: standalone South-facing `64×64` sprite (`ref2_emperor_seated_S_64.png`, ~44px true seated height, NO chair baked in).
  - Officials / Guards: North-facing (`N`, pure back view) `1×4` bow strip (`ref2_civil_official_N_1x4.png`) + **zero-cost direct reuse** of `N` and `S` rows from existing `iso8` 8-dir character sheets!

### Gate 3: Mandatory Whitebox Previs Gate (Before Paying for Final NB3 Textures!)
**ALWAYS run a Whitebox Previs composition first** using the flat CC0 architectural mannequin + any existing character sprites:
```bash
uv run --with pillow --with numpy python3 tools/compose_axial_court.py --mode previs --out-dir ./pixel_worlds/<slug>/scenes
```
Inspect the previs image with the user to verify:
1. Camera framing, perspective symmetry, and vanishing point.
2. Exact 1:1 scale ratio between seated/standing characters, doorway heights, throne backrest, and pillars.
3. NPC formation spacing and HUD clearance.

Only after the whitebox previs is approved should you invoke NB3 to paint the empty hall / hero assets.

### Gate 4: Dual-Channel Execution Mode
Determine how NB3 (Nano Banana 2 / Gemini Image) will be called:
- **Mode A (Automated API / Tool Mode)**: If you have an image generation tool or `GEMINI_API_KEY` available, call NB3 directly using the mannequin card + style anchor card and prompts from `references/prompt-cookbook.md`.
- **Mode B (Interactive Web / Flow Handoff Mode)**: If no automated image API is configured (or when the user prefers native 2K Web/Flow quality), prepare the exact `#FF00FF` reference card(s) and copy-paste prompt block, wait for the user to drop the downloaded image into `./pixel_worlds/<slug>/raw_nb3/`, and immediately resume extraction + palette-swap + scene assembly.

---

## 3. Unified Pixel Constitution (Non-Negotiable Style Contract)

Every asset across all 4 layers MUST obey the same visual rules so AI sprites, buildings, and procedural VFX blend seamlessly:
1. **Outline Color**: Soft dark warm-plum/charcoal `#2A1F2D` (1px outer silhouette). Never use pure `#000000` outlines or soft anti-aliased edges.
2. **Lighting**: Consistent top-left directional key light, warm highlight tint, cool purple-tinted shadow ramp.
3. **Resampling**: Strictly **Nearest-Neighbor (`NEAREST`)** everywhere — zero bilinear/bicubic blur.
4. **Chroma Key**: Pure solid `#FF00FF` magenta background for all standalone sprites, buildings, mounts, and strips. **Never put magenta/pink clothing on a character** — use crimson (`#9A2828`), purple-indigo (`#5C3478`), or blue (`#356099`) instead.
5. **Palette-Swap-First Hue Isolation**: Whenever a character class needs multiple ranks/factions (officials, soldiers, mages), generate the base sprite in **pure indigo-blue (`#356099`, HSV `H ∈ [0.52, 0.70]`)**, isolated from warm skin tones, black caps/hair, gold belts, and ivory props. Then run `tools/palette_swap.py` for zero-API multiplication.
6. **Virtual-Pixel Block Law**: Keep `rendered_width / virtual_grid_width >= 10` (ideally `>= 10x` on 1K, `>= 16x` on 2K) so 3×3 median extraction achieves `0.0%` background leak.
7. **Pre-Baked Full-Body Variant Sheets + HSV Palette-Swap**: For 3–5 core handheld weapons or unique outfits, bake cohesive full-body sprite sheets from 3D Z-buffer + 2-Bone IK mannequins (`COL_WEAPON` cyan guide) and swap textures at runtime. Use `tools/palette_swap.py` for `$0` rank/faction recolors. Never overlay procedural floating arms ("third hand").
8. **7-Tier 1:1 Character Proportion Lock (`1m ≈ 32px`)**: All humanoid mannequins derive from `tools/body_archetypes.py` (`CHILD`, `YOUTH_PETITE`, `ADULT_SLIM`, `ADULT_STD`, `ELDER`, `TALL_BURLY` in `64×64` at `foot_y=57.5`; `BOSS_TOWERING` in `72×72` at `foot_y=65.5`). Keep adult skull width strictly in **`17–20px`**, `SEAT_TOP_Z = 13px`, `TABLE_TOP_Z = 22px`, upward head chain (`chest_top + head_ry + neck_gap`), and engine sprite `scale` strictly `±1.0` (mirror only — zero non-integer Mixel scaling).

---

## 4. Bundled CLI Toolchain (`tools/`)

All tools are 100% self-contained Python scripts runnable via `uv run --with pillow --with numpy python3 ...`:

| Script | Purpose | Example Command |
| :--- | :--- | :--- |
| `tools/body_archetypes.py` | Verifies the 7-tier canonical body archetype proportions (`1m ≈ 32px`, `17–20px` adult skull band, `stand`/`seated`/`crouch`) and exports a `3×` nearest-neighbor lineup previs. | `uv run --with pillow --with numpy python3 tools/body_archetypes.py --previs-out out_lineup.png` |
| `tools/build_mannequins.py` | Regenerates all 6 CC0 mannequins + `mannequins/MANNEQUIN_CATALOG.json` (and serves as template for creating custom mannequins). | `uv run --with pillow --with numpy python3 tools/build_mannequins.py` |
| `tools/extract_pixel_asset.py` | Generalized lossless virtual-grid extractor (`single`, `2x2`, `1x4`, `2x4`, `scene`) with sub-pixel phase search, 3×3 median sampling, border-flood `#FF00FF` removal, and `leak_pct` QC metrics. | `uv run --with pillow --with numpy python3 tools/extract_pixel_asset.py --input raw.png --output clean.png --mode single --grid 64x64` |
| `tools/palette_swap.py` | Zero-API HSV region-protected Palette-Swap-First multiplier (`tang_ranks`, `cloak_factions`). | `uv run --with pillow --with numpy python3 tools/palette_swap.py --input samples/court_assets/civil_official_blue_N_4f.png --preset tang_ranks --out-dir out_swaps` |
| `tools/compose_axial_court.py` | End-to-end 1-command Hybrid Imperial Morning Court compositor (`--mode previs\|final`), including plaque calligraphy surgery (`--plaque "太 极 殿"`), 8-frame incense smoke VFX, lantern glow, Y-Sort, and PNG+GIF export. | `uv run --with pillow --with numpy python3 tools/compose_axial_court.py --mode final --out-dir out_court` |
| `tools/pixel_zcanvas.py` | Shared 3D Z-buffer + 2-Bone IK + 4-tone limb-coded rendering kernel used to author new custom mannequins. | Imported by `build_mannequins.py` |

---

## 5. Deep-Dive Reference Documents

Read the relevant reference file when executing a stage:
- **Architecture & ROI**: [references/hybrid-architecture.md](references/hybrid-architecture.md) — 4-layer architecture, AI vs Procedural decision matrix, 1:1 scale table, and chapter-level cost comparison.
- **Character Proportions & Equipment Standard**: [references/character-proportion-standard.md](references/character-proportion-standard.md) — Pre-Baked Full-Body + HSV Palette-Swap standard, 7-tier `CHAR.*` body archetype table, anatomical invariants, and `1m ≈ 32px` world-scale anchors.
- **Step-by-Step SOP**: [references/production-sop.md](references/production-sop.md) — 5-step industrial workflow, Whitebox Previs Gate checklist, Plaque Calligraphy Surgery, and multi-era reuse blueprint.
- **Copy-Paste NB3 Prompts**: [references/prompt-cookbook.md](references/prompt-cookbook.md) — Battle-tested NB3 prompts for every asset type (characters, buildings, mounts, combat slash, empty axial throne hall, seated ruler, back-view official) plus troubleshooting.
- **Game Engine Import**: [references/engine-import-guide.md](references/engine-import-guide.md) — Godot 4, Unity, and Phaser 3 setup (`Nearest` filtering, `foot_y` pivots, Y-Sort tree, animation FPS).
