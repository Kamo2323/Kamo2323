"""Animated ASCII hero: the X banner's peak and moon, drifting fog, twinkling stars, a typed name.

python tools/hero.py  ->  assets/profile/hero.svg
"""
import os, numpy as np
from PIL import Image
from common import SRC, OUT, RAMP, LEVEL, font_face, rows_to_text, runs_path, esc, num

W, H, CW, CH = 1200, 480, 6, 10
COLS, ROWS = W // CW, H // CH
LOOP = 16  # seconds; every looping layer divides this
rng = np.random.default_rng(23)

NAME = "Maximilian Haskell"
TAG = "AI Engineer @ Xcceleraite · Open-source builder · Prague"
NAME_FS, TAG_FS = 34, 15
TX, NAME_Y, TAG_Y = 286, 112, 150


# ---------- luminance -------------------------------------------------------
def peak_lum():
    im = Image.open(os.path.join(SRC, 'peak-lum.png')).convert('L').resize((1440, 480), Image.LANCZOS)
    return np.asarray(im.crop((0, 0, W, H))).astype(np.float32) / 255


def moon_lum():
    # moon-lum.png is in banner space: circle centre (1121, 350), r 290.
    s, cx, cy = 0.78, 975, 292
    im = Image.open(os.path.join(SRC, 'moon-lum.png')).convert('L')
    inv = (1 / s, 0, 1121 - cx / s, 0, 1 / s, 350 - cy / s)
    im = im.transform((W, H), Image.AFFINE, inv, resample=Image.BICUBIC)
    return np.asarray(im).astype(np.float32) / 255


def cells(lum):
    return lum.reshape(ROWS, CH, COLS, CW).mean(axis=(1, 3))


def to_level(v, gain=1.0):
    return np.clip(np.floor(np.clip(v * gain, 0, 1) * 9.99), 0, 9).astype(int)


peak = cells(peak_lum())
moon = cells(moon_lum())

# ordered-ish dither so flat areas break into mixed glyphs, like the banner
bayer = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - 0.5
dith = np.tile(bayer, (ROWS // 4 + 1, COLS // 4 + 1))[:ROWS, :COLS]

peak_lv = to_level(peak ** 0.92 + dith * 0.07, 1.08)
peak_lv[peak < 0.035] = 0

moon_frames = []
for f in range(4):
    n = rng.normal(0, 0.045, moon.shape)
    lv = to_level(moon ** 0.72 + dith * 0.06 + n, 1.25)
    lv[moon < 0.03] = 0
    moon_frames.append(lv)
moon_frames = np.array(moon_frames)
# the peak stands in front of the moon where they overlap (they don't, but be safe)
moon_frames[:, peak_lv > 0] = 0

# ---------- mist ------------------------------------------------------------
def periodic_noise(rows, period, spacings, seed):
    r = np.random.default_rng(seed)
    total = np.zeros((rows, period))
    amp, norm = 1.0, 0
    for sx, sy in spacings:
        nx, ny = period // sx, rows // sy + 2
        lat = r.random((ny, nx))
        ys = np.arange(rows) / sy; xs = np.arange(period) / sx
        y0 = np.floor(ys).astype(int); x0 = np.floor(xs).astype(int)
        fy = ys - y0; fx = xs - x0
        fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
        a = lat[y0][:, x0 % nx]; b = lat[y0][:, (x0 + 1) % nx]
        c = lat[y0 + 1][:, x0 % nx]; d = lat[y0 + 1][:, (x0 + 1) % nx]
        top = a + (b - a) * fx; bot = c + (d - c) * fx
        total += amp * (top + (bot - top) * fy[:, None]); norm += amp; amp *= 0.5
    return total / norm


MIST_RAMP = " .-~=:"


def mist_layer(period, seed, profile, strength):
    n = periodic_noise(ROWS, period, [(period // 4, 6), (period // 10, 3), (period // 20, 2)], seed)
    dens = np.clip((n - 0.5) * 3.2, 0, 1) * profile[:, None] * strength
    lv = np.clip(np.floor(dens * 6), 0, 5).astype(int)
    width = COLS + period
    tiled = np.tile(lv, (1, width // period + 1))[:, :width]
    return tiled


rr = np.arange(ROWS)
valley = np.clip((rr - 36) / 11, 0, 1) ** 1.5                  # thick at the bottom edge
wisps = np.exp(-((rr - 28.5) / 1.8) ** 2) * 0.75                # a thin band across the slopes
MA = mist_layer(40, 5, valley * 1.0 + wisps * 0.6, 1.2)      # back layer, slower
MB = mist_layer(60, 9, valley * 0.85 + np.exp(-((rr - 35) / 1.6) ** 2) * 0.6, 1.0)  # front, faster
MIST_COL = {1: '#33375f', 2: '#474c7c', 3: '#636999', 4: '#868cb8', 5: '#aeb3d6'}

# ---------- stars -----------------------------------------------------------
from scipy_free import dilate  # noqa: E402  (tiny helper below)


def star_cells():
    occupied = (peak > 0.02) | (moon > 0.015)
    occ = dilate(occupied, 2)
    # keep the text block clear
    tx0, tx1 = (TX - 24) // CW, (TX + len(TAG) * TAG_FS * 0.6 + 24) // CW
    ty0, ty1 = (NAME_Y - 44) // CH, (TAG_Y + 22) // CH
    occ[int(ty0):int(ty1) + 1, int(tx0):int(tx1) + 1] = True
    occ[33:, :] = True  # fog lives there
    picks = []
    for r in range(ROWS):
        for c in range(COLS):
            if not occ[r, c] and rng.random() < 0.028 * (1.25 - r / ROWS):
                picks.append((r, c))
    return picks


def svg():
    parts, css = [], []
    css.append('text{font-family:JBM,ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;white-space:pre}')
    css.append('.a{font-size:10px}')
    css += [f'.c{k}{{fill:{v}}}' for k, v in LEVEL.items()]
    css += [f'.m{k}{{fill:{v}}}' for k, v in MIST_COL.items()]

    # mountain
    pc = [(r, c, RAMP[peak_lv[r, c]], peak_lv[r, c]) for r in range(ROWS) for c in range(COLS) if peak_lv[r, c]]
    parts.append(f'<g class="a">{rows_to_text(pc, CW, CH)}</g>')

    # moon: cells that never change, then per-frame cells split into 8 phase groups
    stable = np.all(moon_frames == moon_frames[0], axis=0)
    base = [(r, c, RAMP[moon_frames[0][r, c]], moon_frames[0][r, c]) for r in range(ROWS) for c in range(COLS)
            if stable[r, c] and moon_frames[0][r, c]]
    parts.append(f'<g class="a">{rows_to_text(base, CW, CH)}</g>')
    phase = rng.integers(0, 8, (ROWS, COLS))
    MOON_T = 8
    for f in range(4):
        css.append(f'@keyframes f{f}{{0%,{num(f*25)}%{{opacity:0}}{num(f*25+0.001)}%,{num(f*25+25)}%{{opacity:1}}{num(f*25+25.001)}%,100%{{opacity:0}}}}')
    for f in range(4):
        for g in range(8):
            cl = [(r, c, RAMP[moon_frames[f][r, c]], moon_frames[f][r, c]) for r in range(ROWS) for c in range(COLS)
                  if not stable[r, c] and phase[r, c] == g and moon_frames[f][r, c]]
            if not cl:
                continue
            style = f'animation:f{f} {MOON_T}s linear {num(-g * MOON_T / 32)}s infinite'
            default = '' if f == 0 else ';opacity:0'
            parts.append(f'<g class="a" style="{style}{default}">{rows_to_text(cl, CW, CH)}</g>')

    # stars
    stars = star_cells()
    groups = {}
    for (r, c) in stars:
        kind = rng.random()
        if kind < 0.55:
            parts.append('')
            groups.setdefault('static', []).append((r, c, '.', 2 if rng.random() < 0.6 else 4))
        else:
            g = int(rng.integers(0, 8))
            bright = '+' if rng.random() < 0.7 else '*'
            groups.setdefault(('tw', g), []).append((r, c, bright))
    parts.append(f'<g class="a">{rows_to_text(groups.get("static", []), CW, CH)}</g>')
    css.append('@keyframes on{0%,6%{opacity:1}6.001%,100%{opacity:0}}')
    css.append('@keyframes off{0%,6%{opacity:0}6.001%,100%{opacity:1}}')
    for g in range(8):
        cl = groups.get(('tw', g), [])
        if not cl:
            continue
        d = num(-g * 2.0 - 0.37 * g)
        dur = 8 if g % 2 == 0 else 16
        dim = [(r, c, '.', 5) for r, c, _ in cl]
        brt = [(r, c, b, 9) for r, c, b in cl]
        parts.append(f'<g class="a" style="animation:off {dur}s linear {d}s infinite">{rows_to_text(dim, CW, CH)}</g>')
        parts.append(f'<g class="a" style="animation:on {dur}s linear {d}s infinite;opacity:0">{rows_to_text(brt, CW, CH)}</g>')

    # mist: knockout + glyphs, translated one cell at a time
    for name, M, dur in (('A', MA, LOOP), ('B', MB, LOOP)):
        period = M.shape[1] - COLS
        cl = [(r, c, MIST_RAMP[M[r, c]], M[r, c]) for r in range(ROWS) for c in range(M.shape[1]) if M[r, c]]
        css.append(f'@keyframes d{name}{{from{{transform:translateX(0)}}to{{transform:translateX(-{period * CW}px)}}}}')
        parts.append(f'<g style="animation:d{name} {dur}s steps({period}) infinite">'
                     f'<path fill="#000" d="{runs_path([(r, c) for r, c, g, l in cl if l >= 2], CW, CH)}"/>'
                     f'<g class="a">{rows_to_text(cl, CW, CH, cls_of=lambda l: f"m{l}")}</g></g>')

    # typed name and tagline
    t0n, dtn = 0.9, 0.075
    t0t, dtt = t0n + len(NAME) * dtn + 0.45, 0.032
    css.append('@keyframes tp{from{fill-opacity:0}to{fill-opacity:1}}')
    css.append('.k{animation:tp .01s steps(1,start) both}')

    def typed(s, t0, dt, cls_map):
        out = []
        for i, ch in enumerate(s):
            cls = cls_map(ch)
            out.append(f'<tspan class="k {cls}" style="animation-delay:{num(t0 + i * dt)}s">{esc(ch)}</tspan>')
        return ''.join(out)

    css.append('.nm{font-size:%dpx;font-weight:700;fill:#f2f4fb;letter-spacing:0}' % NAME_FS)
    css.append('.tg{font-size:%dpx;fill:#a2a8df}.tg .dot{fill:#5355a8}.tg .at{fill:#8187cf}' % TAG_FS)
    parts.append(f'<text x="{TX}" y="{NAME_Y}" class="nm">{typed(NAME, t0n, dtn, lambda c: "")}</text>')
    parts.append(f'<text x="{TX}" y="{TAG_Y}" class="tg">{typed(TAG, t0t, dtt, lambda c: "dot" if c == "·" else ("at" if c == "@" else ""))}</text>')

    # cursors: default (no motion) state is the finished line with a still cursor at the end
    na, ta = NAME_FS * 0.6, TAG_FS * 0.6
    n_end, t_end = TX + len(NAME) * na, TX + len(TAG) * ta
    tn_done, tt_done = t0n + len(NAME) * dtn, t0t + len(TAG) * dtt
    css.append(f'@keyframes mvN{{from{{transform:translateX(-{num(len(NAME) * na)}px)}}to{{transform:translateX(0)}}}}')
    css.append(f'@keyframes mvT{{from{{transform:translateX(-{num(len(TAG) * ta)}px)}}to{{transform:translateX(0)}}}}')
    css.append(f'@keyframes shN{{0%,{num((t0t - 0.05) / (t0t) * 100)}%{{opacity:1}}{num(t0t / t0t * 100 - 0.001)}%,100%{{opacity:0}}}}')
    css.append('@keyframes blink{0%,49.9%{opacity:1}50%,100%{opacity:0}}')
    css.append('@keyframes hide{from{opacity:0}to{opacity:1}}')
    parts.append(f'<g style="opacity:0;animation:shN {num(t0t)}s linear both">'
                 f'<rect x="{num(n_end + 3)}" y="{NAME_Y - 26}" width="{num(na * 0.55)}" height="31" fill="#a2a8df" '
                 f'style="animation:mvN {num(len(NAME) * dtn)}s steps({len(NAME)},start) {num(t0n)}s both"/></g>')
    parts.append(f'<g style="animation:hide .01s steps(1,end) {num(t0t - 0.05)}s both">'
                 f'<g style="animation:blink 1.1s steps(1,end) {num(tt_done)}s infinite">'
                 f'<rect x="{num(t_end + 3)}" y="{TAG_Y - 12}" width="{num(ta * 0.6)}" height="16" fill="#a2a8df" '
                 f'style="animation:mvT {num(len(TAG) * dtt)}s steps({len(TAG)},start) {num(t0t)}s both"/></g></g>')

    css.append('@media (prefers-reduced-motion:reduce){*{animation:none!important}}')

    used = set(RAMP + MIST_RAMP + NAME + TAG + '+*.')
    fonts = font_face('JBM', 400, ''.join(used - set(NAME))) + font_face('JBM', 700, NAME)
    label = f"{NAME}. {TAG}. ASCII art of a mountain peak and a rising moon at night, fog drifting across the slopes and stars twinkling."
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc_attr(label)}">'
            f'<title>{esc_attr(NAME)}</title>'
            f'<defs><clipPath id="r"><rect width="{W}" height="{H}" rx="20"/></clipPath></defs>'
            f'<style>{fonts}{"".join(css)}</style>'
            f'<g clip-path="url(#r)"><rect width="{W}" height="{H}" fill="#000"/>{"".join(parts)}</g></svg>')


def esc_attr(s):
    return s.replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    s = svg()
    p = os.path.join(OUT, 'hero.svg')
    open(p, 'w').write(s)
    print(p, len(s.encode()) // 1024, 'KB')
