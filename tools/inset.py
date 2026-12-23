"""Slim (or embolden) outlines by moving every edge a fixed distance along its normal.

Node structure is kept: on-curve points move by the mitred normal offset and
handles are rescaled with their segment, which is exact for straight segments
and accurate well below 1 unit for the few-unit corrections used here.
"""
import math


def _area(pts):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) / 2


def _unit(a, b):
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    return ((b[0] - a[0]) / d, (b[1] - a[1]) / d) if d > 1e-6 else None


def inset_glyph(glyph, d, miter_limit=2.5):
    """Move all edges of `glyph` d units into the ink (negative d: outwards)."""
    contours = [c for c in glyph.contours if len(c) > 2]
    if not contours or not d:
        return
    pts = [[(p.x, p.y) for p in c] for c in contours]
    # the largest contour is an outer one; its direction says where the ink is
    sign = 1 if max((_area(p) for p in pts), key=abs) > 0 else -1
    for contour, old in zip(contours, pts):
        n = len(old)
        on = [i for i in range(n) if contour[i].type is not None]
        shift = {}
        for i in on:
            tin = next((u for k in range(1, n) if (u := _unit(old[i - k], old[i]))), None)
            tout = next((u for k in range(1, n) if (u := _unit(old[i], old[(i + k) % n]))), None)
            a, b = (-tin[1] * sign, tin[0] * sign), (-tout[1] * sign, tout[0] * sign)
            sx, sy = a[0] + b[0], a[1] + b[1]
            k = 2 / max(sx * sx + sy * sy, 1e-6) * d
            length = abs(k) * math.hypot(sx, sy)
            if length > miter_limit * abs(d):
                k *= miter_limit * abs(d) / length
            shift[i] = (sx * k, sy * k)
        new = {i: (old[i][0] + shift[i][0], old[i][1] + shift[i][1]) for i in on}
        for i, j in zip(on, on[1:] + on[:1]):
            offs = [(i + k) % n for k in range(1, (j - i) % n or n)]
            c0 = math.dist(old[i], old[j])
            scale = math.dist(new[i], new[j]) / c0 if c0 > 1e-6 else 1.0
            for pos, k in enumerate(offs):
                o = i if pos < len(offs) / 2 else j
                new[k] = (new[o][0] + (old[k][0] - old[o][0]) * scale,
                          new[o][1] + (old[k][1] - old[o][1]) * scale)
        for i, p in enumerate(contour):
            p.x, p.y = round(new[i][0]), round(new[i][1])
