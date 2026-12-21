"""Frame-independent photography, color transforms and typography for the film."""

from art import *
from math import tan, ceil
from PIL import Image, ImageFilter

lime = 0xFFDA4B
ivory = 0xFFFDF6
deep = 0x070B11
smoke = 0x9FADB9
teal = 0x8CEADF
blue = 0x19293C
orange = 0xFF9A41


def fade(t, a, b, d=0.46):
    return step(t, a, a + d) * (1 - step(t, b - d, b))


def interp(x, *p):
    for (u, a), (v, b) in zip(p, p[1:]):
        if x <= v:
            return mix(a, b, step(x, u, v))
    return p[-1][1]


def layer(alpha):
    G.c.saveLayer(None, brush(pale, alpha))


def full(c=deep, a=1):
    panel(-1, -1, 1082, 1442, c, a)


def shade(z=1, top=530, bot=1000):
    if z:
        panel(
            0,
            0,
            1080,
            top,
            linear(0, 0, 0, top, [(deep, z * 0.94), (deep, z * 0.68), (deep, 0)], [0, 0.44, 1]),
        )
        panel(0, bot, 1080, 1440 - bot, linear(0, bot, 0, 1440, [(deep, 0), (deep, z * 0.95)]))


def ground(t):
    full(deep)
    glow(387 + 450 * sin(0.42 * t), 610 + 320 * cos(0.65 * t), 1000, 0x214567, 0.56)
    glow(950 + 230 * cos(0.33 * t), 1320, 835, 0x114342, 0.32)


def logo(x, y, s, a=1):
    save()
    clip(x - s * 0.5, y - s * 0.5, s, s, 0.229 * s)
    draw("assets/icon.png", x - s * 0.5, y - s * 0.5, s, s, a)
    reset()
    panel(x - s * 0.5, y - s * 0.5, s, s, ivory, 0.38 * a, 0.229 * s, 2)


def glass(x, y, w, h, amt=1, fill=0x0A1017, rad=None):
    r = h * 0.5 if rad is None else rad
    panel(x, y, w, h, fill, 0.68 * amt, r)
    panel(
        x,
        y,
        w,
        h,
        linear(
            x, y, x + 0.25 * w, y + h, [(ivory, 0.19 * amt), (ivory, 0.037 * amt), (ivory, 0.09 * amt)]
        ),
        r=r,
    )
    panel(x, y, w, h, ivory, 0.49 * amt, r, 1.8)
    line(x + r * 0.87, y + 1, x + w * 0.68, y + 1, ivory, amt * 0.52, 1.6)


def pin(x, y, r, c=lime, a=1):
    for u in [-1, 1]:
        for v in [-1, 1]:
            path(
                [(x + r * u, y + 0.56 * r * v), (x + r * u, y + r * v), (x + 0.56 * r * u, y + r * v)],
                c,
                a,
                4,
            )
    circ(x, y, 4, c, a)


def tell(t, s, tag, sub, main, accent="", sz=98, end=4, xx=60, y=221):
    # Reveal each glyph with its own local travel, keeping its resting baseline.
    q = t - s
    a = fade(q, -0.06, end - 0.08, 0.32)
    if a <= 0:
        return
    yy = y - 30 * step(q, end - 0.55, end)
    line(xx, yy - 122, xx + 51 * a, yy - 122, lime, a, 6)
    label(xx + 70, yy - 111, tag, 31, lime, "m", a=a, ls=2)
    X = xx
    for i, ch in enumerate(main + accent):
        p = fast(q, i * 0.042, 0.53 + i * 0.042)
        save()
        clip(X - 10, yy - sz * 1.12, sz * 1.35, sz * 1.32)
        label(X, yy + (1 - p) * sz * 1.28, ch, sz, ivory if i < len(main) else lime, a=a * p)
        reset()
        X += length(ch, sz) - 1
    if sub:
        label(xx, yy + 65 + (1 - fast(q, 0.23, 0.88)) * 24, sub, 37, ivory, a=a * step(q, 0.23, 0.63))


def crop(im, x, y, w, h, z=1, cx=0.5, cy=0.5):
    iw, ih = im.width(), im.height()
    ss = max(w / iw, h / ih) * z
    sw, sh = w / ss, h / ss
    return clamp(iw * cx - sw / 2, 0, iw - sw), clamp(ih * cy - sh / 2, 0, ih - sh), sw, sh


@functools.lru_cache(None)
def photo(k, grade=""):
    name = "assets/" + k + ".jpg"
    if not grade:
        return pic(name).makeRasterImage()
    im = Image.open(name).convert("RGB")
    if grade == "blur":
        im = im.resize((420, 280)).filter(ImageFilter.GaussianBlur(8))
    else:
        pal = {
            "gold": [[12, 12, 30], [114, 55, 52], [221, 133, 72], [255, 201, 114], [255, 253, 228]],
            "teal": [[3, 13, 31], [5, 65, 80], [62, 153, 149], [160, 227, 202], [255, 255, 234]],
            "silver": [[6, 13, 14], [41, 44, 49], [117, 121, 122], [206, 208, 205], [254, 253, 244]],
        }
        a = np.asarray(im).astype("f")
        if grade in pal:
            lum = a[:, :, 0] * 0.24 + a[:, :, 1] * 0.61 + a[:, :, 2] * 0.15
            v = np.stack([np.interp(lum, [0, 64, 128, 192, 255], l) for l in zip(*pal[grade])], axis=2)
            a = 0.18 * a + 0.82 * v if grade != "silver" else v
        elif grade == "lift":
            # y = x + a soft shadow shoulder. Maintain zero and white points.
            a = 255 * (a / 255) ** 0.66
        elif grade == "night":
            a = 255 * ((a / 255) ** 0.68) * [1.1, 1, 0.96]
        im = Image.fromarray(np.clip(a, 0, 255).astype("uint8"))
    return sk.Image.fromarray(
        np.asarray(im.convert("RGBA")), colorType=sk.ColorType.kRGBA_8888_ColorType, copy=True
    )


def shot(k, x=0, y=0, w=1080, h=1440, z=1, cx=0.5, cy=0.5, r=0, a=1, g=""):
    if a <= 0 or min(w, h) < 0.01:
        return
    im = photo(k, g)
    if r:
        save()
        clip(x, y, w, h, r)
    draw(im, x, y, w, h, a, crop(im, x, y, w, h, z, cx, cy))
    if r:
        reset()


def grid(x, y, w, h, a):
    for i in [1, 2]:
        line(x + w * i / 3, y, x + w * i / 3, y + h, ivory, a, 1.9)
        line(x, y + h * i / 3, x + w, y + h * i / 3, ivory, a, 1.9)


def dial(cx, cy, r, t, a=1, n=120):
    u = np.arange(n)
    v = t + u * 2 * pi / n
    pts = pairs(cx, cy, r, 0, v, np.where(u % 10 == 0, 34, np.where(u % 5 == 0, 21, 9)))
    points(pts, ivory, 0.52 * a, 2, True)
    circ(cx, cy, r + 11, ivory, 0.23 * a, 1.6)
    arc(cx, cy, r + 11, t * 57, t * 57 + 64, lime, a, 4)


def shutter(x, y, r, a=1, q=0):
    circ(x, y, r, ivory, a, 7)
    circ(x, y, r * (0.82 - 0.17 * q), ivory, a)


def touch(x, y, p, size=99):
    if 0 < p < 1:
        circ(x, y, size * (0.33 + 0.75 * p), ivory, 0.29 * sin(pi * p))
        circ(x, y, size * p, ivory, sin(pi * p), 3)


def cameraUI(t, name="lake", android=False):
    panel(0, 0, 1080, 2340, deep)
    shot(name, 0, 450, 1080, 1440, 1.23, 0.645, 0.595)
    grid(0, 450, 1080, 1440, 0.39)
    pin(540, 1160, 90)
    for x, tx in [(135, "JPEG"), (540, "澄影"), (947, "4:3")]:
        middle(x, 321, tx, 48, ivory, "c" if x == 540 else "s")
    glass(174, 1623, 732, 135)
    for i, n in enumerate(["0.5", "1×", "2", "3"]):
        X = 291 + 168 * i
        if i == 1:
            circ(X, 1691, 54, deep)
        middle(X, 1708, n, 48, lime if i == 1 else ivory, "s")
    for i, n in enumerate(["视频", "照片", "专业"]):
        middle(335 + 205 * i, 1973, n, 46, lime if i == 1 else ivory)
    shutter(540, 2142, 111)
    shot("flower", 123, 2071, 143, 143, r=27)
    circ(882, 2141, 73, 0x29303B)
    arc(882, 2141, 37, -75, 220, ivory, 1, 7)
    path([(917, 2129), (892, 2089), (878, 2121)], ivory)
    if not android:
        panel(370, 2302, 340, 12, ivory, 0.91, 6)


def screen(t, name="lake", android=False):
    old = G.__dict__.copy()
    start(390, 844)
    cameraUI(t, name, android)
    buf = G.buf
    G.__dict__.update(old)
    return buf


def flatphone(t, cx, cy, w, rot, name, android=False):
    save()
    move(cx, cy)
    turn(rot)
    scale(w / 1080)
    move(-540, -1170)
    r = 96 if android else 153
    panel(
        -41,
        -40,
        1162,
        2420,
        linear(0, 0, 965, 2226, [0x42526D, 0xBCC7DA, 0x293139, 0x91AEC1, 0x31424E]),
        r=r + 39,
    )
    panel(-31, -31, 1142, 2402, 0x020306, r=r + 29)
    save()
    clip(0, 0, 1080, 2340, r)
    cameraUI(t, name, android)
    if android:
        circ(540, 74, 32, 0x030509)
    else:
        panel(370, 63, 340, 95, 0x030309, 1, 48)
    reset()
    panel(0, 0, 1080, 2340, linear(-150, 1300, 1180, 1850, [(ivory, 0), (ivory, 0.1), (ivory, 0)]), r=r)
    reset()


def subtitles(f):
    a, b, txt = captions[f // 240]
    k = fade(f, a - 4, b, 7)
    if k > 0:
        w = length(txt, 39) + 69
        if w > 1030:
            raise ValueError(txt)
        y = 1342 + (1 - k) * 8
        panel(540 - w / 2, y - 53, w, 80, 0x04080D, k * 0.75, 40)
        middle(540, y + 1, txt, 39, ivory, "c", k)
