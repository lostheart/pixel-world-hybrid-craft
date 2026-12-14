"""
Multi-Category CC0 Procedural Pixel Mannequin Builder (MIT / CC0-1.0)
=====================================================================
Generates 6 clean-room CC0 procedural mannequins extending the 4-tone virtual-grid
mannequin paradigm beyond locomotion humanoids to full game worlds:

  1. building_iso_192/     : 2:1 Isometric Architectural Blockout (192x192 -> 1920x1920)
  2. mount_rider_iso_2x2/  : 2:1 Isometric Quadruped + Seated Rider 4f Trot (2x2 on 192x192)
  3. combat_slash_iso_1x4/ : studio_64 Iso8 SE 4f Combat Slash + Cyan Blade Guide (160x90)
  4. axial_court_384x216/  :
       - ref2_axial_court_hall_384x216.png (Frontal-axial symmetrical throne hall empty blockout)
       - ref2_emperor_seated_S_64.png      (South-facing seated ruler, true ~44px seated height)
       - ref2_civil_official_N_1x4.png     (Straight-North back-view 4f bowing official)

Usage:
  uv run --with pillow --with numpy python3 tools/build_mannequins.py
"""

import os
import sys
import json
import math
from PIL import Image, ImageDraw

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(TOOLS_DIR)
MAN_ROOT = os.path.join(REPO_ROOT, "mannequins")
sys.path.insert(0, TOOLS_DIR)

from pixel_zcanvas import (
    PixelZCanvas,
    STUDIO_64_CFG,
    COL_OUTLINE,
    COL_LEFT,
    COL_MID,
    COL_RIGHT,
    COL_SADDLE,
    COL_WEAPON,
    MAGENTA,
    PID_HEAD,
    PID_CHEST,
    PID_WAIST,
    PID_R_ARM,
    PID_L_ARM,
    PID_R_LEG,
    PID_L_LEG,
    PID_M_BODY,
    PID_M_NECK,
    PID_M_HEAD,
    PID_M_NFL,
    PID_M_NBL,
    PID_M_FFL,
    PID_M_FBL,
    PID_M_TAIL,
    PID_SADDLE,
    PID_WEAPON,
    local_to_world,
    rot_x_local,
    rot_y_local,
    solve_2bone_ik_yz,
    finalize_pixel_art,
)


def build_iso_building_mannequin():
    out_dir = os.path.join(MAN_ROOT, "building_iso_192")
    os.makedirs(out_dir, exist_ok=True)
    W, H = 192, 192
    im = Image.new("RGBA", (W, H), MAGENTA)
    dr = ImageDraw.Draw(im)
    cx = 96

    def iso(u, v, z):
        return (int(round(cx + (u - v) * 2)), int(round(182 - (u + v) - z)))

    top_plat = [iso(0, 0, 12), iso(34, 0, 12), iso(34, 34, 12), iso(0, 34, 12)]
    left_plat = [iso(0, 0, 12), iso(0, 34, 12), iso(0, 34, 0), iso(0, 0, 0)]
    right_plat = [iso(0, 0, 12), iso(34, 0, 12), iso(34, 0, 0), iso(0, 0, 0)]
    dr.polygon(left_plat, fill=COL_MID, outline=COL_OUTLINE)
    dr.polygon(right_plat, fill=COL_LEFT, outline=COL_OUTLINE)
    dr.polygon(top_plat, fill=COL_RIGHT, outline=COL_OUTLINE)

    for st in range(3):
        z_hi, z_lo = 12 - st * 4, max(0, 8 - st * 4)
        v_in, v_out = -2 * st, -2 * (st + 1)
        step_top = [iso(10, v_in, z_hi), iso(24, v_in, z_hi), iso(24, v_out, z_hi), iso(10, v_out, z_hi)]
        step_front = [iso(10, v_out, z_hi), iso(24, v_out, z_hi), iso(24, v_out, z_lo), iso(10, v_out, z_lo)]
        dr.polygon(step_front, fill=COL_LEFT, outline=COL_OUTLINE)
        dr.polygon(step_top, fill=COL_RIGHT, outline=COL_OUTLINE)

    wall_left = [iso(5, 5, 62), iso(5, 29, 62), iso(5, 29, 12), iso(5, 5, 12)]
    wall_front = [iso(5, 5, 62), iso(29, 5, 62), iso(29, 5, 12), iso(5, 5, 12)]
    dr.polygon(wall_left, fill=COL_RIGHT, outline=COL_OUTLINE)
    dr.polygon(wall_front, fill=COL_MID, outline=COL_OUTLINE)

    door = [iso(12, 5, 52), iso(22, 5, 52), iso(22, 5, 12), iso(12, 5, 12)]
    dr.polygon(door, fill=COL_LEFT, outline=COL_OUTLINE)

    eave_front = [iso(1, 1, 58), iso(33, 1, 58), iso(29, 9, 82), iso(5, 9, 82)]
    eave_left = [iso(1, 1, 58), iso(1, 33, 58), iso(9, 29, 82), iso(9, 5, 82)]
    dr.polygon(eave_left, fill=COL_RIGHT, outline=COL_OUTLINE)
    dr.polygon(eave_front, fill=COL_MID, outline=COL_OUTLINE)

    u_wall_l = [iso(8, 8, 98), iso(8, 26, 98), iso(8, 26, 80), iso(8, 8, 80)]
    u_wall_f = [iso(8, 8, 98), iso(26, 8, 98), iso(26, 8, 80), iso(8, 8, 80)]
    dr.polygon(u_wall_l, fill=COL_RIGHT, outline=COL_OUTLINE)
    dr.polygon(u_wall_f, fill=COL_MID, outline=COL_OUTLINE)

    r_front = [iso(4, 4, 96), iso(30, 4, 96), iso(25, 17, 126), iso(9, 17, 126)]
    r_left = [iso(4, 4, 96), iso(4, 30, 96), iso(9, 17, 126)]
    r_back = [iso(4, 30, 96), iso(30, 30, 96), iso(25, 17, 126), iso(9, 17, 126)]
    dr.polygon(r_back, fill=COL_LEFT, outline=COL_OUTLINE)
    dr.polygon(r_left, fill=COL_RIGHT, outline=COL_OUTLINE)
    dr.polygon(r_front, fill=COL_MID, outline=COL_OUTLINE)
    dr.line([iso(9, 17, 126), iso(25, 17, 126)], fill=COL_OUTLINE, width=2)

    im.save(os.path.join(out_dir, "building_iso_192_skeleton.png"))
    card_p = os.path.join(out_dir, "ref2_building_iso_192.png")
    im.convert("RGB").resize((1920, 1920), Image.NEAREST).save(card_p)
    print(f"[OK] {card_p}")


def build_mount_rider_mannequin():
    out_dir = os.path.join(MAN_ROOT, "mount_rider_iso_2x2")
    os.makedirs(out_dir, exist_ok=True)
    frames = []
    yaw_rad = math.radians(45.0)
    for f_idx in range(4):
        cv = PixelZCanvas(96, 84.0, 0.4472)
        ang = 2.0 * math.pi * (f_idx / 4.0)
        bob = 1.6 * math.sin(2.0 * ang)
        s_a = math.cos(ang)
        s_b = -s_a
        lift_a = max(0.0, math.sin(ang)) * 5.0
        lift_b = max(0.0, -math.sin(ang)) * 5.0
        head_nod = 1.4 * math.cos(2.0 * ang)
        body_y = 31.5 + bob

        cv.draw_ellipsoid((0.0, body_y, 7.5), 8.2, 8.6, 10.5, yaw_rad, PID_M_BODY, COL_MID)
        cv.draw_ellipsoid((0.0, body_y - 0.3, -1.0), 8.4, 8.4, 11.5, yaw_rad, PID_M_BODY, COL_MID)
        cv.draw_ellipsoid((0.0, body_y + 0.5, -10.5), 8.2, 8.8, 9.8, yaw_rad, PID_M_BODY, COL_MID)

        cv.draw_capsule((0.0, body_y + 3.5, 13.5), (0.0, body_y + 17.5 + head_nod, 19.5), 6.2, 4.2, yaw_rad, PID_M_NECK, COL_MID, steps=12)
        head_c = (0.0, body_y + 18.8 + head_nod, 23.0)
        muzzle = (0.0, body_y + 13.2 + head_nod, 30.2)
        cv.draw_ellipsoid(head_c, 4.4, 5.0, 5.4, yaw_rad, PID_M_HEAD, COL_MID, z_bias=0.25)
        cv.draw_capsule(head_c, muzzle, 4.0, 2.7, yaw_rad, PID_M_HEAD, COL_MID, z_bias=0.25, steps=10)
        cv.draw_capsule((-2.2, body_y + 22.0 + head_nod, 20.5), (-2.6, body_y + 26.8 + head_nod, 20.0), 1.5, 0.9, yaw_rad, PID_M_HEAD, COL_MID, z_bias=0.3, steps=6)
        cv.draw_capsule((+2.2, body_y + 22.0 + head_nod, 20.5), (+2.6, body_y + 26.8 + head_nod, 20.0), 1.5, 0.9, yaw_rad, PID_M_HEAD, COL_MID, z_bias=0.3, steps=6)

        cv.draw_capsule((0.0, body_y + 3.0, -18.5), (0.0, body_y - 3.5 + 0.8 * s_a, -25.0), 3.0, 3.6, yaw_rad, PID_M_TAIL, COL_LEFT, steps=8)
        cv.draw_capsule((0.0, body_y - 3.5 + 0.8 * s_a, -25.0), (0.0, body_y - 13.5 + 1.5 * s_a, -27.5), 3.5, 1.8, yaw_rad, PID_M_TAIL, COL_LEFT, steps=8)

        def draw_leg(x_side, z_hip, stride_s, lift, is_front, pid, col):
            hip = (x_side, body_y - 3.5, z_hip)
            hoof = (x_side, 3.0 + lift, z_hip + stride_s * 7.4)
            mid_z = 3.2 if is_front else -3.8
            knee = (x_side, 0.5 * (hip[1] + hoof[1]) + (1.2 if is_front else 2.0), 0.5 * (hip[2] + hoof[2]) + mid_z + (2.0 if lift > 1.5 else 0.0))
            cv.draw_capsule(hip, knee, 3.3, 2.5, yaw_rad, pid, col, steps=10)
            cv.draw_capsule(knee, hoof, 2.4, 2.2, yaw_rad, pid, col, steps=10)
            cv.draw_ellipsoid(hoof, 2.4, 2.1, 2.6, yaw_rad, pid, col, z_bias=0.05)

        draw_leg(-5.2, +11.0, s_a, lift_a, True,  PID_M_NFL, COL_RIGHT)
        draw_leg(+5.2, +11.0, s_b, lift_b, True,  PID_M_FFL, COL_LEFT)
        draw_leg(-5.2, -11.5, s_b, lift_b, False, PID_M_NBL, COL_RIGHT)
        draw_leg(+5.2, -11.5, s_a, lift_a, False, PID_M_FBL, COL_LEFT)

        cv.draw_ellipsoid((0.0, body_y + 7.2, -1.5), 8.6, 2.8, 7.2, yaw_rad, PID_SADDLE, COL_SADDLE, z_bias=0.22)

        seat_y = body_y + 9.2 + bob * 0.23
        seat_z = -1.5
        cv.draw_ellipsoid((0.0, seat_y + 4.5, seat_z), 6.2, 4.0, 5.2, yaw_rad, PID_WAIST, COL_MID, z_bias=0.35)
        cv.draw_ellipsoid((0.0, seat_y + 11.5, seat_z + 0.5), 6.8, 6.2, 5.5, yaw_rad, PID_CHEST, COL_RIGHT, z_bias=0.38)
        r_head = (0.0, seat_y + 25.5, seat_z + 1.0)
        cv.draw_ellipsoid(r_head, 8.2, 8.0, 7.8, yaw_rad, PID_HEAD, COL_MID, z_bias=0.65)

        for side, pid, col, zb in [(-1.0, PID_R_LEG, COL_RIGHT, 0.42), (+1.0, PID_L_LEG, COL_LEFT, 0.10)]:
            cv.draw_capsule((side * 5.8, seat_y + 1.5, seat_z + 0.5), (side * 8.2, seat_y - 4.5, seat_z + 5.8), 3.3, 2.8, yaw_rad, pid, col, z_bias=zb, steps=8)
            cv.draw_capsule((side * 8.2, seat_y - 4.5, seat_z + 5.8), (side * 8.4, seat_y - 13.5, seat_z + 2.8), 2.8, 2.4, yaw_rad, pid, col, z_bias=zb + 0.03, steps=8)
        for side, pid, col, zb in [(-1.0, PID_R_ARM, COL_RIGHT, 0.50), (+1.0, PID_L_ARM, COL_LEFT, 0.30)]:
            cv.draw_capsule((side * 6.8, seat_y + 14.0, seat_z + 0.5), (side * 7.5, seat_y + 8.0, seat_z + 4.5), 2.9, 2.4, yaw_rad, pid, col, z_bias=zb, steps=8)
            cv.draw_capsule((side * 7.5, seat_y + 8.0, seat_z + 4.5), (side * 3.5, seat_y + 7.5, seat_z + 10.5), 2.4, 2.3, yaw_rad, pid, col, z_bias=zb + 0.02, steps=8)

        hwx, hwy, hwz = local_to_world(*r_head, yaw_rad)
        hsx, hsy, _ = cv.project(hwx, hwy, hwz)
        hcx, hcy = int(round(hsx - 0.5)), int(round(hsy - 0.5))
        frames.append(finalize_pixel_art(cv, crease_dz=2.4, eye_pts=[(hcx + 1, hcy + 1, 2, 3, PID_HEAD), (hcx + 5, hcy + 0, 2, 3, PID_HEAD)]))

    strip = Image.new("RGBA", (96 * 4, 96), (0, 0, 0, 0))
    grid = Image.new("RGBA", (192, 192), MAGENTA)
    for i, fr in enumerate(frames):
        strip.paste(fr, (i * 96, 0))
        grid.alpha_composite(fr, ((i % 2) * 96, (i // 2) * 96))
    strip.save(os.path.join(out_dir, "mount_rider_SE_4f_skeleton.png"))
    card_p = os.path.join(out_dir, "ref2_mount_rider_SE_2x2.png")
    grid.convert("RGB").resize((1920, 1920), Image.NEAREST).save(card_p)
    print(f"[OK] {card_p}")


def build_combat_slash_mannequin():
    out_dir = os.path.join(MAN_ROOT, "combat_slash_iso_1x4")
    os.makedirs(out_dir, exist_ok=True)
    cfg = STUDIO_64_CFG
    cell = cfg["cell"]
    yaw_rad = math.radians(45.0)
    poses = [
        (-0.5,  2.0, -18.0, -3.5, +4.0,  -25.0, -15.0, 42.0,  22.0, (-0.2,  0.8,  -0.5)),
        (+0.8, -6.0, -28.0, -5.0, +4.5, -148.0, -10.0, 28.0,  38.0, (-0.1,  0.95, -0.2)),
        (-2.2, 15.0, +34.0, +7.5, -6.5,  +72.0, +25.0, 10.0, -35.0, (+0.2, -0.2,  +1.0)),
        (-1.0,  9.0, +20.0, +5.0, -4.5,  +45.0, +18.0, 22.0, -20.0, (+0.3, -0.65, +0.65)),
    ]
    L_rest = max(4.0, cfg["hip_y"] - cfg["ankle_y0"])
    L1, L2 = L_rest * 0.535, L_rest * 0.495

    frames = []
    for bob, lean, twist, rz, lz, ra_p, ra_y, r_elb, la_p, bvec in poses:
        cv = PixelZCanvas(cell, cfg["foot_y"], 0.4472)
        hip_y = cfg["hip_y"] + bob
        piv = (0.0, hip_y, 0.0)

        def xf(pt, tw=True):
            p = rot_y_local(*pt, *piv, twist) if tw else pt
            return rot_x_local(*p, *piv, lean)

        head_c = rot_x_local(0.0, cfg["head_y"] + bob, 0.0, *piv, lean * 0.45)
        cv.draw_ellipsoid(xf((0.0, cfg["chest_y"] + bob, 0.0), False), cfg["chest_rx"], cfg["chest_ry"], cfg["chest_rz"], yaw_rad, PID_CHEST, COL_RIGHT)
        cv.draw_ellipsoid(xf((0.0, cfg["waist_y"] + bob, 0.0), False), cfg["waist_rx"], cfg["waist_ry"], cfg["waist_rz"], yaw_rad, PID_WAIST, COL_MID, z_bias=0.06)
        cv.draw_ellipsoid(head_c, cfg["head_rx"], cfg["head_ry"], cfg["head_rz"], yaw_rad, PID_HEAD, COL_MID, z_bias=0.45)

        for side, lfwd, pid, col in [(-1.0, rz, PID_R_LEG, COL_RIGHT), (+1.0, lz, PID_L_LEG, COL_LEFT)]:
            hip = rot_y_local(side * cfg["hip_x"], hip_y, 0.0, 0.0, hip_y, 0.0, -twist * 0.35)
            knee, ank = solve_2bone_ik_yz(hip, (side * (cfg["hip_x"] + 0.8), cfg["ankle_y0"], lfwd), L1, L2)
            toe = (ank[0], cfg["ankle_y0"] - 0.3, ank[2] + cfg["toe_len"])
            cv.draw_capsule(hip, knee, cfg["leg_ra"], cfg["leg_rb"], yaw_rad, pid, col)
            cv.draw_capsule(knee, ank, cfg["leg_rb"], cfg["ankle_r"], yaw_rad, pid, col)
            cv.draw_capsule(ank, toe, cfg["foot_r"], cfg["foot_r"] * 0.88, yaw_rad, pid, col)

        r_sh = xf((-cfg["sh_x"], cfg["sh_y"] + bob, 0.0), True)
        rp, ry = math.radians(ra_p), math.radians(ra_y)
        ua, fa = cfg["upper_arm"], cfg["fore_arm"]
        r_el = (r_sh[0] - 0.8 + ua * math.sin(ry), r_sh[1] - ua * math.cos(rp), r_sh[2] + ua * math.sin(rp) * math.cos(ry))
        rp2 = rp + math.radians(r_elb)
        r_hand = (r_el[0] + fa * math.sin(ry) * 0.6, r_el[1] - fa * math.cos(rp2), r_el[2] + fa * math.sin(rp2) * math.cos(ry))
        cv.draw_capsule(r_sh, r_el, cfg["arm_ra"], cfg["arm_rb"], yaw_rad, PID_R_ARM, COL_RIGHT, z_bias=0.20)
        cv.draw_capsule(r_el, r_hand, cfg["arm_rb"], cfg["hand_r"], yaw_rad, PID_R_ARM, COL_RIGHT, z_bias=0.24)

        bn = math.sqrt(sum(v * v for v in bvec))
        btip = tuple(r_hand[i] + bvec[i] / bn * 14.0 for i in range(3))
        cv.draw_capsule(r_hand, btip, 1.5, 1.1, yaw_rad, PID_WEAPON, COL_WEAPON, z_bias=0.35, steps=12)

        l_sh = xf((+cfg["sh_x"], cfg["sh_y"] + bob, 0.0), True)
        lp = math.radians(la_p)
        l_el = (l_sh[0] + 1.0, l_sh[1] - ua * math.cos(lp), l_sh[2] + ua * math.sin(lp))
        l_hd = (l_el[0] - 0.4, l_el[1] - fa * math.cos(lp + 0.45), l_el[2] + fa * math.sin(lp + 0.45))
        cv.draw_capsule(l_sh, l_el, cfg["arm_ra"], cfg["arm_rb"], yaw_rad, PID_L_ARM, COL_LEFT, z_bias=0.14)
        cv.draw_capsule(l_el, l_hd, cfg["arm_rb"], cfg["hand_r"], yaw_rad, PID_L_ARM, COL_LEFT, z_bias=0.18)

        hwx, hwy, hwz = local_to_world(*head_c, yaw_rad)
        hsx, hsy, _ = cv.project(hwx, hwy, hwz)
        hcx, hcy = int(round(hsx - 0.5)), int(round(hsy - 0.5))
        frames.append(finalize_pixel_art(cv, crease_dz=2.5, eye_pts=[(hcx + 1, hcy + 1, 2, 3, PID_HEAD), (hcx + 5, hcy + 0, 2, 3, PID_HEAD)]))

    strip = Image.new("RGBA", (cell * 4, cell), (0, 0, 0, 0))
    gw, gh = cfg["nb3_grid"]
    dy_shift = cfg["nb3_base_y"] - int(round(cfg["foot_y"]))
    canvas = Image.new("RGBA", (gw, gh), MAGENTA)
    for k, fr in enumerate(frames):
        strip.paste(fr, (k * cell, 0))
        canvas.alpha_composite(fr, (cfg["nb3_centers"][k] - cell // 2, dy_shift))
    strip.save(os.path.join(out_dir, "combat_slash_SE_4f_skeleton.png"))
    card_p = os.path.join(out_dir, "ref2_combat_slash_SE_1x4.png")
    canvas.convert("RGB").resize((2560, 1440), Image.NEAREST).save(card_p)
    print(f"[OK] {card_p}")


def build_axial_court_mannequins():
    out_dir = os.path.join(MAN_ROOT, "axial_court_384x216")
    os.makedirs(out_dir, exist_ok=True)
    W, H = 384, 216
    cx = W // 2
    C_FLOOR, C_CARPET = (72, 68, 76, 255), (156, 48, 46, 255)
    C_MARBLE, C_MARBLE_SD = (226, 222, 214, 255), (176, 172, 166, 255)
    C_GOLD, C_PILLAR = (232, 194, 86, 255), (168, 52, 44, 255)
    C_EAVE, C_WALL, C_BRONZE = (56, 86, 98, 255), (112, 54, 48, 255), (146, 124, 72, 255)

    im = Image.new("RGBA", (W, H), C_FLOOR)
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, W - 1, 110], fill=C_WALL, outline=COL_OUTLINE)
    for side in (-1, 1):
        for bx in (156, 118):
            x0, x1 = sorted([cx + side * (bx - 16), cx + side * (bx + 16)])
            dr.rectangle([x0, 34, x1, 98], fill=(164, 116, 72, 255), outline=COL_OUTLINE)
    dr.rectangle([cx - 88, 26, cx + 88, 108], fill=(86, 36, 36, 255), outline=COL_OUTLINE)
    dr.rectangle([0, 110, W - 1, H - 1], fill=C_FLOOR)
    for fy in [116, 124, 134, 146, 160, 176, 194, 214]:
        dr.line([(0, fy), (W - 1, fy)], fill=(92, 86, 94, 255))
    for k in range(-9, 10):
        dr.line([(cx + int(round(k * 16.5)), 110), (cx + k * 28, H - 1)], fill=(92, 86, 94, 255))

    dr.polygon([(cx - 30, 124), (cx + 30, 124), (cx + 46, H - 1), (cx - 46, H - 1)], fill=C_CARPET, outline=COL_OUTLINE)
    dr.line([(cx - 26, 124), (cx - 40, H - 1)], fill=C_GOLD, width=2)
    dr.line([(cx + 26, 124), (cx + 40, H - 1)], fill=C_GOLD, width=2)

    for hw_t, hw_b, yt, ym, yb in [(94, 102, 102, 114, 123), (78, 84, 92, 102, 109), (60, 64, 80, 90, 97)]:
        dr.polygon([(cx - hw_t, yt), (cx + hw_t, yt), (cx + hw_b, ym), (cx - hw_b, ym)], fill=C_MARBLE, outline=COL_OUTLINE)
        dr.rectangle([cx - hw_b, ym, cx + hw_b, yb], fill=C_MARBLE_SD, outline=COL_OUTLINE)

    for side in (-1, 1):
        for px in (36, 56, 78, 98):
            y_b = 90 if px <= 60 else (102 if px <= 82 else 114)
            dr.rectangle([cx + side * px - 2, y_b - 11, cx + side * px + 2, y_b], fill=C_MARBLE, outline=COL_OUTLINE)

    dr.polygon([(cx - 13, 90), (cx + 13, 90), (cx + 18, 126), (cx - 18, 126)], fill=C_GOLD, outline=COL_OUTLINE)
    for side in (-1, 1):
        xit, xot = sorted([cx + side * 14, cx + side * 32])
        xib, xob = sorted([cx + side * 19, cx + side * 40])
        dr.polygon([(xit, 90), (xot, 90), (xob, 126), (xib, 126)], fill=C_MARBLE, outline=COL_OUTLINE)
        for sy in (96, 102, 108, 114, 120):
            t = (sy - 90) / 36.0
            dr.line([(int(round(xit + (xib - xit) * t)), sy), (int(round(xot + (xob - xot) * t)), sy)], fill=C_MARBLE_SD)

    for dx0, dx1, top_y in [(-54, -40, 40), (-40, -26, 36), (-26, -12, 32), (-12, 12, 27), (12, 26, 32), (26, 40, 36), (40, 54, 40)]:
        dr.rectangle([cx + dx0, top_y, cx + dx1, 84], fill=C_GOLD, outline=COL_OUTLINE)
    dr.rectangle([cx - 20, 42, cx + 20, 76], fill=(214, 152, 46, 255), outline=COL_OUTLINE)
    dr.rectangle([cx - 24, 72, cx + 24, 84], fill=C_GOLD, outline=COL_OUTLINE)
    dr.rectangle([cx - 26, 62, cx - 20, 82], fill=(246, 212, 104, 255), outline=COL_OUTLINE)
    dr.rectangle([cx + 20, 62, cx + 26, 82], fill=(246, 212, 104, 255), outline=COL_OUTLINE)
    dr.rectangle([cx - 15, 84, cx + 15, 89], fill=(168, 46, 42, 255), outline=COL_OUTLINE)

    for side in (-1, 1):
        crx, inx = cx + side * 78, cx + side * 56
        dr.rectangle([crx - 4, 84, crx + 4, 96], fill=C_BRONZE, outline=COL_OUTLINE)
        dr.ellipse([crx - 5, 72, crx + 5, 84], fill=C_GOLD, outline=COL_OUTLINE)
        dr.rectangle([crx - 2, 62, crx + 2, 74], fill=C_GOLD, outline=COL_OUTLINE)
        dr.ellipse([inx - 8, 114, inx + 8, 126], fill=C_BRONZE, outline=COL_OUTLINE)
        dr.rectangle([inx - 6, 124, inx + 6, 130], fill=C_MARBLE_SD, outline=COL_OUTLINE)

    for px, r, base_y in [(cx - 98, 9, 124), (cx + 98, 9, 124), (cx - 166, 11, 148), (cx + 166, 11, 148)]:
        dr.rectangle([px - r - 4, base_y - 7, px + r + 4, base_y + 3], fill=C_MARBLE, outline=COL_OUTLINE)
        dr.rectangle([px - r, 22, px + r, base_y - 6], fill=C_PILLAR, outline=COL_OUTLINE)
        for gy in range(34, base_y - 16, 16):
            dr.line([(px - r + 2, gy), (px + r - 2, gy + 6)], fill=C_GOLD, width=2)

    dr.rectangle([0, 0, W - 1, 24], fill=C_EAVE, outline=COL_OUTLINE)
    dr.rectangle([0, 20, W - 1, 25], fill=C_GOLD, outline=COL_OUTLINE)
    dr.rectangle([cx - 32, 6, cx + 32, 26], fill=(32, 44, 88, 255), outline=C_GOLD, width=2)
    for side in (-1, 1):
        lx = cx + side * 66
        dr.line([(lx, 24), (lx, 32)], fill=COL_OUTLINE)
        dr.ellipse([lx - 6, 30, lx + 6, 44], fill=(238, 92, 54, 255), outline=COL_OUTLINE)

    im.save(os.path.join(out_dir, "axial_court_hall_384x216_skeleton.png"))
    hall_card = os.path.join(out_dir, "ref2_axial_court_hall_384x216.png")
    im.convert("RGB").resize((1920, 1080), Image.NEAREST).save(hall_card)
    print(f"[OK] {hall_card}")

    # Seated Ruler S (true ~44px seated height)
    cv = PixelZCanvas(64, 58.0, 0.50)
    seat_y = 13.0
    cv.draw_ellipsoid((0.0, seat_y + 3.5, 0.0), 7.2, 4.0, 5.6, 0.0, PID_WAIST, COL_MID, z_bias=0.1)
    cv.draw_ellipsoid((0.0, seat_y + 10.5, 0.0), 7.4, 6.0, 5.6, 0.0, PID_CHEST, COL_RIGHT, z_bias=0.15)
    hc = (0.0, seat_y + 23.8, 0.5)
    cv.draw_ellipsoid(hc, 8.2, 7.8, 7.8, 0.0, PID_HEAD, COL_MID, z_bias=0.45)
    for side, pid, col in [(-1.0, PID_R_LEG, COL_RIGHT), (+1.0, PID_L_LEG, COL_LEFT)]:
        cv.draw_capsule((side * 4.5, seat_y + 1.0, 0.5), (side * 5.2, seat_y - 0.5, 7.5), 3.5, 3.0, 0.0, pid, col, steps=8)
        cv.draw_capsule((side * 5.2, seat_y - 0.5, 7.5), (side * 4.8, seat_y - 8.5, 8.5), 2.9, 2.5, 0.0, pid, col, steps=8)
    for side, pid, col in [(-1.0, PID_R_ARM, COL_RIGHT), (+1.0, PID_L_ARM, COL_LEFT)]:
        cv.draw_capsule((side * 7.4, seat_y + 13.0, 0.0), (side * 9.4, seat_y + 6.5, 2.5), 3.0, 2.5, 0.0, pid, col, z_bias=0.25, steps=8)
        cv.draw_capsule((side * 9.4, seat_y + 6.5, 2.5), (side * 8.4, seat_y + 5.8, 8.0), 2.5, 2.4, 0.0, pid, col, z_bias=0.28, steps=8)
    hsx, hsy, _ = cv.project(*local_to_world(*hc, 0.0))
    hcx, hcy = int(round(hsx - 0.5)), int(round(hsy - 0.5))
    emp_im = finalize_pixel_art(cv, crease_dz=2.4, eye_pts=[(hcx - 3, hcy + 1, 2, 3, PID_HEAD), (hcx + 2, hcy + 1, 2, 3, PID_HEAD)])
    emp_bg = Image.new("RGBA", (64, 64), MAGENTA)
    emp_bg.alpha_composite(emp_im)
    emp_card = os.path.join(out_dir, "ref2_emperor_seated_S_64.png")
    emp_bg.convert("RGB").resize((1024, 1024), Image.NEAREST).save(emp_card)
    print(f"[OK] {emp_card}")

    # Back-view Straight-North Bowing Official (1x4 on 160x90)
    cfg = STUDIO_64_CFG
    cell = cfg["cell"]
    yaw_rad = math.radians(180.0)
    L_rest = max(4.0, cfg["hip_y"] - cfg["ankle_y0"])
    L1, L2 = L_rest * 0.535, L_rest * 0.495
    n_frames = []
    for bob, lean in [(0.0, 0.0), (-1.2, 16.0), (-2.6, 28.0), (-1.0, 12.0)]:
        cv2 = PixelZCanvas(cell, cfg["foot_y"], 0.50)
        hip_y = cfg["hip_y"] + bob
        piv = (0.0, hip_y, 0.0)
        xf = lambda pt: rot_x_local(*pt, *piv, lean)
        cv2.draw_ellipsoid(xf((0.0, cfg["chest_y"] + bob, 0.0)), cfg["chest_rx"], cfg["chest_ry"], cfg["chest_rz"], yaw_rad, PID_CHEST, COL_RIGHT)
        cv2.draw_ellipsoid(xf((0.0, cfg["waist_y"] + bob, 0.0)), cfg["waist_rx"], cfg["waist_ry"], cfg["waist_rz"], yaw_rad, PID_WAIST, COL_MID, z_bias=0.06)
        cv2.draw_ellipsoid(xf((0.0, cfg["head_y"] + bob, 0.0)), cfg["head_rx"], cfg["head_ry"], cfg["head_rz"], yaw_rad, PID_HEAD, COL_MID, z_bias=0.45)
        for side, pid, col in [(-1.0, PID_R_LEG, COL_RIGHT), (+1.0, PID_L_LEG, COL_LEFT)]:
            hip = (side * cfg["hip_x"], hip_y, 0.0)
            knee, ank = solve_2bone_ik_yz(hip, (side * (cfg["hip_x"] + 0.3), cfg["ankle_y0"], 0.0), L1, L2)
            toe = (ank[0], cfg["ankle_y0"] - 0.3, ank[2] + cfg["toe_len"])
            cv2.draw_capsule(hip, knee, cfg["leg_ra"], cfg["leg_rb"], yaw_rad, pid, col)
            cv2.draw_capsule(knee, ank, cfg["leg_rb"], cfg["ankle_r"], yaw_rad, pid, col)
            cv2.draw_capsule(ank, toe, cfg["foot_r"], cfg["foot_r"] * 0.88, yaw_rad, pid, col)
        for side, pid, col in [(-1.0, PID_R_ARM, COL_RIGHT), (+1.0, PID_L_ARM, COL_LEFT)]:
            sh = xf((side * cfg["sh_x"], cfg["sh_y"] + bob, 0.0))
            el = xf((side * (cfg["sh_x"] + 1.8), cfg["sh_y"] - 5.2 + bob, 4.5))
            hd = xf((side * 2.5, cfg["chest_y"] + 0.5 + bob, 10.0))
            cv2.draw_capsule(sh, el, cfg["arm_ra"], cfg["arm_rb"], yaw_rad, pid, col, z_bias=0.18)
            cv2.draw_capsule(el, hd, cfg["arm_rb"], cfg["hand_r"], yaw_rad, pid, col, z_bias=0.14)
        n_frames.append(finalize_pixel_art(cv2, crease_dz=2.5, eye_pts=None))

    gw, gh = cfg["nb3_grid"]
    dy_shift = cfg["nb3_base_y"] - int(round(cfg["foot_y"]))
    ncanvas = Image.new("RGBA", (gw, gh), MAGENTA)
    for k, fr in enumerate(n_frames):
        ncanvas.alpha_composite(fr, (cfg["nb3_centers"][k] - cell // 2, dy_shift))
    off_card = os.path.join(out_dir, "ref2_civil_official_N_1x4.png")
    ncanvas.convert("RGB").resize((2560, 1440), Image.NEAREST).save(off_card)
    print(f"[OK] {off_card}")


def write_catalog():
    catalog = {
        "version": "1.0",
        "license": "CC0-1.0 Clean-Room Original",
        "baseCharacterScale": "studio_64 (64x64 cell, 54-59px tall)",
        "mannequins": [
            {
                "id": "building_iso_192",
                "category": "building",
                "perspective": "iso2to1",
                "virtualGrid": [192, 192],
                "aspect": "1:1",
                "card": "mannequins/building_iso_192/ref2_building_iso_192.png",
                "notes": "Locks 2:1 isometric terrace footprint, front SE stairs, and 1:1 studio_64 doorway height.",
            },
            {
                "id": "mount_rider_iso_2x2",
                "category": "mount_rider",
                "perspective": "iso2to1_SE",
                "frames": 4,
                "cell": [96, 96],
                "virtualGrid": [192, 192],
                "aspect": "1:1",
                "card": "mannequins/mount_rider_iso_2x2/ref2_mount_rider_SE_2x2.png",
                "notes": "Cross-species quadruped diagonal trot + seated studio_64 rider (horses, stags, etc.).",
            },
            {
                "id": "combat_slash_iso_1x4",
                "category": "combat_action",
                "perspective": "iso2to1_SE",
                "frames": 4,
                "cell": [64, 64],
                "virtualGrid": [160, 90],
                "aspect": "16:9",
                "card": "mannequins/combat_slash_iso_1x4/ref2_combat_slash_SE_1x4.png",
                "notes": "2-Bone IK lunge slash with chroma-safe cyan weapon orientation guide bar.",
            },
            {
                "id": "axial_court_hall_384x216",
                "category": "interior_hall",
                "perspective": "frontal_axial",
                "virtualGrid": [384, 216],
                "aspect": "16:9",
                "card": "mannequins/axial_court_384x216/ref2_axial_court_hall_384x216.png",
                "notes": "Strict axial-symmetry empty imperial throne hall (3-tier dais, 7-panel screen, empty throne, 4 dragon pillars).",
            },
            {
                "id": "emperor_seated_S_64",
                "category": "seated_character",
                "perspective": "frontal_S",
                "cell": [64, 64],
                "virtualGrid": [64, 64],
                "aspect": "1:1",
                "card": "mannequins/axial_court_384x216/ref2_emperor_seated_S_64.png",
                "notes": "Standalone South-facing seated ruler (~44px true seated height) with zero chair baked in.",
            },
            {
                "id": "civil_official_N_1x4",
                "category": "court_action",
                "perspective": "frontal_N",
                "frames": 4,
                "cell": [64, 64],
                "virtualGrid": [160, 90],
                "aspect": "16:9",
                "card": "mannequins/axial_court_384x216/ref2_civil_official_N_1x4.png",
                "notes": "Straight-North pure back-view 4-frame respectful bow designed for Palette-Swap-First HSV rank multiplication.",
            },
        ],
    }
    with open(os.path.join(MAN_ROOT, "MANNEQUIN_CATALOG.json"), "w", encoding="utf-8") as f:
        json.dump(catalog, f, indent=2, ensure_ascii=False)
    print("[OK] Updated mannequins/MANNEQUIN_CATALOG.json")


if __name__ == "__main__":
    build_iso_building_mannequin()
    build_mount_rider_mannequin()
    build_combat_slash_mannequin()
    build_axial_court_mannequins()
    write_catalog()
