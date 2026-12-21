"""A spherical contact sheet, then a first person camera on a helical track."""

from studio import *

photos = "lake canoe fuji sea peak aurora sunset forest ny dune flower car snow shore tokyo city wave sky".split()


def quad(img, vs, a, stroke=0, sw=3, src=None):
    if a < 0.003:
        return
    mat = sk.Matrix()
    if mat.setPolyToPoly([(0, 0), (400, 0), (400, 300), (0, 300)], vs):
        save()
        G.c.concat(mat)
        draw(img, 0, 0, 400, 300, a, src)
        reset()
        if stroke:
            path(vs, stroke, a, sw, True)


def pano(t):
    ground(t)
    release = step(t, 43.04, 44.47)
    u = step(t, 39.67, 40.87)
    spin = interp(t, (40.4, 0), (41.04, 0), (41.92, 1), (42.11, 1), (42.98, 2), (43.11, 2), (44.6, 3.2))
    # Camera inside a unit sphere. Each photographic panel has locked meridians.
    offset = (spin - 1) * 0.57
    F = 1040 - 436 * release

    def project(h, v):
        lat = (v - 1.5) * 0.404
        lon = (h - 1.5) * 0.57 - offset
        return (540 + F * tan(lon), 733 + F * tan(lat) / cos(lon))

    pic0 = photo("peak")
    W, H = pic0.width(), pic0.height()
    dial(540, 733, 694 + 47 * sin(t * 0.8), t * 0.2, 0.4)
    for i in range(-3, 6):
        for j in range(-1, 4):
            if max(abs((i + k - 1.5) * 0.57 - offset) for k in [0, 1]) > 1.54:
                continue
            vs = [project(i + a, j + b) for a, b in [(0, 0), (1, 0), (1, 1), (0, 1)]]
            if min(x for x, y in vs) > 1081 or max(x for x, y in vs) < -2:
                continue
            done = step(t, 40.83 + i, 41.19 + i) if j == 1 and 0 <= i <= 2 else 0
            if i in [0, 1, 2] and j in [0, 1, 2]:
                src = (W * i / 3, H * j / 3, W / 3, H / 3)
                quad(pic0, vs, mix(0.157, 1, done), src=src)
            path(vs, ivory, 0.4, 2, True)
            if done > 0:
                path(vs, lime, done, 6, True)
            cx, cy = project(i + 0.5, j + 0.5)
            if j == 1 and 0 <= i <= 2:
                if done < 1:
                    circ(cx, cy, 17, lime, 1 - done)
                touch(cx, cy, unit(t, 40.93 + i, 41.41 + i), 136)
                if done:
                    circ(cx + 216, cy - 146, 23, lime, done)
                    path(
                        [(cx + 205, cy - 146), (cx + 213, cy - 138), (cx + 226, cy - 154)], deep, done, 4
                    )
    shade(0.99, 473, 962)
    tell(t, 39.86, "09     PANORAMA", "对齐圆圈，记录每个方向", "全景", "拍摄", 102, 4.07)
    p = 1 - release
    circ(540, 733, 62, pale, 0.9 * p, 4)
    circ(540, 733, 81, lime, p * 0.4, 2)
    middle(540, 1212, "360°", 110, ivory, "s", p)
    for i in range(3):
        line(
            396 + i * 101,
            1063,
            479 + i * 101,
            1063,
            lime,
            0.23 + 0.77 * step(t, 40.81 + i, 41.12 + i),
            7,
        )


def hero(x, y, w, h, r, a=1):
    shot("lake", x, y, w, h, 1, 0.5, 0.54, r, a)


@functools.lru_cache(None)
def thumb(name):
    im = Image.open("assets/" + name + ".jpg").convert("RGB")
    im.thumbnail((680, 550))
    return sk.Image.fromarray(
        np.asarray(im.convert("RGBA")), colorType=sk.ColorType.kRGBA_8888_ColorType, copy=True
    )


def tube(t):
    d = step(t, 43.17, 48.44)
    zz = 21.3 * d
    ground(t)
    end = step(t, 46.79, 48.29)

    # Center line of the tunnel, changing altitude and a gentle bank.
    def center(z):
        return (1.12 * sin(0.324 * z), 1.19 * cos(0.39 * z))

    ex, ey = center(zz)
    bank = 0.30 * sin(zz * 0.47) * (1 - end)
    c, s = cos(bank), sin(bank)
    focus = 651

    def project(xx, yy, z):
        X, Y = xx - ex, yy - ey
        return (540 + focus * (X * c - Y * s) / (z - zz), 720 + focus * (X * s + Y * c) / (z - zz))

    # Long-exposure light threads along the path
    for j in range(12):
        points0 = []
        for z in np.arange(zz + 1.54, 27, 0.57):
            x, y = center(z)
            a = j * pi / 6 + 0.215 * z
            points0.append(project(x + 3.85 * cos(a), y + 3.85 * sin(a), z))
        path(points0, lime if j % 3 == 0 else teal, 0.19 * (1 - end), 2.3)
    for row in reversed(range(11)):
        z = 2.0 + 2.12 * row
        if z - zz < 0.7:
            continue
        x, y = center(z)
        alpha = clamp((z - zz - 0.68) / 1.48) * clamp((16 - z + zz) / 11)
        for j in range(6):
            a = j * pi / 3 + 0.223 * z
            dx, dy = cos(a), sin(a)
            vs = []
            for v, h in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
                # Slant wall panels forward, roll their edges about the optical axis.
                px = x + dx * (3.28 + 0.77 * h) - dy * 1.38 * v
                py = y + dy * (3.28 + 0.77 * h) + dx * 1.38 * v
                vs.append(project(px, py, z - 0.66 * h))
            if min(x for x, y in vs) > 1080 or max(x for x, y in vs) < 0:
                continue
            if min(y for x, y in vs) > 1440 or max(y for x, y in vs) < 0:
                continue
            name = photos[(j * 5 + row * 7) % len(photos)]
            img = thumb(name)
            quad(img, vs, alpha * (1 - end), 0xFAECD5, 1.8, crop(img, 0, 0, 400, 300))
    q = step(t, 45.74, 48.13)
    if q > 0:
        w = 956 * max(0.001, q)
        at(540, 720, 1, -17 * (1 - q))
        hero(540 - w / 2, 720 - 0.39749 * w, w, 0.79498 * w, 49 * q, q)
        reset()
    shade(0.95 * (1 - end), 420, 1102)


def fly(t):
    # Three shutter positions for the fastest motion only.
    if G.w >= 600 and 43.8 < t < 47.97:
        spread = 0.0045 * sin(pi * (t - 43.8) / 4.17)
        tube(t - spread)
        layer(0.66)
        tube(t + spread)
        reset()
        layer(0.42)
        tube(t)
        reset()
    else:
        tube(t)
    a = fade(t, 43.91, 47.15, 0.82)
    if a:
        glow(540, 705, 525, deep, 0.98 * a)
        at(540, 720, 0.75 + 0.25 * a)
        middle(540, 677, "几百张照片", 94, ivory, a=a)
        middle(540, 821, "怎么找？", 130, lime, a=a)
        reset()
