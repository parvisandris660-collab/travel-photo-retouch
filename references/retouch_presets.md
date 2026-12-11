# Retouch Presets & Prompt Templates

Reference recipes for [grade_4k.py](../scripts/grade_4k.py) and `image-generator` localized patches.

---

## 1. Color Grading Presets (`grade_4k.py --preset`)

### `award-sunrise-editorial` (Award-Winning Blockbuster: 日照金山, Sunrise/Sunset Portraits & Epics)
- Graduated Sky ND (`sky_nd 0.34–0.42`) deepens pale dawn sky into velvety twilight cobalt blue.
- Shifts lemon-yellow peaks subtly toward rich molten amber-gold while keeping 100% 4K snow crevice detail unclipped.
- Hue-protected 3-way split toning cools shadowed valleys into deep alpine indigo while warming sunlit peaks & face bounce light.
- Pairs with authentic Orton glow (`orton 0.16–0.22`) + darkroom `--spotlight` Dodge & Burn on the hero peaks/subject and foreground burn (`--bottom-burn`, `--vignette`).

### `award-alpine-drama` (Award-Winning Blockbuster: Chiaroscuro Snow Mountains & Storm Clouds)
- Heavy luminance-preserving dehaze + multi-scale rock/glacier chiseling (`clarity 0.44`) + brooding storm-sky ND (`sky_nd 0.26–0.36`).
- Pure cool silver-white snow & cloud shadows (`hi_warm 0.0`, `tint -0.02`) to eliminate olive-green cloud contamination.
- Pair with a strong positive `--spotlight` directly on the central snow peaks (`boost ~0.55–0.65, clarity ~0.70`) so peaks explode out of backlit mist like a modern Ansel Adams / Sony World Photography Award print.

### `alpine-cinematic` (Clean Natural Snow Mountains & High-Altitude Skies)
- Neutralizes camera cyan/green cast on snow & clouds.
- Applies luminance-preserving dehaze on midtones/mountains without creating orange/peach haze artifacts.
- Shifts electric cyan sky toward refined deep alpine cobalt blue and tones down neon saturation.
- Adds clean multi-scale rock/glacier clarity and a restrained filmic shadow floor.

### `golden-sunrise` (日照金山, Sunrise/Sunset Landscapes & Portraits)
- Enhances warm golden-amber sunlit peaks without clipping highlights.
- Keeps shadowed valleys/foreground cool-slate for natural warm-vs-cool contrast.
- Lifts backlit portrait shadows gently while keeping sky blue refined (no muddy cyan).

### `valley-water` (Blue Moon Valley, Lakes, Waterfalls, Forests)
- Preserves turquoise/emerald water clarity while removing milky blue mountain haze in the background.
- Restores rich conifer green/autumn foliage separation without oversaturating neon greens.
- Protects waterfall white highlights from blowing out.

### `snow-fog` (Overcast / Misty Snowy Boardwalks & High-Altitude Fog)
- Lifts foggy contrast cleanly (`dehaze 0.30–0.45`) while preserving natural atmospheric mood.
- Fixes blue/gray snow white balance so snow reads crisp neutral-white.
- Keeps dark winter coats textured instead of crushed black.

### `natural-film` (General Travel, Street, Architecture, Mixed Portraits)
- Subtle balanced white balance, gentle S-curve, clean soft highlight roll-off, understated Kodak/Leica-inspired color harmony, and ultra-fine organic grain.

### `sunny-coastal-film` (Breezy Sunlit Lakes, Seagulls, Beaches, Daytime Freedom)
- Bright, luminous Fuji Classic Chrome / Kodak Portra sunlit daylight palette (`exposure +0.14`, gentle `sky_nd 0.08`, soft `dehaze 0.12`).
- Preserves glowing white birds/clouds and translucent turquoise-blue waves — **never crushes bright coastal scenes into dark moody storms**.
- Includes subtle `--aqua-fix` to keep high-altitude skies crisp azure instead of greenish cyan.

### `autumn-oil-painting` (Monet Autumn Lakes, Red Metasequoia, Golden Reeds & Autumn Portraits)
- Airy sunlit afternoon clouds + selective `--red-glow` (`0.36–0.46`) that lifts shadow luminance and crimson warmth inside autumn foliage so dark trees glow like translucent maple rather than burnt brown.
- Harmonizes cool-toned clothing naturally into warm autumn daylight with calm Morandi blue water/mountains.

### `warm-afternoon-film` (Cozy Windows, Café Still Lifes, Rooftop Coffee, Gentle Japanese Cinema)
- High `--aqua-fix` (`0.55–0.78`) strips digital green-cyan glare from sunlit window haze & distant valleys into soft pastel sky.
- Low clarity (`0.10–0.14`) and strong highlight recovery (`0.44–0.52`) keep distant rooftops atmospheric and tile reflections silky rather than harsh crunchy static.
- Pairs cleanly with `--yellow-to-bronze` (`0.60–0.85`) whenever harsh yellow railings, curbs, or urban fixtures compete with the foreground hero.

---

## 1.5 Surgical Element-Level Color Flags (`grade_4k.py`)

- `--aqua-fix 0..1`: Neutralizes digital green-cyan cast (`h ∈ [140°, 200°]`) in bright skies, distant hazy mountains, and backlit window scenes without affecting warm foliage or wood.
- `--yellow-to-bronze 0..1`: Desaturates (`-58%`), slightly deepens (`-16%`), and shifts harsh mustard/canary yellow railings or clutter (`h ∈ [36°, 76°]`) warm (`-16°`) into refined antique bronze/espresso without dulling ruby reds or skin.
- `--red-glow 0..1`: Selectively lifts mid-shadow luminosity and translucent crimson warmth in autumn foliage (`h ∈ [350°, 32°]`, high saturation guard so pale skin is untouched).

---

## 2. Localized AI Inpainting Prompts (Bystander / Clutter Removal)

Use with `patch_tools.py extract` crops (`16:9` or `4:3`). Always enforce strict preservation of lighting, grain, and main subject boundaries:

```text
Edit this cropped 4K photograph patch at `<PATCH_PATH>`.
Remove ONLY <TARGET_DESCRIPTION, e.g., "the bystander wearing a neon-green jacket and black beanie in the lower-right corner">.
Reconstruct the occluded area naturally with seamless continuation of the surrounding background (<BACKGROUND_DESCRIPTION, e.g., "dark alpine pine trees, distant shadowed valley slope, and wooden railing edge">).

STRICT PRESERVATION RULES:
- Keep the exact resolution sharpness, camera lens grain, exposure, white balance, and shadows identical to the surrounding area.
- Do NOT alter, repaint, smooth, or shift any pixels outside the removed object area—especially keep <PROTECTED_ELEMENTS, e.g., "the sunlit golden mountain ridge, sky, and main person"> 100% untouched.
- Maintain exact frame geometry and aspect ratio (no zooming, cropping, or stretching).
```

---

## 3. Clipped Dead-Black / Blown-Sky Recovery Prompt

Use ONLY when pixels are genuinely clipped (`p50 < 12` dead black or `p98 > 252` blown white) and always fuse back via `patch_tools.py blend-mask`:

```text
Recover realistic, restrained shadow detail ONLY within the crushed black <REGION, e.g., "backlit lower-left alpine mountain slope"> in `<IMAGE_PATH>`.
- Strict backlit exposure discipline: keep the slope firmly in rich low-key shadow (Zone II–III, overall dark so it never looks like fake flat HDR or competes with the mid-ground peaks).
- Fill with physically consistent <DETAIL_TYPE, e.g., "dense dark subalpine spruce/fir conifer forest matching the jagged pine silhouettes along the ridge crest">.
- Low saturation muted dark charcoal-pine tones with cool skylight bounce (no bright vivid greens).
- Preserve all mountains, sky, clouds, and framing 100% faithfully.
```

---

## 4. Natural Portrait Beauty Guidelines (No AI Plastic Skin)

- **Default preference**: Use `grade_4k.py --face-box ... --portrait-beauty 0.30..0.45` (native 4K edge-preserving frequency separation + subtle warm shadow lift). It brightens shadowed backlit faces, reduces harsh skin blotchiness/under-eye shadows, and preserves 100% pore texture, eyebrow/eyelash sharpness, sunglasses reflections, and facial bone structure.
- **Avoid**: Never run a full-frame generative model over a personal travel portrait just for beauty retouching—it degrades 4K hair/clothing sharpness and alters facial likeness.
