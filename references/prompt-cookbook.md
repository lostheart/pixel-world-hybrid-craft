# NB3 (Nano Banana 2) Prompt Cookbook & Chroma-Key Guide

All prompts below are battle-tested with Nano Banana 2 / Gemini Image (`NB3`) and engineered to pair directly with the bundled CC0 mannequins in `mannequins/` and starters in `starters/`.

> **How to use**: Attach the listed Reference Image(s) (`Ref 1`, `Ref 2`) in your NB3 API call or Web/Flow prompt, select the exact aspect ratio, then pass the downloaded image to `tools/extract_pixel_asset.py`.

---

## 1. Custom Character Starter Restyle (`64×64`, Aspect `1:1`)

- **Ref 1**: Any bundled `#FF00FF` character starter card (e.g., `starters/tang_mingguang_64_nb3_card.png`).
- **Extractor**: `--mode single --grid 64x64`

```text
Pixel art game character sprite restyle on a 64x64 virtual pixel grid,
strictly matching the proportions, head-to-body ratio (54-59px tall),
1px soft dark warm-plum outline (#2A1F2D), top-left lighting, and crisp
nearest-neighbor pixel clusters of Ref 1.

Character design: [INSERT CHARACTER: e.g., Ming Dynasty Embroidered Uniform
Guard (Jinyiwei) wearing a crimson and gold Flying-Fish robe (Feiyufu),
black gauze official hat, dark leather belt, holding a curved Xiuchun saber].

CRITICAL RULES:
- Background MUST be 100% flat solid pure magenta (#FF00FF) with ZERO gradients,
  ZERO floor shadow, ZERO props on the ground, and ZERO grid lines.
- NO anti-aliasing, NO blur, NO painterly brush strokes; every pixel block must
  be crisp and flat.
- Keep at least 3 virtual pixels of pure #FF00FF margin on all four edges.
- Do NOT use magenta or hot-pink colors anywhere on the character's outfit.
```

---

## 2. 2:1 Isometric Hero Building (`192×192`, Aspect `1:1`)

- **Ref 1 (Style Anchor)**: A bundled character or building starter (e.g., `starters/bldg_shangzhou_temple_nb3_card.png` or `starters/tang_mingguang_64_nb3_card.png`).
- **Ref 2 (Geometry Lock)**: `mannequins/building_iso_192/ref2_building_iso_192.png`
- **Extractor**: `--mode single --grid 192x192`

```text
Crisp 2:1 isometric pixel art game building sprite rendered on a 192x192
virtual pixel grid. Follow the EXACT 2:1 diamond terrace footprint, front
southeast staircase placement, doorway opening scale (1:1 walkable for a
56px character), and silhouette envelope of Ref 2. Match the pixel art style,
1px soft dark warm-plum outline (#2A1F2D), and top-left lighting of Ref 1.

Architecture theme: [INSERT THEME: e.g., High Tang Dynasty two-story wooden
watchtower pavilion with curved dark ceramic roof tiles, vermilion pillars,
carved dougong bracket sets, hanging warm-glowing red palace lanterns, and
carved stone balustrade].

CRITICAL RULES:
- Background MUST be 100% flat solid pure magenta (#FF00FF), zero ground tiles
  outside the diamond base, zero floating text, zero people.
- Crisp nearest-neighbor pixel blocks only; no blur or anti-aliasing.
- Keep the entire roof finial and base corners cleanly inside the frame with
  pure #FF00FF margin around all edges.
```

---

## 3. 2:1 Isometric Mount + Rider 4-Frame Trot (`2×2` = `192×192`, Aspect `1:1`)

- **Ref 1 (Rider Identity)**: Your `64×64` `#FF00FF` character card (e.g., `starters/tang_mingguang_64_nb3_card.png`).
- **Ref 2 (Pose & Gait Lock)**: `mannequins/mount_rider_iso_2x2/ref2_mount_rider_SE_2x2.png`
- **Extractor**: `--mode 2x2 --grid 192x192 --cell 96`

```text
Crisp 2:1 isometric pixel art 2x2 animation sprite sheet (4 frames of 96x96
each on a 192x192 virtual grid) showing the rider from Ref 1 mounted on
[INSERT MOUNT: e.g., an armored High Tang warhorse with gilded barding and
crimson saddle cloth], trotting toward the bottom-right (Southeast / SE).

Follow the EXACT 2x2 layout, quadruped diagonal trot leg phases, rider torso
bob, and pixel scale of Ref 2 in every one of the 4 cells. Match the exact
armor, face, helmet, palette, and 1px #2A1F2D outline of Ref 1.

CRITICAL RULES:
- Pure solid flat #FF00FF magenta background everywhere (NO borders, NO dividing
  grid lines, NO ground shadows, NO frame numbers).
- Keep mount hooves, tail, and rider crest cleanly inside each 96x96 quadrant.
- Pure nearest-neighbor pixel art only, zero anti-aliasing.
```

---

## 4. 2:1 Isometric 4-Frame Combat Slash (`1×4` = `160×90`, Aspect `16:9`)

- **Ref 1 (Character Identity)**: Your `64×64` `#FF00FF` character card.
- **Ref 2 (IK Pose & Blade Lock)**: `mannequins/combat_slash_iso_1x4/ref2_combat_slash_SE_1x4.png`
- **Extractor**: `--mode 1x4 --grid 160x90 --cell 64 --foot-y 61`

```text
Crisp 2:1 isometric pixel art 1x4 horizontal combat animation strip (4 poses
side-by-side on a 160x90 virtual pixel grid) of the character from Ref 1
performing a Southeast (SE) melee sword slash:
Frame 1: coiled wind-up; Frame 2: mid-swing; Frame 3: full lunge cleave;
Frame 4: recovery guard stance.

Follow the EXACT body posture, arm IK angles, foot planting, and weapon blade
orientation shown by the cyan guide bars in Ref 2. Replace the cyan guide bar
with the character's actual steel weapon + subtle crisp golden-white pixel
slash arc on Frame 2 and Frame 3 only. Match Ref 1's exact design and 1px
#2A1F2D outline.

CRITICAL RULES:
- Solid flat pure #FF00FF magenta background everywhere, ZERO grid lines,
  ZERO text, ZERO ground shadows.
- Keep weapon tips cleanly inside the canvas bounds.
- Crisp nearest-neighbor pixel blocks only; NO soft glowing blur.
```

---

## 5. 16:9 Frontal-Axial Empty Ceremonial Interior (`384×216`, Aspect `16:9`)

- **Ref 1 (Style Anchor)**: A character/building starter matching the target dynasty/palette.
- **Ref 2 (Axial Architecture Lock)**: `mannequins/axial_court_384x216/ref2_axial_court_hall_384x216.png`
- **Extractor**: `--mode scene --grid 384x216`

```text
Full-bleed 16:9 retro pixel art interior background (384x216 virtual pixel
grid) depicting a grand frontal-axial symmetrical [INSERT HALL: e.g., High
Tang Dynasty Imperial Throne Hall (Taiji Hall / 太极殿)].

Strictly preserve the EXACT frontal bilateral symmetry, 3-tier elevated white
jade dais, central EMPTY carved golden dragon throne, 7-panel gilded dragon
folding screen behind the throne, 4 symmetrical vermilion dragon pillars,
overhead ornate golden caisson ceiling with a centered dark-blue plaque in a
gilded frame, red central carpet runner, and twin bronze crane incense burners
from Ref 2. Match the crisp pixel cluster style, warm golden-amber palette,
and soft dark #2A1F2D pixel outlines of Ref 1.

CRITICAL RULES:
- STRICTLY EMPTY HALL: ZERO people, ZERO emperor, ZERO guards, ZERO officials
  anywhere in the image! The dragon throne seat MUST be completely empty so
  a separate sprite can sit on it in-engine.
- Fill the entire 16:9 canvas edge-to-edge (NO magenta background, NO borders).
- Crisp 1:1 nearest-neighbor pixel art only; no painterly blur or gradients.
```

---

## 6. Standalone Seated Ruler (`64×64`, Aspect `1:1`)

- **Ref 1 (Style Anchor)**: Style-matching character card.
- **Ref 2 (Seated Scale Lock)**: `mannequins/axial_court_384x216/ref2_emperor_seated_S_64.png`
- **Extractor**: `--mode single --grid 64x64`

```text
Crisp frontal South-facing pixel art sprite on a 64x64 virtual pixel grid
depicting [INSERT RULER: e.g., a High Tang Dynasty Emperor in an imperial
bright-yellow embroidered dragon robe, black futou imperial crown with gold
ornaments, jade belt, hands resting calmly on knees/lap in a dignified seated
posture facing straight toward the viewer].

Follow the EXACT seated body height (~44px tall), straight-frontal symmetry,
lap/knee silhouette, and pixel position of Ref 2. Match Ref 1's pixel art
style and 1px #2A1F2D outline.

CRITICAL RULES:
- DO NOT draw any chair, throne, cushion, footrest, or background behind the
  ruler! Draw ONLY the seated person isolated on pure flat #FF00FF magenta.
- Keep clean #FF00FF margin around all edges; zero blur or anti-aliasing.
```

---

## 7. Palette-Swap-First Base Official (`1×4` = `160×90`, Aspect `16:9`)

- **Ref 1 (Style Anchor)**: Style-matching character card.
- **Ref 2 (Back-View Bow Lock)**: `mannequins/axial_court_384x216/ref2_civil_official_N_1x4.png`
- **Extractor**: `--mode 1x4 --grid 160x90 --cell 64 --foot-y 61`
- **Post-process**: Run `tools/palette_swap.py --preset tang_ranks`

```text
Crisp pixel art 1x4 horizontal animation strip (4 poses on a 160x90 virtual
pixel grid) showing a pure back-view (straight North-facing / N) [INSERT
CLASS: e.g., High Tang Dynasty civil court official wearing a black wing-cap
(futou), a long wide-sleeved official robe, a gold-ornamented leather waist
belt, dark court boots, and holding an ivory hu-tablet in front].

Animate the 4-frame respectful court bow matching Ref 2 exactly:
Frame 1: upright standing attention; Frame 2: slight forward bow;
Frame 3: deep respectful bow; Frame 4: returning upright.

CRITICAL PALETTE-SWAP-FIRST RULES:
- The main robe fabric MUST be painted in clean, saturated PURE INDIGO-BLUE
  (#356099 with blue highlights/shadows only) so it can be cleanly HSV
  palette-swapped into purple, crimson, and green ranks afterward.
- Keep the black cap, gold belt, ivory tablet, and dark boots completely free
  of blue tint.
- Pure flat solid #FF00FF magenta background everywhere; ZERO grid lines,
  ZERO floor shadows, ZERO anti-aliasing.
```

---

## Troubleshooting Quick Reference

| Symptom | Root Cause | Fix |
| :--- | :--- | :--- |
| Pink/magenta halo around extracted sprite | Anti-aliased edges or pink/magenta used on clothing | Never put magenta/pink on outfits; ensure prompt specifies `1px #2A1F2D outline` and `no anti-aliasing`; use `extract_pixel_asset.py` which runs border-flood BFS + magenta despill |
| `leak_pct > 5%` on dense `2×4` sheets | Rendered width `< 10×` virtual grid width (1K resolution limit) | Render dense multi-frame sheets at **2K** (`>= 2048px`) via API or Web/Flow handoff, or split into `1×4` (`160×90`) strips |
| Garbled Chinese/English text on hall plaque | Diffusion models struggle with tiny pixel glyphs | Do NOT re-roll NB3 — run programmatic plaque surgery (`tools/compose_axial_court.py --plaque "YOUR TEXT"`) |
| Seated character floats above or sinks into throne | Skipped Whitebox Previs Gate | Always verify `--mode previs` first and adjust `foot_y` or seated mannequin height before final NB3 generation |
| Weapon tips or roof finials cut off at edges | Mannequin too close to canvas border | Keep `>= 4–8` virtual pixels of `#FF00FF` safety padding around all limbs, blades, and roof tips |
