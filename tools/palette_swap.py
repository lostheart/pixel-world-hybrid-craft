"""
Palette-Swap-First HSV Region Multiplier (MIT)
==============================================
Zero-API-cost programmatic rank/faction variant generator.
Targets ONLY a cleanly isolated source hue range (e.g., pure indigo-blue robes
H in [0.52, 0.70] or scarlet cloaks H <= 0.05 | H >= 0.94) so skin tones, black
hair/caps, gold belts, and ivory props remain 100% untouched.

Usage:
  uv run --with pillow --with numpy python3 tools/palette_swap.py \
    --input samples/court_assets/civil_official_blue_N_4f.png \
    --preset tang_ranks \
    --out-dir out/ranks
"""

import os
import argparse
import colorsys
import numpy as np
from PIL import Image


def swap_hue_range(im_rgba, src_ranges, target_hue, sat_mult=1.0, val_mult=1.0, min_sat=0.22, min_val=0.18):
    arr = np.array(im_rgba.convert("RGBA")).copy()
    r = arr[..., 0].astype(np.float32) / 255.0
    g = arr[..., 1].astype(np.float32) / 255.0
    b = arr[..., 2].astype(np.float32) / 255.0
    a = arr[..., 3] > 0
    H, W = arr.shape[:2]
    for y in range(H):
        for x in range(W):
            if not a[y, x]:
                continue
            h, s, v = colorsys.rgb_to_hsv(r[y, x], g[y, x], b[y, x])
            if s < min_sat or v < min_val:
                continue
            if any(lo <= h <= hi for lo, hi in src_ranges):
                nr, ng, nb = colorsys.hsv_to_rgb(
                    target_hue,
                    max(0.0, min(1.0, s * sat_mult)),
                    max(0.0, min(1.0, v * val_mult)),
                )
                arr[y, x, 0] = int(round(nr * 255))
                arr[y, x, 1] = int(round(ng * 255))
                arr[y, x, 2] = int(round(nb * 255))
    return Image.fromarray(arr, "RGBA")


PRESETS = {
    # Authentic Tang Dynasty 4-Rank Official Robes from 1 pure indigo-blue base sprite
    "tang_ranks": {
        "src_ranges": [(0.52, 0.70)],
        "min_sat": 0.22,
        "min_val": 0.18,
        "variants": {
            "purple_rank3":  (0.77,  0.88, 0.82),  # 三品紫袍宰相
            "crimson_rank4": (0.015, 1.18, 0.98),  # 四五品绯袍尚书
            "green_rank6":   (0.41,  0.92, 0.88),  # 六品绿袍侍郎
            "blue_rank7":    (0.60,  1.00, 1.00),  # 七品青袍御史 (original)
        },
    },
    # Military officer cloak/plume variants from 1 scarlet-cloak general sprite
    "cloak_factions": {
        "src_ranges": [(0.0, 0.05), (0.94, 1.0)],
        "min_sat": 0.50,
        "min_val": 0.28,
        "variants": {
            "amber_gold": (0.085, 0.95, 0.95),
            "deep_teal":  (0.51,  0.88, 0.88),
            "royal_plum": (0.78,  0.82, 0.82),
        },
    },
}


def main():
    ap = argparse.ArgumentParser(description="Zero-API HSV Palette-Swap-First Sprite Multiplier.")
    ap.add_argument("--input", required=True, help="Input transparent PNG sprite or strip")
    ap.add_argument("--preset", required=True, choices=list(PRESETS.keys()))
    ap.add_argument("--out-dir", required=True, help="Output directory for generated variants")
    args = ap.parse_args()

    im = Image.open(args.input).convert("RGBA")
    cfg = PRESETS[args.preset]
    os.makedirs(args.out_dir, exist_ok=True)
    stem = os.path.splitext(os.path.basename(args.input))[0]
    for name, (th, sm, vm) in cfg["variants"].items():
        out_im = swap_hue_range(im, cfg["src_ranges"], th, sm, vm, cfg["min_sat"], cfg["min_val"])
        out_p = os.path.join(args.out_dir, f"{stem}_{name}.png")
        out_im.save(out_p)
        print(f"[OK] {out_p}")


if __name__ == "__main__":
    main()
