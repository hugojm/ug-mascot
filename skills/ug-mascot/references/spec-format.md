# Spec format

One JSON file per mascot. Minimal valid spec:

```json
{
  "name": "Boqui",
  "palette": {"K": "#0F1620", "B": "#232F3E", "W": "#F4F7FA", "H": "#FFFFFF"},
  "sprites": {
    "base": [
      ".KKKK.",
      "KBHBBK",
      "KWWWWK",
      ".KKKK."
    ]
  }
}
```

## Top level

| Key | Required | Meaning |
|---|---|---|
| `name` | yes | Display name; also used in SVG titles |
| `slug` | no | File prefix (default: lower-cased name) |
| `palette` | yes | `{char: "#RRGGBB"}`. One character per colour; `.` is reserved for transparent |
| `sprites` | yes | `{name: [rows]}`. All rows the same width. Must include `base` |
| `poses` | no | Sprite names to export as standalone poses (`base` is always exported) |
| `avatar` | no | `{"sprite": "base", "background": "#CDE7F8"}` |
| `ink` | no | Default dark colour, used for the sheet title |
| `sheet_title` | no | Title printed on the A4 sheet (pixel font, upper case) |
| `stickers` | no | List of compositions (below) |
| `prints` | no | List of compositions plus `width_cm` (default 28) and `dpi` (default 300) |
| `tagline`, `community` | no | Free text for your own records; ignored by the generator |

Colours in layers can be a palette key (`"A"`) or a hex value (`"#FFFFFF"`).

## Compositions (stickers and prints)

```json
{"name": "en-la-nube", "title": "Boqui en la nube", "width": 24, "layers": [ ... ]}
```

- `name`: file name. `title`: SVG title.
- `width`: canvas width in cells. Needed only when a layer uses `"x": "center"`.
- Layers are drawn in order, so later layers go on top. Coordinates are in cells and may be negative. The output is cropped to the content.

### Layer types

**sprite**
```json
{"sprite": "base", "x": 4, "y": 2, "scale": 1, "outline": "#FFFFFF"}
```
`outline` adds a 1-cell ring in that colour, so a dark mascot reads on a dark shirt. `x` may be `"center"`.

**text** (3×5 pixel font, upper case)
```json
{"text": "EN LA NUBE", "x": "center", "y": 17, "color": "#232F3E", "scale": 1}
```
Accents sit 2–3 cells above the letter, so leave room above any line containing Á É Í Ó Ú Ñ. The comma and ¡¿ have descenders.

**bubble** (speech bubble with a tail)
```json
{"bubble": [["QUILLO,", "N"], ["CÓMO ", "N", "ESCALA", "A"]],
 "x": 2, "y": 0, "pad": 5, "fill": "#FFFFFF", "line": "N",
 "tail": "down-right", "tail_x": 32}
```
- Each line is `[text, colour, text, colour, …]`, so one line can mix colours. A plain string uses `line`'s colour.
- Lines are 9 cells apart.
- `pad` is the inner padding: 5 suits a t-shirt and 3 suits a compact sticker.
- `tail` is `down-right` or `down-left`; `tail_x` is the cell where it starts. Keep the tail at least 7 cells inside the bubble's edge on the side it leans away from.

## Tips
- Poses: copy `base` and edit only the eye cells. Diffs this small keep the character consistent.
- For a "blink", a closed eye is a horizontal 3-cell line in the outline colour.
- Check sizes: a 20-cell-wide mascot on a 75 mm sticker gives about 3.5 mm per cell, which is crisp. At 40+ cells the details get lost on small stickers.
- Run `check` after every edit: it reports *all* problems at once, with sprite, row and column.
