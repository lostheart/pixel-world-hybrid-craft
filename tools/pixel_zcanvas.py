"""
Self-Contained 3D-to-2D Pixel Z-Buffer & 2-Bone IK Core (MIT)
=============================================================
Provides deterministic 3D ellipsoid/capsule rasterization, analytic sagittal
2-bone inverse kinematics, and 4-tone greyscale limb coding for clean-room CC0
pixel-art mannequins.

Attribution:
  The PixelZCanvas Z-buffer rasterizer, 2-bone IK solver, and 4-tone left/right
  greyscale limb-coding convention are adapted from the open-source project
  `nb3-pixel-character-craft` (https://github.com/cayden970207/nb3-pixel-character-craft,
  MIT License / CC0-1.0).
"""

import math
import numpy as np
from PIL import Image

# Unified 4-tone neutral greyscale limb-coding palette
COL_OUTLINE = (18, 18, 22, 255)      # #121216 Pitch Charcoal (1px closed outline + creases + eyes)
COL_LEFT    = (94, 98, 107, 255)     # #5E626B Deep Slate (far / character's LEFT arm & leg)
COL_MID     = (156, 160, 166, 255)   # #9C9FA6 Mid Grey (head / waist / mount torso)
COL_RIGHT   = (216, 220, 227, 255)   # #D8DCE3 Bright Silver (near / character's RIGHT arm & leg + chest)
COL_SADDLE  = (126, 130, 138, 255)   # Subtle mid-dark grey saddle divider
COL_WEAPON  = (110, 215, 225, 255)   # Cyan prop/blade guide bar (chroma-safe from #FF00FF)
MAGENTA     = (255, 0, 255, 255)     # #FF00FF chroma-key background

# Semantic part IDs for depth-aware occlusion creases
PID_NONE   = 0
PID_HEAD   = 1
PID_CHEST  = 2
PID_WAIST  = 3
PID_R_ARM  = 4
PID_L_ARM  = 5
PID_R_LEG  = 6
PID_L_LEG  = 7
PID_M_BODY = 10
PID_M_NECK = 11
PID_M_HEAD = 12
PID_M_NFL  = 13
PID_M_NBL  = 14
PID_M_FFL  = 15
PID_M_FBL  = 16
PID_M_TAIL = 17
PID_SADDLE = 18
PID_WEAPON = 19

# Flagship studio_64 anatomical parameters (54-59px tall in 64x64 cell, ~2.7 heads)
STUDIO_64_CFG = {
    "cell": 64,
    "foot_y": 57.5,
    "nb3_grid": (160, 90),
    "nb3_centers": [20, 60, 100, 140],
    "nb3_base_y": 75,
    "head_rx": 8.6, "head_ry": 8.3, "head_rz": 8.2, "head_y": 46.5,
    "chest_rx": 6.9, "chest_ry": 6.2, "chest_rz": 5.7, "chest_y": 31.4,
    "waist_rx": 6.6, "waist_ry": 4.1, "waist_rz": 5.5, "waist_y": 24.2,
    "hip_y": 19.3, "hip_x": 3.75,
    "sh_y": 33.8, "sh_x": 7.15,
    "upper_arm": 6.9, "fore_arm": 6.4, "arm_ra": 3.1, "arm_rb": 2.55, "hand_r": 2.7,
    "leg_ra": 3.6, "leg_rb": 3.05, "ankle_r": 2.5, "foot_r": 2.85, "toe_len": 2.9, "ankle_y0": 2.9,
}


def local_to_world(lx, ly, lz, yaw_rad):
    sy, cy = math.sin(yaw_rad), math.cos(yaw_rad)
    return lz * sy + lx * cy, ly, lz * cy - lx * sy


def rot_x_local(px, py, pz, cx, cy, cz, deg):
    r = math.radians(deg)
    dy, dz = py - cy, pz - cz
    return px, cy + dy * math.cos(r) - dz * math.sin(r), cz + dy * math.sin(r) + dz * math.cos(r)


def rot_y_local(px, py, pz, cx, cy, cz, deg):
    r = math.radians(deg)
    dx, dz = px - cx, pz - cz
    return cx + dx * math.cos(r) - dz * math.sin(r), py, cz + dx * math.sin(r) + dz * math.cos(r)


def solve_2bone_ik_yz(hip, ankle, L1, L2):
    """Exact analytic 2-bone IK in sagittal (Y, Z) plane with forward (+Z) knee bend."""
    dy = ankle[1] - hip[1]
    dz = ankle[2] - hip[2]
    d = math.hypot(dy, dz)
    max_d = (L1 + L2) * 0.996
    min_d = abs(L1 - L2) + 0.5
    if d > max_d and d > 1e-5:
        scale = max_d / d
        dy *= scale
        dz *= scale
        ankle = (ankle[0], hip[1] + dy, hip[2] + dz)
        d = max_d
    elif d < min_d:
        d = min_d
    cos_a = max(-1.0, min(1.0, (L1 * L1 + d * d - L2 * L2) / (2.0 * L1 * d)))
    sin_a = math.sqrt(max(0.0, 1.0 - cos_a * cos_a))
    uy, uz = dy / d, dz / d
    py, pz = uz, -uy
    if pz < 0.0:
        py, pz = -py, -pz
    ky = hip[1] + L1 * (uy * cos_a + py * sin_a)
    kz = hip[2] + L1 * (uz * cos_a + pz * sin_a)
    kx = 0.5 * (hip[0] + ankle[0])
    return (kx, ky, kz), ankle


class PixelZCanvas:
    """Vectorized orthographic 3D-to-2D Z-buffer pixel rasterizer."""

    def __init__(self, cell, foot_y, pitch_sin):
        self.w = cell
        self.h = cell
        self.cx = cell * 0.5
        self.foot_y = foot_y
        self.psin = pitch_sin
        self.pcos = math.sqrt(1.0 - pitch_sin * pitch_sin)
        self.zbuf = np.full((cell, cell), -1e9, dtype=np.float32)
        self.pbuf = np.zeros((cell, cell), dtype=np.uint8)
        self.cbuf = np.zeros((cell, cell, 4), dtype=np.uint8)

    def project(self, wx, wy, wz):
        sx = self.cx + wx
        sy = self.foot_y - wy * self.pcos + wz * self.psin
        depth = wz * self.pcos + wy * self.psin
        return sx, sy, depth

    def draw_ellipsoid(self, p0, rx, ry, rz, yaw_rad, pid, col, z_bias=0.0):
        wx0, wy0, wz0 = local_to_world(p0[0], p0[1], p0[2], yaw_rad)
        sx0, sy0, d0 = self.project(wx0, wy0, wz0)
        rmax = max(rx, ry, rz) + 2.0
        x0 = max(1, int(math.floor(sx0 - rmax)))
        x1 = min(self.w - 2, int(math.ceil(sx0 + rmax)))
        y0 = max(1, int(math.floor(sy0 - rmax)))
        y1 = min(self.h - 2, int(math.ceil(sy0 + rmax)))
        if x0 > x1 or y0 > y1:
            return

        sy_w, cy_w = math.sin(yaw_rad), math.cos(yaw_rad)
        vx_l = -self.pcos * sy_w
        vy_l = self.psin
        vz_l = self.pcos * cy_w
        inv_rx2, inv_ry2, inv_rz2 = 1.0 / (rx * rx), 1.0 / (ry * ry), 1.0 / (rz * rz)
        A = vx_l * vx_l * inv_rx2 + vy_l * vy_l * inv_ry2 + vz_l * vz_l * inv_rz2

        xs = (np.arange(x0, x1 + 1, dtype=np.float32) + 0.5) - sx0
        ys = (np.arange(y0, y1 + 1, dtype=np.float32) + 0.5) - sy0
        dx_s, dy_s = np.meshgrid(xs, ys)
        dwx = dx_s
        dwy = -dy_s * self.pcos
        dwz = dy_s * self.psin
        ox = dwx * cy_w - dwz * sy_w
        oy = dwy
        oz = dwx * sy_w + dwz * cy_w
        B = 2.0 * (ox * vx_l * inv_rx2 + oy * vy_l * inv_ry2 + oz * vz_l * inv_rz2)
        C = ox * ox * inv_rx2 + oy * oy * inv_ry2 + oz * oz * inv_rz2 - 1.0
        disc = B * B - 4.0 * A * C
        hit = disc >= 0.0
        if not np.any(hit):
            return
        t_hit = np.zeros_like(disc)
        t_hit[hit] = (-B[hit] + np.sqrt(disc[hit])) / (2.0 * A)
        z_hit = d0 + t_hit + z_bias
        sub_z = self.zbuf[y0:y1 + 1, x0:x1 + 1]
        upd = hit & (z_hit > sub_z)
        if np.any(upd):
            sub_z[upd] = z_hit[upd]
            self.pbuf[y0:y1 + 1, x0:x1 + 1][upd] = pid
            self.cbuf[y0:y1 + 1, x0:x1 + 1][upd] = col

    def draw_capsule(self, pa, pb, ra, rb, yaw_rad, pid, col, z_bias=0.0, steps=14):
        for i in range(steps + 1):
            u = i / float(steps)
            px = pa[0] + (pb[0] - pa[0]) * u
            py = pa[1] + (pb[1] - pa[1]) * u
            pz = pa[2] + (pb[2] - pa[2]) * u
            r = ra + (rb - ra) * u
            self.draw_ellipsoid((px, py, pz), r, r, r, yaw_rad, pid, col, z_bias=z_bias)


def finalize_pixel_art(cv, crease_dz=2.5, eye_pts=None):
    """Prunes 1px spurs, adds closed 1px outer outline & depth-aware internal creases."""
    mask = cv.pbuf > 0
    nb = (
        np.roll(mask, 1, 0).astype(int)
        + np.roll(mask, -1, 0).astype(int)
        + np.roll(mask, 1, 1).astype(int)
        + np.roll(mask, -1, 1).astype(int)
    )
    spur = mask & (nb <= 1)
    cv.pbuf[spur] = 0
    cv.cbuf[spur] = 0
    cv.zbuf[spur] = -1e9
    mask = cv.pbuf > 0

    out = cv.cbuf.copy()
    dil4 = (
        np.roll(mask, 1, 0) | np.roll(mask, -1, 0)
        | np.roll(mask, 1, 1) | np.roll(mask, -1, 1)
    )
    outer_ring = dil4 & (~mask)

    crease = np.zeros((cv.h, cv.w), dtype=bool)
    for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        p_nb = np.roll(np.roll(cv.pbuf, dy, axis=0), dx, axis=1)
        z_nb = np.roll(np.roll(cv.zbuf, dy, axis=0), dx, axis=1)
        diff_part = mask & (p_nb > 0) & (p_nb != cv.pbuf)
        smooth_pair = (
            ((cv.pbuf == PID_CHEST) & (p_nb == PID_WAIST))
            | ((cv.pbuf == PID_WAIST) & (p_nb == PID_CHEST))
            | ((cv.pbuf == PID_M_BODY) & (p_nb == PID_M_NECK))
            | ((cv.pbuf == PID_M_NECK) & (p_nb == PID_M_BODY))
        )
        head_chin = (cv.pbuf != PID_HEAD) & (p_nb == PID_HEAD) & (dy == -1) & (z_nb > cv.zbuf + 0.8)
        limb_sep = diff_part & (~smooth_pair) & (z_nb > cv.zbuf + crease_dz)
        crease |= (head_chin | limb_sep)

    out[crease] = COL_OUTLINE
    out[outer_ring] = COL_OUTLINE

    if eye_pts:
        for (ix, iy, ew, eh, req_pid) in eye_pts:
            if 2 <= ix < cv.w - ew - 1 and 2 <= iy < cv.h - eh - 1:
                if np.all(cv.pbuf[iy:iy + eh, ix:ix + ew] == req_pid):
                    out[iy:iy + eh, ix:ix + ew] = COL_OUTLINE

    return Image.fromarray(out, "RGBA")
