"""A single photograph is the shared element of the year, month, grid and editor."""

from space import *


def nav(t, x, y, w, pos, active, icons, sel, opacity=1):
    def words():
        for j, s in enumerate(["图库", "精选集", "搜索"] if icons else ["年", "月", "全部"]):
            xx = (j - 1) * 280
            c = lime if icons and j == sel else ivory
            middle(xx, 77 if icons else 21, s, 47 if icons else 57, c)
            cy = -37
            if not icons:
                continue
            if j == 0:
                panel(xx - 38, cy - 35, 74, 65, c, 1, 9, 6)
                path(
                    [
                        (xx - 34, cy + 17),
                        (xx - 9, cy - 9),
                        (xx + 3, cy + 4),
                        (xx + 11, cy - 6),
                        (xx + 36, cy + 17),
                    ],
                    c,
                    1,
                    5,
                )
                circ(xx + 16, cy - 17, 6, c)
            elif j == 1:
                for i in [-1, 1]:
                    for k in [-1, 1]:
                        panel(xx + i * 19 - 16, cy + k * 19 - 16, 31, 31, c, 1, 7, 5)
            else:
                circ(xx - 7, cy - 7, 28, c, 1, 6)
                line(xx + 15, cy + 15, xx + 38, cy + 38, c, 1, 7)

    if opacity <= 0:
        return
    save()
    move(x, y)
    scale(w / 864)
    if opacity < 1:
        layer(opacity)
    h = 228 if icons else 138
    xx = 280 * (pos - 1)
    glass(-432, -h / 2, 864, h)
    panel(xx - 135, -h / 2 + 11, 270, h - 22, ivory, 0.125 * (1 - active), h * 0.5 - 11)
    panel(xx - 135, -h / 2 + 11, 270, h - 22, ivory, 0.25 * (1 - active), h * 0.5 - 11, 2)
    words()
    if active:
        # Clip to the lifted lens; outside glyphs stay at normal size.
        hh = (h - 22) + 66 * active
        ww = 270 + 36 * active
        save()
        clip(xx - ww / 2, -hh / 2, ww, hh, hh / 2)
        panel(xx - ww / 2, -hh / 2, ww, hh, 0x28323C, 0.98)
        glow(xx - 48, -46, 208, 0x99C9F9, 0.32 * active)
        at(xx, 0, 1 + 0.17 * active)
        words()
        reset()
        reset()
        panel(xx - ww / 2, -hh / 2, ww, hh, ivory, 0.84 * active, hh / 2, 3)
        line(xx - ww / 2 + hh * 0.47, -hh / 2 + 2, xx + 35, -hh / 2 + 2, ivory, active, 4)
    if opacity < 1:
        reset()
    reset()


def gridcell(i):
    return 34 + (i % 4) * 255, 307 + 255 * (i // 4), 247, 247


def glassdemo(t):
    ground(t)
    m = step(t, 49.02, 49.97)
    g = step(t, 50.45, 51.61)
    large = fade(t, 51.65, 56.51, 0.82)
    filterMode = step(t, 57.82, 58.85)
    # Entry values equal the end of the flight within a tenth of a pixel.
    tell(t, 48.01, "10     LIBRARY", "年   /   月   /   全部", "沿时间", "找照片", 91, 3.88)
    pos = fade(t, 52.25, 56.13, 0.48)
    titles = fade(t, 56.29, 60.15, 0.46)
    for i in range(12):
        if i == 5:
            continue
        a = step(t, 50.54 + i * 0.038, 51.25 + i * 0.038)
        if a <= 0:
            continue
        x, y, w, h = gridcell(i)
        y += 60 * (1 - a)
        shot(photos[(i + 4) % 18], x, y, w, h, r=12, a=a * (1 - filterMode * 0.27))
        if filterMode:
            shot(
                [
                    "sky",
                    "sea",
                    "forest",
                    "fuji",
                    "flower",
                    "ny",
                    "wave",
                    "snow",
                    "sunset",
                    "canoe",
                    "dune",
                    "peak",
                ][i],
                x,
                y,
                w,
                h,
                r=12,
                a=filterMode,
            )
        if filterMode:
            panel(x + 2, y + 2, w - 4, h - 4, orange, filterMode, 10, 4)
    # Monthly covers drift in behind the anchored image.
    for j, k in enumerate(["ny", "flower", "sea"]):
        x = 552 if j != 1 else 62
        y = 341 if j == 0 else 732
        a = m * (1 - g)
        if a <= 0.001:
            continue
        shot(k, x + 116 * (1 - m), y + (1 - m) * 120, 466, 367, r=34, a=a)
        panel(x + 116 * (1 - m), y + (1 - m) * 120, 466, 367, deep, a * 0.27, 34)
        label(x + 31, y + 90, ["九月", "八月", "七月"][j], 55, ivory, a=a)
    X, Y, W, H = gridcell(5)
    x = mix(62, X, g)
    y = mix(340, Y, g)
    w = mix(mix(956, 466, m), W, g)
    h = mix(mix(760, 367, m), H, g)
    hero(x, y, w, h, mix(49, 12, max(m * 0.5, g)))
    if filterMode:
        panel(x + 2, y + 2, w - 4, h - 4, orange, filterMode, 11, 4)
    k = fade(t, 48, 51.33, 0.35)
    if k:
        panel(x, y, w, h, deep, 0.19 * k, 42)
        label(x + 37, y + 128 - 43 * m, "2026", 119, ivory, "s", a=(1 - m) * k)
        label(x + 33, y + 91, "十月", 55, ivory, a=m * k)
    if large:
        panel(0, 0, 1080, 1440, deep, large * 0.58)
        shot("wave", 0, 0, 1080, 1440, z=1.13 + 0.041 * sin(t), a=0.66 * large, g="blur")
        shade(0.79 * large, 520, 926)
        tell(t, 51.9, "11     LIQUID GLASS", "静止时，图标和文字保持清晰", "按住", "才折射", 106, 4.13)
    if titles:
        layer(titles)
        q = step(t, 56.97, 57.37) * (1 - step(t, 57.92, 58.22))
        txt = "图库" if filterMode < 0.5 else "由澄影拍摄"
        label(46, 180, txt, 77, ivory, a=abs(2 * filterMode - 1))
        X = 46 + mix(length("图库", 77), length("由澄影拍摄", 77), filterMode) + 63
        circ(X, 154, 38, ivory, 0.15)
        path([(X - 14, 152 - 4), (X, 162), (X + 14, 148)], ivory, 1, 6)
        touch(X, 154, unit(t, 56.8, 57.4))
        label(1017, 174, "选择", 49, lime, align=1)
        if q:
            layer(q)
            save()
            move(0, -42 * (1 - q))
            glass(44, 223, 643, 276, 1, 0x020308, 46)
            label(102, 316, "全部照片", 51, ivory)
            line(85, 356, 646, 356, ivory, 0.32, 2)
            label(102, 451, "由澄影拍摄", 51, lime)
            path([(579, 427), (594, 444), (624, 408)], lime, 1, 6)
            touch(330, 430, unit(t, 57.46, 58.1), 124)
            reset()
            reset()
        reset()
    press = fade(t, 52.47, 54.97, 0.32)
    drag = step(t, 52.9, 54.61)
    nav(
        t,
        540,
        mix(1194, 646, large),
        mix(571, 811, large),
        m + g - drag,
        press,
        False,
        0,
        fade(t, 48, 56.15, 0.37),
    )
    p = fade(t, 52.55, 55.19, 0.29)
    nav(
        t,
        540,
        mix(1168, 976, large),
        mix(703, 971, large),
        step(t, 53.05, 54.78),
        p,
        True,
        int(t >= 55.17),
        fade(t, 51.71, 56.24, 0.51),
    )
    if large:
        a = fade(t, 52.16, 55.98, 0.33)
        for x, txt, k in [
            (265, "长按", fade(t, 52.35, 53.36, 0.26)),
            (540, "滑动", fade(t, 53.06, 54.93, 0.4)),
            (815, "松手", step(t, 54.8, 55.22)),
        ]:
            middle(x, 480, txt, 44, ivory, "c", a * 0.62)
            middle(x, 480, txt, 44, lime, "c", a * k)
    if titles:
        middle(540, 1191, "按拍摄来源筛选", 65, ivory, "c", titles)
    touch(413, 689, unit(t, 59.21, 59.91), 148)


def buoy(x, y, a):
    save()
    move(x, y)
    circ(0, 18, 53, 0x0C1218, a * 0.5)
    # Painted flotation device and red reflection in the water.
    circ(0, 0, 48, linear(-20, -48, 25, 44, [(0xFFBF60, a), (0xFF3A26, a), (0x851217, a)]))
    panel(-45, 10, 90, 14, ivory, a * 0.89, 6)
    circ(0, -54, 10, 0xFF7D23, a, 5)
    for i in range(20):
        w = 30 - 1.3 * i
        d = 9 * sin(i * 3.79)
        line(-w + d, 54 + i * 3, w + d, 54 + i * 3, 0xF54730, a * (0.65 - i * 0.029), 2.5)
    reset()


def editing(t):
    ground(t)
    z = step(t, 63.4, 64.73)
    h = mix(804, 1440, z)
    y = mix(338, 0, z)
    shot("lake", 0, y, 1080, h, z=1.08 + 0.083 * sin((t - 60) * 0.43), cx=0.6, cy=0.561)
    if t < 64:
        k = 1 - step(t, 62.14, 62.99)
        u = step(t, 60.99, 62.41)
        buoy(274, 976, k)
        if u and k:
            j = np.linspace(0, u, 130)
            xx = 275 + np.sin(5.9 * pi * j) * 45
            yy = 902 + 192 * j
            p = np.stack([xx, yy], axis=1)
            path(p, teal, 0.59 * k, 86)
            circ(xx[-1], yy[-1], 43, ivory, k, 3)
        tell(t, 59.89, "12     ERASER", "涂抹要移除的区域", "一笔", "消除", 106, 4.06)
        a = fade(t, 60.01, 63.88, 0.31)
        if a:
            label(64, 1242, "画笔大小", 43, ivory, a=a)
            line(294, 1228, 823, 1228, ivory, a * 0.37, 7)
            line(294, 1228, 555, 1228, teal, a, 7)
            circ(555, 1228, 17, ivory, a)
            middle(943, 1241, "完成", 43, lime, a=a)
    if z:
        shade(z, 535, 1086)
        tell(t, 63.99, "13     WATERMARK", "玻璃药丸   /   拍摄参数", "留下", "拍摄信息", 97, 3.87)
        v = fast(t, 64.62, 65.89)
        y = 1108 + (1 - v) * 259
        if v:
            at(540, y, 0.72 + 0.28 * v)
            save()
            clip(84, y - 89, 912, 178, 89)
            shot("lake", 0, -30, 1080, 1500, z=1.18, cx=0.57, cy=0.549, g="blur")
            x = mix(-450, 1720, step(t, 65.1, 67.59))
            glow(x, y - 29, 303, ivory, 0.48)
            reset()
            glass(84, y - 89, 912, 178, 1, 0x112433)
            logo(188, y, 104)
            label(280, y - 5, "澄影相机", 46, ivory)
            label(280, y + 44, "LUCIDA", 27, teal, "m", ls=5)
            line(525, y - 48, 525, y + 46, ivory, 0.44)
            label(570, y - 8, "24 mm    f/1.8", 42, ivory, "s")
            label(570, y + 42, "1/250s     ISO 100", 34, ivory, "m")
            reset()


def plan(t):
    shot("shore", z=1.1 + 0.086 * sin(t), g="blur")
    shade(0.89, 680, 766)
    tell(t, 67.89, "14     PRESETS", "保存当前配置，分享给朋友", "个人", "方案", 109, 4.15)
    u = step(t, 69.69, 71.23)
    save()
    move(0, -u * 109)
    a = step(t, 68.09, 68.86)
    glass(71, 433, 938, 711, a, 0x0B111B, 71)
    if a:
        layer(a)
        logo(182, 550, 101)
        label(275, 572, "我的玻璃方案", 51)
        label(939, 569, "保存", 44, lime, align=1)
        touch(893, 550, unit(t, 69.4, 69.98), 95)
        for i, (tx, n) in enumerate([("透明度", 0.64), ("折射强度", 0.33), ("折射宽度", 0.52)]):
            Y = 721 + i * 146
            label(139, Y, tx, 44, ivory)
            q = n * fast(t, 68.25 + i * 0.24, 69.18 + i * 0.24)
            line(376, Y - 17, 858, Y - 17, ivory, 0.43, 9)
            line(376, Y - 17, 376 + 482 * q, Y - 17, lime, 1, 10)
            circ(376 + 482 * q, Y - 17, 19, ivory)
            label(952, Y, str(round(q * 100)), 40, ivory, "m", align=1)
        reset()
    reset()
    if u:
        y = 1158 + 113 * (1 - u)
        panel(193, y - 72, 694, 144, lime, u, 72)
        middle(540, y + 18, "导出 JSON  文件", 51, deep, "c", u)
        touch(540, y, unit(t, 70.5, 71.36))
