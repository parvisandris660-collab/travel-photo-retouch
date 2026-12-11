#!/usr/bin/env python3
"""Inspect a travel photo folder or single image: resolutions, clipping stats, and labeled contact sheet."""

import argparse
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageOps

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff"}


def analyze_image(path):
    with Image.open(path) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        w, h = im.size
        # Downsample slightly for fast accurate stats
        small = im.copy()
        small.thumbnail((960, 960), Image.Resampling.BILINEAR)
        arr = np.asarray(small, dtype=np.float32)

    lum = 0.2126 * arr[..., 0] + 0.7152 * arr[..., 1] + 0.0722 * arr[..., 2]
    p5, p50, p95 = np.percentile(lum, [5, 50, 95])
    dead_black_pct = float(np.mean(lum < 10.0) * 100.0)
    deep_shadow_pct = float(np.mean(lum < 25.0) * 100.0)
    blown_hi_pct = float(np.mean(lum > 246.0) * 100.0)
    mean_rgb = arr.mean(axis=(0, 1))
    size_mb = os.path.getsize(path) / (1024.0 * 1024.0)

    flags = []
    if dead_black_pct > 15.0:
        flags.append(f"DEAD_BLACK({dead_black_pct:.0f}%)")
    elif deep_shadow_pct > 25.0:
        flags.append(f"HEAVY_SHADOW({deep_shadow_pct:.0f}%)")
    if blown_hi_pct > 6.0:
        flags.append(f"BLOWN_HI({blown_hi_pct:.0f}%)")
    if mean_rgb[2] - mean_rgb[0] > 28:
        flags.append("COOL_BLUE_CAST")
    elif mean_rgb[0] - mean_rgb[2] > 28:
        flags.append("WARM_CAST")
    if p95 - p5 < 110:
        flags.append("LOW_CONTRAST/HAZY")

    return {
        "path": path,
        "name": os.path.basename(path),
        "width": w,
        "height": h,
        "size_mb": size_mb,
        "p5": p5,
        "p50": p50,
        "p95": p95,
        "dead_black_pct": dead_black_pct,
        "blown_hi_pct": blown_hi_pct,
        "mean_rgb": tuple(round(float(x), 1) for x in mean_rgb),
        "flags": flags,
    }


def make_contact_sheet(infos, out_path, cols=2, tile_w=640, tile_h=360, pad=16):
    n = len(infos)
    cols = min(cols, max(1, n))
    rows = (n + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tile_w + (cols + 1) * pad, rows * tile_h + (rows + 1) * pad), (18, 18, 22))
    draw = ImageDraw.Draw(sheet)

    for idx, info in enumerate(infos):
        with Image.open(info["path"]) as im:
            im = ImageOps.exif_transpose(im).convert("RGB")
            im.thumbnail((tile_w, tile_h), Image.Resampling.LANCZOS)
            c, r = idx % cols, idx // cols
            x = pad + c * (tile_w + pad)
            y = pad + r * (tile_h + pad)
            ox = x + (tile_w - im.width) // 2
            oy = y + (tile_h - im.height) // 2
            sheet.paste(im, (ox, oy))

        label = f"[{idx+1}] {info['name']} ({info['width']}x{info['height']})"
        draw.rectangle([x, y, x + min(tile_w, len(label) * 7 + 16), y + 24], fill=(0, 0, 0))
        draw.text((x + 6, y + 5), label, fill=(255, 255, 255))

        if info["flags"]:
            f_str = " | ".join(info["flags"])
            draw.rectangle([x, y + tile_h - 22, x + min(tile_w, len(f_str) * 7 + 14), y + tile_h], fill=(20, 20, 28))
            draw.text((x + 6, y + tile_h - 17), f_str, fill=(255, 210, 120))

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    sheet.save(out_path, quality=92)
    return out_path


def main():
    parser = argparse.ArgumentParser(description="Inspect photo folder or image for 4K retouching diagnosis.")
    parser.add_argument("target", help="Folder path or single image file path")
    parser.add_argument("--out-dir", default="/tmp/retouch_inspect", help="Directory for contact sheet")
    parser.add_argument("--cols", type=int, default=2, help="Contact sheet columns")
    args = parser.parse_args()

    if not os.path.exists(args.target):
        print(f"Error: path not found: {args.target}", file=sys.stderr)
        sys.exit(1)

    if os.path.isfile(args.target):
        paths = [args.target]
    else:
        paths = sorted(
            os.path.join(args.target, f)
            for f in os.listdir(args.target)
            if not f.startswith(".") and os.path.splitext(f)[1].lower() in IMAGE_EXTS
        )

    if not paths:
        print("No supported image files found.")
        sys.exit(0)

    infos = [analyze_image(p) for p in paths]
    print(f"Found {len(infos)} image(s):\n")
    for idx, info in enumerate(infos, 1):
        flag_txt = ", ".join(info["flags"]) if info["flags"] else "BALANCED"
        print(
            f"[{idx}] {info['name']:30s} | {info['width']}x{info['height']} ({info['size_mb']:.2f}MB) "
            f"| L(p5/p50/p95)={info['p5']:.0f}/{info['p50']:.0f}/{info['p95']:.0f} "
            f"| black<10:{info['dead_black_pct']:.1f}% hi>246:{info['blown_hi_pct']:.1f}% "
            f"| RGB={info['mean_rgb']} | {flag_txt}"
        )

    sheet_path = os.path.join(args.out_dir, "contact_sheet.jpg")
    make_contact_sheet(infos, sheet_path, cols=args.cols)
    print(f"\nContact sheet saved: {sheet_path}")


if __name__ == "__main__":
    main()
