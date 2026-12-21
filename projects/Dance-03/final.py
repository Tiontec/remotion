"""Twin handset silhouettes collapse into the rim of the Lucida lens."""

from gallery import *

rng = np.random.default_rng(1407)
n = 2904
u = np.linspace(0, 2 * pi, n, endpoint=False)
b0 = rng.uniform(0, 2 * pi, n)
z0 = rng.normal(size=n)
mixes = rng.integers(0, 6, n)


def swarm(t, p):
    a = fade(t, 74.06, 78.52, 0.98)
    if a <= 0:
        return
    q = step(t, 74.65, 76.91)
    side = np.where(np.arange(n) % 2 == 0, 1, -1)
    x0 = 229 * np.sign(np.cos(u)) * abs(np.cos(u)) ** 0.32
    y0 = 459 * np.sign(np.sin(u)) * abs(np.sin(u)) ** 0.32
    # The random phase belongs to a given particle throughout its travel.
    launch = sin(pi * q)
    phase = b0 + 5.8 * q + 1.3 * launch * z0
    radius = 283 + 32 * z0 + 171 * launch + 31 * np.sin(4 * phase + 3 * t)
    xf = radius * np.cos(phase)
    yf = radius * np.sin(phase)
    x = x0 * np.cos(0.103 * side) - y0 * np.sin(0.103 * side) + 244 * side
    y = y0 * np.cos(0.103 * side) + x0 * np.sin(0.103 * side)
    dep = 1 + 0.114 * np.cos(phase * 2 + q * 4)
    xy = np.stack(
        [
            540 + dep * ((1 - q) * x + xf * q + 84 * launch * np.sin(phase * 2 + u)),
            mix(777, 491, q) + dep * ((1 - q) * y + yf * q + 129 * launch * np.cos(u + 2 * phase)),
        ],
        axis=1,
    )
    for i in range(6):
        points(
            xy[mixes == i],
            [teal, lime, ivory][i % 3],
            a * [0.48, 0.58, 0.71, 0.66, 0.7, 0.89][i],
            2 + i * 0.82,
        )


def finish(t):
    ground(t)
    p = step(t, 74.46, 76.58)
    ringy = mix(871, 489, p)
    for i in range(3):
        r = 375 + i * 129 + 119 * (1 - p)
        dial(540, ringy, r, 0.081 * t * (-1) ** i + i, 0.32 * (1 - 0.19 * i))
    glow(534, ringy, 737, 0x727ABE, 0.31)
    stage = fade(t, 71.61, 75.77, 0.78)
    if stage:
        k = fast(t, 71.63, 73.28)
        layer(stage)
        logo(200, 155, 136)
        label(315, 199, "澄影相机", 108, ivory)
        middle(540, 302, "iOS    +    Android", 53, lime, "s", ls=2)
        reset()
    for i in [0, 1]:
        s = i * 2 - 1
        k = fast(t, 71.58 + 0.19 * i, 73.66 + 0.2 * i)
        w = (386 + 29 * step(t, 72.69, 74.46)) * (1 - step(t, 74.91, 76.34))
        if w > 0.8:
            y = 807 + 661 * (1 - k) + 15 * cos(t * 2 + i * 2) - 277 * p
            x = 540 + s * (234 + 123 * (1 - k) + 24 * step(t, 73, 74.62)) * (1 - p)
            ang = s * (5.9 + 13 * (1 - k) + 2 * sin(1.4 * t) + 31 * p)
            flatphone(t, x, y, w, ang, ["lake", "fuji"][i], i == 1)
    swarm(t, p)
    k = fast(t, 75.75, 77.39)
    if k:
        logo(540, 489, 405 * k, k)
        a = fast(t, 76.13, 77.45)
        middle(540, 953 + 61 * (1 - a), "澄影", 196, ivory, "c", a, 7)
        middle(540, 1045 + 33 * (1 - a), "LUCIDA    CAMERA", 41, lime, "s", a, 7)
        q = step(t, 76.88, 77.97)
        middle(540, 1160, "iOS   +   Android", 53, ivory, "s", q)
        middle(540, 1236, "github.com/Tiontec", 32, smoke, "m", q)
