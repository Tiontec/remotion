from capture import *
from space import *
from gallery import *
from final import *
from light import *


def transition(t, prev, nxt, c, d, mode="iris", xy=(540, 720)):
    p = step(t, c - d / 2, c + d / 2)
    if p < 1:
        prev(t)
    if p <= 0:
        return
    if p == 1:
        nxt(t)
        return
    save()
    if mode == "iris":
        x, y = xy
        r = (max(1080 - x, x) ** 2 + max(1440 - y, y) ** 2) ** 0.5 * p + 1
        clipcircle(x, y, r)
    elif mode == "wave":
        x = 1440 * (1 - p)
        arcpath = sk.Path()
        arcpath.moveTo(-40, x)
        arcpath.cubicTo(400, x - 300 * sin(pi * p), 780, x + 253 * sin(pi * p), 1120, x)
        arcpath.lineTo(1120, 1460)
        arcpath.lineTo(-40, 1460)
        arcpath.close()
        G.c.clipPath(arcpath, doAntiAlias=True)
    elif mode == "side":
        x = 1520 * (1 - p) - 440
        path0 = sk.Path()
        path0.addPoly([(x, -1), (1100, -1), (1100, 1441), (x + 440, 1441)], True)
        G.c.clipPath(path0, doAntiAlias=True)
    elif mode == "round":
        w = 1 + 1100 * p
        h = 1 + 1490 * p
        clip(540 - w / 2, 720 - h / 2, w, h, 300 * sin(pi * p))
    nxt(t)
    reset()
    if mode == "iris":
        circ(x, y, r, ivory, 0.73 * sin(pi * p), 4)


def picture(t):
    if t < 7.92:
        opener(t)
    elif t < 21:
        transition(t, shoot, pro, 19.85, 1.32, xy=(540, 1143))
    elif t < 30:
        transition(t, pro, color, 27.85, 1.31, "wave")
    elif t < 39:
        transition(t, color, live, 35.95, 1.18, "iris", (354, 893))
    elif t < 42:
        transition(t, live, pano, 39.88, 1.52, "iris", (540, 674))
    elif t < 48.28:
        transition(t, pano, fly, 43.99, 1.35, "round")
        if t > 47.85:
            layer(step(t, 47.85, 48.28))
            glassdemo(t)
            reset()
    elif t < 57:
        glassdemo(t)
    elif t < 65:
        transition(t, glassdemo, editing, 59.89, 1.08, "iris", (414, 683))
    elif t < 70:
        transition(t, editing, plan, 67.95, 1.16, "side")
    else:
        transition(t, plan, finish, 71.88, 1.38, "iris", (540, 1158))
