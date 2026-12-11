# travel-photo-retouch

**4K/8K Hybrid Lossless Travel Photography Retouching Skill** for AI coding & multimodal agents (Antigravity / Claude Code / Codex / Cursor).

Preserves **100% native 4K/8K optical sharpness, EXIF metadata, and authentic facial identity** by combining:
1. **Art-Director Visual Audit** — Negative-element scan (bystanders, trash, napkins, watermarks, poles, distracting props), compositional geometry re-architecture (`2.1:1`, `16:10`, `16:9`, `3:2`, `4:3`), and scene-matched emotional color palettes.
2. **Localized Aspect-Padded AI Patch-Back (`scripts/patch_tools.py`)** — Extracts tight `16:9` / `4:3` / `3:4` patches around clutter or bystanders so generative models concentrate full resolution locally, then seamlessly color-aligns and blends them back into the native 4K/8K base.
3. **32-bit Float Photographic Grading Engine (`scripts/grade_4k.py`)** — Zero 8-bit sky banding, Graduated Sky ND, Hue-Protected 3-Way Split Toning, Orton Atmospheric Glow, Darkroom Dodge & Burn Spotlights, Native-4K Frequency-Separation Portrait Beauty, and surgical element-level HSL controls (`--aqua-fix`, `--yellow-to-bronze`, `--red-glow`) with automatic 8K wide-blur acceleration.
4. **Mandatory Multimodal Visual QA** — Generates Before/After & 100% native-pixel zoom sheets before delivery.

## Directory Structure

```text
travel-photo-retouch/
├── SKILL.md                       # Agent runbook & Art-Director workflow
├── references/
│   └── retouch_presets.md         # Master presets, surgical HSL flags & inpainting prompts
├── scripts/
│   ├── inspect_folder.py          # Batch folder scanner & labeled contact sheet builder
│   ├── grade_4k.py                # 32-bit float native 4K/8K grading & cropping engine
│   └── patch_tools.py             # Aspect-padded extract, color-aligned blend, mask-fuse & QA
└── requirements.txt
```

## Quick Install (Agent Skill)

Clone into your agent's global skills directory:

```bash
git clone https://github.com/parvisandris660-collab/travel-photo-retouch.git ~/.gemini/config/skills/travel-photo-retouch
pip install -r ~/.gemini/config/skills/travel-photo-retouch/requirements.txt
```

## Presets Included

- `award-sunrise-editorial` — Golden sunrise peaks & backlit portraits
- `award-alpine-drama` — High-contrast chiaroscuro snow peaks
- `sunny-coastal-film` — Bright breezy lakes, seagulls & sunlit skies
- `autumn-oil-painting` — Luminous maple/metasequoia foliage & warm afternoon air
- `warm-afternoon-film` — Cozy windows, cafés, de-greened haze & soft rooftops
- `alpine-cinematic` / `golden-sunrise` / `valley-water` / `snow-fog` / `natural-film`
