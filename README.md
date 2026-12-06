# ug-mascot

**Design a pixel-art mascot for your tech user group, and get merch-ready files out of it.**

An agent skill (Claude Code plugin) from AWS User Group Málaga, born while we designed **Boqui**, our pixel *boquerón*: *"the fish that swims in the cloud, not in the sea."*

<p align="center"><img src="docs/boqui-avatar.png" width="200" alt="Boqui"></p>

You tell your agent *"design a mascot for our user group"*. It interviews you about your city, brainstorms concepts, draws the mascot as ASCII pixel art in a JSON spec, and renders:

| Output | |
|---|---|
| Poses (SVG + 256/512/1024 PNG) | <img src="docs/boqui-base-256.png" width="64"> <img src="docs/boqui-happy-256.png" width="64"> <img src="docs/boqui-sleep-256.png" width="64"> <img src="docs/boqui-dizzy-256.png" width="64"> <img src="docs/boqui-shades-256.png" width="64"> |
| Avatar for Meetup, Slack and social | square, coloured background |
| Die-cut stickers + A4 sticker sheet (300 dpi) | [see the sheet](docs/sticker-sheet.png) |
| Sticker Mule-ready uploads | solid white border, no cut line |
| T-shirt print, true size at 300 dpi | [see the preview](docs/tshirt-black-back.png) |

The generator is plain Python 3: no Pillow, no ImageMagick, no pip install.

## Install

### As a Claude Code plugin (recommended)
```
/plugin marketplace add hugojm/ug-mascot
/plugin install ug-mascot@ug-mascot
```

### As a plain skill (Claude Code or any agent that reads `SKILL.md`)
```bash
git clone https://github.com/hugojm/ug-mascot /tmp/ug-mascot
cp -r /tmp/ug-mascot/skills/ug-mascot ~/.claude/skills/
```

### On claude.ai
Zip the `skills/ug-mascot` folder and upload it under **Settings → Capabilities → Skills**.

## Use it
Ask your agent:

> Design a mascot for the Kubernetes meetup in Bilbao.

It follows the workflow in [`SKILL.md`](skills/ug-mascot/SKILL.md): interview → 3 concepts → spec → check → build → review → merch prep. It prepares quotes and carts but **never places orders**.

You can also run the generator yourself:

```bash
cd skills/ug-mascot
python3 scripts/mascot.py check examples/boqui.json
python3 scripts/mascot.py build examples/boqui.json --out out/
python3 scripts/mascot.py glyphs   # characters the pixel font supports (incl. Á É Í Ó Ú Ñ ¡ ¿)
```

A mascot is a palette plus ASCII grids:

```
.....KKKKKKKK.......
...KKBBBBBBBBKK...KK
..KBBBBBBBBBBBBK.KBK
.KBBHEBBBBBBBBBBKBBK
.KBBEEBBBBBBBBBBBBK.
KSSSSSSSSSSSSSSSSK..
KSPSSSSSSSSSSSSSSBK.
.KWWWWWWWWWWWWWWBBBK
.KWWWWWWWWWWWWWK.KBK
..KKWWWWWWWWWKK...KK
....KKKKKKKKK.......
```

Stickers and prints are lists of layers: sprites (with scale and outline), pixel-font text and speech bubbles. See [`references/spec-format.md`](skills/ug-mascot/references/spec-format.md) and the full worked example [`examples/boqui.json`](skills/ug-mascot/examples/boqui.json).

## What we learned
- **Keep the character local and let the tagline carry the tech.** Boqui almost carried S3 buckets.
- Give the mascot personality by swapping eye pixels, not by redrawing the body.
- No vendor logos in the art. Name your group in text.

More in [`design-lessons.md`](skills/ug-mascot/references/design-lessons.md) and [`printing.md`](skills/ug-mascot/references/printing.md) (DTF t-shirts, sticker services, budgets).

## Show us yours
Built a mascot for your group? Open an issue or a PR adding it to `examples/`. Boqui wants friends. 🐟☁️

## Licence
- Code: [MIT](LICENSE)
- Boqui and the artwork: [CC BY 4.0](LICENSE-ART.md), "Boqui by AWS User Group Málaga"
- Mascots you create with this tool are yours.

AWS and related marks are trademarks of Amazon.com, Inc. or its affiliates. AWS User Group Málaga is an independent community group.
