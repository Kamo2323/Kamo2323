"""Project tiles in the hero's ASCII language.

python tools/tiles.py  ->  assets/profile/tile-wren.svg, assets/profile/tile-vault.svg,
                           assets/profile/tile-t3-christmas.svg (the wide tile under the pair),
                           assets/profile/tile-builds.svg (the wide tile on top)
python tools/tiles.py builds  makes only that one
"""
import json, os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from common import SRC, OUT, RAMP, LEVEL, font_face, rows_to_text, esc, num

TW, TH = 423, 210          # one tile; two sit side by side at width 423 in the README
IX, IW, IH, R = 5, 413, 206, 14
rng = np.random.default_rng(7)


def shell(label, title, css, body, chars, TW=TW, TH=TH, IW=IW, IH=IH, DY=0):
    fonts = font_face('JBM', 400, chars) + font_face('JBM', 700, chars)
    base = ('text{font-family:JBM,ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;white-space:pre}'
            + ''.join(f'.c{k}{{fill:{v}}}' for k, v in LEVEL.items())
            + '.h{font-size:26px;font-weight:700;fill:#f2f4fb}.d{font-size:12px;fill:#a2a8df}'
            + '.mt{font-size:10px;fill:#6669bd}.mt .b{fill:#c4caee}'
            + '@media (prefers-reduced-motion:reduce){*{animation:none!important}}')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{TW}" height="{TH}" viewBox="0 0 {TW} {TH}" role="img" aria-label="{esc_attr(label)}">'
            f'<title>{esc_attr(title)}</title><defs><clipPath id="c"><rect x="{IX}" width="{IW}" height="{IH}" rx="{R}"/></clipPath></defs>'
            f'<style>{fonts}{base}{css}</style>{f"<g transform=\"translate(0 {DY})\">" if DY else ""}<g clip-path="url(#c)"><rect x="{IX}" width="{IW}" height="{IH}" fill="#000"/>{body}</g>'
            f'<rect x="{IX + .5}" y=".5" width="{IW - 1}" height="{IH - 1}" rx="{R - .5}" fill="none" stroke="#1c1d33"/>{"</g>" if DY else ""}</svg>')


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


# ---------- T3 Christmas (wide) ---------------------------------------------
WTW = 2 * TW               # spans both tiles above it: width 830 in the README
WIW, WIH = WTW - 2 * IX, 232
WDY = 2 * IX - (TH - IH)   # top padding, so the gap above it matches the gap between the two tiles
WTH = WDY + WIH + TH - IH
# bulb colours sampled from the theme's header lights (docs/hero.png), red, gold, green, blue
# drift body under the rim: glyph and colour level per row, fading out
DRIFT = [('+', 7), ('=', 6), ('-', 5), (':', 4), ('.', 3), ('.', 2), (' ', 0)]
BULBS = [('#ff4d5e', '#6e2430'), ('#ffc23d', '#6b5220'), ('#3ddc84', '#1d5a3c'), ('#5b9bff', '#26407a')]


def xmas_scene(cols, rows, cw, ch):
    """Pines and a snowdrift, drawn at 4x and sampled into cells. Returns far, near and snow coverage."""
    S = 4
    w, h = int(cols * cw * S), int(rows * ch * S)
    far, near, snow = (Image.new('L', (w, h), 0) for _ in range(3))
    df, dn, ds = ImageDraw.Draw(far), ImageDraw.Draw(near), ImageDraw.Draw(snow)

    def pine(dr, cx, base, height, width, caps=None, tiers=4):
        # stacked tiers, each a triangle a little wider than the one above
        for t in range(tiers):
            top = base - height + t * height * 0.22
            bot = top + height * 0.42
            half = width * (0.42 + 0.58 * (t + 1) / tiers) / 2
            tri = [(cx * S, top * S), ((cx - half) * S, bot * S), ((cx + half) * S, bot * S)]
            dr.polygon(tri, fill=255)
            if caps is not None:  # snow along the lit left edge of each tier
                k = 0.55
                caps.polygon([(cx * S, top * S), ((cx - half * k) * S, (top + (bot - top) * k) * S),
                              ((cx - half * k * 0.55) * S, (top + (bot - top) * k * 0.8) * S), ((cx + 1) * S, (top + 3) * S)], fill=255)
        dr.rectangle([(cx - 2) * S, base * S - S, (cx + 2) * S, (base + 6) * S], fill=255)

    # a dimmer, smaller stand between the words and the big pines, for depth
    for cx, hgt in ((352, 46), (384, 62), (418, 50), (452, 74), (486, 58), (516, 84), (596, 70), (640, 60), (700, 76), (756, 66), (806, 72)):
        pine(df, cx, 200, hgt, hgt * 0.62, tiers=3)
    # near pines: a stand on the right
    for cx, hgt in ((560, 92), (610, 128), (668, 104), (722, 150), (782, 118), (830, 96)):
        pine(dn, cx, 204, hgt, hgt * 0.6, caps=ds)
    # the drift: a wavy bright rim that runs the full width, like the theme's composer
    xs = np.arange(0, w + S, S)
    u = xs / S
    top = (213 - 13 * np.exp(-((u - 120) / 140) ** 2) - 21 * np.exp(-((u - 720) / 190) ** 2)
           + 2.5 * np.sin(u / 19 + 1.3)) * S
    ds.polygon([(0, h)] + list(zip(xs, top)) + [(w, h)], fill=255)

    def sample(im):
        return np.asarray(im.resize((cols, rows), Image.BOX)).astype(float) / 255
    return sample(far), sample(near), sample(snow)


def tile_t3_christmas():
    css, body = [], []
    cw, ch, fs = 4.2, 7, 7
    cols, rows = int(WIW // cw) + 1, int(WIH // ch) + 1
    ox, oy = IX, 0
    far, near, snow = xmas_scene(cols, rows, cw, ch)

    # snowfall, behind everything: three sway paths shared by every flake
    fall = WIH + 16
    for k, sway in enumerate((5, -7, 9)):
        css.append(f'@keyframes s{k}{{0%{{transform:translate(0,0)}}25%{{transform:translate({sway}px,{num(fall * .25)}px)}}'
                   f'50%{{transform:translate(0,{num(fall * .5)}px)}}75%{{transform:translate({-sway}px,{num(fall * .75)}px)}}'
                   f'100%{{transform:translate(0,{fall}px)}}}}')
    for i in range(54):
        x = IX + 6 + rng.random() * (WIW - 12)
        big = i % 3 == 0
        dur = (11 if big else 15) + rng.random() * 6
        g, cl = ('*', 'c8') if big else ('.', 'c7')
        fsz = 9 if big else 8
        body.append(f'<text x="{num(x)}" y="-6" class="{cl}" style="font-size:{fsz}px;opacity:{.85 if big else .6};'
                    f'animation:s{i % 3} {num(dur)}s linear {num(-rng.random() * dur)}s infinite">{g}</text>')

    # pines and drift
    cl = []
    for r in range(rows):
        for c in range(cols):
            s, n, f = snow[r, c], near[r, c], far[r, c]
            if s > 0.3:
                # a bright rim along the top of the drift, the body fading into the dark below it
                below = r - next((rr for rr in range(r, -1, -1) if snow[rr, c] <= 0.3), r) - 1
                g, lvl = (('*', 9) if s > 0.7 else ('.', 8)) if below <= 0 else DRIFT[min(below - 1, len(DRIFT) - 1)]
                if g == ' ' or (below > 2 and (r * 7 + c * 3) % 5 == 0):
                    continue
                cl.append((r, c, g, lvl)); continue
            elif n > 0.28:
                lvl = int(np.clip(2 + n * 3 + (1 - c / cols) * 1.2, 2, 5))
            elif f > 0.28:
                lvl = int(np.clip(1 + f * 2.2, 1, 3))
            else:
                continue
            cl.append((r, c, RAMP[lvl], lvl))
    body.append(f'<g style="font-size:{fs}px">{rows_to_text(cl, cw, ch, ox, oy)}</g>')

    # fairy lights: four scallops of wire, 13 bulbs, a chase that runs left to right
    span = WIW - 40
    seg = span / 4
    wire_y = lambda x: 6 + 22 * np.sin(np.pi * (((x - IX - 20) % seg) / seg))
    dots = ''.join(f'<tspan x="{num(x - 1.2)}" y="{num(wire_y(x) + 1.5)}">.</tspan>' for x in np.arange(IX + 20, IX + 20 + span + .1, 3.4))
    body.append(f'<text class="c2" style="font-size:7px">{dots}</text>')
    loop, nb = 3.2, 13
    css.append('@keyframes bl{0%,100%{opacity:.3}12%{opacity:1}40%{opacity:.3}}')
    for k, (hot, dim) in enumerate(BULBS):
        css.append(f'.b{k}{{fill:{hot}}}.g{k}{{fill:{dim}}}')
    for i in range(nb):
        x = IX + 20 + span * (i + .5) / nb
        k = i % 4
        cx, cy = x, wire_y(x) + 8      # centre of the bulb, hanging just under the wire
        halo = ''.join(f'<text x="{num(cx + dx - 2.4)}" y="{num(cy + dy + 2.5)}" class="g{k}" style="font-size:8px">{g}</text>'
                       for dx, dy, g in ((-8, 0, ':'), (8, 0, ':'), (0, 9, '.'), (-6, 6, '.'), (6, 6, '.')))
        body.append(f'<text x="{num(cx - 1.6)}" y="{num(cy - 4)}" class="c3" style="font-size:7px">|</text>')
        body.append(f'<g style="animation:bl {loop}s ease-in-out {num(i * loop / nb - loop)}s infinite">{halo}'
                    f'<text x="{num(cx - 3.6)}" y="{num(cy + 4.2)}" class="b{k}" style="font-size:12px;font-weight:700">@</text></g>')

    # words, on a soft black so the snow passes behind them
    body.append(f'<rect x="{IX}" y="44" width="330" height="126" fill="url(#veil)"/>')
    body.append('<text x="24" y="78" class="h">t3 christmas</text>')
    lines = ["Christmas for T3 Code: snowfall, fairy", "lights, a frosted composer and 11 hidden", "secrets. One prompt installs it."]
    body.append(text_lines(24, 104, lines, 'd', 17))
    body.append('<text x="24" y="172" class="mt">v1.1.0 <tspan class="dot">·</tspan> <tspan class="b">live frontend or CSS theme</tspan></text>')
    css.append('.mt .dot{fill:#43458c}')
    defs = ('<defs><radialGradient id="veil" cx=".3" cy=".5" r=".75"><stop offset="0" stop-color="#000" stop-opacity=".9"/>'
            '<stop offset=".7" stop-color="#000" stop-opacity=".6"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient></defs>')
    label = ('T3 Christmas: a Christmas edition for T3 Code with snowfall, fairy lights, a frosted composer and 11 hidden secrets, '
             'installed with one prompt. v1.1.0, as a live frontend or a CSS theme.')
    chars = ''.join(set('t3 christmas' + ''.join(lines) + 'v1.1.0 · live frontend or CSS theme' + RAMP + '*.:@|+=-'))
    return shell(label, 'T3 Christmas', ''.join(css), defs + ''.join(body), chars, TW=WTW, TH=WTH, IW=WIW, IH=WIH, DY=WDY)


# ---------- builds (wide) ----------------------------------------------------
# The floating islands from the website, in ASCII. Two float at a time, and every few seconds each one turns into the next build.
HOLD, GROUPS, SPREAD = 4.5, 8, 0.13          # seconds per build, and how a change runs through the glyphs
SPOTS = (                                    # centre x, top y, height, cell width, cell height, brightness
    (700, 4, 226, 3.0, 4.1, 1.0),
    (494, 38, 152, 3.0, 4.1, .8),
)


def island_cells(name, height, cw, ch, light):
    """Sample one island picture into cells. Its own colours, cut down to a few so the file stays small."""
    im = Image.open(os.path.join(SRC, 'islands', name + '.png')).convert('RGBA')
    im = im.crop((44, 40, 356, 372))                       # the same frame for all six, so they sit in the same place
    rows = int(round(height / ch)); cols = int(round(height * im.width / im.height / cw))
    a = np.asarray(im).astype(float) / 255
    pre = Image.fromarray((np.dstack([a[..., :3] * a[..., 3:], a[..., 3:]]) * 255).astype(np.uint8), 'RGBA')
    s = np.asarray(pre.resize((cols, rows), Image.BOX)).astype(float) / 255
    al = s[..., 3]; rgb = s[..., :3] / np.maximum(al, .02)[..., None]
    lum = rgb @ np.array([.3, .59, .11])
    soft = lambda m: np.asarray(Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(float) / 255
    near = soft(lum * al) / np.maximum(soft(al), .05)      # how bright the island is around each cell
    v = lum + 1.1 * (lum - near)                           # local contrast, so towers and trees separate
    on = al > .3; lo, hi = np.percentile(v[on], (3, 97)); v = np.clip((v - lo) / (hi - lo), 0, 1)
    rank = np.zeros_like(v); rank[on] = np.argsort(np.argsort(v[on])) / on.sum()
    v = .45 * v + .55 * rank                               # use the whole range of glyphs on every island
    top = np.maximum(rgb.max(axis=2), .05)[..., None]
    c = (rgb / top) ** 1.7 * (.4 + .6 * v ** .6)[..., None]   # glyphs cover a third of a cell, so the colour is lifted
    q = Image.fromarray((np.clip(c * light, 0, 1) * 255).astype(np.uint8)).quantize(16 if light == 1 else 12, kmeans=2)
    pal = np.array(q.getpalette()).reshape(-1, 3); idx = np.asarray(q)
    out = []
    for r in range(rows):
        for k in range(cols):
            if al[r, k] < .3:
                continue
            g = RAMP[int(np.clip(np.floor((.12 + v[r, k] ** 1.1 * .86) * al[r, k] ** .4 * 9.99), 1, 9))]
            out.append((r, k, g, int(idx[r, k])))
    return out, rows, cols, ['#%02x%02x%02x' % tuple(int(x) for x in pal[i]) for i in range(max(idx.flat) + 1)]


def tile_builds():
    css, body = [], []
    names = json.load(open(os.path.join(SRC, 'islands', 'names.json')))
    n = len(names); loop = n * HOLD
    css.append(f'@keyframes on{{0%{{opacity:1}}{100 / n:.4f}%,100%{{opacity:0}}}}.i{{animation:on {num(loop)}s step-end infinite;opacity:0}}.i.z{{opacity:1}}')
    # they float one pixel at a time. A smooth float makes the browser redraw thousands of glyphs on every frame
    rise = [round(2.5 - 2.5 * np.cos(2 * np.pi * (j + .5) / 40)) for j in range(40)]
    css.append('@keyframes up{' + ''.join(f'{num(j * 2.5)}%{{transform:translateY({-v}px)}}' for j, v in enumerate(rise) if j == 0 or v != rise[j - 1]) + '}')
    r2 = np.random.default_rng(12)

    # stars, kept away from the words and the islands
    css.append('@keyframes tw{0%{opacity:1}12%,100%{opacity:.3}}')
    i = 0
    while i < 44:
        x, y = 20 + r2.random() * 800, 8 + r2.random() * 216
        if (x < 300 and 44 < y < 184) or any(abs(x - cx) < h * .5 and top - 6 < y < top + h + 6 for cx, top, h, *_ in SPOTS):
            continue
        i += 1
        if i % 4 == 0:
            body.append(f'<text x="{num(x)}" y="{num(y)}" class="c8" style="font-size:8px;animation:tw {(6, 9, 12)[i % 3]}s step-end {num(-r2.random() * 12)}s infinite">+</text>')
        else:
            body.append(f'<text x="{num(x)}" y="{num(y)}" class="c{3 + i % 3}" style="font-size:8px">.</text>')

    # the islands, furthest first. A change runs up through each one in clumps
    for s, (cx, top, height, cw, ch, light) in list(enumerate(SPOTS))[::-1]:
        layers = []
        for i in range(n):
            k = (i + s) % n                                # which build this spot shows at step i
            cl, rows, cols, pal = island_cells(names[k]['id'], height, cw, ch, light)
            css += [f'.p{s}{k}{chr(97 + j)}{{fill:{v}}}' for j, v in enumerate(pal)]
            clump = np.random.default_rng(3).random((rows // 3 + 1, cols // 8 + 1))
            g = lambda r, c: int(np.clip((.45 * clump[r // 3, c // 8] + .55 * (1 - r / rows)) * GROUPS, 0, GROUPS - 1))
            for q in range(GROUPS):
                part = [x for x in cl if g(x[0], x[1]) == q]
                if part:
                    d = i * HOLD + q * SPREAD + s * .5 - loop - 2.2
                    layers.append(f'<g class="i{" z" if i == 0 else ""}" style="animation-delay:{num(d)}s">'
                                  + rows_to_text(part, cw, ch, cx - cols * cw / 2, top, baseline=.95, cls_of=lambda l: f'p{s}{k}{chr(97 + l)}') + '</g>')
        body.append(f'<g style="font-size:{num(cw / .6)}px;font-weight:700;animation:up {(9, 7)[s]}s step-end {(0, -2)[s]}s infinite">{"".join(layers)}</g>')

    # words
    lines = ["Everything I make with AI models", "and post on X, with the model,", "the prompt and the code."]
    body.append('<text x="24" y="78" class="h">builds</text>')
    body.append(text_lines(24, 104, lines, 'd', 17))
    for i, b in enumerate(names):
        body.append(f'<text x="24" y="172" class="mt i{" z" if i == 0 else ""}" style="animation-delay:{num(i * HOLD + .5 - loop - 2.2)}s"><tspan class="b">{esc_attr(b["name"])}</tspan></text>')
    label = 'builds: everything Maximilian makes with AI models and posts on X, with the model, the prompt and the code. ASCII art of floating islands that change into different builds.'
    chars = ''.join(set('builds' + ''.join(lines) + ''.join(b['name'] for b in names) + RAMP + '+.'))
    # on top of the pair, so the gap goes under it
    return shell(label, 'builds', ''.join(css), ''.join(body), chars, TW=WTW, TH=WIH + 2 * IX, IW=WIW, IH=WIH)


if __name__ == '__main__':
    for name, fn in (('tile-wren.svg', tile_wren), ('tile-vault.svg', tile_vault), ('tile-t3-christmas.svg', tile_t3_christmas), ('tile-builds.svg', tile_builds)):
        if sys.argv[1:] and name[5:-4] not in sys.argv[1:]:
            continue
        s = fn(); p = os.path.join(OUT, name); open(p, 'w').write(s); print(p, len(s.encode()) // 1024, 'KB')
