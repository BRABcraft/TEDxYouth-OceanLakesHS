"""Draws the site's construction-line artwork and the event logo files.

Only needed if you change the artwork or the licensed event name:
    py -m pip install fonttools brotli
    py source/artwork.py

Every blue line is measured from the real outlines of the typeface (Archivo),
so nothing here is decoration laid on top: it is how the letters are built.
"""
import json
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

ROOT = Path(__file__).resolve().parent.parent
ARCHIVO = ROOT / "assets/fonts/archivo.woff2"
INTER = ROOT / "source/fonts/inter.woff2"
OUT = ROOT / "source/art"
CAP = 686
_cache = {}


def font(path=ARCHIVO, **axes):
    key = (str(path), tuple(sorted(axes.items())))
    if key not in _cache:
        f = TTFont(path)
        full = {a.axisTag: axes.get(a.axisTag, a.defaultValue) for a in f["fvar"].axes}
        _cache[key] = instantiateVariableFont(f, full)
    return _cache[key]


def n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def glyph(f, ch):
    return f.getBestCmap()[ord(ch)]


def path(f, name, m):
    pen = SVGPathPen(f.getGlyphSet(), ntos=n)
    f.getGlyphSet()[name].draw(TransformPen(pen, m))
    return pen.getCommands()


def contours(f, name):
    """[(kind, points)] per contour; kind is l (line) or q (curve)."""
    pen = DecomposingRecordingPen(f.getGlyphSet())
    f.getGlyphSet()[name].draw(pen)
    out, cur, at = [], [], None
    for op, pts in pen.value:
        if op == "moveTo":
            cur, at = [], pts[0]
            start = at
        elif op == "lineTo":
            cur.append(("l", [at, pts[0]])); at = pts[0]
        elif op == "qCurveTo":
            cur.append(("q", [at, *pts])); at = pts[-1]
        elif op == "curveTo":
            cur.append(("q", [at, *pts])); at = pts[-1]
        elif op == "closePath":
            if at != start:
                cur.append(("l", [at, start]))
            out.append(cur)
    return out


def row_width(text, wght, wdth, track):
    f = font(wght=wght, wdth=wdth)
    w, gs = 0, f.getGlyphSet()
    first, last = glyph(f, text[0]), glyph(f, text[-1])
    for ch in text:
        w += gs[glyph(f, ch)].width + track
    b0, b1 = BoundsPen(gs), BoundsPen(gs)
    gs[first].draw(b0); gs[last].draw(b1)
    lsb = b0.bounds[0]
    return w - track - lsb - (gs[last].width - b1.bounds[2]), lsb


def fit(text, wght, target, track):
    """Set the row by the font's own width axis, never by stretching it."""
    lo, hi = 62.0, 125.0
    for _ in range(12):
        mid = (lo + hi) / 2
        if row_width(text, wght, mid, track)[0] < target:
            lo = mid
        else:
            hi = mid
    return round((lo + hi) / 2, 1)


def construct(rows, wght=800, target=None, track=-6, gap=96, wdth=112, bleed=900, drafts=(100, 300, 500, 650), crop=False):
    """Returns (drawing, solid, width, height). Drawing = construction lines."""
    guide, draft, handle, node, outline, solid = [], [], [], [], [], []
    y, W = 0, 0
    pitch = CAP + gap
    for r, word in enumerate(rows):
        wd = fit(word, wght, target, track) if target else wdth
        f = font(wght=wght, wdth=wd)
        gs = f.getGlyphSet()
        total, lsb = row_width(word, wght, wd, track)
        W = max(W, total)
        base = y + CAP
        x = -lsb
        guide += [f"M{-bleed} {n(y)}H{n(total + 150)}", f"M{-bleed} {n(base)}H{n(total + 150)}"]
        for i, ch in enumerate(word):
            g = glyph(f, ch)
            m = (1, 0, 0, -1, x, base)
            T = lambda p: (p[0] + x, base - p[1])
            solid.append(path(f, g, m)); outline.append(solid[-1])
            bp = BoundsPen(gs); gs[g].draw(bp)
            x0, y0, x1, y1 = bp.bounds
            cx = x + (x0 + x1) / 2
            # Earlier drafts: the same letter at lighter weights, sharing a centre.
            for w in drafts:
                fd = font(wght=w, wdth=wd)
                bd = BoundsPen(fd.getGlyphSet()); fd.getGlyphSet()[g].draw(bd)
                dx = cx - (bd.bounds[0] + bd.bounds[2]) / 2
                draft.append(path(fd, g, (1, 0, 0, -1, dx, base)))
            for c in contours(f, g):
                on = [T(s[1][0]) for s in c]
                xs = [p[0] for s in c for p in map(T, s[1])]
                ys = [p[1] for s in c for p in map(T, s[1])]
                curves = [s for s in c if s[0] == "q"]
                if len(curves) >= 4 and ch in "SOU0?@“R":
                    ex, ey = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
                    rx, ry = (max(xs) - min(xs)) / 2, (max(ys) - min(ys)) / 2
                    if rx > 40 and ry > 40:
                        guide.append(f"M{n(ex-rx)} {n(ey)}a{n(rx)} {n(ry)} 0 1 0 {n(2*rx)} 0a{n(rx)} {n(ry)} 0 1 0 {n(-2*rx)} 0")
                        guide.append(f"M{n(ex-rx-60)} {n(ey)}h{n(2*rx+120)}M{n(ex)} {n(ey-ry-60)}v{n(2*ry+120)}")
                for kind, pts in c:
                    p = [T(q) for q in pts]
                    if kind == "l":
                        (ax, ay), (bx, by) = p
                        dx, dy = bx - ax, by - ay
                        L = (dx * dx + dy * dy) ** .5
                        if L > 150 and abs(dx) > 8 and abs(dy) > 8:      # diagonals run on
                            k = 260 / L
                            guide.append(f"M{n(ax-dx*k)} {n(ay-dy*k)}L{n(bx+dx*k)} {n(by+dy*k)}")
                        elif L > 300 and abs(dx) <= 8:                   # stems
                            guide.append(f"M{n(ax)} {n(y-70)}V{n(base+70)}")
                    else:
                        handle.append("M" + "L".join(f"{n(a)} {n(b)}" for a, b in p))
                        node += [f"M{n(a-5)} {n(b)}a5 5 0 1 0 10 0a5 5 0 1 0 -10 0" for a, b in p[1:-1]]
                node += [f"M{n(a-7)} {n(b-7)}h14v14h-14z" for a, b in on]
            x += gs[g].width + track
        y += pitch
    H = y - gap
    if crop:                      # frame a lone mark by its own top and bottom
        lo, hi = CAP - y1, CAP - y0
        guide[:2] = [f"M{-bleed} {n(v)}H{n(W + 150)}" for v in (lo, hi)]
        H = (lo, hi - lo)
    seen = lambda a: "".join(dict.fromkeys(a))
    d = (f'<path class="g" d="{seen(guide)}"/><path class="d" d="{seen(draft)}"/>'
         f'<path class="h" d="{seen(handle)}"/><path class="o" d="{seen(outline)}"/><path class="n" d="{seen(node)}"/>')
    return d, f'<path class="s" d="{"".join(solid)}"/>', W, H


def save(name, rows, pad=(60, 60, 60, 60), **kw):
    d, s, W, H = construct(rows, **kw)
    t, r, b, l = pad
    top, H = H if isinstance(H, tuple) else (0, H)
    box = f"{-l} {n(top-t)} {n(W+l+r)} {n(H+t+b)}"
    (OUT / f"{name}.json").write_text(json.dumps({"box": box, "w": W, "h": H, "draw": d, "solid": s}), "utf8")
    print(f"{name:8} {n(W)} x {n(H)}  {len(d)+len(s):>6} bytes")
    return d, s, box


# TED's official "TEDx" outline, copied unchanged from TED's own logo generator
# (landing-pages.ted.com/tedx-logo-generator). Do not redraw or recolour it.
TEDX = ("M205.62,240.63H50.79V98.84H530.5V240.63H375.73V652.07H205.62Z"
        "M556.94,98.84h465.67V240.63H727.16v68.94h295.45V441.34H727.16v68.94h295.53V652.07H556.94Z"
        "M1051.26,98.84h279.33c184.12,0,249.2,136.37,249.2,275.8,0,169.74-89.76,277.43-282.44,277.43H1051.26Z"
        "m170.21,411.44H1288c106,0,121.54-86,121.54-138,0-34.8-10.89-131.65-133.93-131.65h-54.17Z"
        "M1824.37,440.24,1772.44,354l-50.63,86.22H1597.1L1715.49,265.9l-114-166.76h124.75l46.2,82.43L1820,99.14h124.72l-114,166.76,118.4,174.34Z")


def logo(place="Ocean Lakes HS ", modifier="Youth"):
    """Same proportions as TED's generator: mark 50 high, Inter at 66.5, 65.33 line pitch, -2 tracking."""
    size, pitch, track = 66.5, 65.33, -2
    x, parts = 0, []
    for txt, wght in ((place, 200), (modifier, 700)):
        f = font(INTER, wght=wght, opsz=32)
        k = size / f["head"].unitsPerEm
        for ch in txt:
            g = glyph(f, ch)
            if ch != " ":
                parts.append(path(f, g, (k, 0, 0, -k, x, 50 + pitch)))
            x += f.getGlyphSet()[g].width * k + (track if ch != " " else 0)
    k = 50 / (652.07 - 98.84)
    mark = f'<path fill="#EB0028" transform="scale({k:.5f}) translate(-50.79 -98.84)" d="{TEDX}"/>'
    w, h = x + 2, 50 + pitch + 1
    for tone, colour, bg in (("on-white", "#000", "#fff"), ("on-black", "#fff", "#000")):
        body = f'{mark}<path fill="{colour}" d="{"".join(parts)}"/>'
        svg = lambda vb, extra="": (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" role="img" '
                                    f'aria-label="TEDx Ocean Lakes HS Youth">{extra}{body}</svg>')
        (ROOT / f"assets/img/logo-{tone}.svg").write_text(svg(f"0 0 {n(w)} {n(h)}"), "utf8")
        m = 40
        pad = f'<rect x="{-m}" y="{-m}" width="{n(w+2*m)}" height="{n(h+2*m)}" fill="{bg}"/>'
        (ROOT / f"brand/logo/logo-{tone}.svg").write_text(svg(f"{-m} {-m} {n(w+2*m)} {n(h+2*m)}", pad), "utf8")
    print(f"logo     {n(w)} x {n(h)}")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    save("hero", ["SHOW", "YOUR", "WORK"], target=2900)
    save("about", ["?"], wdth=125, gap=0, bleed=150)
    save("speak", ["“"], wdth=125, gap=0, bleed=150, crop=True)
    save("attend", ["100"], wdth=112, gap=0, bleed=150)
    save("sponsors", ["+"], wdth=125, gap=0, bleed=150, crop=True)
    save("contact", ["@"], wdth=110, gap=0, bleed=150, crop=True)
    save("missing", ["404"], wdth=112, gap=0, bleed=150)
    logo()
