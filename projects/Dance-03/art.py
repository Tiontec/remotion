"""Vector, lettering, palette, and compositing helpers. Coordinates are in 1080 x 1440 design pixels."""

import json, functools
import skia as sk
from motion import *
from math import pi, sin, cos, sqrt, atan2
from pathlib import Path

ink = 0x0B0B12
night = 0x151421
sun = 0xFFDD38
ice = 0xB8AEFF
pale = 0xF5F4F2
muted = 0xAAAABF
mint = 0x88FFDE
events = json.loads(Path("notes/cues.json").read_text())["events"]
captions = json.loads(Path("notes/captions.json").read_text())
ct = np.array([e["frame"] for e in events])
pulses = np.array([e["strength"] for e in events])


def beat(f, fall=6):
    return float(np.max(np.where(ct <= f, pulses * np.exp(-np.abs(f - ct) / fall), 0)))


class Target:
    pass


G = Target()


def start(width=1080, height=None):
    height = height if height else width * 4 // 3
    G.w = width
    G.h = height
    G.buf = np.empty((height, width, 4), dtype="u1")
    G.surface = sk.Surface(G.buf, colorType=sk.ColorType.kRGBA_8888_ColorType)
    G.c = G.surface.getCanvas()
    G.c.scale(width / 1080, width / 1080)


def save():
    G.c.save()


def reset():
    G.c.restore()


def move(x, y):
    G.c.translate(x, y)


def scale(x, y=None):
    G.c.scale(x, y if y != None else x)


def turn(deg):
    G.c.rotate(deg)


def at(x, y, s=1, r=0):
    save()
    move(x, y)
    turn(r)
    scale(s)
    move(-x, -y)


def col(c, a=1):
    return int(c) | (int(255 * clamp(a) + 0.5) << 24)


def brush(c=pale, a=1, w=0):
    p = sk.Paint(Color=col(c, a), AntiAlias=True)
    if w:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeCap(sk.Paint.kRound_Cap)
        p.setStrokeJoin(sk.Paint.kRound_Join)
    return p


def cast(c, a=1, w=0):
    return c if isinstance(c, sk.Paint) else brush(c, a, w)


def linear(x, y, l, r, cs, ps=None):
    p = brush()
    p.setShader(
        sk.GradientShader.MakeLinear(
            [(x, y), (l, r)], [col(*k) if isinstance(k, tuple) else col(k) for k in cs], ps
        )
    )
    return p


def radial(x, y, r, cs, ps=None):
    p = brush()
    p.setShader(
        sk.GradientShader.MakeRadial(
            (x, y), r, [col(*k) if isinstance(k, tuple) else col(k) for k in cs], ps
        )
    )
    return p


def bg(c):
    G.c.clear(col(c))


def panel(x, y, w, h, c, a=1, r=0, stroke=0):
    G.c.drawRoundRect(sk.Rect.MakeXYWH(x, y, w, h), r, r, cast(c, a, stroke))


def circ(x, y, r, c, a=1, w=0):
    if r > 0:
        G.c.drawCircle(x, y, r, cast(c, a, w))


def glow(x, y, r, c, a=1):
    circ(x, y, r, radial(x, y, r, [(c, a), (c, a * 0.28), (c, 0)], [0, 0.45, 1]))


def path(pts, c, a=1, w=0, close=None):
    p = sk.Path()
    p.addPoly(list(map(tuple, pts)), not w if close is None else close)
    G.c.drawPath(p, cast(c, a, w))


def line(x, y, x1, y1, c, a=1, w=2):
    G.c.drawLine(x, y, x1, y1, cast(c, a, w))


def points(pts, c, a, w, lines=False):
    if len(pts):
        G.c.drawPoints(
            sk.Canvas.kLines_PointMode if lines else sk.Canvas.kPoints_PointMode,
            list(map(tuple, pts)),
            brush(c, a, w),
        )


def clip(x, y, w, h, r=0):
    rr = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x, y, w, h), r, r)
    G.c.clipRRect(rr, doAntiAlias=True)


def clipcircle(x, y, r):
    p = sk.Path()
    p.addCircle(x, y, r)
    G.c.clipPath(p, doAntiAlias=True)


def arc(x, y, r, a0, a1, c, a=1, w=2):
    G.c.drawArc(sk.Rect.MakeLTRB(x - r, y - r, x + r, y + r), a0, a1 - a0, False, cast(c, a, w))


faces = {
    i: sk.Typeface.MakeFromFile("assets/fonts/" + f)
    for i, f in zip("csm", ["SC.otf", "Display.ttf", "Mono.ttf"])
}


@functools.lru_cache(maxsize=300)
def font(k, size):
    f = sk.Font(faces[k], size)
    f.setSubpixel(True)
    f.setHinting(sk.FontHinting.kNone)
    f.setEdging(sk.Font.Edging.kAntiAlias)
    f.setLinearMetrics(True)
    return f


def length(s, size, k="c"):
    return font(k, size).measureText(s)


def label(x, y, s, sz, c=pale, k="c", align=0, a=1, ls=0, w=0):
    if a < 0.004 or not s:
        return
    f = font(k, sz)
    p = cast(c, a, w)
    x -= (f.measureText(s) + ls * (len(s) - 1)) * align
    if ls:
        for ch in s:
            G.c.drawString(ch, x, y, f, p)
            x += f.measureText(ch) + ls
    else:
        G.c.drawString(s, x, y, f, p)


def middle(x, y, s, sz, c=pale, k="c", a=1, ls=0, w=0):
    label(x, y, s, sz, c, k, 0.5, a, ls, w)


@functools.lru_cache(maxsize=100)
def pic(src):
    return sk.Image.open(src)


opts = sk.SamplingOptions(sk.FilterMode.kLinear)


def draw(im, x=0, y=0, w=1080, h=1440, a=1, src=None):
    if isinstance(im, str):
        im = pic(im)
    src = sk.Rect.MakeXYWH(*src) if src is not None else sk.Rect.MakeWH(im.width(), im.height())
    G.c.drawImageRect(im, src, sk.Rect.MakeXYWH(x, y, w, h), opts, brush(pale, a))


def arrimage(arr):
    return sk.Image.fromarray(
        arr,
        colorType=sk.ColorType.kRGBA_8888_ColorType,
        alphaType=sk.AlphaType.kPremul_AlphaType,
        copy=True,
    )


def burst(x, y, p, c, maxr):
    if 0 < p < 1:
        circ(x, y, mix(19, maxr, p), c, (1 - p) ** 1.6, 2 + 19 * (1 - p))


def pairs(x, y, r, orient, values, inner):
    a = orient + np.asarray(values)
    return np.stack(
        [
            np.stack((np.sin(a) * r + x, -np.cos(a) * r + y), -1),
            np.stack((np.sin(a) * (r - inner) + x, -np.cos(a) * (r - inner) + y), -1),
        ],
        1,
    ).reshape(-1, 2)
