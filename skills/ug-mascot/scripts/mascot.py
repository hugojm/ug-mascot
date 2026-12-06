#!/usr/bin/env python3
"""ug-mascot: turn a pixel-art mascot spec (JSON) into merch-ready files.

  python3 mascot.py check  mascot.json            validate the spec, print problems
  python3 mascot.py build  mascot.json --out DIR  write every asset
  python3 mascot.py glyphs                        list characters the pixel font supports

No dependencies beyond Python 3.8+. See references/spec-format.md for the format.
"""
import argparse, json, os, struct, sys, zlib

# ---------------------------------------------------------------- pixel font (3x5, upper case)
FONT = {
 'A': [".#.", "#.#", "###", "#.#", "#.#"], 'B': ["##.", "#.#", "##.", "#.#", "##."],
 'C': ["###", "#..", "#..", "#..", "###"], 'D': ["##.", "#.#", "#.#", "#.#", "##."],
 'E': ["###", "#..", "##.", "#..", "###"], 'F': ["###", "#..", "##.", "#..", "#.."],
 'G': ["###", "#..", "#.#", "#.#", "###"], 'H': ["#.#", "#.#", "###", "#.#", "#.#"],
 'I': ["###", ".#.", ".#.", ".#.", "###"], 'J': ["..#", "..#", "..#", "#.#", "###"],
 'K': ["#.#", "#.#", "##.", "#.#", "#.#"], 'L': ["#..", "#..", "#..", "#..", "###"],
 'M': ["#...#", "##.##", "#.#.#", "#...#", "#...#"], 'N': ["#..#", "##.#", "#.##", "#..#", "#..#"],
 'Ñ': ["#..#", "##.#", "#.##", "#..#", "#..#"],
 'O': ["###", "#.#", "#.#", "#.#", "###"], 'P': ["##.", "#.#", "##.", "#..", "#.."],
 'Q': ["###", "#.#", "#.#", "###", "..#"], 'R': ["##.", "#.#", "##.", "#.#", "#.#"],
 'S': ["###", "#..", "###", "..#", "###"], 'T': ["###", ".#.", ".#.", ".#.", ".#."],
 'U': ["#.#", "#.#", "#.#", "#.#", "###"], 'V': ["#.#", "#.#", "#.#", "#.#", ".#."],
 'W': ["#...#", "#...#", "#.#.#", "##.##", "#...#"], 'X': ["#.#", "#.#", ".#.", "#.#", "#.#"],
 'Y': ["#.#", "#.#", ".#.", ".#.", ".#."], 'Z': ["###", "..#", ".#.", "#..", "###"],
 '0': ["###", "#.#", "#.#", "#.#", "###"], '1': [".#.", "##.", ".#.", ".#.", "###"],
 '2': ["###", "..#", "###", "#..", "###"], '3': ["###", "..#", ".##", "..#", "###"],
 '4': ["#.#", "#.#", "###", "..#", "..#"], '5': ["###", "#..", "###", "..#", "###"],
 '6': ["###", "#..", "###", "#.#", "###"], '7': ["###", "..#", ".#.", ".#.", ".#."],
 '8': ["###", "#.#", "###", "#.#", "###"], '9': ["###", "#.#", "###", "..#", "###"],
 '.': [".", ".", ".", ".", "#"], ',': ["..", "..", "..", "..", ".#", "#."],
 '!': ["#", "#", "#", ".", "#"], '¡': ["#", ".", "#", "#", "#"],
 '?': ["###", "..#", ".##", "...", ".#."], '¿': [".#.", "...", "##.", "#..", "###"],
 '-': ["...", "...", "###", "...", "..."], ':': [".", "#", ".", "#", "."],
 '·': [".", ".", "#", ".", "."], "'": ["#", "#", ".", ".", "."],
 '&': [".#.", "#.#", ".#.", "#.#", ".##"], '@': ["###", "#.#", "#.#", "#..", "###"],
 '/': ["..#", "..#", ".#.", "#..", "#.."], '+': ["...", ".#.", "###", ".#.", "..."],
 ' ': ["..", "..", "..", "..", ".."],
}
ACCENTED = {'Á': 'A', 'É': 'E', 'Í': 'I', 'Ó': 'O', 'Ú': 'U'}
TILDE = {'Ñ'}


def glyph(ch):
    return FONT[ACCENTED.get(ch, ch)]


def text_width(s):
    return sum(len(glyph(c)[0]) + 1 for c in s) - 1


def unsupported(s):
    return sorted({c for c in s if c not in FONT and c not in ACCENTED})


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self):
        self.px = {}

    def put(self, x, y, c):
        self.px[(x, y)] = c

    def grid(self, grid, x, y, k=1):
        for gy, row in enumerate(grid):
            for gx, c in enumerate(row):
                if c is None:
                    continue
                for dy in range(k):
                    for dx in range(k):
                        self.px[(x + gx * k + dx, y + gy * k + dy)] = c

    def text(self, s, x, y, color, k=1):
        tmp = {}
        cx = 0
        for ch in s:
            gl = glyph(ch)
            for dy, r in enumerate(gl):
                for dx, c in enumerate(r):
                    if c == '#':
                        tmp[(cx + dx, dy)] = color
            mid = cx + len(gl[0]) // 2
            if ch in ACCENTED:            # acute: 2-pixel diagonal above the letter
                tmp[(mid, -2)] = color
                tmp[(mid + 1, -3)] = color
            if ch in TILDE:
                for dx in range(len(gl[0])):
                    tmp[(cx + dx, -2)] = color
            cx += len(gl[0]) + 1
        for (tx, ty), c in tmp.items():
            for dy in range(k):
                for dx in range(k):
                    self.px[(x + tx * k + dx, y + ty * k + dy)] = c

    def rect(self, x0, y0, w, h, fill, line):
        for x in range(x0, x0 + w):
            for y in range(y0, y0 + h):
                xe, ye = x in (x0, x0 + w - 1), y in (y0, y0 + h - 1)
                if xe and ye:
                    continue  # rounded pixel corners
                self.px[(x, y)] = line if (xe or ye) else fill


def finish(cv, border=0, pad=1, cut="#D3DBE3", fill="#FFFFFF"):
    """Crop to content. With border>0 add a solid sticker border (holes filled) whose
    outermost ring is `cut`. Returns (w, h, grid) where grid cells are colours or None."""
    xs = [p[0] for p in cv.px]
    ys = [p[1] for p in cv.px]
    m = border + pad if border else 0
    x0, y0 = min(xs) - m, min(ys) - m
    w, h = max(xs) - min(xs) + 1 + 2 * m, max(ys) - min(ys) + 1 + 2 * m
    grid = [[None] * w for _ in range(h)]
    for (x, y), c in cv.px.items():
        grid[y - y0][x - x0] = c
    if border:
        filled = {(x - x0, y - y0) for (x, y) in cv.px}
        r2 = (border + 0.3) ** 2
        offs = [(dx, dy) for dx in range(-border - 1, border + 2) for dy in range(-border - 1, border + 2)
                if dx * dx + dy * dy <= r2]
        halo = {(x + dx, y + dy) for (x, y) in filled for dx, dy in offs}
        outside, stack = set(), [(0, 0)]
        while stack:
            x, y = stack.pop()
            if (x, y) in outside or (x, y) in halo or not (0 <= x < w and 0 <= y < h):
                continue
            outside.add((x, y))
            stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
        for y in range(h):
            for x in range(w):
                if (x, y) in outside or grid[y][x] is not None:
                    continue
                edge = any((x + dx, y + dy) in outside or not (0 <= x + dx < w and 0 <= y + dy < h)
                           for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                grid[y][x] = cut if edge else fill
    return w, h, grid


# ---------------------------------------------------------------- writers
def runs(grid):
    for y, row in enumerate(grid):
        x = 0
        while x < len(row):
            c = row[x]
            if c is None:
                x += 1
                continue
            x1 = x
            while x1 < len(row) and row[x1] == c:
                x1 += 1
            yield x, y, x1 - x, c
            x = x1


def svg_body(grid, ox=0, oy=0, s=1):
    return ''.join(f'<rect x="{ox + x * s}" y="{oy + y * s}" width="{n * s}" height="{s}" fill="{c}"/>'
                   for x, y, n, c in runs(grid))


def write_svg(path, w, h, grid, title, bg=None, size_attr=None):
    size = size_attr or f'width="{w * 16}" height="{h * 16}"'
    body = (f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else '') + svg_body(grid)
    with open(path, 'w') as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" {size} '
                f'shape-rendering="crispEdges"><title>{title}</title>{body}</svg>\n')


def rgba(c):
    return bytes([int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), 255])


def write_png(path, W, H, paint, dpi=None):
    buf = bytearray(W * H * 4)
    paint(buf, W)
    raw = b''.join(b'\x00' + bytes(buf[y * W * 4:(y + 1) * W * 4]) for y in range(H))

    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 6, 0, 0, 0))
    if dpi:
        ppm = round(dpi / 0.0254)
        png += chunk(b'pHYs', struct.pack('>IIB', ppm, ppm, 1))
    png += chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)


def fill_rect(buf, W, x, y, w, h, color):
    row = rgba(color) * w
    for yy in range(y, y + h):
        i = (yy * W + x) * 4
        buf[i:i + w * 4] = row


def paint_grid(buf, W, grid, ox, oy, s):
    for x, y, n, c in runs(grid):
        fill_rect(buf, W, ox + x * s, oy + y * s, n * s, s, c)


def png_of(path, w, h, grid, target, bg=None, square=False, dpi=None):
    s = max(1, target // max(w, h))
    if square:
        W = H = target
        ox, oy = (W - w * s) // 2, (H - h * s) // 2
    else:
        W, H, ox, oy = w * s, h * s, 0, 0

    def paint(buf, Wd):
        if bg:
            fill_rect(buf, Wd, 0, 0, W, H, bg)
        paint_grid(buf, Wd, grid, ox, oy, s)
    write_png(path, W, H, paint, dpi)
    return W, H


# ---------------------------------------------------------------- spec handling
class SpecError(Exception):
    pass


def color(spec, c, where):
    if isinstance(c, str) and len(c) == 1:
        if c not in spec['palette']:
            raise SpecError(f"{where}: colour key '{c}' is not in the palette")
        return spec['palette'][c]
    if isinstance(c, str) and c.startswith('#') and len(c) == 7:
        return c.upper()
    raise SpecError(f"{where}: colour must be a palette key or #RRGGBB, got {c!r}")


def sprite_grid(spec, name, where):
    if name not in spec['sprites']:
        raise SpecError(f"{where}: unknown sprite '{name}'")
    pal = spec['palette']
    return [[pal[c] if c != '.' else None for c in row] for row in spec['sprites'][name]]


def outlined(grid, col):
    cv = Canvas()
    cv.grid(grid, 0, 0)
    return finish(cv, border=1, pad=1, cut=col, fill=col)[2]


def compose(spec, item, where):
    """Draw a sticker/print's layers onto a Canvas."""
    cv = Canvas()
    width = item.get('width')
    for i, L in enumerate(item.get('layers', [])):
        w = f"{where} layer {i + 1}"
        k = int(L.get('scale', 1))
        if 'sprite' in L:
            g = sprite_grid(spec, L['sprite'], w)
            if L.get('outline'):
                g = outlined(g, color(spec, L['outline'], w))
            x = L.get('x', 0)
            if x == 'center':
                if not width:
                    raise SpecError(f"{w}: x='center' needs 'width' on the {where}")
                x = (width - len(g[0]) * k) // 2
            cv.grid(g, int(x), int(L.get('y', 0)), k)
        elif 'text' in L:
            s = L['text'].upper()
            bad = unsupported(s)
            if bad:
                raise SpecError(f"{w}: the pixel font has no glyph for {bad} (run `glyphs`)")
            x = L.get('x', 0)
            if x == 'center':
                if not width:
                    raise SpecError(f"{w}: x='center' needs 'width' on the {where}")
                x = (width - text_width(s) * k) // 2
            cv.text(s, int(x), int(L.get('y', 0)), color(spec, L.get('color', '#232F3E'), w), k)
        elif 'bubble' in L:
            lines = L['bubble']
            line_fill = color(spec, L.get('fill', '#FFFFFF'), w)
            line_col = color(spec, L.get('line', '#18212D'), w)
            texts = []
            for ln in lines:
                if isinstance(ln, str):
                    ln = [ln, L.get('color', line_col)]
                parts = [(ln[j].upper(), color(spec, ln[j + 1], w)) for j in range(0, len(ln), 2)]
                for s, _ in parts:
                    bad = unsupported(s)
                    if bad:
                        raise SpecError(f"{w}: the pixel font has no glyph for {bad}")
                texts.append(parts)
            tw = max(text_width(''.join(s for s, _ in p)) for p in texts)
            bx, by = int(L.get('x', 0)), int(L.get('y', 0))
            pd = int(L.get('pad', 5))
            bw, bh = tw + 2 * pd, 2 * pd + 9 * len(texts) - 5
            cv.rect(bx, by, bw, bh, line_fill, line_col)
            for li, parts in enumerate(texts):
                full = ''.join(s for s, _ in parts)
                x = bx + (bw - text_width(full)) // 2
                for s, c in parts:
                    cv.text(s, x, by + pd + li * 9, c)
                    x += text_width(s) + 1
            tail = L.get('tail', 'down-right')
            tx = int(L.get('tail_x', bx + bw // 3))
            sgn = 1 if tail == 'down-right' else -1
            for r in range(6):
                for j in range(6 - r):
                    cv.put(tx + sgn * (r + j), by + bh - 1 + r, line_fill)
                cv.put(tx + sgn * (r - 1), by + bh - 1 + r, line_col)
                cv.put(tx + sgn * (r + 6 - r), by + bh - 1 + r, line_col)
        else:
            raise SpecError(f"{w}: a layer needs 'sprite', 'text' or 'bubble'")
    if not cv.px:
        raise SpecError(f"{where}: nothing drawn")
    return cv


def check(spec):
    """Return a list of problems (empty if the spec is valid)."""
    errs = []
    for key in ('name', 'palette', 'sprites'):
        if key not in spec:
            errs.append(f"missing top-level '{key}'")
    if errs:
        return errs
    for k, v in spec['palette'].items():
        if len(k) != 1 or k == '.':
            errs.append(f"palette key {k!r} must be one character and not '.'")
        if not (isinstance(v, str) and v.startswith('#') and len(v) == 7):
            errs.append(f"palette '{k}': {v!r} is not #RRGGBB")
    if 'base' not in spec['sprites']:
        errs.append("sprites must include 'base' (the main mascot)")
    for name, rows in spec['sprites'].items():
        widths = {len(r) for r in rows}
        if len(widths) != 1:
            errs.append(f"sprite '{name}': rows have different widths {sorted(widths)}")
        for y, r in enumerate(rows):
            for x, c in enumerate(r):
                if c != '.' and c not in spec['palette']:
                    errs.append(f"sprite '{name}' row {y} col {x}: '{c}' not in palette")
    for p in spec.get('poses', []):
        if p not in spec['sprites']:
            errs.append(f"pose '{p}' is not a sprite")
    av = spec.get('avatar', {})
    if av and av.get('sprite', 'base') not in spec['sprites']:
        errs.append(f"avatar sprite '{av.get('sprite')}' is not a sprite")
    for kind in ('stickers', 'prints'):
        for it in spec.get(kind, []):
            nm = it.get('name', '?')
            try:
                compose(spec, it, f"{kind[:-1]} '{nm}'")
            except SpecError as e:
                errs.append(str(e))
            except (KeyError, ValueError, TypeError) as e:
                errs.append(f"{kind[:-1]} '{nm}': {e!r}")
    t = spec.get('sheet_title', '').upper()
    if unsupported(t):
        errs.append(f"sheet_title: no glyph for {unsupported(t)}")
    return errs


# ---------------------------------------------------------------- build
def build(spec, out):
    slug = spec.get('slug') or spec['name'].lower().replace(' ', '-')
    dirs = {d: os.path.join(out, d) for d in ('poses', 'stickers', 'stickermule', 'prints')}
    for d in dirs.values():
        os.makedirs(d, exist_ok=True)
    made = []

    # 1. poses: transparent, no border
    for p in ['base'] + [x for x in spec.get('poses', []) if x != 'base']:
        g = sprite_grid(spec, p, p)
        w, h = len(g[0]), len(g)
        write_svg(f"{dirs['poses']}/{slug}-{p}.svg", w, h, g, f"{spec['name']} ({p})")
        for t in (256, 512, 1024):
            png_of(f"{dirs['poses']}/{slug}-{p}-{t}.png", w, h, g, t)
    made.append(f"poses/ ({1 + len([x for x in spec.get('poses', []) if x != 'base'])} poses × SVG + 3 PNG sizes)")

    # 2. avatar
    av = spec.get('avatar', {'sprite': 'base', 'background': '#CDE7F8'})
    g = sprite_grid(spec, av.get('sprite', 'base'), 'avatar')
    w, h = len(g[0]), len(g)
    side = max(w, h) + 12
    sq = [[None] * side for _ in range(side)]
    ox, oy = (side - w) // 2, (side - h) // 2
    for y in range(h):
        for x in range(w):
            sq[oy + y][ox + x] = g[y][x]
    bg = color(spec, av.get('background', '#CDE7F8'), 'avatar')
    write_svg(f"{out}/{slug}-avatar.svg", side, side, sq, f"{spec['name']} avatar", bg=bg)
    for t in (256, 512, 1024):
        png_of(f"{out}/{slug}-avatar-{t}.png", side, side, sq, t, bg=bg, square=True)
    made.append("avatar (SVG + 256/512/1024 PNG)")

    # 3. stickers (preview border + cut line) and Sticker Mule files (solid white border)
    sts = []
    for it in spec.get('stickers', []):
        cv = compose(spec, it, f"sticker '{it['name']}'")
        title = it.get('title', it['name'])
        w, h, g = finish(cv, border=3)
        write_svg(f"{dirs['stickers']}/sticker-{it['name']}.svg", w, h, g, title)
        png_of(f"{dirs['stickers']}/sticker-{it['name']}.png", w, h, g, 1024)
        sts.append((w, h, g))
        w2, h2, g2 = finish(cv, border=2, cut="#FFFFFF")
        write_svg(f"{dirs['stickermule']}/{slug}-{it['name']}.svg", w2, h2, g2, title)
        png_of(f"{dirs['stickermule']}/{slug}-{it['name']}.png", w2, h2, g2, 2000)
    if sts:
        made.append(f"stickers/ + stickermule/ ({len(sts)} designs)")

        # 4. A4 sheet, 300 dpi, 2 columns
        W, H, M, TOP = 2480, 3508, 120, 360
        cols = 2
        rows = (len(sts) + 1) // 2
        cw, ch = (W - 2 * M) // cols, (H - TOP - M) // max(rows, 1)
        placed = []
        title = (spec.get('sheet_title') or spec['name']).upper()
        tcv = Canvas()
        tcv.text(title, 0, 3, color(spec, spec.get('ink', '#232F3E'), 'ink'))
        tw, th, tg = finish(tcv)
        ts = min(1600 // tw, 60)
        placed.append((tg, (W - tw * ts) // 2, M + 40, ts))
        for i, (w, h, g) in enumerate(sts):
            cx, cy = M + (i % cols) * cw, TOP + (i // cols) * ch
            s = max(1, min((cw - 140) // w, (ch - 100) // h))
            placed.append((g, cx + (cw - w * s) // 2, cy + (ch - h * s) // 2, s))

        def paint(buf, Wd):
            fill_rect(buf, Wd, 0, 0, W, H, "#FFFFFF")
            for g, x, y, s in placed:
                paint_grid(buf, Wd, g, x, y, s)
        write_png(f"{out}/{slug}-sticker-sheet-A4.png", W, H, paint, dpi=300)
        body = f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>' + ''.join(svg_body(g, x, y, s) for g, x, y, s in placed)
        with open(f"{out}/{slug}-sticker-sheet-A4.svg", 'w') as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="210mm" height="297mm" '
                    f'shape-rendering="crispEdges"><title>{spec["name"]} sticker sheet</title>{body}</svg>\n')
        made.append("sticker sheet A4 (PNG 300 dpi + SVG)")

    # 5. prints (e.g. t-shirt back): transparent PNG at 300 dpi + SVG in cm
    for it in spec.get('prints', []):
        cv = compose(spec, it, f"print '{it['name']}'")
        w, h, g = finish(cv)
        dpi = int(it.get('dpi', 300))
        target = round(float(it.get('width_cm', 28)) / 2.54 * dpi)
        s = max(1, target // w)
        png_of(f"{dirs['prints']}/{it['name']}.png", w, h, g, s * max(w, h), dpi=dpi)
        cw_, ch_ = w * s / dpi * 2.54, h * s / dpi * 2.54
        write_svg(f"{dirs['prints']}/{it['name']}.svg", w, h, g, it.get('title', it['name']),
                  size_attr=f'width="{cw_:.1f}cm" height="{ch_:.1f}cm"')
        made.append(f"prints/{it['name']} ({cw_:.1f} × {ch_:.1f} cm at {dpi} dpi)")
    return made


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    c = sub.add_parser('check')
    c.add_argument('spec')
    b = sub.add_parser('build')
    b.add_argument('spec')
    b.add_argument('--out', default='out')
    sub.add_parser('glyphs')
    a = ap.parse_args()
    if a.cmd == 'glyphs':
        print(''.join(sorted(k for k in FONT if k != ' ')) + ''.join(sorted(ACCENTED)) + "  (and space)")
        print("Upper case only; lower-case text is converted to capitals.")
        return 0
    with open(a.spec, encoding='utf-8') as f:
        spec = json.load(f)
    errs = check(spec)
    if errs:
        print("Spec problems:")
        for e in errs:
            print(" -", e)
        return 1
    if a.cmd == 'check':
        print(f"OK: {spec['name']} — {len(spec['sprites'])} sprites, {len(spec.get('stickers', []))} stickers, "
              f"{len(spec.get('prints', []))} prints")
        return 0
    for line in build(spec, a.out):
        print("wrote", line)
    print("output:", os.path.abspath(a.out))
    return 0


if __name__ == '__main__':
    sys.exit(main())
