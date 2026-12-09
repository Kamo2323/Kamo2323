"""Project tiles in the hero's ASCII language.

python tools/tiles.py  ->  assets/profile/tile-wren.svg, assets/profile/tile-vault.svg
"""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from common import SRC, OUT, RAMP, LEVEL, font_face, rows_to_text, esc, num

TW, TH = 423, 210          # one tile; two sit side by side at width 423 in the README
IX, IW, IH, R = 5, 413, 206, 14
rng = np.random.default_rng(7)


def shell(label, title, css, body, chars):
    fonts = font_face('JBM', 400, chars) + font_face('JBM', 700, chars)
    base = ('text{font-family:JBM,ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;white-space:pre}'
            + ''.join(f'.c{k}{{fill:{v}}}' for k, v in LEVEL.items())
            + '.h{font-size:26px;font-weight:700;fill:#f2f4fb}.d{font-size:12px;fill:#a2a8df}'
            + '.mt{font-size:10px;fill:#6669bd}.mt .b{fill:#c4caee}'
            + '@media (prefers-reduced-motion:reduce){*{animation:none!important}}')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{TW}" height="{TH}" viewBox="0 0 {TW} {TH}" role="img" aria-label="{esc_attr(label)}">'
            f'<title>{esc_attr(title)}</title><defs><clipPath id="c"><rect x="{IX}" width="{IW}" height="{IH}" rx="{R}"/></clipPath></defs>'
            f'<style>{fonts}{base}{css}</style><g clip-path="url(#c)"><rect x="{IX}" width="{IW}" height="{IH}" fill="#000"/>{body}</g>'
            f'<rect x="{IX + .5}" y=".5" width="{IW - 1}" height="{IH - 1}" rx="{R - .5}" fill="none" stroke="#1c1d33"/></svg>')


def esc_attr(s):
    return s.replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;')


def text_lines(x, y, lines, cls, lh):
    return ''.join(f'<text x="{x}" y="{y + i * lh}" class="{cls}">{"".join(esc(c) for c in ln)}</text>' for i, ln in enumerate(lines))


# ---------- Wren ------------------------------------------------------------
def wren_bird(cols, rows):
    """Rasterise the real Wren mark (src/components/Icon.tsx, viewBox 4 6 58 54) and sample it into cells."""
    S = 24  # px per unit
    vx, vy, vw, vh = 4, 6, 58, 54
    body = Image.new('L', (vw * S, vh * S), 0); wing = Image.new('L', body.size, 0)
    d, dw = ImageDraw.Draw(body), ImageDraw.Draw(wing)
    P = lambda x, y: ((x - vx) * S, (y - vy) * S)

    def circle(dr, cx, cy, r, fill=255):
        (x0, y0), (x1, y1) = P(cx - r, cy - r), P(cx + r, cy + r); dr.ellipse([x0, y0, x1, y1], fill=fill)

    def quad(p0, c, p1, n=24):
        return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1]) for t in np.linspace(0, 1, n)]

    circle(d, 30, 38, 15.5); circle(d, 42.5, 27, 9.8)
    d.polygon([P(33, 26), P(42, 17.5), P(45, 37)], fill=255)
    beak = quad((51.2, 23.4), (56, 24.6), (60, 27.6)) + quad((60, 27.6), (55.6, 28.2), (51.2, 29.4))
    d.polygon([P(*p) for p in beak], fill=255)
    # tail: line, arc (r 3.9 from 7.8,15.2 to 14.6,11.8), line
    arc_c = (11.2, 13.5)  # centre of the 3.9 arc, close enough at this size
    a0, a1 = np.arctan2(15.2 - arc_c[1], 7.8 - arc_c[0]), np.arctan2(11.8 - arc_c[1], 14.6 - arc_c[0])
    if a1 > a0: a1 -= 2 * np.pi
    arc = [(arc_c[0] + 3.9 * np.cos(a), arc_c[1] + 3.9 * np.sin(a)) for a in np.linspace(a0, a1, 16)]
    d.polygon([P(16.5, 36)] + [P(*p) for p in arc] + [P(27, 29)], fill=255)
    d.line([P(26.5, 52), P(25, 57.5)], fill=255, width=3 * S); d.line([P(34.5, 52.5), P(34.5, 57.5)], fill=255, width=3 * S)
    circle(d, 45.6, 24.8, 2.4, 0)  # eye
    wing_pts = quad((18.5, 38.5), (27, 30.5), (40.5, 34.5)) + quad((40.5, 34.5), (33.5, 46), (18.5, 38.5))
    dw.polygon([P(*p) for p in wing_pts], fill=255)
    b = np.asarray(body.resize((cols, rows), Image.BOX)).astype(float) / 255
    w = np.asarray(wing.resize((cols, rows), Image.BOX)).astype(float) / 255
    return b, w


def tile_wren():
    css, body = [], []
    cw, ch, fs = 4.2, 7, 7
    cols = 42
    rows = int(round(cols * cw / ch * 54 / 58))
    b, w = wren_bird(cols, rows)
    ox, oy = IX + IW - cols * cw - 14, 14
    # light from the top right: brighter glyphs towards the head
    yy, xx = np.mgrid[0:rows, 0:cols]
    shade = 0.78 + 0.22 * ((xx / cols) * 0.6 + (1 - yy / rows) * 0.4)
    cl = []
    for r in range(rows):
        for c in range(cols):
            v = b[r, c]
            if v < 0.12:
                continue
            if w[r, c] > 0.5:
                lvl = 4 if (r + c) % 2 else 5; g = '=' if lvl == 4 else '-'
            else:
                lvl = int(np.clip(np.floor(v * shade[r, c] * 9.99), 1, 9)); g = RAMP[lvl]
            cl.append((r, c, g, lvl))
    body.append(f'<g style="font-size:{fs}px">{rows_to_text(cl, cw, ch, ox, oy)}</g>')

    # a live waveform under the text: 12 frames, each a few rows of glyphs
    wcols, wrows, wcw, wch = 30, 5, 6, 9
    wx, wy = 24, 124
    nF, step = 12, 0.18
    env = np.convolve(rng.random(400), np.ones(9) / 9, 'same')
    frames = []
    for f in range(nF):
        amp = []
        for c in range(wcols):
            a = env[(c * 3 + f * 7) % 380] * (0.55 + 0.45 * np.sin(c * 0.5 + f * 0.9) ** 2)
            a *= 0.35 + 0.65 * np.exp(-((c - 15 + 6 * np.sin(f * 0.52)) / 11) ** 2)
            amp.append(np.clip(a * 1.9, 0.06, 1))
        frames.append(amp)
    dur = nF * step
    for f, amp in enumerate(frames):
        a0, a1 = f / nF * 100, (f + 1) / nF * 100
        css.append(f'@keyframes w{f}{{0%,{num(a0)}%{{opacity:0}}{num(a0 + .001)}%,{num(a1)}%{{opacity:1}}{num(a1 + .001)}%,100%{{opacity:0}}}}')
        cl = []
        mid = (wrows - 1) / 2
        for c, a in enumerate(amp):
            h = a * (mid + 0.5)
            for r in range(wrows):
                dist = abs(r - mid)
                if dist == 0:
                    k = int(np.clip(a * 7, 1, 6)); cl.append((r, c, ".:-=+*#"[k], 3 + k))
                elif dist <= h - 0.5:
                    cl.append((r, c, '|', 7 if dist < 1.5 else 5))
                elif dist < h:
                    cl.append((r, c, '.', 3))
        default = '' if f == 0 else ';opacity:0'
        body.append(f'<g style="font-size:10px;animation:w{f} {num(dur)}s linear infinite{default}">{rows_to_text(cl, wcw, wch, wx, wy)}</g>')

    body.append(f'<text x="24" y="50" class="h">wren</text>')
    body.append(text_lines(24, 78, ["Free, open-source, fully", "local dictation for Mac", "and Windows."], 'd', 17))
    body.append(f'<text x="24" y="186" class="mt">v0.1.21 <tspan class="dot">·</tspan> <tspan class="b">Cohere Transcribe 2 Nano</tspan></text>')
    css.append('.mt .dot{fill:#43458c}')
    label = 'Wren: free, open-source, fully local dictation for Mac and Windows. Runs Cohere Transcribe 2 Nano since v0.1.21.'
    chars = ''.join(set('wren' + 'Free, open-source, fully local dictation for Mac and Windows.' + 'v0.1.21 · Cohere Transcribe 2 Nano' + RAMP + '|-=.#'))
    return shell(label, 'Wren', ''.join(css), ''.join(body), chars)


# ---------- vault -----------------------------------------------------------
def tile_vault():
    """A small ASCII copy of the vault's home page: the dusk peaks, the glow and the paste-a-link box."""
    css, body = [], []
    im = Image.open(os.path.join(SRC, 'vault-home.jpg')).convert('RGB')
    # paint out the page headline behind the peaks: each row becomes its own median colour
    a = np.asarray(im).astype(float)
    for y in range(275, 352):
        a[y, 290:1150] = np.median(a[y, 290:1150], axis=0)
    im = Image.fromarray(a.astype(np.uint8))
    X0, Y0, X1, Y1 = 0, 300, 1440, 640
    crop = im.crop((X0, Y0, X1, Y1))
    cw, ch, fs = 3.6, 6, 6
    cols = int(IW // cw) + 1
    scale = cols * cw / (X1 - X0)
    rows = int(round((Y1 - Y0) * scale / ch))
    ox, oy = IX, IH - rows * ch + 2
    small = np.asarray(crop.filter(ImageFilter.GaussianBlur(1.4)).resize((cols, rows), Image.BOX)).astype(float) / 255
    L = np.asarray(crop.convert('L')).astype(float) / 255
    Lb = np.asarray(crop.convert('L').filter(ImageFilter.GaussianBlur(28))).astype(float) / 255
    L = np.clip(L + 2.2 * (L - Lb), 0, 1)                   # local contrast, so the dark peaks separate from the sky
    lum = np.asarray(Image.fromarray((L * 255).astype(np.uint8)).resize((cols, rows), Image.BOX)).astype(float) / 255
    lum = np.clip((lum - 0.16) / 0.5, 0, 1) ** 0.9
    # the real input box sits at x 395-1046, y 387-435 on the page
    bx0, by0 = ox + (395 - X0) * scale, oy + (387 - Y0) * scale
    bx1, by1 = ox + (1046 - X0) * scale, oy + (435 - Y0) * scale
    cl, colors = [], {}
    for r in range(rows):
        for c in range(cols):
            x, y = ox + c * cw, oy + r * ch
            if bx0 - 4 <= x <= bx1 + 2 and by0 - 6 <= y <= by1 + 2:
                continue
            v = lum[r, c]
            lvl = int(np.clip(np.floor(v * 9.99), 0, 9))
            if lvl == 0:
                continue
            rgb = small[r, c]
            rgb = np.clip(rgb / max(rgb.max(), 1e-3) * (0.5 + 0.5 * v), 0, 1)
            key = '#%02x%02x%02x' % tuple(min(255, int(round(x * 255 / 20) * 20)) for x in rgb)
            colors.setdefault(key, f'v{len(colors)}')
            cl.append((r, c, RAMP[lvl], key))
    css += [f'.{n}{{fill:{k}}}' for k, n in colors.items()]
    body.append(f'<g style="font-size:{fs}px">{rows_to_text(cl, cw, ch, ox, oy, cls_of=lambda k: colors[k])}</g>')
    # soften the top edge of the art into the black
    body.append(f'<rect x="{IX}" y="{num(oy - 1)}" width="{IW}" height="26" fill="url(#fade)"/>')

    # stars in the black above the art
    css.append('@keyframes tw{0%,7%{opacity:1}7.001%,100%{opacity:.3}}')
    for i in range(10):
        x = IX + 150 + rng.random() * 250; y = 12 + rng.random() * 34
        g = '+' if i % 4 == 0 else '.'
        body.append(f'<text x="{num(x)}" y="{num(y)}" style="font-size:8px;fill:#dde2f6;opacity:.3;'
                    f'animation:tw {5 + i % 3 * 2}s linear {num(-i * 0.9)}s infinite">{g}</text>')

    # the box: placeholder, a link typed in, then where it was filed
    bx, by, bw, bh = bx0, by0 - 3, bx1 - bx0, by1 - by0 + 3
    link = 'github.com/Kamo2323/wren'
    adv = 9 * 0.6
    tx, ty = bx + 7, by + bh / 2 + 3.2
    loop = 10
    body.append(f'<defs><clipPath id="bx"><rect x="{num(bx)}" y="{num(by)}" width="{num(bw)}" height="{num(bh)}"/></clipPath></defs>')
    body.append(f'<rect x="{num(bx)}" y="{num(by)}" width="{num(bw)}" height="{num(bh)}" rx="2" fill="#120d1c" stroke="#4a3d5e" stroke-width=".8"/>')
    css.append('.ph{font-size:9px;fill:#7d7293}.ln{font-size:9px;fill:#f2f4fb}.ok{font-size:9px;fill:#f0a265}')
    css.append('@keyframes ph{0%,22%{opacity:1}22.001%,97%{opacity:0}97.001%,100%{opacity:1}}')
    css.append('@keyframes ln{0%,22%{opacity:0}22.001%,62%{opacity:1}62.001%,100%{opacity:0}}')
    css.append(f'@keyframes cv{{0%,24%{{transform:translateX(0);animation-timing-function:steps({len(link)},end)}}46%,100%{{transform:translateX({num(len(link) * adv)}px)}}}}')
    css.append('@keyframes ok{0%,62%{opacity:0}62.001%,97%{opacity:1}97.001%,100%{opacity:0}}')
    body.append(f'<g clip-path="url(#bx)">'
                f'<text x="{num(tx)}" y="{num(ty)}" class="ph" style="animation:ph {loop}s linear infinite">paste a link</text>'
                f'<g style="opacity:0;animation:ln {loop}s linear infinite"><text x="{num(tx)}" y="{num(ty)}" class="ln">{link}</text>'
                f'<rect x="{num(tx - 1)}" y="{num(by + 1)}" width="{num(len(link) * adv + 2)}" height="{num(bh - 2)}" fill="#120d1c" style="animation:cv {loop}s linear infinite"/></g>'
                f'<text x="{num(tx)}" y="{num(ty)}" class="ok" style="opacity:0;animation:ok {loop}s linear infinite">filed in Saved / Repos</text></g>')

    body.append('<text x="24" y="46" class="h">vault</text>')
    lines = ["A website on your computer for everything", "your coding agent has installed and", "everything you save."]
    body.append(text_lines(24, 72, lines, 'd', 16))
    label = 'vault: a website on your computer for everything your coding agent has installed and everything you save.'
    defs = ('<defs><linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000"/>'
            '<stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient></defs>')
    chars = ''.join(set('vault' + ''.join(lines) + 'paste a link' + link
                        + 'filed in Saved / Repos' + RAMP + '+.'))
    return shell(label, 'vault', ''.join(css), defs + ''.join(body), chars)


if __name__ == '__main__':
    for name, fn in (('tile-wren.svg', tile_wren), ('tile-vault.svg', tile_vault)):
        s = fn(); p = os.path.join(OUT, name); open(p, 'w').write(s); print(p, len(s.encode()) // 1024, 'KB')
