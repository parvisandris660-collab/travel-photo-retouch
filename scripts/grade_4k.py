#!/usr/bin/env python3
"""Native 4K Lossless Float32 Master Photographic Grading Engine.
Includes Fine-Art Darkroom Dodge & Burn, Graduated Sky ND, Orton Atmospheric Glow,
3-Way Split Toning, Natural 4K Frequency-Separation Portrait Retouching, and Lossless Cropping.
"""

import argparse
import math
import os
import numpy as np
from PIL import Image, ImageFilter, ImageOps


PRESETS = {
    "none": {},
    "alpine-cinematic": {
        "exposure": 0.0,
        "shadow_lift": 0.12,
        "highlight_recover": 0.25,
        "dehaze": 0.34,
        "clarity": 0.26,
        "warmth": 0.02,
        "tint": -0.015,
        "cyan_desat": 0.38,
        "blue_desat": 0.16,
        "blue_hue_shift": 7.0,
        "gold_boost": 0.0,
        "vibrance": 0.06,
        "contrast": 0.18,
        "black_lift": 0.012,
        "grain": 0.0022,
        "sky_nd": 0.0,
        "orton": 0.0,
        "shadow_cool": 0.0,
        "hi_warm": 0.0,
        "vignette": 0.0,
        "bottom_burn": 0.0,
    },
    "award-alpine-drama": {
        "exposure": 0.10,
        "shadow_lift": 0.08,
        "highlight_recover": 0.42,
        "dehaze": 0.48,
        "clarity": 0.42,
        "warmth": 0.015,
        "tint": -0.012,
        "cyan_desat": 0.42,
        "blue_desat": 0.04,
        "blue_hue_shift": 9.0,
        "gold_boost": 0.16,
        "vibrance": 0.22,
        "contrast": 0.34,
        "black_lift": 0.006,
        "grain": 0.0020,
        "sky_nd": 0.32,
        "orton": 0.24,
        "shadow_cool": 0.28,
        "hi_warm": 0.22,
        "vignette": 0.26,
        "bottom_burn": 0.18,
    },
    "golden-sunrise": {
        "exposure": 0.04,
        "shadow_lift": 0.26,
        "highlight_recover": 0.35,
        "dehaze": 0.22,
        "clarity": 0.20,
        "warmth": 0.035,
        "tint": 0.005,
        "cyan_desat": 0.26,
        "blue_desat": 0.10,
        "blue_hue_shift": 5.0,
        "gold_boost": 0.22,
        "vibrance": 0.12,
        "contrast": 0.16,
        "black_lift": 0.008,
        "grain": 0.0020,
        "sky_nd": 0.0,
        "orton": 0.0,
        "shadow_cool": 0.0,
        "hi_warm": 0.0,
        "vignette": 0.0,
        "bottom_burn": 0.0,
    },
    "award-sunrise-editorial": {
        "exposure": 0.02,
        "shadow_lift": 0.14,
        "highlight_recover": 0.46,
        "dehaze": 0.34,
        "clarity": 0.32,
        "warmth": 0.025,
        "tint": 0.004,
        "cyan_desat": 0.36,
        "blue_desat": 0.06,
        "blue_hue_shift": 8.0,
        "gold_boost": 0.42,
        "vibrance": 0.16,
        "contrast": 0.30,
        "black_lift": 0.006,
        "grain": 0.0020,
        "sky_nd": 0.38,
        "orton": 0.22,
        "shadow_cool": 0.34,
        "hi_warm": 0.30,
        "vignette": 0.28,
        "bottom_burn": 0.24,
    },
    "valley-water": {
        "exposure": 0.02,
        "shadow_lift": 0.22,
        "highlight_recover": 0.28,
        "dehaze": 0.32,
        "clarity": 0.24,
        "warmth": 0.015,
        "tint": -0.01,
        "cyan_desat": 0.10,
        "blue_desat": 0.15,
        "blue_hue_shift": 4.0,
        "gold_boost": 0.08,
        "vibrance": 0.14,
        "contrast": 0.18,
        "black_lift": 0.008,
        "grain": 0.0018,
        "sky_nd": 0.18,
        "orton": 0.10,
        "shadow_cool": 0.12,
        "hi_warm": 0.10,
        "vignette": 0.14,
        "bottom_burn": 0.0,
    },
    "snow-fog": {
        "exposure": 0.06,
        "shadow_lift": 0.25,
        "highlight_recover": 0.20,
        "dehaze": 0.36,
        "clarity": 0.24,
        "warmth": 0.025,
        "tint": -0.008,
        "cyan_desat": 0.28,
        "blue_desat": 0.18,
        "blue_hue_shift": 4.0,
        "gold_boost": 0.0,
        "vibrance": 0.10,
        "contrast": 0.20,
        "black_lift": 0.006,
        "grain": 0.0018,
        "sky_nd": 0.12,
        "orton": 0.12,
        "shadow_cool": 0.15,
        "hi_warm": 0.08,
        "vignette": 0.16,
        "bottom_burn": 0.0,
    },
    "natural-film": {
        "exposure": 0.02,
        "shadow_lift": 0.16,
        "highlight_recover": 0.22,
        "dehaze": 0.14,
        "clarity": 0.14,
        "warmth": 0.02,
        "tint": 0.0,
        "cyan_desat": 0.18,
        "blue_desat": 0.10,
        "blue_hue_shift": 4.0,
        "gold_boost": 0.08,
        "vibrance": 0.10,
        "contrast": 0.16,
        "black_lift": 0.010,
        "grain": 0.0022,
        "sky_nd": 0.10,
        "orton": 0.06,
        "shadow_cool": 0.08,
        "hi_warm": 0.08,
        "vignette": 0.12,
        "bottom_burn": 0.0,
    },
    "sunny-coastal-film": {
        "exposure": 0.14,
        "shadow_lift": 0.34,
        "highlight_recover": 0.34,
        "dehaze": 0.12,
        "clarity": 0.16,
        "warmth": 0.028,
        "tint": 0.004,
        "cyan_desat": 0.06,
        "blue_desat": 0.0,
        "blue_hue_shift": 2.5,
        "gold_boost": 0.12,
        "vibrance": 0.24,
        "contrast": 0.12,
        "black_lift": 0.014,
        "grain": 0.0018,
        "sky_nd": 0.08,
        "orton": 0.12,
        "shadow_cool": 0.08,
        "hi_warm": 0.18,
        "vignette": 0.08,
        "bottom_burn": 0.0,
        "aqua_fix": 0.18,
        "yellow_to_bronze": 0.0,
        "red_glow": 0.0,
    },
    "autumn-oil-painting": {
        "exposure": 0.12,
        "shadow_lift": 0.36,
        "highlight_recover": 0.32,
        "dehaze": 0.14,
        "clarity": 0.18,
        "warmth": 0.036,
        "tint": 0.006,
        "cyan_desat": 0.12,
        "blue_desat": 0.04,
        "blue_hue_shift": 3.5,
        "gold_boost": 0.24,
        "vibrance": 0.22,
        "contrast": 0.14,
        "black_lift": 0.014,
        "grain": 0.0018,
        "sky_nd": 0.08,
        "orton": 0.16,
        "shadow_cool": 0.08,
        "hi_warm": 0.22,
        "vignette": 0.10,
        "bottom_burn": 0.0,
        "aqua_fix": 0.15,
        "yellow_to_bronze": 0.0,
        "red_glow": 0.36,
    },
    "warm-afternoon-film": {
        "exposure": 0.08,
        "shadow_lift": 0.32,
        "highlight_recover": 0.44,
        "dehaze": 0.16,
        "clarity": 0.12,
        "warmth": 0.038,
        "tint": 0.014,
        "cyan_desat": 0.32,
        "blue_desat": 0.08,
        "blue_hue_shift": 8.0,
        "gold_boost": 0.14,
        "vibrance": 0.14,
        "contrast": 0.14,
        "black_lift": 0.014,
        "grain": 0.0020,
        "sky_nd": 0.12,
        "orton": 0.16,
        "shadow_cool": 0.04,
        "hi_warm": 0.22,
        "vignette": 0.14,
        "bottom_burn": 0.04,
        "aqua_fix": 0.55,
        "yellow_to_bronze": 0.0,
        "red_glow": 0.10,
    },
}


def smoothstep(edge0, edge1, x):
    t = np.clip((x - edge0) / (edge1 - edge0 + 1e-8), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _box_blur_1d(arr, r, axis):
    if r <= 0:
        return arr
    pad_w = [(0, 0)] * arr.ndim
    pad_w[axis] = (r, r)
    padded = np.pad(arr, pad_w, mode="edge")
    cs = np.cumsum(padded, axis=axis, dtype=np.float64)
    k = 2 * r + 1
    sl_hi = [slice(None)] * arr.ndim
    sl_lo = [slice(None)] * arr.ndim
    sl_hi[axis] = slice(k, None)
    sl_lo[axis] = slice(0, -k)
    # Prepend a zero slice for exact window sum
    z_shape = list(padded.shape)
    z_shape[axis] = 1
    cs0 = np.concatenate([np.zeros(z_shape, dtype=np.float64), cs], axis=axis)
    return ((cs0[tuple(sl_hi)] - cs0[tuple(sl_lo)]) / float(k)).astype(np.float32)


def _resize_float(arr, new_h, new_w):
    """Fast bilinear resize for float32 2D or 3D arrays (preserves 32-bit float precision)."""
    h, w = arr.shape[:2]
    ys = np.linspace(0, h - 1, new_h, dtype=np.float32)
    xs = np.linspace(0, w - 1, new_w, dtype=np.float32)
    y0 = np.floor(ys).astype(np.int32)
    x0 = np.floor(xs).astype(np.int32)
    y1 = np.minimum(y0 + 1, h - 1)
    x1 = np.minimum(x0 + 1, w - 1)
    wy = (ys - y0)
    wx = (xs - x0)
    if arr.ndim == 3:
        wy = wy[:, None, None]
        wx = wx[None, :, None]
    else:
        wy = wy[:, None]
        wx = wx[None, :]
    top = arr[y0][:, x0] * (1.0 - wx) + arr[y0][:, x1] * wx
    bot = arr[y1][:, x0] * (1.0 - wx) + arr[y1][:, x1] * wx
    return (top * (1.0 - wy) + bot * wy).astype(np.float32)


def blur_arr(arr, radius):
    """True 32-bit float separable Gaussian blur (3-pass box approximation) -> ZERO 8-bit sky banding!
    Automatically accelerates wide low-frequency blurs on 6K/8K images via 2x float pyramid."""
    if radius <= 0.4:
        return arr.copy()
    h, w = arr.shape[:2]
    if max(h, w) > 4000 and radius >= 14.0:
        sh, sw = max(2, h // 2), max(2, w // 2)
        small = _resize_float(arr.astype(np.float32, copy=False), sh, sw)
        r = max(1, int(round(radius * 0.5 * 0.85)))
        for _ in range(3):
            small = _box_blur_1d(small, r, axis=0)
            small = _box_blur_1d(small, r, axis=1)
        return _resize_float(small, h, w)
    # Sigma ~= radius -> 3 passes of box radius r ~= round(radius * 0.85)
    r = max(1, int(round(radius * 0.85)))
    out = arr.astype(np.float32, copy=True)
    for _ in range(3):
        out = _box_blur_1d(out, r, axis=0)
        out = _box_blur_1d(out, r, axis=1)
    return out


def rgb_to_hsv(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    maxc = np.maximum(np.maximum(r, g), b)
    minc = np.minimum(np.minimum(r, g), b)
    v = maxc
    deltac = maxc - minc
    s = np.where(maxc > 1e-6, deltac / np.maximum(maxc, 1e-6), 0.0)

    h = np.zeros_like(maxc)
    mask = deltac > 1e-6
    rc = np.where(mask, (maxc - r) / np.maximum(deltac, 1e-6), 0.0)
    gc = np.where(mask, (maxc - g) / np.maximum(deltac, 1e-6), 0.0)
    bc = np.where(mask, (maxc - b) / np.maximum(deltac, 1e-6), 0.0)

    h = np.where(mask & (r == maxc), bc - gc, h)
    h = np.where(mask & (g == maxc), 2.0 + rc - bc, h)
    h = np.where(mask & (b == maxc), 4.0 + gc - rc, h)
    h = (h / 6.0) % 1.0
    return h, s, v


def hsv_to_rgb(h, s, v):
    h6 = (h % 1.0) * 6.0
    i = np.floor(h6).astype(np.int32)
    f = h6 - i
    p = v * (1.0 - s)
    q = v * (1.0 - s * f)
    t = v * (1.0 - s * (1.0 - f))
    i = i % 6

    r = np.choose(i, [v, q, p, p, t, v])
    g = np.choose(i, [t, v, v, q, p, p])
    b = np.choose(i, [p, p, t, v, v, q])
    return np.stack([r, g, b], axis=-1)


def hue_weight(h_deg, center, width):
    diff = np.abs(((h_deg - center + 180.0) % 360.0) - 180.0)
    w = np.clip(1.0 - diff / width, 0.0, 1.0)
    return 0.5 * (1.0 - np.cos(np.pi * w))


def parse_box(box_str, W, H):
    vals = [float(v.strip()) for v in box_str.split(",")]
    if max(vals) <= 1.0001:
        x0, y0, x1, y1 = int(round(vals[0] * W)), int(round(vals[1] * H)), int(round(vals[2] * W)), int(round(vals[3] * H))
    else:
        x0, y0, x1, y1 = [int(round(v)) for v in vals]
    return max(0, x0), max(0, y0), min(W, x1), min(H, y1)


def rotate_inscribed(pil_img, angle_deg):
    if abs(angle_deg) < 0.05:
        return pil_img
    w, h = pil_img.size
    rad = abs(math.radians(angle_deg))
    sin_a, cos_a = math.sin(rad), math.cos(rad)
    scale = min(w / (w * cos_a + h * sin_a), h / (h * cos_a + w * sin_a))
    rot = pil_img.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=False)
    nw, nh = int(round(w * scale)), int(round(h * scale))
    x0 = (w - nw) // 2
    y0 = (h - nh) // 2
    return rot.crop((x0, y0, x0 + nw, y0 + nh))


def apply_portrait_beauty(img, face_box_str, face_lift, beauty, warm_bounce=0.25):
    """Restrained native-4K frequency-separation skin refinement + editorial backlit face sculpting.
    Strictly preserves eyes, eyebrows, sunglasses, lips, hair, and skin pores."""
    H, W, _ = img.shape
    x0, y0, x1, y1 = parse_box(face_box_str, W, H)
    pad = max(24, int(0.28 * max(x1 - x0, y1 - y0)))
    rx0, ry0 = max(0, x0 - pad), max(0, y0 - pad)
    rx1, ry1 = min(W, x1 + pad), min(H, y1 + pad)
    roi = img[ry0:ry1, rx0:rx1].copy()
    rh, rw, _ = roi.shape

    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    cx = (x0 + x1) * 0.5 - rx0
    cy = (y0 + y1) * 0.5 - ry0
    rad_x = max(12.0, (x1 - x0) * 0.58)
    rad_y = max(12.0, (y1 - y0) * 0.58)
    ell = np.exp(-0.5 * (((xx - cx) / rad_x) ** 2 + ((yy - cy) / rad_y) ** 2))
    ell = smoothstep(0.15, 0.72, ell)

    h, s, v = rgb_to_hsv(roi)
    h_deg = h * 360.0
    is_skin_hue = np.maximum(hue_weight(h_deg, 22.0, 28.0), hue_weight(h_deg, 355.0, 18.0))
    is_skin_sat = smoothstep(0.06, 0.16, s) * smoothstep(0.68, 0.48, s)
    is_skin_val = smoothstep(0.10, 0.22, v) * smoothstep(0.98, 0.86, v)
    skin_mask = blur_arr(is_skin_hue * is_skin_sat * is_skin_val * ell, radius=max(2.0, rw * 0.012))

    if face_lift > 0:
        lift_w = (0.80 * skin_mask + 0.20 * ell * smoothstep(0.08, 0.22, v))
        roi_lifted = np.power(np.clip(roi, 1e-4, 1.0), 1.0 - 0.34 * face_lift * lift_w[..., None])
        # Subtle editorial warm ambient bounce light (so face belongs to the sunrise/sunset atmosphere!)
        warm = np.stack([
            (0.032 + 0.022 * warm_bounce) * face_lift * skin_mask,
            (0.015 + 0.010 * warm_bounce) * face_lift * skin_mask,
            (-0.008 - 0.008 * warm_bounce) * face_lift * skin_mask,
        ], axis=-1)
        roi = np.clip(roi_lifted + warm, 0.0, 1.0)

    if beauty > 0:
        face_w = max(80.0, float(x1 - x0))
        r_fine = max(1.6, face_w * 0.009)
        r_mid = max(6.0, face_w * 0.036)

        low = blur_arr(roi, radius=r_mid)
        fine_blur = blur_arr(roi, radius=r_fine)
        high_pores = roi - fine_blur
        mid_blotches = fine_blur - low

        lum_roi = 0.2126 * roi[..., 0] + 0.7152 * roi[..., 1] + 0.0722 * roi[..., 2]
        gx = np.abs(np.diff(lum_roi, axis=1, prepend=lum_roi[:, :1]))
        gy = np.abs(np.diff(lum_roi, axis=0, prepend=lum_roi[:1, :]))
        edge = blur_arr(np.clip(np.sqrt(gx * gx + gy * gy) * 18.0, 0.0, 1.0), radius=max(1.5, r_fine))
        edge_safe = smoothstep(0.45, 0.12, edge)

        eff_mask = (skin_mask * edge_safe * np.clip(beauty, 0.0, 1.0))[..., None]
        refined = low + mid_blotches * (1.0 - 0.60 * eff_mask) + high_pores * (1.0 - 0.12 * eff_mask)
        roi = np.clip(refined, 0.0, 1.0)

    out = img.copy()
    out[ry0:ry1, rx0:rx1] = roi
    return out


def apply_spotlights(img, spotlights, scale):
    """Fine-art darkroom Dodge & Burn ellipses: cx,cy,rx,ry,boost[,warmth[,clarity]]"""
    H, W, _ = img.shape
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    xn = xx / W
    yn = yy / H

    for sp in spotlights:
        parts = [float(v.strip()) for v in sp.split(",")]
        cx, cy, rx, ry, boost = parts[0], parts[1], parts[2], parts[3], parts[4]
        warm = parts[5] if len(parts) > 5 else 0.0
        cl = parts[6] if len(parts) > 6 else 0.0

        w = np.exp(-0.5 * (((xn - cx) / max(0.02, rx)) ** 2 + ((yn - cy) / max(0.02, ry)) ** 2))
        lum = 0.2126 * img[..., 0] + 0.7152 * img[..., 1] + 0.0722 * img[..., 2]
        # Never lift dead crushed blacks (<0.04) or clip pure whites (>0.96)
        tonal_guard = smoothstep(0.03, 0.14, lum) * smoothstep(0.99, 0.85, lum)
        eff = w * tonal_guard

        if abs(boost) > 1e-4:
            # Dodge (>0) or Burn (<0) smoothly in luminance ratio
            gamma = np.clip(1.0 - 0.45 * boost * eff, 0.55, 1.75)
            lum_new = np.power(np.clip(lum, 1e-4, 1.0), gamma)
            if boost > 0:
                # Extra luminous highlight brilliance for gleaming snow/gold peaks
                lum_new = np.clip(lum_new * (1.0 + 0.18 * boost * eff * smoothstep(0.25, 0.70, lum)), 0.0, 1.0)
            ratio = np.clip(lum_new / np.maximum(lum, 1e-4), 0.55, 1.65)
            img = np.clip(img * ratio[..., None], 0.0, 1.0)

        if abs(warm) > 1e-4:
            w_hi = w * smoothstep(0.18, 0.65, lum) * smoothstep(0.97, 0.82, lum)
            tint_add = np.stack([
                0.085 * warm * w_hi,
                0.042 * warm * w_hi,
                -0.032 * warm * w_hi,
            ], axis=-1)
            img = np.clip(img + tint_add, 0.0, 1.0)

        if cl > 1e-4:
            lum_c = 0.2126 * img[..., 0] + 0.7152 * img[..., 1] + 0.0722 * img[..., 2]
            b1 = blur_arr(lum_c, radius=max(2.5, 4.5 * scale))
            b2 = blur_arr(lum_c, radius=max(9.0, 16.0 * scale))
            d = np.clip(lum_c - b1, -0.055, 0.055) * 0.7 + np.clip(lum_c - b2, -0.065, 0.065) * 0.6
            lum_s = np.clip(lum_c + cl * d * eff, 0.0, 1.0)
            ratio = np.clip(lum_s / np.maximum(lum_c, 1e-4), 0.72, 1.32)
            img = np.clip(img * ratio[..., None], 0.0, 1.0)

    return img


def grade_image(img, cfg, face_box=None, face_lift=0.0, portrait_beauty=0.0, spotlights=None):
    H, W, _ = img.shape
    scale = max(W, H) / 1024.0
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    xn = xx / W
    yn = yy / H

    # 0. Pre-Dehaze 8-bit Flat-Sky Debanding (strictly flat zero-gradient sky interior,
    #    leaves 100% of cloud edges, mountains, trees, and faces razor-sharp with ZERO halos!)
    if cfg.get("dehaze", 0.0) > 0.20 or cfg.get("sky_nd", 0.0) > 0.15:
        lum0 = 0.2126 * img[..., 0] + 0.7152 * img[..., 1] + 0.0722 * img[..., 2]
        gx0 = np.abs(np.diff(lum0, axis=1, prepend=lum0[:, :1]))
        gy0 = np.abs(np.diff(lum0, axis=0, prepend=lum0[:1, :]))
        grad0 = blur_arr(np.clip(np.sqrt(gx0 * gx0 + gy0 * gy0) * 50.0, 0.0, 1.0), radius=max(5.0, 8.0 * scale))
        flat_region = smoothstep(0.14, 0.025, grad0) * smoothstep(0.14, 0.28, lum0) * smoothstep(0.85, 0.65, lum0)
        debanded = blur_arr(img, radius=max(3.5, 5.0 * scale))
        img = img * (1.0 - 0.75 * flat_region[..., None]) + debanded * (0.75 * flat_region[..., None])

    # 1. Exposure (EV)
    ev = cfg.get("exposure", 0.0)
    if abs(ev) > 1e-4:
        img = np.clip(img * (2.0 ** ev), 0.0, 1.0)

    # 2. Clean White Balance (highlight-protected)
    warmth = cfg.get("warmth", 0.0)
    tint = cfg.get("tint", 0.0)
    if abs(warmth) > 1e-4 or abs(tint) > 1e-4:
        lum = 0.2126 * img[..., 0] + 0.7152 * img[..., 1] + 0.0722 * img[..., 2]
        prot = smoothstep(0.99, 0.80, lum)[..., None]
        gains = np.array([1.0 + warmth - 0.35 * tint, 1.0 + tint, 1.0 - warmth - 0.35 * tint], dtype=np.float32)
        img = np.clip(img * (1.0 - prot) + (img * gains) * prot, 0.0, 1.0)

    # 3. Graduated Sky ND Filter (Award-winning depth: deepens upper sky zenith so sunlit peaks POP!)
    sky_nd = cfg.get("sky_nd", 0.0)
    if sky_nd > 1e-4:
        h0, s0, v0 = rgb_to_hsv(img)
        h0_deg = h0 * 360.0
        # Stronger on upper sky/clouds (top 38% of frame), biased toward cool sky/clouds rather than golden rock
        y_ramp = smoothstep(0.42, 0.0, yn)
        sky_affinity = np.clip(0.55 + 0.45 * hue_weight(h0_deg, 210.0, 55.0) - 0.45 * hue_weight(h0_deg, 38.0, 35.0), 0.15, 1.0)
        nd_w = y_ramp * sky_affinity * smoothstep(0.18, 0.42, v0)
        # Deepen exposure smoothly (-0.55 EV at zenith for sky_nd=0.35) and gently enrich deep cobalt sky saturation
        nd_factor = np.power(2.0, -1.15 * sky_nd * nd_w)
        img_nd = np.clip(img * nd_factor[..., None], 0.0, 1.0)
        # Enrich deep blue richness in the ND-darkened zenith sky
        h_nd, s_nd, v_nd = rgb_to_hsv(img_nd)
        w_sky_blue = hue_weight(h_nd * 360.0, 212.0, 38.0)
        s_nd = np.clip(s_nd * (1.0 + 0.30 * sky_nd * y_ramp * w_sky_blue), 0.0, 1.0)
        img = hsv_to_rgb(h_nd, s_nd, v_nd)

    # 4. Edge-Aware Shadow Lift & Highlight Recovery
    sh = cfg.get("shadow_lift", 0.0)
    hi = cfg.get("highlight_recover", 0.0)
    if abs(sh) > 1e-4 or abs(hi) > 1e-4:
        lum = 0.2126 * img[..., 0] + 0.7152 * img[..., 1] + 0.0722 * img[..., 2]
        lum_low = blur_arr(lum, radius=max(8.0, 18.0 * scale))
        lum_new = lum.copy()
        if sh > 0:
            sh_w = smoothstep(0.46, 0.08, lum_low) * smoothstep(0.015, 0.06, lum)
            lum_new = np.power(np.clip(lum_new, 1e-4, 1.0), 1.0 - 0.36 * sh * sh_w)
        if hi > 0:
            hi_ex = np.maximum(lum_new - 0.68, 0.0)
            lum_new = np.where(
                lum_new > 0.68,
                0.68 + hi_ex * (1.0 - 0.24 * hi) / (1.0 + 0.45 * hi * hi_ex),
                lum_new,
            )
        ratio = np.clip(lum_new / np.maximum(lum, 1e-4), 0.62, 1.75)
        img = np.clip(img * ratio[..., None], 0.0, 1.0)

    # 5. Luminance-Preserving Dehaze (Carves dramatic depth out of misty mountains!)
    dehaze = cfg.get("dehaze", 0.0)
    if dehaze > 1e-4:
        lum = 0.2126 * img[..., 0] + 0.7152 * img[..., 1] + 0.0722 * img[..., 2]
        haze_zone = smoothstep(0.06, 0.18, lum) * smoothstep(0.92, 0.66, lum)
        gamma = 1.0 + 0.38 * dehaze * haze_zone
        lum_d = np.power(np.clip(lum, 1e-4, 1.0), gamma)
        lum_low = blur_arr(lum_d, radius=max(8.0, 14.0 * scale))
        dehaze_edge_guard = smoothstep(0.26, 0.07, np.abs(lum_d - lum_low))
        lum_d = np.clip(lum_d + 0.28 * dehaze * np.clip(lum_d - lum_low, -0.05, 0.05) * haze_zone * dehaze_edge_guard, 0.0, 1.0)
        ratio = np.clip(lum_d / np.maximum(lum, 1e-4), 0.62, 1.34)
        img = np.clip(img * ratio[..., None], 0.0, 1.0)

    # 6. Selective HSL Color Refinement (Cobalt Sky, Aqua De-Green, Yellow-to-Bronze, Autumn Red Glow, Vibrance)
    h, s, v = rgb_to_hsv(img)
    h_deg = h * 360.0

    w_aqua = hue_weight(h_deg, 172.0, 32.0)
    w_cyan = hue_weight(h_deg, 190.0, 30.0)
    w_blue = hue_weight(h_deg, 215.0, 32.0)
    w_gold = hue_weight(h_deg, 38.0, 32.0)
    w_yellow = hue_weight(h_deg, 56.0, 20.0)
    w_red_autumn = np.maximum(hue_weight(h_deg, 14.0, 20.0), hue_weight(h_deg, 355.0, 14.0))

    non_black = smoothstep(0.04, 0.14, v)
    b_shift = cfg.get("blue_hue_shift", 0.0)
    aqua_fix = cfg.get("aqua_fix", 0.0)
    y2b = cfg.get("yellow_to_bronze", 0.0)
    red_glow = cfg.get("red_glow", 0.0)

    # Shift lemon-yellow sunrise peaks subtly toward rich amber-gold (-7 deg) so gold looks rich, never neon lemon!
    g_boost = cfg.get("gold_boost", 0.0)
    g_hue_shift = -7.5 * min(1.0, g_boost / 0.35) * hue_weight(h_deg, 46.0, 24.0) * smoothstep(0.38, 0.80, v)
    # Aqua-fix pulls digital green-cyan haze cleanly toward pure sky blue (+18 deg)
    aqua_shift = 18.0 * aqua_fix * w_aqua * smoothstep(0.25, 0.65, v)
    # Yellow-to-bronze pulls harsh mustard/canary yellow railings toward refined warm antique bronze (-16 deg)
    y2b_shift = -16.0 * y2b * w_yellow * smoothstep(0.18, 0.45, s)
    h_new = ((h_deg + (b_shift * w_cyan + 0.45 * b_shift * w_blue + g_hue_shift + aqua_shift + y2b_shift) * non_black) % 360.0) / 360.0

    c_desat = cfg.get("cyan_desat", 0.0)
    b_desat = cfg.get("blue_desat", 0.0)
    vib = cfg.get("vibrance", 0.0)

    sat_mult = 1.0 - (c_desat * w_cyan + b_desat * w_blue + 0.45 * aqua_fix * w_aqua) * non_black
    sat_mult = sat_mult - (0.58 * y2b * w_yellow * smoothstep(0.18, 0.45, s)) * non_black
    sat_mult = sat_mult + g_boost * w_gold * smoothstep(0.22, 0.60, v) * non_black
    if red_glow > 1e-4:
        # Enrich & brighten autumn crimson/copper foliage without affecting pale skin (s > 0.24 guard)
        foliage_w = w_red_autumn * smoothstep(0.22, 0.42, s) * smoothstep(0.06, 0.20, v) * smoothstep(0.92, 0.72, v)
        sat_mult = sat_mult + 0.28 * red_glow * foliage_w
    if abs(vib) > 1e-4:
        skin_guard = 1.0 - 0.60 * hue_weight(h_deg, 22.0, 24.0)
        sat_mult = sat_mult + vib * (1.0 - s) * skin_guard * non_black

    s_new = np.clip(s * sat_mult, 0.0, 1.0)
    # Deepen bright electric blue sky & slightly boost golden peak luminance so gold gleams!
    v_new = v * (1.0 - 0.06 * (b_desat / 0.20) * w_blue * smoothstep(0.38, 0.78, s) * non_black)
    if y2b > 1e-4:
        v_new = v_new * (1.0 - 0.16 * y2b * w_yellow * smoothstep(0.18, 0.45, s) * non_black)
    if red_glow > 1e-4:
        foliage_lift = w_red_autumn * smoothstep(0.24, 0.44, s) * smoothstep(0.05, 0.16, v) * smoothstep(0.68, 0.34, v)
        v_new = np.power(np.clip(v_new, 1e-4, 1.0), 1.0 - 0.34 * red_glow * foliage_lift)
    if g_boost > 0.15:
        v_new = v_new * (1.0 + 0.06 * min(1.0, g_boost / 0.35) * w_gold * smoothstep(0.45, 0.82, v) * smoothstep(0.98, 0.86, v))
    img = hsv_to_rgb(h_new, s_new, np.clip(v_new, 0.0, 1.0))

    # 7. Native 4K Multi-Scale Optical Clarity (Edge-Safe: Chiseled Rock & Glacier Relief, ZERO Cloud Halos!)
    clarity = cfg.get("clarity", 0.0)
    if clarity > 1e-4:
        lum = 0.2126 * img[..., 0] + 0.7152 * img[..., 1] + 0.0722 * img[..., 2]
        b_fine = blur_arr(lum, radius=max(1.2, 2.0 * scale))
        b_med = blur_arr(lum, radius=max(3.0, 5.5 * scale))
        b_mac = blur_arr(lum, radius=max(8.0, 14.0 * scale))
        d_fine = np.clip(lum - b_fine, -0.035, 0.035)
        d_med = np.clip(lum - b_med, -0.042, 0.042)
        d_mac = np.clip(lum - b_mac, -0.038, 0.038)
        # Suppress wide macro clarity right next to extreme sky/cloud contrast jumps (prevents dark HDR halos!)
        macro_edge_guard = smoothstep(0.28, 0.08, np.abs(lum - b_mac))
        mid_w = smoothstep(0.07, 0.20, lum) * smoothstep(0.95, 0.74, lum)
        lum_c = np.clip(lum + clarity * (0.40 * d_fine + 0.65 * d_med + 0.40 * d_mac * macro_edge_guard) * mid_w, 0.0, 1.0)
        ratio = np.clip(lum_c / np.maximum(lum, 1e-4), 0.78, 1.25)
        img = np.clip(img * ratio[..., None], 0.0, 1.0)

    # 8. Darkroom Sculpted Dodge & Burn Spotlights (Before Orton & Split Toning!)
    if spotlights:
        img = apply_spotlights(img, spotlights, scale)

    # 9. 3-Way Fine-Art Split Toning (Hue-Protected: Deep Cool Slate-Cobalt Shadows vs Warm Gold Highlights
    #    NEVER muddies blue skies or turns cyan clouds olive-green!)
    sh_cool = cfg.get("shadow_cool", 0.0)
    hi_warm = cfg.get("hi_warm", 0.0)
    if sh_cool > 1e-4 or hi_warm > 1e-4:
        lum = 0.2126 * img[..., 0] + 0.7152 * img[..., 1] + 0.0722 * img[..., 2]
        h_st, s_st, _ = rgb_to_hsv(img)
        h_st_deg = h_st * 360.0
        # Protect blue/cyan sky & cloud shadows from yellow/olive contamination!
        cool_sky_guard = 1.0 - hue_weight(h_st_deg, 205.0, 52.0) * smoothstep(0.06, 0.22, s_st)
        sh_w = smoothstep(0.42, 0.12, lum) * smoothstep(0.02, 0.08, lum) * sh_cool
        hi_w = smoothstep(0.48, 0.76, lum) * smoothstep(0.97, 0.84, lum) * hi_warm * cool_sky_guard
        tone_shift = np.stack([
            -0.026 * sh_w + 0.038 * hi_w,
            -0.008 * sh_w + 0.014 * hi_w,
            +0.034 * sh_w - 0.024 * hi_w,
        ], axis=-1)
        img = np.clip(img + tone_shift, 0.0, 1.0)

    # 10. Authentic Fine-Art Orton Atmospheric Glow (Dreamy luminous highlights, ZERO loss of 4K sharp edges!)
    orton = cfg.get("orton", 0.0)
    if orton > 1e-4:
        lum = 0.2126 * img[..., 0] + 0.7152 * img[..., 1] + 0.0722 * img[..., 2]
        # Isolate luminous highlights/mid-bright glow (sunlit peaks, bright mist, glowing clouds)
        hi_iso = img * smoothstep(0.42, 0.80, lum)[..., None]
        # Boost contrast & subtle warmth on the glow layer, then blur broadly
        glow = blur_arr(np.power(np.clip(hi_iso, 1e-4, 1.0), 0.88), radius=max(14.0, 26.0 * scale))
        # Soft-Screen blend strictly proportional to orton strength (retains razor-sharp 4K base!)
        screen_glow = 1.0 - (1.0 - img) * (1.0 - glow * (0.55 * orton))
        # Also slight dark-shadow anchor in Orton so contrast deepens instead of washing out
        img = np.clip(img * (1.0 - 0.15 * orton) + screen_glow * (0.15 * orton) + (screen_glow - img) * (0.45 * orton), 0.0, 1.0)

    # 11. Restrained Native 4K Portrait Beauty & Editorial Warm Backlit Face Lift
    if face_box and (face_lift > 0 or portrait_beauty > 0):
        img = apply_portrait_beauty(img, face_box, face_lift, portrait_beauty, warm_bounce=max(0.25, hi_warm))

    # 12. Cinematic Vignette & Bottom Foreground Burn (Directs eye straight to the hero!)
    vig = cfg.get("vignette", 0.0)
    bot_burn = cfg.get("bottom_burn", 0.0)
    if vig > 1e-4 or bot_burn > 1e-4:
        dx = (xn - 0.5) * 1.15
        dy = (yn - 0.46) * 1.05
        r2 = dx * dx + dy * dy
        vig_mask = smoothstep(0.18, 0.78, r2) * vig
        bot_mask = smoothstep(0.76, 1.0, yn) * bot_burn
        burn_total = np.clip(vig_mask * 0.42 + bot_mask * 0.45, 0.0, 0.65)
        img = np.clip(img * (1.0 - burn_total[..., None]), 0.0, 1.0)

    # 13. Filmic Chiaroscuro S-Curve + Subtle Velvet Black Floor + Fine Organic 4K Grain
    contrast = cfg.get("contrast", 0.0)
    if contrast > 1e-4:
        s_curve = img - (0.052 * contrast) * np.sin(2.0 * np.pi * img)
        img = np.clip(s_curve, 0.0, 1.0)

    black_lift = cfg.get("black_lift", 0.0)
    if black_lift > 1e-4:
        lum = 0.2126 * img[..., 0] + 0.7152 * img[..., 1] + 0.0722 * img[..., 2]
        dead_w = smoothstep(0.07, 0.02, lum)[..., None]
        gray = lum[..., None]
        img = img * (1.0 - 0.65 * dead_w) + gray * (0.65 * dead_w)
        img = np.clip(img + black_lift * np.exp(-img / 0.085), 0.0, 1.0)

    grain = cfg.get("grain", 0.0)
    if grain > 1e-4:
        rng = np.random.default_rng(42)
        g_mask = smoothstep(0.96, 0.55, img.mean(axis=2))[..., None]
        g = rng.normal(0.0, grain, size=(H, W, 1)).astype(np.float32)
        img = np.clip(img + g * g_mask, 0.0, 1.0)

    return img


def apply_crop(pil_img, crop_box=None, crop_ratio=None, crop_anchor="0.5,0.5"):
    W, H = pil_img.size
    if crop_box:
        x0, y0, x1, y1 = parse_box(crop_box, W, H)
        return pil_img.crop((x0, y0, x1, y1))
    if crop_ratio:
        a, b = [float(x) for x in crop_ratio.split(":")]
        target_ar = a / b
        cur_ar = W / H
        ax, ay = [float(x) for x in crop_anchor.split(",")]
        if cur_ar > target_ar:
            nw = int(round(H * target_ar))
            nh = H
        else:
            nw = W
            nh = int(round(W / target_ar))
        cx = ax * W
        cy = ay * H
        x0 = max(0, min(W - nw, int(round(cx - nw / 2))))
        y0 = max(0, min(H - nh, int(round(cy - nh / 2))))
        return pil_img.crop((x0, y0, x0 + nw, y0 + nh))
    return pil_img


def main():
    parser = argparse.ArgumentParser(description="Native 4K Lossless Master Photographic Grading Engine")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--preset", choices=list(PRESETS.keys()), default="natural-film")

    for k in [
        "exposure", "shadow_lift", "highlight_recover", "dehaze", "clarity",
        "warmth", "tint", "cyan_desat", "blue_desat", "blue_hue_shift",
        "gold_boost", "vibrance", "contrast", "black_lift", "grain",
        "sky_nd", "orton", "shadow_cool", "hi_warm", "vignette", "bottom_burn",
        "aqua_fix", "yellow_to_bronze", "red_glow",
    ]:
        parser.add_argument(f"--{k.replace('_', '-')}", type=float, default=None)

    parser.add_argument(
        "--spotlight",
        action="append",
        default=[],
        help="Darkroom Dodge/Burn ellipse cx,cy,rx,ry,boost[,warmth[,clarity]] (repeatable)",
    )
    parser.add_argument("--face-box", default="", help="Face bounding box x0,y0,x1,y1 (px or 0..1)")
    parser.add_argument("--face-lift", type=float, default=0.0, help="Backlit face shadow lift (0..1)")
    parser.add_argument("--portrait-beauty", type=float, default=0.0, help="Restrained natural beauty (0..1)")

    parser.add_argument("--rotate", type=float, default=0.0, help="Horizon rotation in degrees (auto-cropped)")
    parser.add_argument("--crop-ratio", default="", help="Aspect ratio crop e.g. 2:1, 16:9, 3:2, 4:3")
    parser.add_argument("--crop-anchor", default="0.5,0.5", help="Normalized crop center cx,cy")
    parser.add_argument("--crop-box", default="", help="Explicit crop box x0,y0,x1,y1 (px or 0..1)")
    parser.add_argument("--quality", type=int, default=96)
    args = parser.parse_args()

    src_pil = Image.open(args.input)
    exif = src_pil.info.get("exif")
    pil = ImageOps.exif_transpose(src_pil).convert("RGB")

    if abs(args.rotate) >= 0.05:
        pil = rotate_inscribed(pil, args.rotate)

    cfg = dict(PRESETS[args.preset])
    for k in [
        "exposure", "shadow_lift", "highlight_recover", "dehaze", "clarity",
        "warmth", "tint", "cyan_desat", "blue_desat", "blue_hue_shift",
        "gold_boost", "vibrance", "contrast", "black_lift", "grain",
        "sky_nd", "orton", "shadow_cool", "hi_warm", "vignette", "bottom_burn",
        "aqua_fix", "yellow_to_bronze", "red_glow",
    ]:
        val = getattr(args, k)
        if val is not None:
            cfg[k] = val

    arr = np.asarray(pil, dtype=np.float32) / 255.0
    graded = grade_image(
        arr,
        cfg,
        face_box=args.face_box if args.face_box else None,
        face_lift=args.face_lift,
        portrait_beauty=args.portrait_beauty,
        spotlights=args.spotlight,
    )
    out_pil = Image.fromarray(np.clip(np.round(graded * 255.0), 0, 255).astype(np.uint8))

    if args.crop_box or args.crop_ratio:
        out_pil = apply_crop(out_pil, crop_box=args.crop_box or None, crop_ratio=args.crop_ratio or None, crop_anchor=args.crop_anchor)

    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    if args.output.lower().endswith(".png"):
        out_pil.save(args.output, compress_level=6)
    else:
        save_kw = {"quality": args.quality, "subsampling": 0}
        if exif:
            save_kw["exif"] = exif
        out_pil.save(args.output, **save_kw)

    print(f"Graded 4K Master saved: {args.output} ({out_pil.width}x{out_pil.height}) [preset={args.preset}]")


if __name__ == "__main__":
    main()
