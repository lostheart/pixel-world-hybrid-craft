# Character Proportion Standard & Production Equipment Strategy

This specification locks the production-validated **character equipment workflow** and **7-tier 1:1 world-scale proportion standard** for `pixel-world-hybrid-craft`.

---

## 1. Locked Production Strategy: Pre-Baked Full-Body Variant Sheets + Zero-API HSV Palette-Swap

This pipeline uses **Pre-Baked Full-Body Variant Sheets + Zero-API HSV Palette-Swap** as the standard character equipment and variant workflow:

| Use Case | Production Method | Why |
| :--- | :--- | :--- |
| **Core Handheld Weapons / Major Outfits** (typically 3–5 variants per faction/chapter) | **Pre-Baked Full-Body Variant Sheets** (3D Z-buffer + 2-Bone IK + cyan `COL_WEAPON` guide → NB3 → `extract_pixel_asset.py`) | 100% cohesive silhouettes, lighting, outlines, and hand-weapon grips; zero cross-frame jitter; 1-line texture swap at runtime |
| **Ranks, Factions & Color Variants** (officials, guards, troops, gear tiers) | **Zero-API HSV Palette-Swap** (`tools/palette_swap.py`) from a single pure indigo-blue (`#356099`) or isolated-hue base sprite | `$0` API cost, 0.2s per variant, zero silhouette drift |
| **Off-Hand / Deployed / Orbital Tactical Gear** (turrets, thrown bombs, orbital blades) | **Separate World VFX / HUD Icon** (keep character empty-handed or on primary weapon sheet) | Avoids combinatorial sprite explosion without compromising visual cohesion |

### Rejected Anti-Patterns
- **Floating-Arm / "Third-Hand" Overlays**: Never composite procedural sleeves or floating weapon hands over an already-baked AI sprite.
- **Non-Integer Engine Scaling (Mixels)**: Never use arbitrary `scale` values (e.g., `0.85` or `1.18`) to force mismatched sprites to look similar in size.

---

## 2. Global 1:1 Scale Anchors

All sprites, furniture, buildings, mounts, and props share a single pixel density baseline:

| Constant (`tools/body_archetypes.py`) | Value | Meaning |
| :--- | :--- | :--- |
| `PX_PER_METER` | `32.0` | Universal scale anchor: **`1 m ≈ 32 px`** |
| `PITCH_SIN_ISO` | `0.4472` | Locked 2:1 isometric projection (`sin 26.565°`) |
| `STANDARD_FOOT_Y` | `57.5` | Baseline foot anchor in `64×64` character cells |
| `BOSS_FOOT_Y` | `65.5` | Baseline foot anchor in `72×72` towering boss cells |
| `SEAT_TOP_Z` | `13.0` | Shared seat surface height for co-calibrated furniture & seated characters |
| `TABLE_TOP_Z` | `22.0` | Shared tabletop height for dining/desk calibration |
| `ADULT_HEAD_W_BAND` | `(17, 20)` | Outlined skull width band across all 4 adult tiers |
| Cross-strip height delta | `<= 2 px` | Max standing height variance between different action strips of the same character |
| Allowed engine sprite `scale` | `±1.0` | Mirroring horizontally only (`flip_h` / `-1.0`); zero non-integer scaling |

---

## 3. Canonical 7-Tier Body Archetype Registry (`CHAR.*`)

![Canonical 7-Tier Body Archetypes](../samples/showcase_body_archetypes_1to1.png)

All humanoids derive from `tools/body_archetypes.py` (`CANONICAL_BODY_ARCHETYPES`):

| Archetype Key | Canvas | `foot_y` | `scale_y` | `head_scale` | `chest_w` | `limb_scale` | `lean_deg` | Stand H (px) | Sit H (px) | Crouch H (px) | Skull W (px) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`CHILD`** | `64×64` | `57.5` | `0.68` | `0.84` | `0.72` | `0.76` | `3.0°` | `38–42` | `31–36` | `33–37` | `14–17` |
| **`YOUTH_PETITE`** | `64×64` | `57.5` | `0.88` | `0.94` | `0.84` | `0.86` | `3.0°` | `48–52` | `40–45` | `37–42` | `16–19` |
| **`ADULT_SLIM`** *(Anchor)* | `64×64` | `57.5` | `1.03` | `0.98` | `0.92` | `0.94` | `3.5°` | `52–56` | `44–49` | `40–45` | `17–20` |
| **`ADULT_STD`** | `64×64` | `57.5` | `1.08` | `1.00` | `1.02` | `1.00` | `3.5°` | `54–58` | `45–50` | `42–47` | `17–20` |
| **`ELDER`** *(Stooped)* | `64×64` | `57.5` | `1.00` | `0.98` | `0.94` | `0.92` | `11.5°` | `50–54` | `42–47` | `37–42` | `17–20` |
| **`TALL_BURLY`** | `64×64` | `57.5` | `1.15` | `1.02` | `1.20` | `1.14` | `4.5°` | `57–61` | `48–53` | `44–49` | `18–21` |
| **`BOSS_TOWERING`** | `72×72` | `65.5` | `1.32` | `1.06` | `1.36` | `1.28` | `5.0°` | `63–68` | `53–59` | `49–55` | `19–23` |

> **Why `BOSS_TOWERING` uses `72×72`**: Preserves the full `1m ≈ 32px` scale hierarchy without clipping shoulders, helmets, or feet inside a cramped `64×64` cell.

---

## 4. Four Non-Negotiable Anatomical Invariants

1. **Locked Adult Skull Band (`17–20 px`)**: Across `ADULT_SLIM`, `ADULT_STD`, `ELDER`, and `TALL_BURLY`, `head_scale` stays strictly within `[0.98, 1.02]`. Character physique reads through height, shoulder/chest breadth (`chest_w`), limb thickness (`limb_scale`), and posture lean (`torso_lean_deg`) — never via wildly different head sizes.
2. **Upward Anatomical Head Chain**: Always derive head placement upward from the chest:
   ```text
   head_y = chest_y + chest_ry + head_ry + neck_gap
   ```
   Never compute `head_y * scale_y`, which causes tall characters' heads to float and short/elder characters' heads to sink into their collar.
3. **Co-Calibrated Furniture & Posture Separation**:
   - Tables, chairs/benches, and seated characters MUST be physically separated into 3 independent assets (never bake benches onto tables or chairs onto seated sprites) so Y-Sort depth stays accurate.
   - Seated characters calibrate in the same `PixelZCanvas` 3D space with `SEAT_TOP_Z = 13.0` and `TABLE_TOP_Z = 22.0` (`±0 px` contact verified in Previs).
   - Crouch poses keep the **exact same skull scale** as standing (zero head shrinkage).
4. **1:1 World-Scale Reference Table** (derived from `1m ≈ 32px`):

| Category | Spec / Clear Opening | Reference Overlay in Previs |
| :--- | :--- | :--- |
| Standard Doorway | `64–68 px` clear height | `TALL_BURLY` (`~58 px`) standing in doorway |
| Grand Gate / Palace Door | `72–84 px` clear height | `TALL_BURLY` (`~58 px`) standing in doorway |
| Building Story Height (1F / 2F) | 1F: `96–108 px` · 2F: `>= 88 px` hard floor | `TALL_BURLY` (`~58 px`) |
| Single / Double Bed | `bed_top_z = 16 px` · inner length `>= 66 px` | `ADULT_STD` lying flat (`~55 px`) |
| Mounted Rider (`96×96`) | Horse shoulder `46–50 px` · total `78–86 px` | Inherits exact adult skull width |
| Dialogue Bust Portrait | `96×96` (adult top margin `4–8 px`, eye y `34–42 px`) | Portrait safe-frame grid |
| UI Item / Skill Icon | `32×32` (`2 px` safe margin, body `24–28 px`) | 32×32 icon grid |

---

## 5. Verification CLI

Run the self-contained verifier before authoring new character mannequins or approving Previs boards:

```bash
# Print full 7-tier measurement table (exits non-zero if any tier misses its band)
uv run --with pillow --with numpy python3 tools/body_archetypes.py

# Export a 3x nearest-neighbor lineup previs across stand / seated / crouch
uv run --with pillow --with numpy python3 tools/body_archetypes.py --previs-out out_demo/body_archetypes_previs.png
```
