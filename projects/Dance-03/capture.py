from studio import *
from valley import logwheel
from device import Device


@functools.lru_cache(1)
def handset(w):
    return Device(w)


@functools.lru_cache(1)
def texture():
    return screen(0)


def opener(t):
    ground(t)
    k = step(t, 2.97, 5.72)
    l = step(t, 5.82, 7.87)
    u = fast(t, -0.27, 2.96)
    dial(626, 856, 595 + 83 * k, 0.15 * t, 0.46)
    dial(626, 856, 712 + 91 * k, -0.081 * t, 0.24)
    glow(794 - 220 * k, 826, 740, 0x6D64DC, 0.42)
    if t < 4.4:
        a = 1 - step(t, 3.19, 4.25)
        x = 64 - 600 * (1 - a)
        logo(x + 58, 120, 118, u * a)
        label(x + 150, 144, "LUCIDA", 62, ivory, "s", a=a * u, ls=9)
        for i, ch in enumerate("澄影"):
            v = fast(t, -0.22 + i * 0.13, 1.15 + i * 0.13)
            label(x + 226 * i, 404 + 130 * (1 - v), ch, 230, ivory if not i else lime, a=a * v)
        label(x + 11, 479, "iOS  +  Android", 42, ivory, "s", a=a * u)
    tell(t, 3.86, "LUCIDA     /     CAMERA", "iOS   +   Android", "两端，", "同一视角", 88, 2.66)
    # Pivot around the lens island; end with an exactly frontal screen and enter it.
    angle = interp(t, (0, -26), (2.8, 8), (3.35, 13), (5.42, 193), (6.77, 180))
    sc = interp(t, (0, 27), (2.9, 18.5), (3.92, 10.25), (5.67, 6.12), (6.03, 6.12), (7.45, 16.593))
    x = interp(t, (0, 895), (3.1, 755), (4.6, 540))
    y = interp(t, (0, 1050), (3, 956), (5.52, 816), (7.45, 720))
    R = interp(t, (0, 24), (3, 11), (5.27, -7), (6.52, 0))
    anchor = (mix(23.155, 35.725, k), mix(23.9, 73.73, k), mix(6, -3.96, k))
    a = step(t, 6.82, 7.4)
    if a < 1:
        m = handset(min(780, G.w))
        buf = m.draw(t, angle, -10 * (1 - k), R, sc, anchor, (x, y), texture() if t > 3.27 else None)
        draw(arrimage(buf))
    if 0.35 < t < 3.26:
        from device import matrix

        v = matrix(angle, -10 * (1 - k), R)

        def front(xx, yy):
            a, b, d = v @ (np.array([xx, yy, 8.15]) - anchor)
            return (x + 2050 * a / (2050 / sc - d), y + 2050 * b / (2050 / sc - d))

        p = fade(t, 0.35, 3.26, 0.83)
        dst = [front(14.28 + u * 6, 14.28 + v * 6) for u, v in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
        mx = sk.Matrix()
        if mx.setPolyToPoly([(0, 0), (300, 0), (300, 300), (0, 300)], dst):
            save()
            G.c.concat(mx)
            clipcircle(150, 150, 148)
            shot("lake", 0, 0, 300, 300, 1.13 + 0.65 * step(t, 1, 2.9), 0.696, 0.75, a=p * 0.89)
            circ(150, 150, 147, lime, p * 0.85, 4)
            reset()
    if a > 0:
        # Replace 390px screen texture by the same vector viewfinder at full resolution.
        layer(a)
        save()
        move(x, y)
        scale(sc * 65.09 / 1080)
        move(-540, -1170)
        clip(0, 0, 1080, 2340, 153)
        cameraUI(t)
        panel(370, 63, 340, 95, deep, 1, 48)
        reset()
        reset()
    if t > 7.44:
        layer(step(t, 7.44, 7.92))
        shoot(t)
        reset()


zs = np.loadtxt("notes/sim.csv")
tap = zs[zs[:, 0] == 0.5, 2]


def zoom(t):
    if t < 12:
        return 1 + 2 * clamp((np.interp((t - 9) * 60, range(len(tap)), tap) - 0.5) / 2.5)
    return exp(log(3) * (1 - step(t, 12.49, 15.61)))


def shoot(t):
    z = zoom(t)
    k = step(t, 15.51, 16.49)
    if k < 1:
        shot("lake", z=1.23 * z, cx=0.645 + 0.033 * (z - 1), cy=0.595 + 0.095 * (z - 1))
        grid(0, 0, 1080, 1440, 0.4)
        pin(540, 720, 89 + 14 * fade(t, 9, 9.82, 0.37), lime, 0.91)
        shade(0.96, 562, 1060)
        tell(t, 7.69, "01     TAP TO ZOOM", "点按倍率，视角平稳推进", "丝滑", "变焦", 106, 4.21)
        tell(t, 11.86, "02     ZOOM DIAL", "沿着刻度，微调构图", "指尖", "控焦", 106, 4.14)
        dialup = step(t, 11.54, 12.46)
        if dialup < 1:
            y = 1126 + 146 * dialup
            a = 1 - dialup
            glass(182, y - 71, 716, 142, a)
            circ(447 + 334 * step(t, 8.96, 9.5), y, 57, deep, a)
            for i, n in enumerate(["0.5", "1", "2", "3"]):
                sel = (i == 1 and t < 9.22) or (i == 3 and t >= 9.22)
                middle(
                    280 + 167 * i, y + 18, n + ("×" if sel else ""), 48, lime if sel else ivory, "s", a
                )
            touch(781, y, unit(t, 8.8, 9.48))
        if dialup:
            logwheel(t * 60, z, dialup, 1932 + (1 - dialup) * 237, 934)
        h = fade(t, 9.2, 12, 0.5)
        if h:
            label(60, 544, "3", 289, ivory, "s", a=h)
            label(245, 516, "×", 159, lime, "s", a=h)
    if k > 0:
        save()
        if k < 1:
            clip(0, 1440 * (1 - k), 1080, 1440)
        angle = -6 * (1 - step(t, 16.76, 18.18))
        at(540, 720, 1.01 - 0.025 * angle, angle)
        shot("canoe", z=1 + 0.017 * sin((t - 16) * 1.2) ** 2)
        reset()
        shade(0.97, 516, 977)
        grid(0, 0, 1080, 1440, 0.56)
        tell(t, 15.96, "03     COMPOSITION", "九宫格   /   水平仪", "让地平线", "归位", 97, 3.92)
        line(288, 720, 416, 720, ivory, 0.93, 4)
        line(664, 720, 792, 720, ivory, 0.93, 4)
        at(540, 720, 1, angle * 2)
        line(407, 720, 673, 720, ivory, 1, 5)
        line(407, 720, 673, 720, lime, step(t, 17.89, 18.26), 6)
        reset()
        middle(540, 659, "%.1f°" % abs(angle), 46, lime if abs(angle) < 0.8 else ivory, "s")
        shutter(540, 1143, 90, 1, fade(t, 18.78, 19.26, 0.2))
        touch(540, 1143, unit(t, 18.97, 19.6), 163)
        reset()
