"""Shared interpolation and zoom-label helpers."""

from math import exp, log
import numpy as np


def clamp(a, lo=0.0, hi=1.0):
    return min(max(a, lo), hi)


def unit(f, a, b):
    return clamp((f - a) / (b - a))


def step(f, a, b):
    x = unit(f, a, b)
    return x * x * (3 - 2 * x)


def fast(f, a, b):
    x = unit(f, a, b)
    return 1 - (1 - x) ** 4


def mix(a, b, t):
    return a + (b - a) * t


def zstring(v):
    return f"{v:.1f}".removesuffix(".0") + "×"
