"""Small vector and colour helpers shared by the landscape generators."""

import math
from functools import lru_cache


def hash01(x, y=0, seed=0):
    n = (x * 374761393 + y * 668265263 + seed * 1442695040888963407) & 0xFFFFFFFF
    n = (n ^ (n >> 13)) * 1274126177 & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFFFF) / 0xFFFFFF


@lru_cache(maxsize=4096)
def _rgb(value):
    value = value.lstrip("#")
    return int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16)


def mix_hex(a, b, t):
    t = max(0.0, min(1.0, t))
    ar, ag, ab = _rgb(a)
    br, bg, bb = _rgb(b)
    return "#%02x%02x%02x" % (
        round(ar + (br - ar) * t),
        round(ag + (bg - ag) * t),
        round(ab + (bb - ab) * t),
    )


def darken(color, amount):
    return mix_hex(color, "#07110c", amount)


def lighten(color, amount):
    return mix_hex(color, "#ffffff", amount)


def _catmull(p0, p1, p2, p3, t):
    t2 = t * t
    t3 = t2 * t
    return (
        0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3),
        0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3),
    )


def resample(points, steps=8):
    """Walk a smooth curve through the points and return the sampled line."""
    pts = [(float(x), float(y)) for x, y in points]
    if len(pts) < 2:
        return pts
    extended = [pts[0]] + pts + [pts[-1]]
    samples = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = extended[i], extended[i + 1], extended[i + 2], extended[i + 3]
        for j in range(steps):
            samples.append(_catmull(p0, p1, p2, p3, j / steps))
    samples.append(pts[-1])
    return samples


def smooth_path(points, closed=False):
    """Catmull-Rom through every point, emitted as cubic beziers."""
    pts = [(float(x), float(y)) for x, y in points]
    if len(pts) < 2:
        return ""
    if closed:
        extended = [pts[-1]] + pts + [pts[0], pts[1]]
    else:
        extended = [pts[0]] + pts + [pts[-1]]
    d = f"M {pts[0][0]:.2f} {pts[0][1]:.2f} "
    count = len(pts) if closed else len(pts) - 1
    for i in range(count):
        p0, p1, p2, p3 = extended[i], extended[i + 1], extended[i + 2], extended[i + 3]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6.0, p1[1] + (p2[1] - p0[1]) / 6.0)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6.0, p2[1] - (p3[1] - p1[1]) / 6.0)
        d += f"C {c1[0]:.2f} {c1[1]:.2f} {c2[0]:.2f} {c2[1]:.2f} {p2[0]:.2f} {p2[1]:.2f} "
    if closed:
        d += "Z"
    return d


def organic_blob(cx, cy, rx, ry, seed=0, points=16, irregularity=0.1, lobes=5):
    """A soft, asymmetric mass with no repeating grid or hard corners."""
    phase = hash01(seed, 0, 901) * math.tau
    outline = []
    for i in range(points):
        angle = i / points * math.tau
        wobble = 1.0
        wobble += irregularity * 0.62 * math.sin(angle * lobes + phase)
        wobble += irregularity * 0.38 * math.sin(angle * (lobes + 2) + phase * 1.7)
        wobble += (hash01(i, seed, 902) - 0.5) * irregularity * 0.45
        outline.append((cx + math.cos(angle) * rx * wobble, cy + math.sin(angle) * ry * wobble))
    return smooth_path(outline, closed=True)


def tapered_limb(points, w0, w1, seed=0):
    """A filled, tapering branch with soft shoulders instead of square caps."""
    samples = resample(points, steps=9)
    left = []
    right = []
    total = max(1, len(samples) - 1)
    for i, (x, y) in enumerate(samples):
        t = i / total
        width = (w0 + (w1 - w0) * t) * (1.0 + 0.08 * math.sin(t * 7 + seed))
        before = samples[max(0, i - 1)]
        after = samples[min(len(samples) - 1, i + 1)]
        dx = after[0] - before[0]
        dy = after[1] - before[1]
        length = math.hypot(dx, dy) or 1.0
        nx = -dy / length
        ny = dx / length
        left.append((x + nx * width / 2, y + ny * width / 2))
        right.append((x - nx * width / 2, y - ny * width / 2))
    outline = left + list(reversed(right))
    return smooth_path(outline, closed=True), smooth_path(samples)


def petal(cx, cy, length, width, angle, fill, opacity=1.0):
    """A single teardrop petal, rotated around its base."""
    rad = math.radians(angle)
    cos_a, sin_a = math.cos(rad), math.sin(rad)
    tip_x = cx + cos_a * length
    tip_y = cy + sin_a * length
    side_x = -sin_a * width
    side_y = cos_a * width
    return (
        f'<path d="M {cx:.2f} {cy:.2f} '
        f'C {cx + side_x:.2f} {cy + side_y:.2f} {tip_x + side_x * 0.55:.2f} {tip_y + side_y * 0.55:.2f} {tip_x:.2f} {tip_y:.2f} '
        f'C {tip_x - side_x * 0.55:.2f} {tip_y - side_y * 0.55:.2f} {cx - side_x:.2f} {cy - side_y:.2f} {cx:.2f} {cy:.2f} Z" '
        f'fill="{fill}" opacity="{opacity:.2f}"/>'
    )
