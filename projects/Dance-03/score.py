"""Lucida / Dance. Original stereo score, 40 bars at 120 bpm. 1 beat = 30 frames."""

from pathlib import Path
from functools import lru_cache
import scipy.signal as sg
import numpy as np
import soundfile as sf

S = 48000
Path("build").mkdir(exist_ok=True)
out = np.zeros((S * 80, 2), "f")
notes = np.zeros_like(out)
gen = np.random.default_rng(108)


def axis(d):
    return np.arange(round(S * d)) / S


def filt(a, f, b="low"):
    return sg.sosfilt(sg.butter(2, f, b, fs=S, output="sos"), a)


def put(beat, v, level, pan=0, bus=out):
    j = round(beat * S / 2)
    x = v[: max(0, len(bus) - j)]
    if j < 0:
        x = x[-j:]
        j = 0
    if len(x):
        bus[j : j + len(x), 0] += x * level * np.sqrt(1 - pan)
        bus[j : j + len(x), 1] += x * level * np.sqrt(1 + pan)


def sin(x):
    return np.sin(2 * np.pi * x)


def noise(d):
    return gen.normal(size=round(S * d))


def hz(n):
    return 440 * 2 ** ((n - 69) / 12)


def smooth(t, dt):
    return np.clip(t / dt, 0, 1) ** 2 * (3 - 2 * np.clip(t / dt, 0, 1))


@lru_cache(None)
def tone(n, mode):
    f = hz(n)
    if mode == "pad":
        t = axis(2.8)
        q = t * f
        return (
            (sin(q * 1.002) + sin(q * 0.998) + 0.39 * sin(q * 2.003) + 0.17 * sin(q * 3.005))
            * 0.49
            * smooth(t, 0.23)
            * smooth(2.8 - t, 0.88)
        )
    if mode == "bass":
        t = axis(0.47)
        q = t * f
        return (
            np.tanh(1.18 * sin(q) + 0.41 * sin(2 * q) + 0.32 * sin(3 * q) * np.exp(-t * 10))
            * smooth(t, 0.015)
            * smooth(0.47 - t, 0.19)
        )
    t = axis(1.8)
    q = t * f
    if mode == "keys":
        return (
            (
                sin(q + 0.17 * sin(2 * q) * np.exp(-t * 7))
                + 0.38 * sin(2.001 * q) * np.exp(-t * 4)
                + 0.11 * sin(q * 3.99) * np.exp(-t * 8)
            )
            * np.exp(-2.6 * t)
            * smooth(t, 0.006)
            * smooth(1.8 - t, 0.19)
        )
    if mode == "mallet":
        return (
            (sin(q) + 0.5 * sin(2.01 * q) * np.exp(-10 * t) + 0.3 * sin(3.99 * q) * np.exp(-18 * t))
            * np.exp(-5 * t)
            * smooth(t, 0.002)
        )
    return (
        (
            sin(q)
            + sin(q * 0.997)
            + 0.5 * sin(2 * q)
            + 0.33 * sin(3 * q)
            + 0.25 * sin(4 * q)
            + 0.2 * sin(5 * q)
        )
        * 0.43
        * smooth(t, 0.012)
        * np.exp(-6 * t)
    )


t = axis(0.6)
kick = (
    np.tanh(1.7 * sin(46 * t - 1.37 * np.exp(-t * 45) - 0.14 * np.exp(-t * 370)) * np.exp(-9.2 * t))
    * smooth(t, 0.001)
    * smooth(0.5 - t, 0.15)
)
sn = filt(noise(0.6), [1200, 9000], "band") * (
    np.exp(-t * 15) + np.exp(-np.abs(t - 0.023) * 175) + np.exp(-np.abs(t - 0.012) * 206)
)
sn += sin(187 * t + 0.08 * sin(21 * t)) * 0.4 * np.exp(-18 * t)


def hat(d):
    t = axis(0.3)
    return filt(noise(0.3), 8500, "high") * np.exp(-t * d) * smooth(t, 0.0009)


# Fmaj9 – Cadd9 – G – Am7. Middle eight reverses the harmonic motion.
harm = [
    (29, [53, 57, 60, 64, 67]),
    (36, [52, 55, 60, 62, 67]),
    (31, [50, 55, 59, 62, 69]),
    (33, [52, 55, 60, 64, 69]),
]
hook = [
    [72, 76, 79, 76, 72, 69],
    [67, 72, 74, 76, 79, 76],
    [71, 74, 79, 81, 79, 74],
    [72, 76, 79, 84, 83, 79],
]
intensity = [
    0.32,
    0.62,
    1,
    1,
    0.8,
    0.86,
    0.55,
    1,
    0.83,
    0.4,
    0.65,
    1,
    0.9,
    0.69,
    0.93,
    0.92,
    0.7,
    0.79,
    1,
    0.38,
]
for bar in range(40):
    b = bar * 4
    ch = bar % 4
    if 16 <= bar < 24:
        ch = [3, 0, 1, 2][bar % 4]
    if bar == 39:
        ch = 1
    root, tri = harm[ch]
    d = intensity[bar // 2]
    for k, n in enumerate(tri):
        put(b + 0.028 * k, tone(n, "pad"), 0.073 if bar < 39 else 0.061, (-1) ** k * 0.46, notes)
        put(b + 0.034 * k, tone(n, "keys"), 0.08 if k != 4 else 0.065, 0.17 * (k - 2), notes)
    if bar == 39:
        put(b, tone(72, "keys"), 0.16, 0, notes)
        continue
    for i, idx in enumerate([0, 2, 1, 3, 4, 3, 1, 2]):
        if d > 0.5 or i % 3 == 0:
            put(b + i * 0.5 + 0.005, tone(tri[idx] + 12, "pulse"), 0.06 * d, (-1) ** i * 0.48, notes)
    for j, off in enumerate([0, 0.75, 1.5, 2.5, 3, 3.5]):
        if (bar % 2 and j in [0, 4, 5]) or (d < 0.48 and j > 2):
            continue
        put(
            b + off,
            tone(hook[ch][j] - (12 if 18 <= bar <= 21 else 0), "mallet"),
            0.115 * (0.5 + 0.5 * d),
            0.23 * np.sin(j * 2.5),
            notes,
        )
    for i in range(4):
        e = b + i
        if bar in (3, 13, 21, 35) and i >= 3:
            continue
        if d > 0.51 or i in (0, 2):
            put(e, kick, 0.42 * (0.48 + 0.52 * d))
        if d > 0.58 and i in (1, 3):
            put(e + 0.009, sn, 0.127 * d)
        if d > 0.56:
            put(e + 0.5, hat(21 if i % 2 == 0 else 28), 0.085 * d, -0.23)
            put(e + 0.25, hat(76), 0.034 * d, 0.48)
            if bar % 4 == 3 or d > 0.91:
                put(e + 0.76, hat(67), 0.052 * d, 0.4)
        if i == 0 or d > 0.47:
            put(e + 0.18, tone(root, "bass"), 0.21 * (0.46 + 0.54 * d))
            if d > 0.74:
                put(
                    e + 0.64, tone(root + 12, "bass")[:9600] * smooth(0.2 - axis(0.2), 0.07), 0.073, 0.04
                )
    if bar in [3, 13, 21, 35]:
        for j in range(4):
            put(b + 3 + j * 0.25, sn, 0.035 + j * 0.018, 0.28 * (-1) ** j)
# Stereo dotted eighth echo with cross-feed. Gate the tail, not the attacks.
for j in range(1, 6):
    m = int(S * 0.375 * j)
    notes[m:] += notes[:-m, :: -1 if j % 2 else 1] * (0.155**j)
for k in range(2):
    c = notes[:, k]
    for delay in [0.061, 0.104, 0.083, 0.137]:
        m = round(S * (delay + 0.007 * k))
        c[m:] += c[:-m] * 0.109
t = axis(80)
notes *= np.interp(t % 0.5, [0, 0.064, 0.23, 0.46, 0.5], [0.67, 0.7, 1, 1, 0.67])[:, None]
out += notes
# Air swells and photographic punctuation
for i in [4, 8, 12, 16, 20, 24, 28, 32, 36, 40, 44, 48, 52, 56, 60, 64, 68, 72, 76]:
    t = axis(1.6)
    u = t - 1.0
    v = filt(noise(1.6), [650, 6200], "band") * np.exp(-abs(u) * 4)
    put(2 * i - 2, v, 0.103 if i in (8, 28, 44, 72) else 0.057, 0.26 * (-1) ** (i // 4))
    if i in [8, 20, 28, 36, 44, 60, 72, 76]:
        t = axis(1.9)
        put(i * 2, sin(36 * t - 0.7 * np.exp(-t * 16)) * np.exp(-t * 3) * smooth(t, 0.01), 0.24)
        put(i * 2, filt(noise(1.9), 4800, "high") * np.exp(-4 * t) * smooth(t, 0.005), 0.047)
for i in [9, 12.5, 19, 37, 41, 42, 43, 49.5, 51, 54.5, 57.5, 62, 65.5, 70.5]:
    t = axis(0.23)
    click = filt(noise(0.23), [950, 6200], "band") * np.exp(-t * 95) + 0.39 * sin(740 * t) * np.exp(
        -t * 65
    )
    put(i * 2, click, 0.20)
    if i in (19, 41, 42, 43):
        put(i * 2 + 0.13, click, 0.12)
t = axis(80)
out *= smooth(80 - t, 1.46)[:, None]
out = 0.887 * np.tanh(out * 1.39)
sf.write("build/music.wav", out, S)
