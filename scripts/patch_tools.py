#!/usr/bin/env python3
"""4K Hybrid Patch-Back Engine:
- extract: Crop aspect-aligned local patch with context margin for full-density AI inpainting.
- blend: Color-match context border ring & 2-band Laplacian/feathered blend AI patch back onto 4K base.
- blend-mask: Blend AI shadow/highlight detail recovery strictly into clipped dark/bright mask on 4K base.
- verify: Build Before/After overview + 100% native-pixel zoom comparison strips for visual QA.
"""

import argparse
import json
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps


def smoothstep(edge0, edge1, x):
    t = np.clip((x - edge0) / (edge1 - edge0 + 1e-8), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def blur_arr(arr, radius):
    if radius <= 0.1:
        return arr.copy()
    u8 = np.clip(arr * 255.0, 0, 255).astype(np.uint8)
    im = Image.fromarray(u8).filter(ImageFilter.GaussianBlur(radius=radius))
    return np.asarray(im, dtype=np.float32) / 255.0


def parse_box(box_str, W, H):
    vals = [float(v.strip()) for v in box_str.split(",")]
    if len(vals) != 4:
        raise ValueError(f"Box must have 4 comma-separated numbers: {box_str}")
    if max(vals) <= 1.0001:
        x0, y0, x1, y1 = int(round(vals[0] * W)), int(round(vals[1] * H)), int(round(vals[2] * W)), int(round(vals[3] * H))
    else:
        x0, y0, x1, y1 = [int(round(v)) for v in vals]
    x0 = max(0, min(W - 1, x0))
    y0 = max(0, min(H - 1, y0))
    x1 = max(x0 + 1, min(W, x1))
    y1 = max(y0 + 1, min(H, y1))
    return x0, y0, x1, y1


def parse_aspect(aspect_str):
    a, b = aspect_str.split(":")
    return float(a) / float(b)


def cmd_extract(args):
    im = ImageOps.exif_transpose(Image.open(args.image)).convert("RGB")
    W, H = im.size
    tx0, ty0, tx1, ty1 = parse_box(args.box, W, H)
    tw, th = tx1 - tx0, ty1 - ty0

    # Expand target box by context margin
    mx = max(int(round(tw * args.margin)), args.min_margin)
    my = max(int(round(th * args.margin)), args.min_margin)
    px0 = max(0, tx0 - mx)
    py0 = max(0, ty0 - my)
    px1 = min(W, tx1 + mx)
    py1 = min(H, ty1 + my)

    pw, ph = px1 - px0, py1 - py0
    # Adjust patch box to match requested aspect ratio (e.g. 16:9 or 4:3) so AI doesn't stretch!
    if args.aspect and args.aspect.lower() != "none":
        target_ar = parse_aspect(args.aspect)
        cur_ar = pw / max(1, ph)
        cx = 0.5 * (px0 + px1)
        cy = 0.5 * (py0 + py1)
        if cur_ar < target_ar:
            new_pw = min(W, int(round(ph * target_ar)))
            new_ph = ph
            if new_pw == W:
                new_ph = max(th, int(round(W / target_ar)))
        else:
            new_ph = min(H, int(round(pw / target_ar)))
            new_pw = pw
            if new_ph == H:
                new_pw = max(tw, int(round(H * target_ar)))

        # Center around previous patch center, clamped to frame bounds and guaranteed to contain target box
        px0 = int(round(cx - new_pw / 2))
        py0 = int(round(cy - new_ph / 2))
        px0 = min(px0, tx0)
        py0 = min(py0, ty0)
        px0 = max(0, min(W - new_pw, px0))
        py0 = max(0, min(H - new_ph, py0))
        px1 = min(W, px0 + new_pw)
        py1 = min(H, py0 + new_ph)
        # Ensure target is still fully inside
        if px1 < tx1:
            shift = tx1 - px1
            px0 = max(0, px0 + shift)
            px1 = min(W, px0 + new_pw)
        if py1 < ty1:
            shift = ty1 - py1
            py0 = max(0, py0 + shift)
            py1 = min(H, py0 + new_ph)

    patch = im.crop((px0, py0, px1, py1))
    out_png = args.out_prefix + ".png"
    out_json = args.out_prefix + ".json"
    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    patch.save(out_png, compress_level=6)

    meta = {
        "source_image": os.path.abspath(args.image),
        "source_size": [W, H],
        "target_box": [tx0, ty0, tx1, ty1],
        "patch_box": [px0, py0, px1, py1],
        "patch_size": [px1 - px0, py1 - py0],
        "aspect": args.aspect,
        "touches_edge": {
            "left": tx0 <= 4,
            "top": ty0 <= 4,
            "right": tx1 >= W - 4,
            "bottom": ty1 >= H - 4,
        },
    }
    with open(out_json, "w") as f:
        json.dump(meta, f, indent=2)

    print(f"Extracted patch: {out_png} ({px1-px0}x{py1-py0}, AR={(px1-px0)/(py1-py0):.3f})")
    print(f"  target_box={meta['target_box']}  patch_box={meta['patch_box']}  touches_edge={meta['touches_edge']}")
    print(f"Metadata saved: {out_json}")


def cmd_blend(args):
    with open(args.meta) as f:
        meta = json.load(f)

    base_pil = ImageOps.exif_transpose(Image.open(args.base)).convert("RGB")
    W, H = base_pil.size
    src_W, src_H = meta["source_size"]
    if (W, H) != (src_W, src_H):
        raise ValueError(f"Base image size {(W, H)} does not match meta source_size {(src_W, src_H)}")

    px0, py0, px1, py1 = meta["patch_box"]
    tx0, ty0, tx1, ty1 = meta["target_box"]
    pw, ph = px1 - px0, py1 - py0

    edited_pil = ImageOps.exif_transpose(Image.open(args.edited)).convert("RGB")
    if edited_pil.size != (pw, ph):
        edited_pil = edited_pil.resize((pw, ph), Image.Resampling.LANCZOS)

    base_arr = np.asarray(base_pil, dtype=np.float32) / 255.0
    orig_patch = base_arr[py0:py1, px0:px1].copy()
    edit_patch = np.asarray(edited_pil, dtype=np.float32) / 255.0

    # Local coordinates of target box inside patch
    ltx0, lty0 = tx0 - px0, ty0 - py0
    ltx1, lty1 = tx1 - px0, ty1 - py0
    touches = meta.get("touches_edge", {"left": False, "top": False, "right": False, "bottom": False})

    # 1. Build context ring mask (pixels inside patch but OUTSIDE dilated target box) for color/exposure alignment
    yy, xx = np.mgrid[0:ph, 0:pw].astype(np.float32)
    f = float(args.feather)

    # Interior-only feather ramps: if target touches the 4K image outer border, keep alpha=1.0 all the way to that border!
    a_left = np.ones((ph, pw), dtype=np.float32) if (touches["left"] and px0 == 0) else smoothstep(max(0.0, ltx0 - f), ltx0 + f * 0.25, xx)
    a_right = np.ones((ph, pw), dtype=np.float32) if (touches["right"] and px1 == W) else smoothstep(min(float(pw), ltx1 + f), ltx1 - f * 0.25, xx)
    a_top = np.ones((ph, pw), dtype=np.float32) if (touches["top"] and py0 == 0) else smoothstep(max(0.0, lty0 - f), lty0 + f * 0.25, yy)
    a_bot = np.ones((ph, pw), dtype=np.float32) if (touches["bottom"] and py1 == H) else smoothstep(min(float(ph), lty1 + f), lty1 - f * 0.25, yy)

    alpha = a_left * a_right * a_top * a_bot
    alpha = blur_arr(alpha, radius=max(2.0, f * 0.22))
    # Re-pin outer border pixels where target touches frame edge to exact 1.0 so edge photobombers never ghost back!
    if touches["left"] and px0 == 0:
        alpha[:, : max(4, int(f * 0.3))] = np.maximum(alpha[:, : max(4, int(f * 0.3))], (a_top * a_bot)[:, : max(4, int(f * 0.3))])
    if touches["right"] and px1 == W:
        s = pw - max(4, int(f * 0.3))
        alpha[:, s:] = np.maximum(alpha[:, s:], (a_top * a_bot)[:, s:])
    if touches["top"] and py0 == 0:
        alpha[: max(4, int(f * 0.3)), :] = np.maximum(alpha[: max(4, int(f * 0.3)), :], (a_left * a_right)[: max(4, int(f * 0.3)), :])
    if touches["bottom"] and py1 == H:
        s = ph - max(4, int(f * 0.3))
        alpha[s:, :] = np.maximum(alpha[s:, :], (a_left * a_right)[s:, :])

    # 2. Color & exposure alignment from outer unaltered context ring (alpha < 0.08)
    ring = alpha < 0.08
    if args.color_match and np.sum(ring) > 500:
        aligned = edit_patch.copy()
        for c in range(3):
            o_vals = orig_patch[..., c][ring]
            e_vals = edit_patch[..., c][ring]
            o_med, e_med = float(np.median(o_vals)), float(np.median(e_vals))
            o_iqr = float(np.percentile(o_vals, 85) - np.percentile(o_vals, 15))
            e_iqr = float(np.percentile(e_vals, 85) - np.percentile(e_vals, 15))
            gain = np.clip(o_iqr / max(e_iqr, 0.02), 0.85, 1.18)
            aligned[..., c] = np.clip((edit_patch[..., c] - e_med) * gain + o_med, 0.0, 1.0)
        edit_patch = aligned
        print("Applied border-ring color/exposure alignment.")

    # 3. 2-Band Laplacian Pyramid Blend for completely invisible lighting/texture transition
    low_r = max(12.0, f * 0.55)
    orig_low = blur_arr(orig_patch, low_r)
    edit_low = blur_arr(edit_patch, low_r)
    orig_hi = orig_patch - orig_low
    edit_hi = edit_patch - edit_low

    alpha_low = blur_arr(alpha, radius=max(6.0, f * 0.45))[..., None]
    alpha_hi = alpha[..., None]

    blended_patch = np.clip(
        (orig_low * (1.0 - alpha_low) + edit_low * alpha_low)
        + (orig_hi * (1.0 - alpha_hi) + edit_hi * alpha_hi),
        0.0,
        1.0,
    )

    out_arr = base_arr.copy()
    out_arr[py0:py1, px0:px1] = blended_patch
    out_u8 = np.clip(np.round(out_arr * 255.0), 0, 255).astype(np.uint8)

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    out_pil = Image.fromarray(out_u8)
    if args.out.lower().endswith(".png"):
        out_pil.save(args.out, compress_level=6)
    else:
        exif = base_pil.info.get("exif")
        save_kw = {"quality": 96, "subsampling": 0}
        if exif:
            save_kw["exif"] = exif
        out_pil.save(args.out, **save_kw)
    print(f"Blended 4K output saved: {args.out} ({W}x{H})")


def cmd_blend_mask(args):
    """Fuse AI shadow or highlight detail synthesis STRICTLY into clipped regions on a 4K base."""
    base_pil = ImageOps.exif_transpose(Image.open(args.base)).convert("RGB")
    W, H = base_pil.size
    ai_pil = ImageOps.exif_transpose(Image.open(args.ai)).convert("RGB")

    if args.ai_crop:
        ax0, ay0, ax1, ay1 = parse_box(args.ai_crop, ai_pil.width, ai_pil.height)
        ai_pil = ai_pil.crop((ax0, ay0, ax1, ay1))

    if ai_pil.size != (W, H):
        ai_pil = ai_pil.resize((W, H), Image.Resampling.LANCZOS)

    base = np.asarray(base_pil, dtype=np.float32) / 255.0
    ai = np.asarray(ai_pil, dtype=np.float32) / 255.0
    lum = 0.2126 * base[..., 0] + 0.7152 * base[..., 1] + 0.0722 * base[..., 2]

    # Spatial region gate
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rx0, ry0, rx1, ry1 = parse_box(args.region, W, H) if args.region else (0, 0, W, H)
    rf = float(args.feather)
    reg_x = smoothstep(rx0 - rf, rx0 + rf, xx) * smoothstep(rx1 + rf, rx1 - rf, xx)
    reg_y = smoothstep(ry0 - rf, ry0 + rf, yy) * smoothstep(ry1 + rf, ry1 - rf, yy)
    if rx0 == 0:
        reg_x = np.where(xx < rx0 + rf, 1.0, reg_x)
    if rx1 == W:
        reg_x = np.where(xx > rx1 - rf, 1.0, reg_x)
    if ry0 == 0:
        reg_y = np.where(yy < ry0 + rf, 1.0, reg_y)
    if ry1 == H:
        reg_y = np.where(yy > ry1 - rf, 1.0, reg_y)
    spatial = reg_x * reg_y

    if args.mode == "shadow":
        # Strictly select crushed/deep shadow pixels in 4K original (preserving 100% 4K bright mountains/sky!)
        clip_mask = smoothstep(args.thresh + 0.035, max(0.0, args.thresh - 0.02), lum)
        if args.erode > 0:
            # Erode mask inward from high-contrast ridge edges to prevent bright-sky pixels from AI leaking in
            k = int(args.erode) * 2 + 1
            cm_u8 = np.clip(clip_mask * 255.0, 0, 255).astype(np.uint8)
            clip_mask = np.asarray(Image.fromarray(cm_u8).filter(ImageFilter.MinFilter(size=k)), dtype=np.float32) / 255.0
    else:
        clip_mask = smoothstep(args.thresh - 0.05, min(1.0, args.thresh + 0.02), lum)

    mask = blur_arr(clip_mask * spatial, radius=max(2.0, args.mask_blur))
    # Prevent leaking onto bright areas adjacent to dark ridge (sharp edge guard for shadows!)
    if args.mode == "shadow":
        mask = mask * smoothstep(args.thresh + 0.06, args.thresh + 0.005, lum)

    # Optional backlit shadow density & cool tone polish on the AI layer before fusion
    ai_adj = ai.copy()
    if args.darken > 0:
        ai_adj = np.power(np.clip(ai_adj, 1e-4, 1.0), 1.0 + args.darken)
    if args.cool_balance > 0:
        gains = np.array([1.0 - 0.07 * args.cool_balance, 1.0 - 0.01 * args.cool_balance, 1.0 + 0.06 * args.cool_balance], dtype=np.float32)
        ai_adj = np.clip(ai_adj * gains, 0.0, 1.0)
    if args.detail_boost > 0:
        ai_blur = blur_arr(ai_adj, radius=2.2)
        ai_adj = np.clip(ai_adj + args.detail_boost * (ai_adj - ai_blur), 0.0, 1.0)

    # Subtle matching micro-grain on AI patch so upscaled AI forest matches 4K camera grain texture
    if args.grain > 0:
        rng = np.random.default_rng(7)
        g = rng.normal(0.0, args.grain, size=(H, W, 1)).astype(np.float32)
        ai_adj = np.clip(ai_adj + g, 0.0, 1.0)

    out = base * (1.0 - mask[..., None]) + ai_adj * mask[..., None]
    out_u8 = np.clip(np.round(out * 255.0), 0, 255).astype(np.uint8)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    out_pil = Image.fromarray(out_u8)
    if args.out.lower().endswith(".png"):
        out_pil.save(args.out, compress_level=6)
    else:
        exif = base_pil.info.get("exif")
        save_kw = {"quality": 96, "subsampling": 0}
        if exif:
            save_kw["exif"] = exif
        out_pil.save(args.out, **save_kw)
    print(f"Mask-fused 4K output saved: {args.out} ({W}x{H}), mask coverage={mask.mean()*100:.1f}%")


def cmd_verify(args):
    b_pil = ImageOps.exif_transpose(Image.open(args.before)).convert("RGB")
    a_pil = ImageOps.exif_transpose(Image.open(args.after)).convert("RGB")

    # Overview row (scaled neatly to 1600px total width: Left=Before, Right=After)
    ov_w = 800
    b_ov = b_pil.copy()
    b_ov.thumbnail((ov_w, ov_w), Image.Resampling.LANCZOS)
    a_ov = a_pil.copy()
    a_ov.thumbnail((ov_w, ov_w), Image.Resampling.LANCZOS)

    pad = 12
    row_h = max(b_ov.height, a_ov.height) + 28
    total_w = b_ov.width + a_ov.width + pad * 3

    zoom_rows = []
    if args.zoom_boxes:
        for z_str in [s.strip() for s in args.zoom_boxes.split(";") if s.strip()]:
            bx0, by0, bx1, by1 = parse_box(z_str, b_pil.width, b_pil.height)
            ax0, ay0, ax1, ay1 = parse_box(z_str, a_pil.width, a_pil.height)
            zb = b_pil.crop((bx0, by0, bx1, by1))
            za = a_pil.crop((ax0, ay0, ax1, ay1))
            # Fit each side cleanly into half width while staying as close to 100% pixels as possible
            max_zw = (total_w - pad * 3) // 2
            if zb.width > max_zw:
                zb.thumbnail((max_zw, max_zw), Image.Resampling.LANCZOS)
            if za.width > max_zw:
                za.thumbnail((max_zw, max_zw), Image.Resampling.LANCZOS)
            zoom_rows.append((z_str, zb, za))

    total_h = pad + row_h + sum(max(zb.height, za.height) + 28 + pad for _, zb, za in zoom_rows) + pad
    canvas = Image.new("RGB", (total_w, total_h), (20, 20, 24))
    draw = ImageDraw.Draw(canvas)

    # Paste overview
    y = pad
    draw.text((pad, y), f"BEFORE ({b_pil.width}x{b_pil.height})", fill=(220, 220, 220))
    draw.text((pad * 2 + b_ov.width, y), f"AFTER ({a_pil.width}x{a_pil.height})", fill=(140, 235, 170))
    canvas.paste(b_ov, (pad, y + 22))
    canvas.paste(a_ov, (pad * 2 + b_ov.width, y + 22))
    y += row_h + pad

    for z_str, zb, za in zoom_rows:
        draw.text((pad, y), f"100% ZOOM BEFORE [{z_str}]", fill=(220, 220, 220))
        draw.text((pad * 2 + (total_w - pad * 3) // 2, y), f"100% ZOOM AFTER [{z_str}]", fill=(140, 235, 170))
        canvas.paste(zb, (pad, y + 22))
        canvas.paste(za, (pad * 2 + (total_w - pad * 3) // 2, y + 22))
        y += max(zb.height, za.height) + 28 + pad

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    canvas.save(args.out, quality=94, subsampling=0)
    print(f"Verification sheet saved: {args.out}")


def main():
    parser = argparse.ArgumentParser(description="4K Hybrid Patch-Back & Verification Toolkit")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_ex = sub.add_parser("extract", help="Extract aspect-padded local patch around edit target")
    p_ex.add_argument("--image", required=True)
    p_ex.add_argument("--box", required=True, help="Target box x0,y0,x1,y1 (pixels or 0..1)")
    p_ex.add_argument("--aspect", default="16:9", help="Target aspect ratio (e.g. 16:9, 4:3, 1:1, or none)")
    p_ex.add_argument("--margin", type=float, default=0.35, help="Context margin ratio around target box")
    p_ex.add_argument("--min-margin", type=int, default=140, help="Minimum pixel context margin")
    p_ex.add_argument("--out-prefix", required=True)

    p_bl = sub.add_parser("blend", help="Color-align & seamlessly blend AI patch back onto 4K base")
    p_bl.add_argument("--base", required=True)
    p_bl.add_argument("--meta", required=True)
    p_bl.add_argument("--edited", required=True)
    p_bl.add_argument("--feather", type=float, default=48.0)
    p_bl.add_argument("--no-color-match", dest="color_match", action="store_false", default=True)
    p_bl.add_argument("--out", required=True)

    p_bm = sub.add_parser("blend-mask", help="Blend AI shadow/highlight recovery strictly into clipped mask")
    p_bm.add_argument("--base", required=True)
    p_bm.add_argument("--ai", required=True)
    p_bm.add_argument("--ai-crop", default="", help="Optional crop box on AI image before scaling to base")
    p_bm.add_argument("--mode", choices=["shadow", "highlight"], default="shadow")
    p_bm.add_argument("--thresh", type=float, default=0.13)
    p_bm.add_argument("--region", default="", help="Optional spatial region x0,y0,x1,y1")
    p_bm.add_argument("--feather", type=float, default=60.0)
    p_bm.add_argument("--mask-blur", type=float, default=6.0)
    p_bm.add_argument("--erode", type=int, default=0, help="Erode shadow mask inward (pixels) to prevent ridge seam")
    p_bm.add_argument("--darken", type=float, default=0.0)
    p_bm.add_argument("--cool-balance", type=float, default=0.0)
    p_bm.add_argument("--detail-boost", type=float, default=0.25)
    p_bm.add_argument("--grain", type=float, default=0.004)
    p_bm.add_argument("--out", required=True)

    p_vr = sub.add_parser("verify", help="Build Before/After overview + 100% zoom inspection strip")
    p_vr.add_argument("--before", required=True)
    p_vr.add_argument("--after", required=True)
    p_vr.add_argument("--zoom-boxes", default="", help="Semicolon-separated boxes x0,y0,x1,y1")
    p_vr.add_argument("--out", required=True)

    args = parser.parse_args()
    if args.cmd == "extract":
        cmd_extract(args)
    elif args.cmd == "blend":
        cmd_blend(args)
    elif args.cmd == "blend-mask":
        cmd_blend_mask(args)
    elif args.cmd == "verify":
        cmd_verify(args)


if __name__ == "__main__":
    main()
