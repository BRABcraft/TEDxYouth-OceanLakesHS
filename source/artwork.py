"""Draws the site's construction-line artwork and the event logo files.

Only needed if you change the artwork or the licensed event name:
    py -m pip install fonttools brotli
    py source/artwork.py

Every blue line is measured from the real outlines of the typeface (Inter),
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
INTER = ROOT / "assets/fonts/inter.woff2"
OUT = ROOT / "source/art"
CAP = 1490       # Inter's cap height, out of 2048 units to the em
UNIT = 700 / CAP  # drawings are made with capitals about 700 high
_cache = {}


def font(path=INTER, **axes):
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


def row_width(text, wght, track):
    """Ink width of a row and its first side bearing, in font units."""
    f = font(wght=wght, opsz=32)
    gs = f.getGlyphSet()
    w = sum(gs[glyph(f, ch)].width + track for ch in text) - track
    b0, b1 = BoundsPen(gs), BoundsPen(gs)
    gs[glyph(f, text[0])].draw(b0); gs[glyph(f, text[-1])].draw(b1)
    return w - b0.bounds[0] - (gs[glyph(f, text[-1])].width - b1.bounds[2]), b0.bounds[0]


def construct(rows, wght=800, target=None, track=-40, gap=96, bleed=900, drafts=(100, 300, 500, 650), crop=False):
    """Returns (drawing, solid, width, height). Drawing = construction lines."""
    guide, draft, handle, node, outline, solid = [], [], [], [], [], []
    y, W = 0, 0
    for r, word in enumerate(rows):
        f = font(wght=wght, opsz=32)
        gs = f.getGlyphSet()
        total, lsb = row_width(word, wght, track)
        k = target / total if target else UNIT      # rows are scaled evenly, never stretched
        cap, total = CAP * k, total * k
        W = max(W, total)
        base = y + cap
        x = -lsb * k
        guide += [f"M{-bleed} {n(y)}H{n(total + 150)}", f"M{-bleed} {n(base)}H{n(total + 150)}"]
        for i, ch in enumerate(word):
            g = glyph(f, ch)
            m = (k, 0, 0, -k, x, base)
            T = lambda p: (p[0] * k + x, base - p[1] * k)
            solid.append(path(f, g, m)); outline.append(solid[-1])
            bp = BoundsPen(gs); gs[g].draw(bp)
            x0, y0, x1, y1 = bp.bounds
            cx = x + (x0 + x1) / 2 * k
            # Earlier drafts: the same letter at lighter weights, sharing a centre.
            for w in drafts:
                fd = font(wght=w, opsz=32)
                bd = BoundsPen(fd.getGlyphSet()); fd.getGlyphSet()[g].draw(bd)
                dx = cx - (bd.bounds[0] + bd.bounds[2]) / 2 * k
                draft.append(path(fd, g, (k, 0, 0, -k, dx, base)))
            for c in contours(f, g):
                on = [T(s[1][0]) for s in c]
                xs = [p[0] for s in c for p in map(T, s[1])]
                ys = [p[1] for s in c for p in map(T, s[1])]
                curves = [s for s in c if s[0] == "q"]
                if len(curves) >= 4 and ch in "SOU0?@…R":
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
                            e = 260 / L
                            guide.append(f"M{n(ax-dx*e)} {n(ay-dy*e)}L{n(bx+dx*e)} {n(by+dy*e)}")
                        elif L > 300 and abs(dx) <= 8:                   # stems
                            t0, t1 = (min(ay, by), max(ay, by)) if crop else (y, base)
                            guide.append(f"M{n(ax)} {n(t0-70)}V{n(t1+70)}")
                    else:
                        handle.append("M" + "L".join(f"{n(a)} {n(b)}" for a, b in p))
                        node += [f"M{n(a-5)} {n(b)}a5 5 0 1 0 10 0a5 5 0 1 0 -10 0" for a, b in p[1:-1]]
                node += [f"M{n(a-7)} {n(b-7)}h14v14h-14z" for a, b in on]
            x += (gs[g].width + track) * k
        y += cap + gap
    H = y - gap
    if crop:                      # frame a lone mark by its own top and bottom
        lo, hi = cap - y1 * k, cap - y0 * k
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
        f = font(wght=wght, opsz=32)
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


def export():
    """Standalone headline files for flyers and slides, on white and on black."""
    a = json.loads((OUT / "hero.json").read_text("utf8"))
    x, y, w, h = map(float, a["box"].split())
    for tone, bg, fg, faint in (("", "#fff", "#0a0a0a", "#a4dded"), ("-dark", "#000", "#fff", "#34748a")):
        css = (f".g,.d,.h,.o{{fill:none}}.g{{stroke:#6fc3de;stroke-width:3}}.d{{stroke:{faint};stroke-width:2.5}}.h{{stroke:#6fc3de;stroke-width:2}}"
               f".o{{stroke:{fg};stroke-width:4}}.n{{fill:{bg};stroke:{fg};stroke-width:2.5}}.s{{fill:{fg}}}")
        for name, split in (("draft", 1), ("split", .42), ("final", 0)):
            c = x + w * split
            cut = f'<path d="M{n(c)} {n(y)}v{n(h)}" stroke="#eb0028" stroke-width="8"/>' if name == "split" else ""
            (ROOT / f"brand/artwork/show-your-work-{name}{tone}.svg").write_text(
                f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{a["box"]}"><style>{css}</style><path fill="{bg}" d="M{n(x)} {n(y)}h{n(w)}v{n(h)}h{n(-w)}z"/>'
                f'<clipPath id="c"><path d="M{n(c)} {n(y)}H{n(x+w)}v{n(h)}H{n(c)}z"/></clipPath>{a["draw"]}<g clip-path="url(#c)">{a["solid"]}</g>{cut}</svg>', "utf8")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    save("hero", ["SHOW", "YOUR", "WORK"], target=2900)
    save("about", ["?"], gap=0, bleed=150)
    save("speak", ["…"], gap=0, bleed=150, crop=True)
    save("attend", ["100"], gap=0, bleed=150)
    save("sponsors", ["+"], gap=0, bleed=150, crop=True)
    save("contact", ["@"], gap=0, bleed=150, crop=True)
    save("missing", ["404"], gap=0, bleed=150)
    logo()
    export()
