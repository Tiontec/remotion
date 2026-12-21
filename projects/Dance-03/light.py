"""Exposure, three color grades and the illustrated live photo."""

from studio import *
from valley import valley


def pro(t):
    ground(t)
    u = step(t, 22.79, 24.5)
    top = mix(351, 0, u)
    h = mix(632, 1440, u)
    v = step(t, 20.61, 21.86)
    w = step(t, 21.89, 23.28)
    shot("ny", 0, top, 1080, h, 1.18 + 0.027 * (t - 20), 0.37 + 0.043 * (t - 20), 0.56)
    if u:
        save()
        clip(0, 0, 1080, 1440)
        # The vertical edge of the bridge pulls the next skyline into the frame.
        x = 1080 * (1 - u)
        clip(x, 0, 1080, 1440)
        shot("tokyo", z=1.06 + 0.034 * (t - 23), cx=0.53 - 0.038 * (t - 24), cy=0.50)
        lift = step(t, 24.55, 26.96)
        shot("tokyo", z=1.06 + 0.034 * (t - 23), cx=0.53 - 0.038 * (t - 24), cy=0.50, g="night", a=lift)
        if u < 1:
            line(x, 0, x, 1440, lime, sin(pi * u), 3)
        reset()
        shade(u, 569, 843)
    if u < 1:
        layer(1 - u)
        tell(t, 19.77, "04     PRO MODE", "手动控制曝光", "快门", "与感光度", 98)
        label(54, 474, "M", 61, lime, "s")
        grid(0, top, 1080, h, 0.27)
        pin(540, 640, 89)
        vals = ["1/" + str(round(250 - 220 * v)), str(round(100 + 700 * w))]
        for j, x in enumerate([62, 575]):
            label(x, 1058, ["快门     S", "感光度     ISO"][j], 39, ivory)
            label(x, 1192, vals[j], 132, lime if ((t <= 21.9) == (j == 0)) else ivory, "s")
            save()
            clip(x, 1210, 417, 58)
            jv = [v, w][j]
            for i in range(-4, 74):
                xx = x + i * 16 - 477 * jv
                if x - 1 < xx < x + 419:
                    line(xx, 1222, xx, 1222 + (32 if i % 5 == 0 else 14), smoke, 0.87, 2.5)
            line(x + 208, 1215, x + 208, 1258, lime, 1, 5)
            reset()
        reset()
    if t > 23.71:
        tell(t, 23.75, "05     NIGHT", "平衡高光与阴影", "留住", "夜色", 106, 4.01)
        y = 1110
        a = fade(t, 24, 27.79, 0.51)
        if a:
            layer(a)
            # Histogram computed from the same photograph, before and after.
            for i, c in enumerate(histogram()):
                for ch, colr in enumerate([0xFF7381, teal, 0x53A3FF]):
                    x = 72 + i * 8
                    v = mathsqrt(mix(c[0, ch], c[1, ch], lift))
                    line(x, y, x, y - 2 * v, colr, 0.52, 5)
            line(68, y + 6, 1010, y + 6, pale, 0.5, 2)
            label(68, 1197, "RGB", 36, ivory, "m")
            label(1006, 1197, "暗部提亮", 39, lime, align=1)
            reset()


def mathsqrt(n):
    return min(98, sqrt(n))


@functools.lru_cache(None)
def histogram():
    a = np.array(Image.open("assets/tokyo.jpg").resize((630, 430)))[:, :, :3] / 255
    return np.stack(
        [
            [np.histogram(np.minimum(i[:, :, k], 1), bins=117, range=(0, 1))[0] for k in range(3)]
            for i in (a, a**0.68 * [1.1, 1, 0.96])
        ],
        2,
    ).transpose(1, 2, 0)


def color(t):
    x = step(t, 27.38, 28.58)
    rise = step(t, 29.1, 30.35)
    s = step(t, 30.94, 32.37)
    m = step(t, 32.93, 34.74)
    w = 1.02 + 0.021 * (t - 27)
    off = 0.52 - 0.019 * (t - 28)

    def paint(g="", a=1):
        shot("sea", z=w, cx=off, cy=0.59, g=g, a=a)

    paint()
    # Two independent shutters give way to three matched strips of the same coast.
    a = 1080 * (1 - step(t, 28.15, 29.57)) * 0.666
    b = 1080 - 360 * step(t, 28.17, 29.75)
    for j, (lf, rt, g) in enumerate([(0, 360 * rise, "silver"), (a, b, "gold"), (b, 1080, "teal")]):
        if rt <= lf:
            continue
        save()
        clip(lf, 0, rt - lf, 1440)
        paint(g, 1 - s)
        reset()
    if s:
        paint("lift", m)
    shade(1, 583, 868)
    tell(t, 27.91, "06     LUT", "导入 LUT，实时预览色彩", "一片海，", "三种色调", 95, 4.03)
    for i, (n, colr) in enumerate([("黑白", ivory), ("暖金", lime), ("青绿", teal)]):
        q = fade(t, [29.32, 28.63, 29.05][i], 31.78, 0.38)
        if q:
            middle(180 + i * 360, 1157 + 39 * (1 - q), n, 58, colr, "c", q)
            middle(
                180 + i * 360, 1218 + 39 * (1 - q), ["MONO", "AMBER", "TEAL"][i], 28, ivory, "m", q, 3
            )
    for xx, p in [(rise * 360, rise), (b, step(t, 28.21, 29.61))]:
        line(xx, 0, xx, 1440, ivory, p * (1 - s) * 0.81, 3)
    tell(t, 31.87, "07     TONE CURVE", "控制亮部与暗部", "手动", "曲线", 106, 3.93)
    q = fade(t, 31.71, 35.98, 0.55)
    if q:
        save()
        move(0, (1 - q) * 550)
        layer(q)
        glass(105, 445, 870, 768, 1, deep, 60)
        for i in range(5):
            line(178, 532 + i * 150, 898, 532 + i * 150, ivory, 0.32, 2)
            line(178 + i * 180, 532, 178 + i * 180, 1132, ivory, 0.32, 2)
        line(178, 1132, 898, 532, ivory, 0.42, 2.5)
        pts = [(178 + 720 * f, 1132 - 600 * mix(f, f**0.66, m)) for f in np.linspace(0, 1, 181)]
        path(pts, lime, 1, 6)
        for i in [0, 46, 146, 180]:
            px, py = pts[i]
            circ(px, py, 15, lime)
            circ(px, py, 9, deep)
        px, py = pts[46]
        circ(px, py, 24, lime, 1, 5)
        touch(px, py, unit(t, 32.66, 33.4))
        reset()
        reset()


def live(t):
    ground(t)
    h = step(t, 36.75, 37.82)
    v = step(t, 38.6, 40.1)
    a = step(t, 36.17, 36.98)
    mt = 72 + 138 * step(t, 36.85, 39.56)
    x = 58 * a * (1 - v)
    y = 350 * a * (1 - v)
    save()
    clip(x, y, 1080 - 2 * x, 1440 - y - 290 * a * (1 - v), 50 * a)
    valley(mt, 1.16 + 0.36 * h, 540, 762)
    reset()
    tell(t, 35.88, "08     LIVE PHOTO", "滑过短预览   /   长按完整播放", "实况", "照片", 105, 3.97)
    k = fade(t, 36.4, 39.65, 0.4)
    if k:
        for i in range(3):
            circ(151, 438, 9 + 12 * i, lime, k, 4 if i else 0)
        arc(151, 438, 43, -90, -90 + 360 * step(t, 36.8, 39.49), lime, k, 4)
        label(213, 457, "实况", 47, lime, a=k)
        line(95, 1218, 985, 1218, ivory, k * 0.41, 4)
        px = 95 + 890 * step(t, 36.82, 39.5)
        line(95, 1218, px, 1218, lime, k, 5)
        circ(px, 1218, 11, lime, k)
        touch(542, 852, unit(t, 36.81, 37.78), 164)
