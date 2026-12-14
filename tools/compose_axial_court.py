"""
Reproducible Hybrid Imperial Morning Court Scene Compositor (MIT)
=================================================================
Demonstrates the complete Hybrid Pixel Pipeline end-to-end in ONE command:
  - Supports `--mode previs` (Whitebox Previs Gate with CC0 axial hall blockout)
    and `--mode final` (renders the full 16-person animated scene from the bundled
    samples/court_assets/ or your own extracted assets!)
  - Performs zero-API Tang 4-Rank HSV robe multiplication + general cloak variants
  - Renders 8-frame procedural rising incense smoke VFX, pulsing lantern aura,
    pixel memorial speech bubble, crisp gilded plaque calligraphy, and strict Y-Sort!

Usage:
  uv run --with pillow --with numpy python3 tools/compose_axial_court.py --mode final --out-dir out/court
  uv run --with pillow --with numpy python3 tools/compose_axial_court.py --mode previs --out-dir out/previs
"""

import os
import sys
import math
import argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(TOOLS_DIR)
sys.path.insert(0, TOOLS_DIR)

from palette_swap import swap_hue_range

INK = (42, 31, 45, 255)


def load_font(size):
    for p in (
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "/System/Library/Fonts/PingFang.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    ):
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def zoom_nn(im, scale):
    return im.resize((im.width * scale, im.height * scale), Image.NEAREST)


def draw_rising_incense_smoke(im, cx, cy, anim_f):
    dr = ImageDraw.Draw(im)
    phase = anim_f / 8.0 * 2.0 * math.pi
    for k in range(8):
        t = (k + (anim_f % 8) * 0.25) % 8.0
        sy = int(round(cy - t * 4.0))
        sx = int(round(cx + math.sin(phase + k * 0.9) * (1.5 + t * 0.4)))
        alpha = max(30, int(190 - t * 21))
        rad = 2 if t < 4.0 else 3
        dr.ellipse([sx - rad, sy - rad + 1, sx + rad, sy + rad - 1], fill=(246, 240, 222, alpha))


def draw_lantern_glow(im, lx, ly, anim_f):
    glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    gdr = ImageDraw.Draw(glow)
    r = 14 if anim_f % 2 == 0 else 16
    a = 38 if anim_f % 2 == 0 else 48
    gdr.ellipse([lx - r, ly - r, lx + r, ly + r], fill=(255, 194, 82, a))
    gdr.ellipse([lx - 8, ly - 8, lx + 8, ly + 8], fill=(255, 224, 132, a + 18))
    return Image.alpha_composite(im, glow)


def draw_speech_bubble(im, bx, by, anim_f):
    dr = ImageDraw.Draw(im)
    y0 = by + (-1 if (anim_f % 4) in (1, 2) else 0)
    dr.rounded_rectangle([bx, y0, bx + 42, y0 + 18], radius=3, fill=(252, 246, 232, 245), outline=INK, width=1)
    dr.polygon([(bx + 14, y0 + 18), (bx + 20, y0 + 18), (bx + 16, y0 + 23)], fill=(252, 246, 232, 245), outline=INK)
    dr.line([(bx + 15, y0 + 18), (bx + 19, y0 + 18)], fill=(252, 246, 232, 245))
    dr.rectangle([bx + 5, y0 + 4, bx + 15, y0 + 14], fill=(238, 192, 76, 255), outline=INK)
    dr.line([(bx + 7, y0 + 7), (bx + 13, y0 + 7)], fill=(154, 48, 38, 255))
    dr.line([(bx + 7, y0 + 10), (bx + 12, y0 + 10)], fill=(154, 48, 38, 255))
    n_dots = (anim_f // 2) % 3 + 1
    for d in range(3):
        col = (168, 46, 38, 255) if d < n_dots else (196, 186, 170, 255)
        dr.rectangle([bx + 21 + d * 6, y0 + 8, bx + 23 + d * 6, y0 + 10], fill=col)


def compose(mode="final", assets_dir=None, out_dir=None, plaque_text="太 极 殿"):
    assets_dir = assets_dir or os.path.join(REPO_ROOT, "samples", "court_assets")
    out_dir = out_dir or os.path.join(REPO_ROOT, "out_court")
    man_dir = os.path.join(REPO_ROOT, "mannequins", "axial_court_384x216")
    os.makedirs(out_dir, exist_ok=True)

    W, H = 384, 216
    cx = W // 2
    is_final = (mode == "final")

    if is_final:
        hall_bg = Image.open(os.path.join(assets_dir, "axial_court_hall_384x216.png")).convert("RGBA")
        emp_im = Image.open(os.path.join(assets_dir, "emperor_seated_S_64.png")).convert("RGBA")
    else:
        hall_bg = Image.open(os.path.join(man_dir, "axial_court_hall_384x216_skeleton.png")).convert("RGBA")
        emp_card = Image.open(os.path.join(man_dir, "ref2_emperor_seated_S_64.png")).convert("RGB").resize((64, 64), Image.NEAREST)
        arr = np.array(emp_card)
        rgba = np.zeros((64, 64, 4), dtype=np.uint8)
        rgba[..., :3] = arr
        rgba[..., 3] = np.where((arr[..., 0] > 200) & (arr[..., 1] < 50) & (arr[..., 2] > 200), 0, 255)
        emp_im = Image.fromarray(rgba, "RGBA")

    off_blue = Image.open(os.path.join(assets_dir, "civil_official_blue_N_4f.png")).convert("RGBA")
    off_purple = swap_hue_range(off_blue, [(0.52, 0.70)], 0.77, 0.88, 0.82)
    off_crimson = swap_hue_range(off_blue, [(0.52, 0.70)], 0.015, 1.18, 0.98)
    off_green = swap_hue_range(off_blue, [(0.52, 0.70)], 0.41, 0.92, 0.88)

    tang_8dir = Image.open(os.path.join(assets_dir, "tang_mingguang_iso8_walk_8dir.png")).convert("RGBA")
    gen_n_red = tang_8dir.crop((0, 4 * 64, 64, 5 * 64))
    gen_n_amber = swap_hue_range(gen_n_red, [(0.0, 0.05), (0.94, 1.0)], 0.085, 0.95, 0.95, 0.50, 0.28)
    gen_n_teal = swap_hue_range(gen_n_red, [(0.0, 0.05), (0.94, 1.0)], 0.51, 0.88, 0.88, 0.50, 0.28)
    guard_s_gold = swap_hue_range(tang_8dir.crop((0, 0, 64, 64)), [(0.0, 0.05), (0.94, 1.0)], 0.08, 0.92, 0.94, 0.50, 0.28)

    bow_seq = [0, 0, 1, 2, 2, 2, 3, 0]
    gif_frames = []

    for anim_f in range(8):
        frame = hall_bg.copy()
        frame = draw_lantern_glow(frame, cx - 66, 37, anim_f)
        frame = draw_lantern_glow(frame, cx + 66, 37, anim_f)

        draw_q = []
        draw_q.append((88, lambda im=frame: (
            ImageDraw.Draw(im).ellipse([cx - 12, 81, cx + 12, 88], fill=(64, 26, 18, 130)),
            im.alpha_composite(emp_im, (cx - 32, 30)),
        )))

        for side in (-1, 1):
            gx, gy = cx + side * 98, 138
            draw_q.append((gy, lambda im=frame, x=gx, y=gy: (
                ImageDraw.Draw(im).ellipse([x - 10, y - 3, x + 10, y + 4], fill=(24, 20, 28, 150)),
                im.alpha_composite(guard_s_gold, (x - 32, y - 57)),
            )))
            ix = cx + side * 56
            draw_q.append((126, lambda im=frame, x=ix, f=(anim_f + (0 if side < 0 else 2)) % 8: draw_rising_incense_smoke(im, x, 106, f)))

        pm_y, pm_f = 186, bow_seq[anim_f]
        draw_q.append((pm_y, lambda im=frame, y=pm_y, bf=pm_f, af=anim_f: (
            ImageDraw.Draw(im).ellipse([cx - 10, y - 3, cx + 10, y + 4], fill=(64, 16, 18, 165)),
            im.alpha_composite(off_purple.crop((bf * 64, 0, (bf + 1) * 64, 64)), (cx - 32, y - 57)),
            draw_speech_bubble(im, cx + 12, y - 74, af),
        )))

        # Historical "East Civil (Emperor's Left = Screen Right), West Military (Emperor's Right = Screen Left)"
        east_civil = [
            (cx + 68, 166, off_crimson, 0), (cx + 108, 166, off_crimson, 1),
            (cx + 72, 190, off_green,   1), (cx + 114, 190, off_green,   0),
            (cx + 76, 212, off_blue,    0), (cx + 120, 212, off_blue,    1),
        ]
        for ex, ey, sh, ph in east_civil:
            sf = 1 if (anim_f in (4, 5) and ph == 0) else 0
            draw_q.append((ey, lambda im=frame, x=ex, y=ey, s=sh, f=sf: (
                ImageDraw.Draw(im).ellipse([x - 10, y - 3, x + 10, y + 4], fill=(24, 20, 28, 145)),
                im.alpha_composite(s.crop((f * 64, 0, (f + 1) * 64, 64)), (x - 32, y - 57)),
            )))

        west_mil = [
            (cx - 68, 166, gen_n_red),   (cx - 108, 166, gen_n_amber),
            (cx - 72, 190, gen_n_amber), (cx - 114, 190, gen_n_teal),
            (cx - 76, 212, gen_n_teal),  (cx - 120, 212, gen_n_red),
        ]
        for wx, wy, sp in west_mil:
            by = 1 if (anim_f in (2, 3, 6, 7)) else 0
            draw_q.append((wy, lambda im=frame, x=wx, y=wy, s=sp, dy=by: (
                ImageDraw.Draw(im).ellipse([x - 10, y - 3, x + 10, y + 4], fill=(24, 20, 28, 145)),
                im.alpha_composite(s, (x - 32, y - 57 + dy)),
            )))

        draw_q.sort(key=lambda it: it[0])
        for _, fn in draw_q:
            fn()

        vp = zoom_nn(frame, 3)
        if is_final and plaque_text:
            vdr = ImageDraw.Draw(vp)
            f_plq = load_font(30)
            tb = vdr.textbbox((0, 0), plaque_text, font=f_plq)
            tw, th = tb[2] - tb[0], tb[3] - tb[1]
            px0 = (vp.width - tw) // 2 + 4
            py0 = 28 + (42 - th) // 2 - tb[1] - 2
            vdr.text((px0 + 2, py0 + 2), plaque_text, fill=(116, 78, 18, 255), font=f_plq)
            vdr.text((px0, py0), plaque_text, fill=(252, 220, 114, 255), font=f_plq)
        gif_frames.append(vp)

    out_png = os.path.join(out_dir, f"axial_court_{mode}.png")
    out_gif = os.path.join(out_dir, f"axial_court_{mode}.gif")
    gif_frames[3].save(out_png)
    p_frames = [f.convert("P", palette=Image.ADAPTIVE) for f in gif_frames]
    p_frames[0].save(out_gif, save_all=True, append_images=p_frames[1:], duration=165, loop=0)
    print(f"[OK] {out_png}")
    print(f"[OK] {out_gif}")


def main():
    ap = argparse.ArgumentParser(description="Reproducible Hybrid Imperial Morning Court Compositor.")
    ap.add_argument("--mode", default="final", choices=["previs", "final"])
    ap.add_argument("--assets-dir", default=None)
    ap.add_argument("--out-dir", default=None)
    ap.add_argument("--plaque", default="太 极 殿")
    args = ap.parse_args()
    compose(args.mode, args.assets_dir, args.out_dir, args.plaque)


if __name__ == "__main__":
    main()
