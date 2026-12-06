---
name: ug-mascot
description: Design a pixel-art mascot for a tech user group or meetup (AWS UG, community, local chapter) and turn it into merch-ready files - poses, avatar, die-cut stickers, an A4 sticker sheet, Sticker Mule uploads and a 300 dpi t-shirt print. Use when someone asks to create, design or iterate on a mascot, pet, character or sticker set for their user group, meetup or tech community, or wants swag files for one. Not for company logos or brand identity work.
---

# ug-mascot

Build a community mascot the way AWS User Group Málaga built **Boqui**, a pixel boquerón ("the fish that swims in the cloud, not in the sea"). You draw the character as ASCII grids in a JSON spec; `scripts/mascot.py` (pure Python 3, no dependencies) renders every asset from that spec.

All paths below are relative to this skill's folder (the folder containing this file); run the script from there or use its absolute path. The worked example is `examples/boqui.json`. Read it before writing a new spec: it covers every feature.

## Workflow

### 1. Interview (keep it short, 4 questions max)
- **City/region:** what do locals actually love? Food, an animal, a landmark, a local word. Boqui came from *boquerones* and *espetos* (Málaga's grilled sardines on a skewer).
- **Community:** which tech (AWS, Kubernetes, Python…) and what's the group's sense of humour?
- **Language:** which phrases or slang should the merch use? (Málaga: *"¡Quillo!"*)
- **Assets:** is there an official group logo, and its colours? Only use it if the group gives it to you.

### 2. Brainstorm 3 concepts
For each concept: the local icon, a one-line personality, a tagline that links it to the tech, and a rough silhouette. Let the user pick or mix.

### 3. Apply the lessons before drawing (`references/design-lessons.md`)
The big one: **don't bolt a vendor service onto the character.** Boqui went through "fish with S3 buckets" and "fish on a λ skewer" before landing on just a fish. The tagline carries the tech link, and the character stays a character. Merch is easier, and nobody needs to know the service to get the joke.

### 4. Draw the spec
Write `<slug>.json` following `references/spec-format.md`:
- `palette`: one character per colour. Use a dark outline colour, 2–3 body tones, one blush/accent and one highlight.
- `sprites.base`: the mascot, about 20×11 to 24×16 cells. Small reads better on a 7 cm sticker.
- Poses as full copies of `base` with only the eyes changed (happy, sleep, dizzy, shades…). Changing just the eyes is cheap and it's what makes the pet feel alive.
- Props (cloud, heart, sun, bubbles) as extra sprites.
- `stickers`: 6–8 layer compositions. Mix pure-mascot stickers with local-joke and tech-joke ones (Boqui has *"500"* dizzy and *"EN LA NUBE"*).
- `prints`: the t-shirt back, if wanted. Set `width` (cells) to centre text, and give the mascot a 1-cell `outline` for dark shirts.

Pixel-font text is upper case (lower case is converted automatically). Run `python3 scripts/mascot.py glyphs` for the character set; it covers Spanish accents, Ñ and ¡¿.

### 5. Check and build
```bash
python3 scripts/mascot.py check  mascot.json            # lists every problem, e.g. unknown colour keys or ragged rows
python3 scripts/mascot.py build  mascot.json --out out/
```
Outputs:

| Path | What |
|---|---|
| `poses/<slug>-<pose>.svg` and `-256/512/1024.png` | Transparent poses |
| `<slug>-avatar.svg/-*.png` | Square avatar on a coloured background (Meetup, Slack, social) |
| `stickers/sticker-*.svg/png` | Preview stickers with a white border and grey cut line |
| `<slug>-sticker-sheet-A4.png/svg` | A4 sheet at 300 dpi, for home printing or a printer |
| `stickermule/<slug>-*.png/svg` | Uploads for Sticker Mule-style die-cut services: solid white border, no cut line (they draw their own) |
| `prints/<name>.png/svg` | T-shirt print at true size, 300 dpi, transparent |

### 6. Look at the output, then iterate
Open the sticker sheet and the print, and check them yourself before showing the user. Look for:
- accents colliding with the line above
- text crowding inside bubbles
- outlines that turned into rectangles
- holes in the sticker border

Iterate on the spec, not on the PNGs.

### 7. Merch and printing (`references/printing.md`)
Give the user the right files for each vendor and a budget. Put dates and "researched on" notes on every price. **Never place orders or enter payment details:** prepare carts or quote emails and let the organiser check out.

## Rules
- **No third-party logos in the art** (no AWS smile or logo, no service icons). User groups are community-run, and vendor trademarks have usage rules. Name the group in text, e.g. "AWS USER GROUP MÁLAGA". Use the group's own logo only if they provide it, and keep it as a separate print area (for example the shirt's left chest). See `references/brand.md`.
- Keep the mascot free of real people's likeness and of other mascots' designs. The style can be inspired by pixel pets, but the character must be original.
- Print files must not be resampled or smoothed. Tell printers so explicitly.
