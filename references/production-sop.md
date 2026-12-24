# 5-Step Industrial Production SOP & Whitebox Previs Workflow

This Standard Operating Procedure walks through reproducing a full multi-layer pixel scene — from architectural research to animated game-engine export — with minimal API calls and zero wasted re-rolls.

---

## Step 1: Spatial & Reference Research (Before Drawing a Single Pixel)

Define the spatial grammar before writing mannequin code:
1. **Camera Projection**:
   - Outdoor map / tactical combat → **2:1 Isometric** (`iso2to1`).
   - Ceremonial throne hall / temple / tavern interior → **Frontal-Axial Symmetry** (`384×216` 16:9).
2. **Architectural Landmarks & Scale Check**:
   - Example (Tang Dynasty Imperial Morning Court / 盛唐太极殿早朝):
     - Strict central axis (`坐北朝南`): Emperor centered on a 3-tier elevated jade dais (`三层白玉御阶`), flanked by a 7-panel gilded screen (`七扇金漆屏风`), 4 vermilion dragon pillars (`四根朱红盘龙金柱`), overhead coffered caisson ceiling (`金龙藻井`) + gilded plaque (`太 极 殿`), red imperial walkway carpet (`朱红御道毯`), and symmetrical civil (`文官`) vs. military (`武官`) flanking ranks.
3. **Color Budget & Hue Reservation**:
   - Reserve `#FF00FF` strictly for chroma-key backgrounds.
   - Reserve pure indigo-blue (`#356099`, HSV `H ∈ [0.52, 0.70]`) for any multi-rank/multi-faction base costume so `tools/palette_swap.py` can recolor it cleanly without touching skin, hair, hats, gold belts, or ivory tablets.

---

## Step 2: Author Custom CC0 Mannequin + Mandatory Whitebox Previs Gate

### 2.1 Generate or Customize Mannequins
Run the bundled generators to verify 7-tier character proportions and build all 6 clean-room CC0 mannequins:
```bash
uv run --with pillow --with numpy python3 tools/body_archetypes.py --previs-out out_demo/body_archetypes_previs.png
uv run --with pillow --with numpy python3 tools/build_mannequins.py
```
To lock character scale before authoring new mannequins, follow [character-proportion-standard.md](character-proportion-standard.md) (`1m ≈ 32px`, adult skull width `17–20px`, `SEAT_TOP_Z = 13px`, engine `scale = ±1.0`). To create a brand-new mannequin (e.g., dragon boat, siege tower, mech, cathedral interior), import `PixelZCanvas` from `tools/pixel_zcanvas.py`:
- Render with 4-tone limb coding (or architectural zone color-coding) on a solid `#FF00FF` canvas.
- Keep a clean `>= 4–8px` virtual-pixel margin on all four edges so weapons, roofs, and plumes never clip.
- Upscale the final NB3 reference card with `Image.NEAREST` so each virtual pixel is a crisp square block.

### 2.2 Run the Whitebox Previs Gate (Zero API Cost!)
Composite existing character sprites onto the flat CC0 hall mannequin **before** spending NB3 calls:
```bash
uv run --with pillow --with numpy python3 tools/compose_axial_court.py --mode previs --out-dir ./out_previs
```
Inspect `out_previs/axial_court_previs.png` against this 4-point checklist:
- [ ] **Scale Alignment**: Does the seated ruler's torso/head fit inside the throne backrest and dragon screen without floating or sinking? *(In real production, this gate catches 6–8px seat-height errors before spending a single cent on AI generation.)*
- [ ] **Margin & Framing**: Are pillars, plaques, and bottom-row characters safely inside the `384×216` viewport with room for RPG dialogue bubbles?
- [ ] **Perspective Lock**: Do all standing characters' `foot_y` anchors align naturally with floor tile rows and stairs?
- [ ] **Formation Clarity**: Are foreground/midground/background silhouettes clearly separated with zero awkward head-over-head occlusion?

If anything looks off, adjust the mannequin geometry in `tools/build_mannequins.py` and re-run previs in 2 seconds until approved.

---

## Step 3: Minimal NB3 Generation (Only What AI Does Best)

Once the Whitebox Previs passes, generate only the **unique high-detail anchors** using prompts from [prompt-cookbook.md](prompt-cookbook.md):
1. **Empty Hero Hall (`1 call`)**: Feed `mannequins/axial_court_384x216/ref2_axial_court_hall_384x216.png` (+ optional style reference card). **Explicitly demand an EMPTY hall with ZERO people.**
2. **Standalone Seated Ruler (`1 call`)**: Feed `mannequins/axial_court_384x216/ref2_emperor_seated_S_64.png` on `#FF00FF` magenta background. **Explicitly demand NO throne/chair baked in.**
3. **1 Base Multi-Rank Official Strip (`1 call`)**: Feed `mannequins/axial_court_384x216/ref2_civil_official_N_1x4.png` in **pure indigo-blue `#356099`**.
4. **Core Weapon / Major Outfit Variants**: Produce cohesive **Pre-Baked Full-Body Variant Sheets** from 3D Z-buffer + `COL_WEAPON` cyan guide mannequins.
5. **Reuse Existing Assets (`0 calls`)**: Pull `N` (back) and `S` (front) sprites directly from existing `iso8` 8-dir character sheets for armored generals and imperial guards.

> **Tip on Resolution**: Built-in 1K generation yields `0.0%` leak on `64×64` single sprites and `160×90` `1×4` strips. For dense `2×4` (8-frame) or `2×2` mount sheets, native 2K rendering (via API or Flow/Web handoff) pushes statistical extraction leak below `0.3%`.

---

## Step 4: Lossless Extraction, Zero-API Palette Swap & Plaque Surgery

### 4.1 Lossless Virtual-Grid Extraction
Extract every raw NB3 output back to crisp 1:1 native pixel grids using `tools/extract_pixel_asset.py`:
```bash
# Single 64x64 sprite (e.g. seated emperor or starter)
uv run --with pillow --with numpy python3 tools/extract_pixel_asset.py \
  --input raw_nb3/emperor_seated.png \
  --output extracted/emperor_seated_S_64.png \
  --mode single --grid 64x64

# 1x4 animation strip (e.g. bowing official or combat slash)
uv run --with pillow --with numpy python3 tools/extract_pixel_asset.py \
  --input raw_nb3/official_bow_1x4.png \
  --output extracted/civil_official_blue_N_4f.png \
  --mode 1x4 --grid 160x90 --cell 64 --foot-y 58

# 2x2 mount + rider trot sheet
uv run --with pillow --with numpy python3 tools/extract_pixel_asset.py \
  --input raw_nb3/mount_trot_2x2.png \
  --output extracted/mount_trot_SE_4f.png \
  --mode 2x2 --grid 192x192 --cell 96

# 16:9 full-bleed empty interior scene (no chroma-key strip)
uv run --with pillow --with numpy python3 tools/extract_pixel_asset.py \
  --input raw_nb3/axial_court_hall.png \
  --output extracted/axial_court_hall_384x216.png \
  --mode scene --grid 384x216
```
Check the JSON QC printout (`leak_pct`, `bbox_wh`, `var_score`) after each run.

### 4.2 Zero-API HSV Palette-Swap-First Multiplication
Multiply 1 pure-blue official strip into 4 historically distinct ranks at `$0`:
```bash
uv run --with pillow --with numpy python3 tools/palette_swap.py \
  --input extracted/civil_official_blue_N_4f.png \
  --preset tang_ranks \
  --out-dir swapped/
```
Outputs:
- `*_purple_rank3.png` (Three-Rank Purple / 三品紫袍)
- `*_crimson_rank4.png` (Four-Rank Crimson / 四品绯袍)
- `*_green_rank6.png` (Six-Rank Green / 六品绿袍)
- `*_blue_rank7.png` (Seven-Rank Blue / 七品青袍)

### 4.3 Programmatic Plaque Calligraphy Surgery
AI image generators excel at golden frames and dragon carvings, but reliably produce garbled characters on small pixel plaques. **Never waste 10 API re-rolls trying to make AI spell pixel text.** Instead:
1. Sample the plaque's interior dark lacquer color (e.g., `#181A33`).
2. Fill the inner plaque rectangle while preserving the AI-painted carved gilded border.
3. Stamp crisp 1-bit pixel font characters in gilded highlight (`#FFE885`) with a `1px` dark drop shadow (`#2A1F2D`).

`tools/compose_axial_court.py` automates this via `--plaque "太 极 殿"` (customizable to any hall name).

---

## Step 5: Procedural VFX + Y-Sort Scene Assembly

Run the reproducible compositor to assemble the full 16-character animated Imperial Morning Court (`PNG` + `8-frame looping GIF`):
```bash
uv run --with pillow --with numpy python3 tools/compose_axial_court.py \
  --mode final \
  --plaque "太 极 殿" \
  --out-dir ./out_final
```
What happens inside the compositor:
1. Loads the extracted `384×216` empty hall and runs plaque calligraphy surgery.
2. Applies `tang_ranks` HSV palette swaps in memory to create 12 civil officials across 4 ranks.
3. Places the Emperor on the elevated throne (`foot_y = 123`), 2 armored generals + 2 guards (`iso8` reuse), and 12 animated bowing officials, sorted strictly by `(foot_y, x)` (**Y-Sort**).
4. Overlays procedural 8-frame rising incense smoke from the twin bronze censers (`鹤形铜炉`) and breathing warm lantern halos.
5. Stamps the crisp pixel-art RPG dialogue bubble and upscales `3×` with `Image.NEAREST` (`1152×648`) for publication-ready PNG & GIF output.

---

## Cross-Genre & Multi-Era Reuse Blueprint

Because the mannequins encode **geometry, perspective, and kinematic poses only**, swapping your entire game's theme requires changing **zero Python code** — only prompt descriptors:

| Theme / Era | Empty Axial Hall (`384×216`) | Seated Leader (`64×64`) | Base Blue Crowd (`1×4`) | 2:1 Iso Building (`192×192`) | 2×2 Mount (`192×192`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **High Tang Dynasty** | 太极殿 (Vermilion pillars, gold dragon screen) | Tang Emperor in yellow dragon robe | Tang civil official (`#356099` robe + ivory tablet) | Tang Pavilion / Watchtower | Armored Warhorse |
| **Shang-Zhou Mythic** | 商周大宗庙 (Bronze ding cauldrons, rammed earth) | Zhou King in ritual jade crown | Bronze-age ritualist (`#356099` hemp robe) | Stepped Ancestral Shrine | White Spirit Stag |
| **Ming Dynasty** | 奉天殿 (White marble balustrade, Ming lacquer) | Ming Emperor in imperial dragons | Ming official in crane badge robe | Courtyard Yamen / Garrison | Border Cavalry Steed |
| **Medieval Fantasy** | Gothic Throne Room (stained glass, stone pillars) | Fantasy King / Archmage | Guild Mages / Councilors (`#356099` cloaks) | Stone Keep / Magic Tower | Armored Griffin / Destrier |
| **Sci-Fi Command** | Starship Bridge (hologram table, viewport) | Fleet Admiral in command chair | Bridge Officers (`#356099` uniforms -> dept swaps) | Outpost / Reactor Dome | Hoverbike / Quad-Mech |
