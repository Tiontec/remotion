"""Art-directed landscape and a calibrated log dial shared by the phone and both demos."""

from art import *


def noise(rng, x):
    result = np.zeros_like(x)
    for k in range(7):
        n = 14 * 2**k
        result += np.interp(x, np.linspace(0, 1, n), rng.uniform(-1, 1, n)) * 0.51**k
    return result


rng = np.random.default_rng(210)
ridges = []
for idx in range(6):
    x = np.linspace(-800, 800, 560)
    y = 60 + idx * 63 + noise(rng, np.linspace(0, 1, len(x))) * (34 + idx * 4)
    y -= np.abs(x + (-1) ** idx * 90) * (0.4 + 0.115 * idx)
    y -= np.exp(-(((x - (-1) ** idx * (320 - idx * 15)) / 135) ** 2)) * (98 + idx * 12)
    y += 110
    ridges.append(np.stack([x, y], 1))
strands = rng.uniform(0, 1, (205, 4))
sparks = rng.uniform(0, 1, (120, 3))


def balloon(x, y, r, f):
    save()
    move(x, y)
    scale(r / 100)
    turn(2.1 * sin(f / 50))
    # Fabric gores with a separate suspended wicker basket.
    for ax in [-16, 16, -8, 8]:
        line(ax, 101, ax * 0.56, 143, 0x2D1630, 1, 2)
    panel(-10, 142, 20, 13, 0x28192A, 1, 2)
    panel(-12, 141, 24, 3, 0x704336)
    p = sk.Path()
    p.moveTo(0, -103)
    p.cubicTo(126, -99, 127, 26, 27, 94)
    p.lineTo(19, 112)
    p.lineTo(-19, 112)
    p.lineTo(-27, 94)
    p.cubicTo(-127, 26, -126, -99, 0, -103)
    p.close()
    G.c.drawPath(p, linear(-100, 0, 103, 30, [0xF9AE3C, 0xFF5726, 0xBD2537, 0x531931]))
    save()
    G.c.clipPath(p, doAntiAlias=True)
    sides = np.sin(np.linspace(-pi / 2, pi / 2, 13))
    for i, (l, h) in enumerate(zip(sides, sides[1:])):
        p = sk.Path()
        p.moveTo(0, -103)
        p.cubicTo(126 * l, -99, 127 * l, 26, 27 * l, 94)
        p.lineTo(19 * l, 112)
        p.lineTo(19 * h, 112)
        p.lineTo(27 * h, 94)
        p.cubicTo(127 * h, 26, 126 * h, -99, 0, -103)
        p.close()
        G.c.drawPath(
            p, linear(77 * l, -33, 80 * h, -34, [(0x3B1838, 0.33), (0x3B1838, 0), (0x431D2E, 0.27)])
        )
        if i % 2 == 0:
            G.c.drawPath(p, linear(-90, -40, 90, 58, [0xFFF7A7, 0xFFCE46, 0xCF5624, 0x35102A]))
    for y, h in [(48, 4), (58, 9), (98, 10), (-85, 5)]:
        p = sk.Path()
        p.moveTo(-105, y - 14)
        p.quadTo(0, y + 10, 105, y - 14)
        p.lineTo(105, y - 14 + h)
        p.quadTo(0, y + 10 + h, -105, y - 14 + h)
        G.c.drawPath(p, brush(0x512035, 0.85))
    glow(-52, -60, 119, 0xFFEB77, 0.6)
    reset()
    reset()


def valley(f, z, cx=540, cy=603):
    save()
    move(cx, cy)
    scale(z)
    panel(
        -1200,
        -1600,
        2400,
        3000,
        linear(
            0,
            -771,
            0,
            319,
            [0x171637, 0x49336F, 0xB8648B, 0xFF9A61, 0xFFDF88, 0xFF6E32],
            [0, 0.27, 0.48, 0.68, 0.84, 1],
        ),
    )
    sx = 38
    sy = -19
    glow(sx, sy, 445, 0xFFB323, 0.65)
    glow(sx, sy, 220, 0xFFE46C, 0.73)
    circ(sx, sy, 146, linear(0, sy - 138, 0, sy + 130, [0xFFFFD0, 0xFFE583]))
    for i in range(11):
        y = -46 - 37 * i
        x = 390 * cos(i * 6.94 + 0.2) - 45 + 30 * sin(f * 0.002 + i * 2.6)
        panel(
            x - 200,
            y,
            404,
            2 + i % 4,
            linear(x - 200, y, x + 204, y, [(0xFFD18B, 0), (0xFFD792, 0.4), (0xFFD18B, 0)]),
            r=4,
        )
    for i, (k1, k2) in enumerate(
        [
            (0xB45473, 0xFFBA66),
            (0x874477, 0xF77A54),
            (0x5C3373, 0xCC5C76),
            (0x382457, 0x995691),
            (0x241B47, 0x67528B),
            (0x15152F, 0x293055),
        ]
    ):
        save()
        move((i + 1) * 3 * sin(f * 0.005), 0)
        pts = ridges[i]
        path([(-800, 540), *pts, (800, 540)], linear(0, -140, 0, 330, [k1, k2]))
        if i < 3:
            path(pts, 0xFFD98A, 0.39, 2)
        if i > 3:
            # Pointed tree line, deterministically attached to this ridge.
            m = pts[::2]
            t = np.arange(len(m))
            height = (5 + 4 * np.sin(t**2)) * (i - 2)
            q = np.stack((m - [5, -2], m - np.stack((0 * height, height), 1), m + [5, 2]), 1).reshape(
                -1, 2
            )
            path([(-800, 520), *q, (800, 520)], linear(0, -140, 0, 330, [k1, k2]))
        reset()
    panel(-950, 306, 1900, 1220, linear(0, 306, 0, 940, [0xF39C74, 0xAA5B8A, 0x51346C, 0x171A38]))
    panel(
        -325,
        306,
        680,
        800,
        linear(-325, 300, 355, 300, [(0xFFE08F, 0), (0xFFD165, 0.56), (0xFFE08F, 0)]),
    )
    for i in range(2):
        s = strands[i::2]
        xx = (s[:, 0] - 0.5) * (1200 if i == 1 else 260) + 22 * np.sin(s[:, 2] * 30 + f * 0.014)
        yy = 307 + s[:, 1] ** 1.7 * 610
        segs = np.stack([np.stack((xx, yy), 1), np.stack((xx + s[:, 3] * 67 + 5, yy), 1)], 1)
        points(
            segs.reshape(-1, 2),
            0xFFFFB7 if i == 0 else 0x2D1740,
            0.61 if i == 0 else 0.5,
            2.2 if i == 0 else 3,
            True,
        )
    for s in [-1, 1]:
        save()
        scale(s, 1)
        path(
            [
                (150, 465),
                (370, 409),
                (427, 305),
                (510, 205),
                (570, 70),
                (825, -100),
                (825, 1200),
                (150, 1150),
            ],
            linear(0, 265, 0, 720, [0x15132F, 0x251734, 0x13102A]),
        )
        for i in range(22):
            x = 325 + i * 16
            y = 457 - max(x - 400, 0) * 1.06
            h = 66 + 45 * sin(i * 29 + s) + 0.5 * (x - 310)
            path(
                [
                    (x - 14, y),
                    (x - 5, y - h * 0.38),
                    (x - 12, y - h * 0.32),
                    (x - 5, y - h * 0.70),
                    (x - 7, y - h * 0.67),
                    (x, y - h),
                    (x + 16, y),
                ],
                0x15132E,
            )
        reset()
    for i in range(6):
        x = -233 + i * 21 + 65 * sin(f * 0.0055)
        y = -81 - 20 * sin(i * 0.93) - 4 * i
        p = sk.Path()
        p.moveTo(x - 9, y - 2)
        p.quadTo(x - 5, y - 3, x, y + 2)
        p.quadTo(x + 4, y - 4, x + 10, y - 2)
        G.c.drawPath(p, brush(ink, 0.85, 1.8))
    for x, y, r in [(-318, 102, 15), (232, 73, 20), (-255, 127, 11), (0, 0, 67)]:
        balloon(
            x + 12 * cos(0.007 * f + r),
            y + 9 * sin(0.012 * f + r) - (0.65 if r > 30 else 0.3) * (f - 116),
            r,
            f,
        )
    reset()


def logwheel(f, zoom, alpha=1, cy=1740, r=885, mini=False):
    save()
    starty = cy - r
    circ(
        540,
        cy,
        r,
        linear(0, starty, 0, starty + 420, [(0x0C0C16, 0.8 * alpha), (0x10101F, 0.98 * alpha)]),
    )
    circ(540, cy, r, pale, 0.33 * alpha, 1.7)
    # Each interval covers exactly the same ratio of zoom.
    marks = [0.5, 0.6, 0.7, 0.8, 0.9, 1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 7, 8, 9]
    main = [0.5, 1, 1.5, 2, 3, 4, 5, 6, 7, 9]
    a = 0.46 * log(zoom / 0.5)
    offsets = np.linspace(0, log(18) * 0.46, 147) - a
    valid = offsets[np.abs(offsets) < 0.825]
    points(pairs(540, cy, r - 18, 0, valid, np.full(len(valid), 21)), pale, 0.67 * alpha, 2.55, True)
    for i, t in enumerate(marks):
        ang = 0.46 * log(t / zoom)
        if abs(ang) > 0.83:
            continue
        at(540, cy, 1, ang * 180 / pi)
        line(540, starty + 18, 540, starty + 63 if t in main else starty + 50, pale, 0.9 * alpha, 4)
        if t in main and abs(ang) > 0.139:
            middle(540, starty + 113, zstring(t)[:-1], 35, pale, "s", alpha)
        reset()
    line(540, starty + 7, 540, starty + 68, sun, alpha, 6)
    middle(540, starty + 139, zstring(zoom), 62, sun, "s", alpha)
    reset()
