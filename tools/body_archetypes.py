"""
Canonical 7-Tier Body Archetypes & 1:1 Proportion Verifier (MIT)
================================================================
Self-contained parametric 3D Z-buffer mannequin builder encoding a unified,
production-validated 7-tier character proportion standard for 2:1 isometric
pixel-art worlds (`studio_64` baseline, 1m ≈ 32px):

  - Locked 2:1 isometric projection pitch: PITCH_SIN_ISO = 0.4472 (sin 26.565°)
  - Locked adult skull diameter band: 17-20px outlined across the 4 adult tiers
    (ADULT_SLIM / ADULT_STD / ELDER / TALL_BURLY keep head_scale in [0.98, 1.02])
  - Upward anatomical placement: head_y = chest_top + head_ry + neck_gap
    (forbids naive `head_y * scale_y` scaling that clips or floats the head)
  - Shared seating datum: SEAT_TOP_Z = 13.0, TABLE_TOP_Z = 22.0,
    STANDARD_FOOT_Y = 57.5 (64x64), BOSS_FOOT_Y = 65.5 (72x72)
  - Zero skull shrinkage in crouch pose

Usage:
  uv run --with pillow --with numpy python3 tools/body_archetypes.py
  uv run --with pillow --with numpy python3 tools/body_archetypes.py --previs-out out_lineup.png
"""

from __future__ import annotations

import os
import sys
import math
import argparse
from typing import Dict, Any, Tuple
import numpy as np
from PIL import Image, ImageDraw, ImageFont

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)

from pixel_zcanvas import (
    PixelZCanvas,
    STUDIO_64_CFG,
    COL_LEFT,
    COL_MID,
    COL_RIGHT,
    PID_HEAD,
    PID_CHEST,
    PID_WAIST,
    PID_R_ARM,
    PID_L_ARM,
    PID_R_LEG,
    PID_L_LEG,
    local_to_world,
    rot_x_local,
    solve_2bone_ik_yz,
    finalize_pixel_art,
)

# Locked global 1:1 world-scale & 2:1 isometric projection constants
PX_PER_METER: float = 32.0
PITCH_SIN_ISO: float = 0.4472
SEAT_TOP_Z: float = 13.0
TABLE_TOP_Z: float = 22.0
STANDARD_FOOT_Y: float = 57.5
BOSS_FOOT_Y: float = 65.5
ADULT_HEAD_W_BAND: Tuple[int, int] = (17, 20)

# Canonical 7-tier body archetype registry
CANONICAL_BODY_ARCHETYPES: Dict[str, Dict[str, Any]] = {
    "CHILD": {
        "label": "Child",
        "cell": 64,
        "foot_y": 57.5,
        "scale_y": 0.68,
        "head_scale": 0.84,
        "chest_w": 0.72,
        "limb_scale": 0.76,
        "torso_lean_deg": 3.0,
        "neck_gap": 0.5,
        "target_stand_h": (38, 42),
        "target_head_w": (14, 17),
        "target_sit_h": (31, 36),
        "target_crouch_h": (33, 37),
        "hip_y_seated": 11.8,
        "head_fwd_z": 0.0,
    },
    "YOUTH_PETITE": {
        "label": "Youth / Petite",
        "cell": 64,
        "foot_y": 57.5,
        "scale_y": 0.88,
        "head_scale": 0.94,
        "chest_w": 0.84,
        "limb_scale": 0.86,
        "torso_lean_deg": 3.0,
        "neck_gap": 0.5,
        "target_stand_h": (48, 52),
        "target_head_w": (16, 19),
        "target_sit_h": (40, 45),
        "target_crouch_h": (37, 42),
        "hip_y_seated": 12.2,
        "head_fwd_z": 0.0,
    },
    "ADULT_SLIM": {
        "label": "Adult Slim (Anchor)",
        "cell": 64,
        "foot_y": 57.5,
        "scale_y": 1.03,
        "head_scale": 0.98,
        "chest_w": 0.92,
        "limb_scale": 0.94,
        "torso_lean_deg": 3.5,
        "neck_gap": 0.6,
        "target_stand_h": (52, 56),
        "target_head_w": (17, 20),
        "target_sit_h": (44, 49),
        "target_crouch_h": (40, 45),
        "hip_y_seated": 12.2,
        "head_fwd_z": 0.0,
    },
    "ADULT_STD": {
        "label": "Adult Standard",
        "cell": 64,
        "foot_y": 57.5,
        "scale_y": 1.08,
        "head_scale": 1.00,
        "chest_w": 1.02,
        "limb_scale": 1.00,
        "torso_lean_deg": 3.5,
        "neck_gap": 0.6,
        "target_stand_h": (54, 58),
        "target_head_w": (17, 20),
        "target_sit_h": (45, 50),
        "target_crouch_h": (42, 47),
        "hip_y_seated": 12.2,
        "head_fwd_z": 0.0,
    },
    "ELDER": {
        "label": "Elder (Stooped)",
        "cell": 64,
        "foot_y": 57.5,
        "scale_y": 1.00,
        "head_scale": 0.98,
        "chest_w": 0.94,
        "limb_scale": 0.92,
        "torso_lean_deg": 11.5,
        "neck_gap": 0.6,
        "target_stand_h": (50, 54),
        "target_head_w": (17, 20),
        "target_sit_h": (42, 47),
        "target_crouch_h": (37, 42),
        "hip_y_seated": 12.2,
        "head_fwd_z": 1.8,
    },
    "TALL_BURLY": {
        "label": "Tall / Burly",
        "cell": 64,
        "foot_y": 57.5,
        "scale_y": 1.15,
        "head_scale": 1.02,
        "chest_w": 1.20,
        "limb_scale": 1.14,
        "torso_lean_deg": 4.5,
        "neck_gap": 0.6,
        "target_stand_h": (57, 61),
        "target_head_w": (18, 21),
        "target_sit_h": (48, 53),
        "target_crouch_h": (44, 49),
        "hip_y_seated": 12.2,
        "head_fwd_z": 0.2,
    },
    "BOSS_TOWERING": {
        "label": "Towering Boss",
        "cell": 72,
        "foot_y": 65.5,
        "scale_y": 1.32,
        "head_scale": 1.06,
        "chest_w": 1.36,
        "limb_scale": 1.28,
        "torso_lean_deg": 5.0,
        "neck_gap": 0.7,
        "target_stand_h": (63, 68),
        "target_head_w": (19, 23),
        "target_sit_h": (53, 59),
        "target_crouch_h": (49, 55),
        "hip_y_seated": 12.5,
        "head_fwd_z": 0.4,
    },
}

ARCHETYPE_ORDER: Tuple[str, ...] = (
    "CHILD",
    "YOUTH_PETITE",
    "ADULT_SLIM",
    "ADULT_STD",
    "ELDER",
    "TALL_BURLY",
    "BOSS_TOWERING",
)


def _compute_eye_pts(cv: PixelZCanvas, head_c: Tuple[float, float, float], yaw_deg: float, yaw_rad: float):
    hwx, hwy, hwz = local_to_world(*head_c, yaw_rad)
    hsx, hsy, _ = cv.project(hwx, hwy, hwz)
    hcx, hcy = int(round(hsx - 0.5)), int(round(hsy - 0.5))
    y_norm = yaw_deg % 360.0
    if y_norm < 22.5 or y_norm >= 337.5:
        return [(hcx - 4, hcy + 1, 2, 3, PID_HEAD), (hcx + 2, hcy + 1, 2, 3, PID_HEAD)]
    if 22.5 <= y_norm < 67.5:
        return [(hcx + 1, hcy + 1, 2, 3, PID_HEAD), (hcx + 5, hcy + 0, 2, 3, PID_HEAD)]
    if 67.5 <= y_norm < 112.5:
        return [(hcx + 4, hcy + 0, 2, 3, PID_HEAD)]
    return []


def render_archetype_mannequin(
    archetype_key: str,
    yaw_deg: float = 0.0,
    pose: str = "stand",
    pitch_sin: float = PITCH_SIN_ISO,
    outline_plum: bool = False,
) -> Image.Image:
    """
    Renders a clean-room CC0 3D Z-buffer mannequin for the requested archetype.

    Args:
        archetype_key: One of ARCHETYPE_ORDER.
        yaw_deg: 0.0=S, 45.0=SE, 90.0=E, 135.0=NE, 180.0=N.
        pose: "stand", "seated" (calibrated to SEAT_TOP_Z=13.0, zero chair baked in),
              or "crouch" (zero skull shrinkage).
        pitch_sin: Locked 2:1 isometric pitch sin (default PITCH_SIN_ISO=0.4472).
        outline_plum: If True, remaps #121216 outline to soft project outline #2A1F2D.
    """
    if archetype_key not in CANONICAL_BODY_ARCHETYPES:
        raise ValueError(f"Unknown archetype_key: {archetype_key}")
    if pose not in ("stand", "seated", "crouch"):
        raise ValueError(f"Unsupported pose: {pose}")

    spec = CANONICAL_BODY_ARCHETYPES[archetype_key]
    cfg = STUDIO_64_CFG

    cell = int(spec["cell"])
    foot_y = float(spec["foot_y"])
    sy = float(spec["scale_y"])
    hs = float(spec["head_scale"])
    cw = float(spec["chest_w"])
    ls = float(spec["limb_scale"])
    lean_deg = float(spec["torso_lean_deg"])
    neck_gap = float(spec["neck_gap"])
    head_fwd_z = float(spec["head_fwd_z"])

    cv = PixelZCanvas(cell, foot_y, pitch_sin)
    yaw_rad = math.radians(yaw_deg)

    # Standing anatomical chain derived upward from hip_y
    stand_hip_y = cfg["hip_y"] * sy
    waist_off_y = (cfg["waist_y"] - cfg["hip_y"]) * sy
    chest_off_y = (cfg["chest_y"] - cfg["hip_y"]) * sy
    sh_off_y = (cfg["sh_y"] - cfg["hip_y"]) * sy

    waist_rx = cfg["waist_rx"] * (0.90 * cw if cw < 1.0 else cw * 0.94)
    waist_ry = cfg["waist_ry"] * max(0.75, sy * 0.95)
    waist_rz = cfg["waist_rz"] * (0.92 if cw < 1.0 else min(1.22, cw * 0.96))

    chest_rx = cfg["chest_rx"] * cw
    chest_ry = cfg["chest_ry"] * sy
    chest_rz = cfg["chest_rz"] * (0.95 if cw < 1.0 else min(1.24, cw * 0.96))

    head_rx = cfg["head_rx"] * hs
    head_ry = cfg["head_ry"] * hs
    head_rz = cfg["head_rz"] * hs

    ankle_y0 = cfg["ankle_y0"] * max(0.78, min(1.12, ls))
    z_shift = 0.0
    if pose == "seated":
        hip_y = float(spec["hip_y_seated"]) + 1.0
        drop = stand_hip_y - hip_y + 2.2
        lean_deg = lean_deg + 1.5
    elif pose == "crouch":
        hip_y = ankle_y0 + (stand_hip_y - ankle_y0) * 0.56
        drop = stand_hip_y - hip_y
        lean_deg = lean_deg + 10.5
        z_shift = -1.6 * sy
    else:
        hip_y = stand_hip_y
        drop = 0.0

    waist_y = stand_hip_y + waist_off_y - drop
    chest_y = stand_hip_y + chest_off_y - drop
    sh_y = stand_hip_y + sh_off_y - drop

    # Upward anti-clipping head placement: chest_top + head_ry + neck_gap
    chest_top = chest_y + chest_ry
    head_y_raw = chest_top + head_ry + neck_gap

    piv = (0.0, hip_y, z_shift)

    def xf(pt: Tuple[float, float, float]) -> Tuple[float, float, float]:
        return rot_x_local(pt[0], pt[1], pt[2] + z_shift, *piv, lean_deg)

    head_c = rot_x_local(0.0, head_y_raw, head_fwd_z + z_shift, *piv, lean_deg * 0.85)

    cv.draw_ellipsoid(xf((0.0, waist_y, 0.0)), waist_rx, waist_ry, waist_rz, yaw_rad, PID_WAIST, COL_MID, z_bias=0.06)
    cv.draw_ellipsoid(xf((0.0, chest_y, 0.0)), chest_rx, chest_ry, chest_rz, yaw_rad, PID_CHEST, COL_RIGHT)
    cv.draw_ellipsoid(head_c, head_rx, head_ry, head_rz, yaw_rad, PID_HEAD, COL_MID, z_bias=0.45)

    hip_x_base = cfg["hip_x"] * max(0.76, min(1.24, cw * 0.96 + 0.04))
    if pose == "seated":
        shin_len = max(5.0, (stand_hip_y - ankle_y0) * 0.54)
        knee_fwd = 5.6 * max(0.72, min(1.12, sy * 0.96))
        foot_z = knee_fwd + 0.6
        foot_y_ank = max(ankle_y0 + 1.2, hip_y - shin_len + 2.2) if archetype_key == "CHILD" else (ankle_y0 + 1.2)
        for side, pid, col in [(-1.0, PID_R_LEG, COL_RIGHT), (1.0, PID_L_LEG, COL_LEFT)]:
            hx = side * hip_x_base
            hip = (hx, hip_y, -0.3)
            knee = (hx * 1.03, hip_y - 1.2, knee_fwd)
            ank = (hx * 1.03, foot_y_ank, foot_z)
            toe = (ank[0], max(1.3, ank[1] - 0.35), ank[2] + cfg["toe_len"] * ls * 0.85)
            cv.draw_capsule(hip, knee, cfg["leg_ra"] * ls, cfg["leg_rb"] * ls, yaw_rad, pid, col)
            cv.draw_capsule(knee, ank, cfg["leg_rb"] * ls, cfg["ankle_r"] * ls, yaw_rad, pid, col)
            cv.draw_capsule(ank, toe, cfg["foot_r"] * ls, cfg["foot_r"] * 0.88 * ls, yaw_rad, pid, col)
    elif pose == "crouch":
        knee_fwd = 4.6 * sy
        knee_y = hip_y + 2.0 * sy
        for side, pid, col in [(-1.0, PID_R_LEG, COL_RIGHT), (1.0, PID_L_LEG, COL_LEFT)]:
            hx = side * hip_x_base
            hip = (hx, hip_y, z_shift - 0.3)
            knee = (hx * 1.36, knee_y, knee_fwd)
            ank = (hx * 1.15, ankle_y0 + 0.5, -0.6 * sy)
            toe = (ank[0], max(1.4, ank[1] - 0.3), ank[2] + cfg["toe_len"] * ls * 0.75)
            cv.draw_capsule(hip, knee, cfg["leg_ra"] * ls, cfg["leg_rb"] * ls, yaw_rad, pid, col)
            cv.draw_capsule(knee, ank, cfg["leg_rb"] * ls, cfg["ankle_r"] * ls, yaw_rad, pid, col)
            cv.draw_capsule(ank, toe, cfg["foot_r"] * ls, cfg["foot_r"] * 0.88 * ls, yaw_rad, pid, col)
    else:
        L_rest = max(4.5, stand_hip_y - ankle_y0)
        L1, L2 = L_rest * 0.535, L_rest * 0.495
        for side, pid, col in [(-1.0, PID_R_LEG, COL_RIGHT), (1.0, PID_L_LEG, COL_LEFT)]:
            hx = side * hip_x_base
            hip = (hx, hip_y, 0.0)
            knee, ank = solve_2bone_ik_yz(hip, (hx * 1.04, ankle_y0, 0.0), L1, L2)
            toe = (ank[0], max(1.3, ank[1] - 0.35), ank[2] + cfg["toe_len"] * ls)
            cv.draw_capsule(hip, knee, cfg["leg_ra"] * ls, cfg["leg_rb"] * ls, yaw_rad, pid, col)
            cv.draw_capsule(knee, ank, cfg["leg_rb"] * ls, cfg["ankle_r"] * ls, yaw_rad, pid, col)
            cv.draw_capsule(ank, toe, cfg["foot_r"] * ls, cfg["foot_r"] * 0.88 * ls, yaw_rad, pid, col)

    sh_x = cfg["sh_x"] * cw
    arm_drop = (cfg["upper_arm"] + cfg["fore_arm"]) * 0.88 * sy
    for side, pid, col, zb_u, zb_l in [
        (-1.0, PID_R_ARM, COL_RIGHT, 0.22, 0.26),
        (1.0, PID_L_ARM, COL_LEFT, 0.18, 0.22),
    ]:
        sh = xf((side * sh_x, sh_y, 0.0))
        if pose == "seated":
            hand = (side * (sh_x * 0.82), hip_y + 2.4, 6.8 * max(0.75, min(1.15, sy)))
            elbow = (
                (sh[0] + hand[0]) * 0.5 + side * 1.7 * ls,
                (sh[1] + hand[1]) * 0.5 - 0.6,
                (sh[2] + hand[2]) * 0.5 - 0.8,
            )
        elif pose == "crouch":
            hand = (side * (sh_x * 0.55), hip_y + 4.4 * sy, 6.0 * sy)
            elbow = (
                (sh[0] + hand[0]) * 0.5 + side * 1.8 * ls,
                (sh[1] + hand[1]) * 0.5 - 0.8,
                (sh[2] + hand[2]) * 0.5 - 0.6,
            )
        else:
            hand = xf((side * (sh_x + 1.15 * ls), sh_y - arm_drop, 0.8 * ls))
            elbow = (
                (sh[0] + hand[0]) * 0.5 + side * 1.4 * ls,
                (sh[1] + hand[1]) * 0.5 - 0.5,
                (sh[2] + hand[2]) * 0.5 - 1.0,
            )
        cv.draw_capsule(sh, elbow, cfg["arm_ra"] * ls, cfg["arm_rb"] * ls, yaw_rad, pid, col, z_bias=zb_u)
        cv.draw_capsule(elbow, hand, cfg["arm_rb"] * ls, cfg["hand_r"] * ls, yaw_rad, pid, col, z_bias=zb_l)

    eyes = _compute_eye_pts(cv, head_c, yaw_deg, yaw_rad)
    im = finalize_pixel_art(cv, crease_dz=2.5, eye_pts=eyes)

    if outline_plum:
        arr = np.asarray(im, dtype=np.uint8).copy()
        m = (arr[:, :, 3] > 0) & (arr[:, :, 0] < 24) & (arr[:, :, 1] < 24) & (arr[:, :, 2] < 28)
        arr[m, :3] = [42, 31, 45]
        im = Image.fromarray(arr, "RGBA")
    return im


def measure_sprite_metrics(im: Image.Image) -> Dict[str, Any]:
    """Measures pixel bbox height, width, skull width, neck y, and head-to-body ratio."""
    arr = np.asarray(im.convert("RGBA"), dtype=np.uint8)
    alpha = arr[:, :, 3] > 128
    ys, xs = np.where(alpha)
    if len(ys) == 0:
        return {
            "h": 0, "w": 0, "y0": -1, "y1": -1,
            "head_w": 0, "neck_y": -1, "head_h": 0, "head_body_ratio": 0.0,
        }

    y0, y1 = int(ys.min()), int(ys.max())
    x0, x1 = int(xs.min()), int(xs.max())
    h = y1 - y0 + 1
    w = x1 - x0 + 1

    row_widths = []
    for y in range(y0, y1 + 1):
        rxs = np.where(alpha[y])[0]
        row_widths.append((y, int(rxs.max() - rxs.min() + 1) if len(rxs) else 0))

    neck_start = max(2, int(round(h * 0.22)))
    neck_end = min(h - 2, max(neck_start + 3, int(round(h * 0.44))))
    neck_slice = row_widths[neck_start:neck_end]
    neck_y = min(neck_slice, key=lambda t: t[1])[0] if neck_slice else y0 + int(round(h * 0.33))
    head_h = max(1, neck_y - y0 + 1)

    skull_end = max(3, min(neck_y - y0, int(round(h * 0.28))))
    skull_slice = row_widths[:skull_end]
    _, head_w = max(skull_slice, key=lambda t: t[1])

    return {
        "h": h,
        "w": w,
        "y0": y0,
        "y1": y1,
        "head_w": head_w,
        "neck_y": neck_y,
        "head_h": head_h,
        "head_body_ratio": round(h / float(head_h), 2),
    }


def _load_ui_font(size: int = 16, bold: bool = False):
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def render_previs_lineup(out_path: str, scale: int = 3) -> None:
    """Renders a publication-grade 3x nearest-neighbor lineup sheet across stand/seated/crouch."""
    poses = [
        ("stand",  0.0,  "Stand (S)",           "Full 1:1 height"),
        ("seated", 45.0, "Seated (SE)",         f"SEAT_TOP_Z={int(SEAT_TOP_Z)}px"),
        ("crouch", 28.0, "Crouch",              "0% skull shrink"),
    ]
    cell_slot_w = 78 * scale
    cell_slot_h = 84 * scale
    pad_l = 178
    pad_t = 128
    pad_r = 24
    pad_b = 26
    W = pad_l + len(ARCHETYPE_ORDER) * cell_slot_w + pad_r
    H = pad_t + len(poses) * cell_slot_h + pad_b

    board = Image.new("RGB", (W, H), (24, 21, 32))
    dr = ImageDraw.Draw(board)
    ft_h = _load_ui_font(26, bold=True)
    ft_sub = _load_ui_font(16, bold=False)
    ft_col = _load_ui_font(15, bold=True)
    ft_meta = _load_ui_font(13, bold=False)
    ft_row = _load_ui_font(18, bold=True)

    # Header banner
    dr.rectangle([0, 0, W, 80], fill=(34, 29, 46))
    dr.line([(0, 80), (W, 80)], fill=(96, 84, 128), width=2)
    dr.text((24, 14), f"Canonical 7-Tier Body Archetypes  (1m ~ {int(PX_PER_METER)}px  |  PITCH_SIN_ISO = {PITCH_SIN_ISO}  |  SEAT_TOP_Z = {int(SEAT_TOP_Z)}px)", fill=(246, 226, 168), font=ft_h)
    dr.text((24, 49), f"Adult Skull Band: {ADULT_HEAD_W_BAND[0]}-{ADULT_HEAD_W_BAND[1]}px outlined  |  Upward Head Chain (chest_top + head_ry + neck_gap)  |  3x NEAREST  |  Engine Scale = +-1.0", fill=(178, 214, 198), font=ft_sub)

    # Column headers
    for ci, key in enumerate(ARCHETYPE_ORDER):
        spec = CANONICAL_BODY_ARCHETYPES[key]
        cx = pad_l + ci * cell_slot_w
        h_lo, h_hi = spec["target_stand_h"]
        hw_lo, hw_hi = spec["target_head_w"]
        # Subtle alternating column backdrop
        if ci % 2 == 1:
            dr.rectangle([cx + 4, pad_t - 42, cx + cell_slot_w - 4, H - pad_b + 6], fill=(30, 26, 40))
        tag = f"{h_lo}-{h_hi}px" + (" · 72x72" if spec["cell"] == 72 else "")
        dr.text((cx + 12, pad_t - 38), key, fill=(240, 234, 220), font=ft_col)
        dr.text((cx + 12, pad_t - 18), f"{tag}  |  head {hw_lo}-{hw_hi}px", fill=(156, 178, 194), font=ft_meta)

    # Pose rows
    for ri, (pose, yaw, r_title, r_sub) in enumerate(poses):
        ry = pad_t + ri * cell_slot_h
        ground_y = ry + cell_slot_h - 10 * scale
        dr.text((24, ry + cell_slot_h // 2 - 20), r_title, fill=(238, 224, 196), font=ft_row)
        dr.text((24, ry + cell_slot_h // 2 + 6), r_sub, fill=(150, 166, 178), font=ft_meta)
        dr.line([(pad_l, ground_y), (W - pad_r, ground_y)], fill=(120, 108, 152), width=2)

        for ci, key in enumerate(ARCHETYPE_ORDER):
            cx = pad_l + ci * cell_slot_w
            if key == "BOSS_TOWERING" and pose != "stand":
                dr.text((cx + cell_slot_w // 2 - 36, ry + cell_slot_h // 2 - 8), "stand only", fill=(98, 92, 114), font=ft_meta)
                continue
            sp = render_archetype_mannequin(key, yaw_deg=yaw, pose=pose, outline_plum=True)
            foot_y = float(CANONICAL_BODY_ARCHETYPES[key]["foot_y"])
            sp_big = sp.resize((sp.width * scale, sp.height * scale), Image.NEAREST)
            px = cx + (cell_slot_w - sp_big.width) // 2
            py = int(round(ground_y - foot_y * scale))
            # Subtle contact shadow under each figure on the ground line
            sw = int(round(sp.width * 0.34 * scale))
            dr.ellipse([cx + cell_slot_w // 2 - sw // 2, ground_y - 4, cx + cell_slot_w // 2 + sw // 2, ground_y + 6], fill=(14, 12, 20))
            board.paste(sp_big, (px, py), sp_big)

    os.makedirs(os.path.dirname(os.path.abspath(out_path)) or ".", exist_ok=True)
    board.save(out_path)
    print(f"[OK] Saved previs lineup: {out_path} ({W}x{H})")


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify canonical 7-tier pixel-art character proportions.")
    ap.add_argument("--previs-out", help="Optional path to render a 3x nearest-neighbor lineup previs PNG")
    args = ap.parse_args()

    print(f"Canonical 7-Tier Body Archetypes (1m≈{int(PX_PER_METER)}px, PITCH_SIN_ISO={PITCH_SIN_ISO}, SEAT_TOP_Z={SEAT_TOP_Z})")
    print(f"{'Key':15s} | {'Pose':6s} | {'Cell':4s} | {'H':>4s} | {'y0..y1':>7s} | {'headW':>5s} | {'headH':>5s} | {'H/headH':>7s} | Status")
    print("-" * 82)

    all_ok = True
    for key in ARCHETYPE_ORDER:
        spec = CANONICAL_BODY_ARCHETYPES[key]
        for pose in ("stand", "seated", "crouch"):
            if key == "BOSS_TOWERING" and pose in ("seated", "crouch"):
                continue
            yaw = 0.0 if pose == "stand" else (45.0 if pose == "seated" else 28.0)
            im = render_archetype_mannequin(key, yaw_deg=yaw, pose=pose)
            m = measure_sprite_metrics(im)
            h_rng = spec["target_stand_h"] if pose == "stand" else (spec["target_sit_h"] if pose == "seated" else spec["target_crouch_h"])
            hw_rng = spec["target_head_w"]
            ok = (h_rng[0] <= m["h"] <= h_rng[1]) and (hw_rng[0] <= m["head_w"] <= hw_rng[1])
            if not ok:
                all_ok = False
            print(
                f"{key:15s} | {pose:6s} | {spec['cell']:4d} | {m['h']:4d} | "
                f"{m['y0']:2d}..{m['y1']:2d}  | {m['head_w']:5d} | {m['head_h']:5d} | {m['head_body_ratio']:7.2f} | {'OK' if ok else 'MISS'}"
            )

    if args.previs_out:
        render_previs_lineup(args.previs_out)

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
