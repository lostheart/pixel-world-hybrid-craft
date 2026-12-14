"""
Generalized Lossless Virtual-Grid Pixel Extractor (MIT)
=======================================================
Extracts razor-sharp 1:1 native pixel-art assets from AI-generated images stamped
onto coarse virtual-pixel grids, supporting:
  - single : 1:1 single sprite (character ref1, building, seated ruler)
  - 2x2    : 1:1 4-frame mount+rider grid (192x192 -> 384x96 strip)
  - 1x4    : 16:9 4-frame action/combat strip (160x90 -> 256x64 strip)
  - 2x4    : 4:3 8-frame studio_64 locomotion sheet (180x135 -> 512x64 strip)
  - scene  : opaque 16:9 interior backdrop (e.g., 384x216 empty throne hall)

Method:
  1. Per-slot 10x10 sub-pixel phase search minimizing intra-block RGB variance.
  2. 3x3 inner-core median sampling per virtual pixel block (eliminates edge blur/JPEG ring).
  3. BFS border flood-fill #FF00FF chroma-key removal + 1px pink-fringe cleanup + sliver pruning.

Attribution:
  Sub-pixel phase search, 3x3 inner-core median downsampling, and #FF00FF flood-fill
  defringing are adapted from `nb3-pixel-character-craft`
  (https://github.com/cayden970207/nb3-pixel-character-craft, MIT License).
"""

import os
import json
import argparse
import numpy as np
from PIL import Image


def is_magenta_bg(rgb):
    r = rgb[..., 0].astype(np.int16)
    g = rgb[..., 1].astype(np.int16)
    b = rgb[..., 2].astype(np.int16)
    strong = (r > 155) & (b > 145) & (g < np.minimum(r, b) - 48)
    soft = (r > 135) & (b > 125) & (g < np.minimum(r, b) - 30) & (np.abs(r - b) < 75)
    return strong, soft


def sample_slot_virtual_grid(arr, sx, sy, vx0, vx1, vy0, vy1):
    H, W = arr.shape[:2]
    best_sc, best_off = 1e18, (0.0, 0.0)
    shifts = (-0.45, -0.35, -0.25, -0.15, -0.05, 0.05, 0.15, 0.25, 0.35, 0.45)
    for dy_f in shifts:
        oy = dy_f * sy
        ys1 = np.clip(np.round((np.arange(vy0, vy1) + 0.38) * sy + oy).astype(int), 0, H - 1)
        ys2 = np.clip(np.round((np.arange(vy0, vy1) + 0.62) * sy + oy).astype(int), 0, H - 1)
        for dx_f in shifts:
            ox = dx_f * sx
            xs1 = np.clip(np.round((np.arange(vx0, vx1) + 0.38) * sx + ox).astype(int), 0, W - 1)
            xs2 = np.clip(np.round((np.arange(vx0, vx1) + 0.62) * sx + ox).astype(int), 0, W - 1)
            a = arr[np.ix_(ys1, xs1)].astype(np.float32)
            b = arr[np.ix_(ys2, xs2)].astype(np.float32)
            c = arr[np.ix_(ys1, xs2)].astype(np.float32)
            d = arr[np.ix_(ys2, xs1)].astype(np.float32)
            sc = float((np.abs(a - b) + np.abs(c - d)).mean())
            if sc < best_sc:
                best_sc, best_off = sc, (ox, oy)
    ox, oy = best_off
    samples = []
    for fy in (0.40, 0.50, 0.60):
        ys = np.clip(np.round((np.arange(vy0, vy1) + fy) * sy + oy).astype(int), 0, H - 1)
        for fx in (0.40, 0.50, 0.60):
            xs = np.clip(np.round((np.arange(vx0, vx1) + fx) * sx + ox).astype(int), 0, W - 1)
            samples.append(arr[np.ix_(ys, xs)])
    stack = np.stack(samples, axis=0)
    rgb = np.median(stack, axis=0).astype(np.uint8)
    mad = np.abs(stack.astype(np.int16) - rgb[None].astype(np.int16)).mean(axis=-1)
    strong_bg, _ = is_magenta_bg(rgb)
    fg = ~strong_bg
    leak = float((mad.mean(axis=0)[fg] > 18.0).mean() * 100.0) if np.any(fg) else 0.0
    return rgb, leak, best_sc


def remove_magenta_and_defringe(grid_rgb):
    gh, gw = grid_rgb.shape[:2]
    strong, soft = is_magenta_bg(grid_rgb)
    bg = np.zeros((gh, gw), dtype=bool)
    q = []
    for x in range(gw):
        for y in (0, gh - 1):
            if strong[y, x] or soft[y, x]:
                bg[y, x] = True
                q.append((y, x))
    for y in range(gh):
        for x in (0, gw - 1):
            if not bg[y, x] and (strong[y, x] or soft[y, x]):
                bg[y, x] = True
                q.append((y, x))
    qi = 0
    while qi < len(q):
        cy, cx = q[qi]
        qi += 1
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < gh and 0 <= nx < gw and not bg[ny, nx]:
                if strong[ny, nx] or soft[ny, nx]:
                    bg[ny, nx] = True
                    q.append((ny, nx))
    bg |= strong

    # Defringe 1px outer silhouette border
    for thr in (22, 26):
        bg_dil = np.roll(bg, 1, 0) | np.roll(bg, -1, 0) | np.roll(bg, 1, 1) | np.roll(bg, -1, 1)
        edge = (~bg) & bg_dil
        r, g, b = grid_rgb[..., 0].astype(np.int16), grid_rgb[..., 1].astype(np.int16), grid_rgb[..., 2].astype(np.int16)
        fringe = edge & (r > 95) & (b > 95) & (g < np.minimum(r, b) - thr) & (np.abs(r - b) < 70)
        bg |= fringe

    fg = ~bg
    rgba = np.zeros((gh, gw, 4), dtype=np.uint8)
    rgba[..., :3] = grid_rgb
    rgba[..., 3] = np.where(fg, 255, 0)
    return prune_edge_slivers(rgba)


def prune_edge_slivers(rgba, min_area=3):
    fg = rgba[..., 3] > 0
    sh, sw = fg.shape
    vis = np.zeros((sh, sw), dtype=bool)
    out = rgba.copy()
    comps = []
    for y in range(sh):
        for x in range(sw):
            if fg[y, x] and not vis[y, x]:
                q, vis[y, x], pts, touch, qi = [(y, x)], True, [], False, 0
                while qi < len(q):
                    cy, cx = q[qi]
                    qi += 1
                    pts.append((cy, cx))
                    if cx == 0 or cx == sw - 1 or cy == 0 or cy == sh - 1:
                        touch = True
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            if dy == 0 and dx == 0:
                                continue
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < sh and 0 <= nx < sw and fg[ny, nx] and not vis[ny, nx]:
                                vis[ny, nx] = True
                                q.append((ny, nx))
                comps.append((len(pts), touch, pts))
    if comps:
        max_a = max(c[0] for c in comps)
        for area, touch, pts in comps:
            if area < min_area or (touch and area < max(35, int(max_a * 0.12))):
                for py, px in pts:
                    out[py, px] = (0, 0, 0, 0)
    return out


def extract_asset(in_path, out_path, mode, gw, gh, cell=64, foot_y=58):
    arr = np.array(Image.open(in_path).convert("RGB"))
    H, W = arr.shape[:2]
    sx, sy = W / float(gw), H / float(gh)
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)

    if mode == "scene":
        rgb, lk, vs = sample_slot_virtual_grid(arr, sx, sy, 0, gw, 0, gh)
        Image.fromarray(rgb, "RGB").save(out_path)
        return {"mode": mode, "grid": [gw, gh], "leak_pct": round(lk, 2), "var_score": round(vs, 2), "out": out_path}

    if mode == "single":
        rgb, lk, vs = sample_slot_virtual_grid(arr, sx, sy, 0, gw, 0, gh)
        rgba = remove_magenta_and_defringe(rgb)
        if cell and cell != gw:
            ys, xs = np.where(rgba[..., 3] > 0)
            out_im = Image.new("RGBA", (cell, cell), (0, 0, 0, 0))
            if len(ys):
                crop = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
                fh, fw = crop.shape[:2]
                tx = max(0, min(cell - fw, (cell - fw) // 2))
                ty = max(0, min(cell - fh, (foot_y - fh + 1) if foot_y else (cell - fh) // 2))
                out_im.paste(Image.fromarray(crop, "RGBA"), (tx, ty))
        else:
            out_im = Image.fromarray(rgba, "RGBA")
        out_im.save(out_path)
        ys, xs = np.where(np.array(out_im)[..., 3] > 0)
        bw = int(xs.max() - xs.min() + 1) if len(xs) else 0
        bh = int(ys.max() - ys.min() + 1) if len(ys) else 0
        return {"mode": mode, "grid": [gw, gh], "bbox_wh": [bw, bh], "leak_pct": round(lk, 2), "var_score": round(vs, 2), "out": out_path}

    if mode == "2x2":
        strip = Image.new("RGBA", (cell * 4, cell), (0, 0, 0, 0))
        hw, hh = gw // 2, gh // 2
        leaks = []
        for f in range(4):
            r, c = f // 2, f % 2
            rgb, lk, _ = sample_slot_virtual_grid(arr, sx, sy, c * hw, (c + 1) * hw, r * hh, (r + 1) * hh)
            leaks.append(lk)
            slot = remove_magenta_and_defringe(rgb)
            ys, xs = np.where(slot[..., 3] > 0)
            if len(ys):
                crop = slot[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
                fh, fw = crop.shape[:2]
                tx = max(0, min(cell - fw, int(xs.min())))
                ty = max(0, min(cell - fh, int(ys.min())))
                strip.paste(Image.fromarray(crop, "RGBA"), (f * cell + tx, ty))
        strip.save(out_path)
        return {"mode": mode, "grid": [gw, gh], "cell": cell, "leak_pct": round(float(np.mean(leaks)), 2), "out": out_path}

    if mode == "1x4":
        centers = [20, 60, 100, 140] if (gw, gh) == (160, 90) else [int((i + 0.5) * gw / 4) for i in range(4)]
        bounds = [0] + [(centers[i] + centers[i + 1]) // 2 for i in range(3)] + [gw]
        base_y = 75 if (gw, gh) == (160, 90) else int(round(gh * 0.83))
        strip = Image.new("RGBA", (cell * 4, cell), (0, 0, 0, 0))
        leaks = []
        for i in range(4):
            rgb, lk, _ = sample_slot_virtual_grid(arr, sx, sy, bounds[i], bounds[i + 1], 0, gh)
            leaks.append(lk)
            slot = remove_magenta_and_defringe(rgb)
            ys, xs = np.where(slot[..., 3] > 0)
            if len(ys):
                crop = slot[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
                fh, fw = crop.shape[:2]
                tx = max(0, min(cell - fw, (bounds[i] + int(xs.min())) - centers[i] + cell // 2))
                ty = max(0, min(cell - fh, int(ys.min()) + (foot_y - base_y)))
                strip.paste(Image.fromarray(crop, "RGBA"), (i * cell + tx, ty))
        strip.save(out_path)
        return {"mode": mode, "grid": [gw, gh], "cell": cell, "leak_pct": round(float(np.mean(leaks)), 2), "out": out_path}

    if mode == "2x4":
        # Default studio_64 2x4 (180x135)
        x_bounds = [0, 45, 90, 135, 180]
        y_bounds = [0, 67, 135]
        centers = [23, 68, 113, 158]
        row_base_y = [60, 127]
        strip = Image.new("RGBA", (cell * 8, cell), (0, 0, 0, 0))
        leaks = []
        for f in range(8):
            r, c = f // 4, f % 4
            rgb, lk, _ = sample_slot_virtual_grid(arr, sx, sy, x_bounds[c], x_bounds[c + 1], y_bounds[r], y_bounds[r + 1])
            leaks.append(lk)
            slot = remove_magenta_and_defringe(rgb)
            ys, xs = np.where(slot[..., 3] > 0)
            if len(ys):
                crop = slot[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
                fh, fw = crop.shape[:2]
                tx = max(0, min(cell - fw, (x_bounds[c] + int(xs.min())) - centers[c] + cell // 2))
                ty = max(0, min(cell - fh, (y_bounds[r] + int(ys.min())) - row_base_y[r] + foot_y))
                strip.paste(Image.fromarray(crop, "RGBA"), (f * cell + tx, ty))
        strip.save(out_path)
        return {"mode": mode, "grid": [gw, gh], "cell": cell, "leak_pct": round(float(np.mean(leaks)), 2), "out": out_path}

    raise ValueError(f"Unsupported mode: {mode}")


def main():
    ap = argparse.ArgumentParser(description="Generalized virtual-grid lossless pixel extractor.")
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--mode", required=True, choices=["single", "2x2", "1x4", "2x4", "scene"])
    ap.add_argument("--grid", required=True, help="Virtual grid WxH, e.g. 64x64, 192x192, 160x90, 180x135, 384x216")
    ap.add_argument("--cell", type=int, default=64)
    ap.add_argument("--foot-y", type=int, default=58)
    args = ap.parse_args()
    gw, gh = map(int, args.grid.lower().split("x"))
    res = extract_asset(args.input, args.output, args.mode, gw, gh, cell=args.cell, foot_y=args.foot_y)
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
