---
name: travel-photo-retouch
description: >-
  4K hybrid lossless travel photography retouching workflow for personal portraits and
  landscapes (single photos or folders such as camera/Insta360 exports). Use when the user
  wants to color grade, refine composition/cropping, apply restrained natural portrait beauty
  retouching, recover crushed shadows or blown highlights, or remove distracting bystanders
  and clutter while strictly preserving native 4K optical resolution and facial identity.
---

# 4K Hybrid Lossless Travel Photo Retouching

A production workflow for real high-resolution travel photos (3K/4K/RAW-exported JPG/PNG) that preserves **100% native optical sharpness and authentic facial identity** instead of letting generative models downscale or repaint the entire image.

## Core Rule: Native 4K Base + Localized AI Patch-Back

Never send a full 4K photograph to an image-generation model and deliver its ~1344×756 output directly—that throws away ~85–90% of real optical pixels and causes painterly smudging or facial drift.

Always follow this separation of responsibilities:

| Task | Engine | Resolution Behavior |
| :--- | :--- | :--- |
| **Color grading, dehaze, HSL, exposure, film curve** | Local `float32` pipeline ([grade_4k.py](./scripts/grade_4k.py)) | 100% native 4K lossless |
| **Composition & horizon/aspect crop** | Local crop in [grade_4k.py](./scripts/grade_4k.py) | 100% native pixels retained |
| **Restrained portrait beauty (brighten dull skin, soften blemishes/under-eye shadows)** | Local frequency-preserving portrait lift OR tight face-free / low-strength local patch | Preserves 100% identity, pores, eyes, hair |
| **Remove bystanders, signs, trash, clutter** | Crop `16:9` / `4:3` local patch ([patch_tools.py](./scripts/patch_tools.py)) → AI inpaint → color-aligned feathered blend back | Full AI resolution concentrated on small box = true 4K density; untouched 90% stays native 4K |
| **Recover dead-black shadows / blown sky** | AI detail synthesis → `blend-mask` strictly into clipped dark/bright mask on 4K base | Native 4K peaks/subjects untouched; details added only where camera clipped |

---

## Step-by-Step Workflow

### Step 1: Inspect & Diagnose (Always Read Real Files on Disk)

If the user points to a folder or photo path, run [inspect_folder.py](./scripts/inspect_folder.py) to inspect native resolution, shadow/highlight clipping percentages, and generate a labeled contact sheet:

```bash
python3 scripts/inspect_folder.py "<folder_or_file>" --out-dir "<work_dir>"
```

View the contact sheet with `read_file` and perform a **Mandatory Art-Director Visual Audit** before touching a single slider:

1. **Negative-Element Scan (Think Beyond Just Tourists!)**:
   Inspect all four corners, edges, foreground props, and subject clothing for ANY element that actively hurts elegance, focus, or atmosphere:
   - *Foreground/edge intruders*: blurred bright napkins/tissues, clipped shoe tips, random sofa/bag corners, asphalt/curb slivers, grey rocks, concrete bollards, floating water trash/debris, half-cut edge tree trunks.
   - *Visual-noise props*: garish neon/pink plastic bags, dangling white trouser drawstrings, QR-code table coasters, sugar packets, metal poles/wires sticking out of water, distracting camera/brand watermarks sitting on hero reflections (ask user if keeping vs removing watermarks is ambiguous).
   - *Subject/garment polish*: overly harsh, crumpled jacket creases or glaring bright glare spots on railings/glass that pull attention away from the hero.
2. **Compositional Geometry Re-Architecture**:
   Never cling blindly to the original `16:9` frame when cropping elevates storytelling:
   - Place subjects with directional gaze/motion on the opposite golden third (leave 60–70% open runway in the direction they look, reach, or move).
   - Trim dead side margins, blank skies, or cluttered bottom margins cleanly (e.g., `2.1:1` cinema scope for panoramic lakes/windows, `16:10` / `3:2` Leica editorial for action portraits and café still lifes, `4:3` for centered monuments).
   - Terminate body/limb crops cleanly (never leave a 2mm clipped shoe tip or sliced hand resting awkwardly on the bottom border).
3. **Element-to-Mood Color Matching (NEVER One-Size-Fits-All!)**:
   Match the grading palette to the **emotional physics of the scene** and balance every visual layer's weight:
   - *High-altitude dramatic snow peaks / sunrise*: `award-alpine-drama` / `award-sunrise-editorial` (deep cobalt sky ND, molten gold peaks, sculpted chiaroscuro).
   - *Breezy sunlit lakes, beaches, seagulls, daytime joy*: `sunny-coastal-film` (bright airy clouds, translucent turquoise-blue water, glowing white highlights — **NEVER crush bright daytime scenes into gloomy black storms!**).
   - *Autumn foliage & lakeside oil-painting landscapes/portraits*: `autumn-oil-painting` (`--red-glow` lifts translucent maple/copper crimson in shadows instead of turning foliage burnt brown; harmonizes cool outfits with warm afternoon air).
   - *Cozy windows, café still lifes, warm afternoon storytelling*: `warm-afternoon-film` (`--aqua-fix` strips green-cyan digital window haze; `--yellow-to-bronze` tames harsh mustard railings into antique bronze; keep distant backgrounds softly atmospheric instead of over-sharpening them into crunchy noise that competes with the foreground hero!).

- If processing a whole folder (>2 photos) or when major editorial removals/watermark decisions arise, align concisely with the user before heavy AI edits.

### Step 2: Localized AI Cleanup First (Before Final Grading, or on Graded Base)

> **Rule of thumb**: Remove bystanders/clutter on the **native 4K base** BEFORE final cropping/film grain, so the color grade and subtle grain unify the blended patch naturally with the rest of the photo.

1. **Extract a local patch** around each distracting bystander/object with generous surrounding background context (auto-padded to `16:9` or `4:3` so `image-generator` does not stretch or outpaint):
   ```bash
   python3 scripts/patch_tools.py extract \
     --image "<src_4k.jpg>" \
     --box x0,y0,x1,y1 \
     --aspect 16:9 \
     --margin 0.35 \
     --out-prefix "<work_dir>/patch_right"
   ```
   - Inspect `<work_dir>/patch_right.png` with `read_file` to verify the crop cleanly covers the target + enough clean background context.
2. **Invoke `image-generator`** on `<work_dir>/patch_right.png` using the exact inpainting prompt templates in [retouch_presets.md](./references/retouch_presets.md) (strictly forbidding alterations to the main subject, horizon, or lighting).
   - If `generate_image` hits `503 MODEL_CAPACITY_EXHAUSTED`, report clearly to the user (or use a scheduled retry if requested).
3. **Seamlessly blend back onto the 4K image**:
   ```bash
   python3 scripts/patch_tools.py blend \
     --base "<src_4k.jpg>" \
     --meta "<work_dir>/patch_right.json" \
     --edited "<ai_edited_patch.jpg>" \
     --feather 48 \
     --out "<work_dir>/cleaned_4k.png"
   ```
   - `blend` automatically aligns border RGB gain/offset from the context ring, respects outer frame borders (no ghost bleed on edge-touching photobombers), and smoothly feathers only interior boundaries.
   - **Pro tip**: When replacing a large dark crowd/building against pure bright white fog or overcast sky, pass `--no-color-match` so dark crowd pixels in the context ring do not tint the reconstructed white mist.

### Step 3: Native 4K Master Grading, Fine-Art Light Sculpting & Composition Crop

Run [grade_4k.py](./scripts/grade_4k.py) on the cleaned 4K image. To achieve **award-winning editorial / National Geographic blockbuster impact** (not just a flat clean correction), always combine:
- **Master preset** (`award-sunrise-editorial` or `award-alpine-drama`)
- **Graduated Sky ND (`--sky-nd`)**: deepens upper sky zenith into velvety twilight cobalt so sunlit peaks explode in contrast
- **Hue-Protected 3-Way Split Toning (`--shadow-cool`, `--hi-warm`)**: deep cool slate-indigo shadows vs warm golden highlights (mathematically protects blue sky and cloud shadows from olive/muddy contamination)
- **Authentic Fine-Art Orton Glow (`--orton`)**: luminous dreamy glow on highlights while keeping 100% razor-sharp 4K underlying micro-contrast
- **Darkroom Dodge & Burn (`--spotlight cx,cy,rx,ry,boost,warmth,clarity`)**: repeatable ellipses to spotlight the hero peaks/subject and burn down distracting corners/railings (`--vignette`, `--bottom-burn`)

```bash
python3 scripts/grade_4k.py \
  --input "<work_dir>/cleaned_4k.png" \
  --output "<out_4k.jpg>" \
  --preset award-sunrise-editorial \
  --sky-nd 0.34 --orton 0.16 --shadow-cool 0.34 --hi-warm 0.18 \
  --spotlight "0.52,0.34,0.38,0.14,0.06,0.20,0.48" \
  --spotlight "0.54,0.68,0.16,0.26,0.14,0.08,0.28" \
  --face-box 0.495,0.485,0.585,0.635 --face-lift 0.52 --portrait-beauty 0.36
```

- **Portrait photos**: pass `--face-box x0,y0,x1,y1` (normalized `0..1` or pixel coordinates) and `--portrait-beauty 0.35` to gently lift backlit face shadows, unify skin tone, reduce harsh dark circles/blemishes via frequency-preserving bilateral smoothing, and warm skin slightly—**never blurring eyes, lips, hair, or altering facial geometry**.

### Step 4: Clipped Dead-Black / Blown-Sky Selective Detail Recovery (Only When Needed)

If a large region is genuinely crushed dead black (e.g., `p50 < 12` with <20 unique tonal values) or clipped pure white where local exposure recovery cannot pull real texture:
1. Generate detail recovery via `image-generator` (using a `16:9` full/half frame with backlit exposure discipline from [retouch_presets.md](./references/retouch_presets.md)).
2. Merge **only into the clipped mask** on the graded 4K base so native 4K peaks/subjects remain untouched:
   ```bash
   python3 scripts/patch_tools.py blend-mask \
     --base "<graded_4k.png>" \
     --ai "<ai_recovered.jpg>" \
     --mode shadow \
     --thresh 0.13 \
     --region 0.0,0.22,0.92,1.0 \
     --darken 0.12 \
     --cool-balance 0.45 \
     --out "<final_4k.jpg>"
   ```

### Step 5: Mandatory Multimodal Visual Verification

Before delivering ANY retouched photo, generate a comparison & 100% zoom inspection strip and view it with `read_file`:

```bash
python3 scripts/patch_tools.py verify \
  --before "<src_4k.jpg>" \
  --after "<final_4k.jpg>" \
  --zoom-boxes "x0,y0,x1,y1;..." \
  --out "<work_dir>/verify_sheet.jpg"
```

Verify every item:
- [ ] **No seams or ghosts** around removed bystanders or shadow-blended boundaries.
- [ ] **Native 4K crispness preserved** on main subjects, mountains, foliage, and eyes (zero AI oil-painting mush or sharpening halos).
- [ ] **Authentic identity & natural skin** on portraits (no waxy skin, no altered face/sunglasses/clothing logos).
- [ ] **Balanced color & tonal depth** (clean whites in snow/clouds, no neon cyan sky, no peach/orange haze artifacts, physically believable shadow depth).

Save deliverables cleanly (never overwrite original camera files—write to a sibling `retouched/` folder or requested output directory, using `quality=96, subsampling=0` JPG and/or lossless PNG).
