"""Shared helpers for the profile SVGs: font subsetting, ASCII grids, text emitters."""
import base64, io, os
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src')
OUT = os.path.join(os.path.dirname(HERE), 'assets', 'profile')

RAMP = " .:-=+*#%@"
# Level colours sampled from the X banner (indigo shadows to near-white highlights).
LEVEL = {1: '#34366e', 2: '#43458c', 3: '#5355a8', 4: '#6669bd', 5: '#8187cf',
         6: '#a2a8df', 7: '#c4caee', 8: '#dde2f6', 9: '#eef1fa'}


def font_face(family, weight, chars):
    """Subset JetBrains Mono (OFL) to `chars` at a fixed weight, as an @font-face rule."""
    f = TTFont(os.path.join(SRC, 'JetBrainsMono.woff2'))
    f = instancer.instantiateVariableFont(f, {'wght': weight})
    opts = subset.Options(); opts.flavor = 'woff2'; opts.layout_features = []
    opts.name_IDs = []; opts.hinting = False; opts.notdef_outline = True
    s = subset.Subsetter(opts); s.populate(text=''.join(sorted(set(chars + ' ')))); s.subset(f)
    buf = io.BytesIO(); f.flavor = 'woff2'; f.save(buf)
    b = base64.b64encode(buf.getvalue()).decode()
    return f"@font-face{{font-family:{family};font-weight:{weight};src:url(data:font/woff2;base64,{b}) format('woff2')}}"


def esc(c):
    return {'<': '&lt;', '>': '&gt;', '&': '&amp;', '"': '&quot;'}.get(c, c)


def num(v):
    return ('%.2f' % v).rstrip('0').rstrip('.')


def rows_to_text(cells, cw, ch, ox=0, oy=0, baseline=0.78, cls_of=lambda lvl: f'c{lvl}', attrs=''):
    """cells: iterable of (row, col, char, level). One <text> per row, a <tspan x> per same-colour run."""
    by_row = {}
    for r, c, g, l in cells:
        by_row.setdefault(r, []).append((c, g, l))
    out = []
    for r in sorted(by_row):
        items = sorted(by_row[r])
        spans, run = [], None
        for c, g, l in items:
            if run and run['l'] == l and run['end'] == c:
                run['s'] += esc(g); run['end'] = c + 1
            else:
                run = {'c': c, 'l': l, 's': esc(g), 'end': c + 1}; spans.append(run)
        y = oy + (r + baseline) * ch
        body = ''.join(f'<tspan x="{num(ox + s["c"] * cw)}" class="{cls_of(s["l"])}">{s["s"]}</tspan>' for s in spans)
        out.append(f'<text y="{num(y)}"{attrs}>{body}</text>')
    return ''.join(out)


def runs_path(cells, cw, ch, ox=0, oy=0):
    """Black knockout rectangles behind cells, merged into horizontal runs, as one path d."""
    by_row = {}
    for r, c in cells:
        by_row.setdefault(r, set()).add(c)
    d = []
    for r in sorted(by_row):
        cols = sorted(by_row[r]); start = prev = cols[0]
        for c in cols[1:] + [None]:
            if c is not None and c == prev + 1:
                prev = c; continue
            d.append(f'M{num(ox + start * cw)} {num(oy + r * ch)}h{num((prev - start + 1) * cw)}v{num(ch)}h-{num((prev - start + 1) * cw)}z')
            if c is not None:
                start = prev = c
    return ''.join(d)
