# Game Engine Import Guide (Godot 4, Unity, Phaser 3)

Every sprite and interior background produced by `pixel-world-hybrid-craft` is delivered on a **crisp 1:1 integer pixel grid** with clean alpha transparency and consistent `foot_y` grounding. Follow these import rules to preserve pixel-perfect rendering in your engine.

---

## 1. Universal Pixel Import Settings

| Setting | Required Value | Why |
| :--- | :--- | :--- |
| Texture Filtering | **Nearest / Point (No Filter)** | Prevents blurry bilinear interpolation |
| Mipmaps | **Disabled / Off** | Prevents muddy downsampling artifacts |
| Compression | **Lossless / Uncompressed (RGBA8)** | Avoids DXT/ETC block artifacts on 1px `#2A1F2D` outlines |
| Viewport Scaling | **Integer Scale (`2×`, `3×`, `4×`)** | Keeps all virtual pixels uniform in width and height |
| Depth Sorting | **Y-Sort by `foot_y` anchor** | Lets characters walk cleanly behind pillars, censers, and other NPCs |

---

## 2. Recommended Sprite Pivots & Animation FPS

| Asset Category | Cell Size | Pivot `(x, y)` | Recommended FPS | Loop |
| :--- | :--- | :--- | :--- | :--- |
| Standing Hero (`iso8` walk / idle) | `64×64` | `(32, 58)` (feet center) | Walk `8–10 fps`, Idle `4–6 fps` | Loop |
| Seated Ruler (`emperor_seated_S_64`) | `64×64` | `(32, 56)` (seat base) | Static or subtle `3 fps` breath | Loop |
| Bowing Official (`1×4` strip) | `64×64` | `(32, 58)` (feet center) | `4–5 fps` (or ping-pong bow) | Event / Loop |
| Mounted Rider (`2×2` -> `1×4`) | `96×96` | `(48, 86)` (hoof midline) | Trot `8 fps`, Gallop `10–12 fps` | Loop |
| Combat Slash (`1×4` strip) | `64×64` | `(32, 58)` (feet center) | `10–12 fps` | One-shot |
| 2:1 Iso Building (`building_iso_192`) | `192×192` | `(96, 168)` (diamond center) | Static | — |
| Incense Smoke / Lantern VFX | Procedural | Emitter anchor | `6–8 fps` | Loop |

---

## 3. Godot 4 Setup (`384×216` Pixel-Perfect Viewport)

### Project Settings
1. **Display → Window**:
   - Viewport Width: `384`, Viewport Height: `216`
   - Window Width Override: `1152` (`3×`), Height Override: `648` (`3×`)
   - Stretch Mode: `viewport`, Aspect: `keep`, Scale Mode: `integer`
2. **Rendering → Textures**:
   - Default Texture Filter: `Nearest`
3. **Rendering → 2D**:
   - Snap 2D Transforms to Pixel: `On`
   - Snap 2D Vertices to Pixel: `On`

### Imperial Morning Court Scene Tree (Y-Sort Ready)
```text
AxialCourtScene (Node2D)
├── HallBackground (Sprite2D)               # axial_court_hall_384x216.png, centered=false, z_index=-10
├── DynamicEntities (Node2D, y_sort_enabled=true)
│   ├── EmperorSeated (Sprite2D)            # position=(192, 123), offset=(0, -32)
│   ├── GeneralLeft (AnimatedSprite2D)      # position=(114, 152)
│   ├── GeneralRight (AnimatedSprite2D)     # position=(270, 152)
│   ├── OfficialRow1_PurpleL (AnimatedSprite2D)
│   ├── OfficialRow1_PurpleR (AnimatedSprite2D)
│   └── ... (all officials sorted automatically by Y!)
├── ForegroundVFX (Node2D, z_index=10)
│   ├── IncenseSmokeLeft (GPUParticles2D / AnimatedSprite2D)
│   ├── IncenseSmokeRight (GPUParticles2D / AnimatedSprite2D)
│   └── LanternGlowLights (PointLight2D / Additive Sprite2D)
└── DialogueHUD (CanvasLayer)
    └── PixelDialogueBox (NinePatchRect + BitmapFont)
```

---

## 4. Unity Setup (URP 2D + Pixel Perfect Camera)

1. Select all extracted PNGs in Project window:
   - **Texture Type**: `Sprite (2D and UI)`
   - **Pixels Per Unit (PPU)**: `16` or `32` (match tile grid consistently)
   - **Filter Mode**: `Point (no filter)`
   - **Compression**: `None`
   - **Pivot**: `Custom` → `(0.5, 0.094)` for `64×64` characters (`foot_y = 58`).
2. Add **Pixel Perfect Camera** component to Main Camera:
   - Reference Resolution: `384 × 216`
   - Upscale Render Texture: `Enabled`
   - Crop Frame: `Letterbox / Pillarbox`
3. Enable Y-Sort:
   - In **Project Settings → Graphics → Transparency Sort Mode**, set **Custom Axis** to `(0, 1, 0)`.

---

## 5. Phaser 3 Setup (Web / HTML5)

```javascript
const config = {
  type: Phaser.AUTO,
  width: 384,
  height: 216,
  pixelArt: true,          // Disables antialiasing & sets NEAREST filtering
  roundPixels: true,
  scale: {
    mode: Phaser.Scale.FIT,
    autoCenter: Phaser.Scale.CENTER_BOTH,
    zoom: 3,               // 1152x648 crisp 3x display
  },
  scene: { preload, create, update },
};

// Inside create(): sort all actors by their foot Y coordinate every frame:
// sprite.setOrigin(0.5, 58 / 64);
// sprite.setDepth(sprite.y);
```
