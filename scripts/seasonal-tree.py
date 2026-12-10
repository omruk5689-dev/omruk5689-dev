#!/usr/bin/env python3
"""Paint the textless seasonal landscape used by the card.

Everything here is drawn in the card's native 1440x800 space. build_card.py
composes the resulting vector scene directly, so this module can spend its
time on shape, light, and atmosphere.
"""
from __future__ import annotations

import math
from functools import lru_cache

W, H = 1440, 800
SEASONS = ["summer", "winter", "monsoon", "autumn", "spring"]

PALETTES = {
    "summer": {
        "sky": ["#22557f", "#3d7fa9", "#6fb0c9", "#b4d9da", "#f6f2df"],
        "sun": ["#fffbe6", "#ffe89a", "#ffc45c"],
        "sun_glow": "#ffd27a",
        "cloud": ["#ffffff", "#edf6f8", "#cfe3e7"],
        "hill_far": "#7f9f79",
        "hill_far_rim": "#d5ddb7",
        "hill_mid": "#5b8b58",
        "hill_mid_rim": "#9ab681",
        "hill_near": "#36633f",
        "hill_near_rim": "#75965b",
        "pine": "#24472f",
        "grass": "#5f9147",
        "grass_dark": "#315a2a",
        "grass_light": "#c6dc8a",
        "soil": "#6a4a2e",
        "soil_dark": "#3f2b1c",
        "water": "#3f8fa3",
        "water_deep": "#286a80",
        "water_light": "#d6f1e9",
        "shore": "#d6bb86",
        "canopy": ["#16321c", "#24512a", "#3d7a37", "#6fae4b", "#c3df86"],
        "trunk": "#69452c",
        "trunk_light": "#a0764d",
        "trunk_dark": "#3b271a",
        "bird": "#2b4a5a",
        "reed": "#3d6e42",
        "lily": "#4a8050",
        "lily_flower": "#f2a0b6",
        "rock": "#7f8a8e",
        "rock_dark": "#586569",
        "mushroom": "#c95c4f",
        "mushroom_dot": "#ffe9d6",
        "flower": ["#e88aa0", "#e8c66a", "#f7f1dd"],
    },
    "winter": {
        "sky": ["#1e2f46", "#334d66", "#55738a", "#8fa8b8", "#d9e5ea"],
        "sun": ["#fdfbf1", "#e8edf4", "#c2d3e2"],
        "sun_glow": "#bcd9ff",
        "cloud": ["#dbe8f5", "#a9bdcd", "#71889d"],
        "hill_far": "#5b7085",
        "hill_far_rim": "#9db0c2",
        "hill_mid": "#435a70",
        "hill_mid_rim": "#71889d",
        "hill_near": "#33495d",
        "hill_near_rim": "#586f84",
        "pine": "#283b4c",
        "grass": "#e9f1f5",
        "grass_dark": "#b9cad4",
        "grass_light": "#ffffff",
        "soil": "#7a90a2",
        "soil_dark": "#5a7080",
        "water": "#8fb4c8",
        "water_deep": "#62869e",
        "water_light": "#eaf6fb",
        "shore": "#d2e3ec",
        "canopy": ["#ffffff", "#ffffff", "#ffffff", "#ffffff", "#ffffff"],
        "trunk": "#5a3f2a",
        "trunk_light": "#7a5a3e",
        "trunk_dark": "#3b291b",
        "bird": "#6a7681",
        "reed": "#8a6a4a",
        "lily": "#bcd9e8",
        "lily_flower": "#e8f8ff",
        "rock": "#b7c6ce",
        "rock_dark": "#8aa0ad",
        "mushroom": "#c96a5e",
        "mushroom_dot": "#ffffff",
        "flower": ["#ffffff", "#ffffff", "#ffffff"],
    },
    "monsoon": {
        "sky": ["#394f55", "#4d686d", "#688487", "#93aaa7", "#d6d2bc"],
        "sun": ["#f0e5c8", "#e6d29c", "#c9b278"],
        "sun_glow": "#e8d29c",
        "cloud": ["#a9b8b8", "#7b8f91", "#536a6e"],
        "hill_far": "#5f7c6c",
        "hill_far_rim": "#8fa896",
        "hill_mid": "#436356",
        "hill_mid_rim": "#6f8e7a",
        "hill_near": "#2f4c43",
        "hill_near_rim": "#557566",
        "pine": "#233f34",
        "grass": "#466d50",
        "grass_dark": "#2c4937",
        "grass_light": "#8fb07c",
        "soil": "#3f3325",
        "soil_dark": "#292116",
        "water": "#5b8b93",
        "water_deep": "#3a6570",
        "water_light": "#cfe6e4",
        "shore": "#8f9a7d",
        "canopy": ["#143226", "#204832", "#32663f", "#4c8450", "#7cae76"],
        "trunk": "#4b3626",
        "trunk_light": "#6a4e38",
        "trunk_dark": "#2e2118",
        "bird": "#31424c",
        "reed": "#4f7a56",
        "lily": "#3f6f4a",
        "lily_flower": "#d7e6ea",
        "rock": "#69757d",
        "rock_dark": "#445159",
        "mushroom": "#ae5549",
        "mushroom_dot": "#e8d6c6",
        "flower": ["#d7e6ea", "#a7bdc7", "#ffffff"],
    },
    "autumn": {
        "sky": ["#3a3153", "#59476e", "#8d6780", "#c98f6c", "#f9d28a"],
        "sun": ["#fff1cc", "#ffcf6e", "#ff9b45"],
        "sun_glow": "#ff9b45",
        "cloud": ["#f3d2a0", "#d6a66c", "#9f7548"],
        "hill_far": "#745c5e",
        "hill_far_rim": "#c0a087",
        "hill_mid": "#533f48",
        "hill_mid_rim": "#8f6b62",
        "hill_near": "#392a30",
        "hill_near_rim": "#6a4a43",
        "pine": "#382525",
        "grass": "#9b7338",
        "grass_dark": "#5f431e",
        "grass_light": "#e0b562",
        "soil": "#523a25",
        "soil_dark": "#362415",
        "water": "#5b7f92",
        "water_deep": "#3a5f75",
        "water_light": "#e3e7dc",
        "shore": "#c9a86c",
        "canopy": ["#4e180d", "#852c14", "#c0541c", "#ec8a2c", "#ffd47e"],
        "trunk": "#553824",
        "trunk_light": "#765033",
        "trunk_dark": "#362216",
        "bird": "#523a28",
        "reed": "#7a6038",
        "lily": "#728044",
        "lily_flower": "#e8a63a",
        "rock": "#7e705f",
        "rock_dark": "#54483c",
        "mushroom": "#b9623b",
        "mushroom_dot": "#fff3d6",
        "flower": ["#e8a63a", "#c9752e", "#f5e7c2"],
    },
    "spring": {
        "sky": ["#4f88ad", "#77b0c8", "#a4d2da", "#d8ebe9", "#fff6e9"],
        "sun": ["#fffbe6", "#fff0a8", "#ffd166"],
        "sun_glow": "#f7d7df",
        "cloud": ["#ffffff", "#fbe8f0", "#f3cadb"],
        "hill_far": "#80a87c",
        "hill_far_rim": "#d6e2bd",
        "hill_mid": "#5d9568",
        "hill_mid_rim": "#9ec09a",
        "hill_near": "#3f7a57",
        "hill_near_rim": "#78aa75",
        "pine": "#35684e",
        "grass": "#5f9a55",
        "grass_dark": "#3a6e3d",
        "grass_light": "#bfdc92",
        "soil": "#54432d",
        "soil_dark": "#382c1e",
        "water": "#5fa9b3",
        "water_deep": "#3d8493",
        "water_light": "#dcf5f3",
        "shore": "#d6c79d",
        "canopy": ["#5c2540", "#903b5d", "#c25f83", "#e894ad", "#ffd3df"],
        "trunk": "#6b4a2f",
        "trunk_light": "#8a6440",
        "trunk_dark": "#4a3020",
        "bird": "#4b6a7a",
        "reed": "#4a7f57",
        "lily": "#619b78",
        "lily_flower": "#e79ab2",
        "rock": "#808b91",
        "rock_dark": "#59656b",
        "mushroom": "#c95c4f",
        "mushroom_dot": "#ffe9d6",
        "flower": ["#e79ab2", "#f6e8dc", "#f2c1d0"],
    },
}


def soft_wash(season, key, y0, y1, color, opacity):
    """A feathered band of light. Gradients avoid the old scan-line steps."""
    wash_id = f"wash-{season}-{key}"
    return (
        f'<defs><linearGradient id="{wash_id}" gradientUnits="userSpaceOnUse" x1="0" y1="{y0}" x2="0" y2="{y1}">'
        f'<stop offset="0" stop-color="{color}" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="{color}" stop-opacity="{opacity}"/>'
        f'<stop offset="1" stop-color="{color}" stop-opacity="0"/>'
        '</linearGradient></defs>'
        f'<rect x="0" y="{y0}" width="{W}" height="{y1 - y0}" fill="url(#{wash_id})"/>'
    )


def hash01(x, y, seed=0):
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


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def step_path(points):
    d = f"M {points[0][0]} {points[0][1]} "
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if x1 != x0:
            d += f"H {x1} "
        if y1 != y0:
            d += f"V {y1} "
    return d


def line_path(points):
    d = f"M {points[0][0]} {points[0][1]} "
    for x, y in points[1:]:
        d += f"L {x} {y} "
    return d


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


def draw_sky(season, pal):
    horizon = 650
    stops = pal["sky"]
    offsets = [0.0, 0.24, 0.5, 0.76, 1.0]
    out = [
        f'<defs><linearGradient id="sky-{season}" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="{horizon}">'
    ]
    for offset, color in zip(offsets, stops):
        out.append(f'<stop offset="{offset}" stop-color="{color}"/>')
    out.append(
        '</linearGradient></defs>'
        f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#sky-{season})"/>'
    )
    # The horizon light is a broad wash, not a stack of scan lines.
    haze = mix_hex(stops[-1], pal["hill_far"], 0.3)
    out.append(soft_wash(season, "horizon", 400, 660, haze, 0.34))
    if season == "monsoon":
        out.append(soft_wash(season, "monsoon-air", 300, 640, "#1d4652", 0.2))
        out.append(soft_wash(season, "monsoon-glow", 470, 650, "#e6dcb8", 0.12))
    if season == "autumn":
        out.append(soft_wash(season, "autumn-air", 350, 660, "#ffb36b", 0.14))
    if season == "spring":
        out.append(soft_wash(season, "spring-air", 360, 640, "#ffe6ef", 0.1))
    # A deeper zenith and a warm bloom around the sun give the sky the
    # soft, painted falloff of a background plate rather than a flat wash.
    zenith = {
        "summer": "#1f5d78",
        "winter": "#16294a",
        "monsoon": "#243a3c",
        "autumn": "#3c2a55",
        "spring": "#2b7f9e",
    }[season]
    out.append(soft_wash(season, "zenith", 90, 210, zenith, 0.16))
    out.append(soft_wash(season, "zenith-high", 0, 90, zenith, 0.1))
    sun_x, sun_y, _ = SUN_POS[season]
    warm = mix_hex(pal["sun_glow"], "#ffffff", 0.22)
    out.append(
        f'<ellipse cx="{sun_x}" cy="{sun_y + 36}" rx="430" ry="210" fill="{warm}" opacity=".07"/>'
    )
    out.append(
        f'<ellipse cx="{sun_x}" cy="{sun_y + 24}" rx="250" ry="120" fill="{pal["sun_glow"]}" opacity=".06"/>'
    )
    # Two broad, feathered bands of high cloud drift above the peak.
    band = mix_hex(pal["cloud"][0], pal["sky"][2], 0.4)
    for i, (x, y, w, thickness, tilt, op) in enumerate([
        (60, 84, 520, 16, -5, 0.08),
        (760, 64, 600, 12, 4, 0.065),
        (980, 150, 400, 9, -3, 0.05),
    ]):
        out.append(_cloud_ribbon(x, y, w, thickness, tilt, 0.8 + i, 380 + i, band, op))
    return "".join(out)


SUN_POS = {
    "summer": (952, 152, 56),
    "winter": (966, 170, 48),
    "monsoon": (842, 144, 46),
    "autumn": (974, 186, 60),
    "spring": (918, 146, 52),
}


def draw_sun(season, pal):
    cx, cy, radius = SUN_POS[season]
    glow_r = round(radius * 6.2)
    colors = pal["sun"]
    if season == "monsoon":
        colors = [mix_hex(c, "#dbe9e4", 0.35) for c in colors]
    out = [
        f'<defs><radialGradient id="sunGlow-{season}" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{glow_r}">'
        f'<stop offset="0" stop-color="{pal["sun_glow"]}" stop-opacity=".30"/>'
        f'<stop offset=".18" stop-color="{pal["sun_glow"]}" stop-opacity=".15"/>'
        f'<stop offset=".48" stop-color="{pal["sun_glow"]}" stop-opacity=".05"/>'
        f'<stop offset="1" stop-color="{pal["sun_glow"]}" stop-opacity="0"/>'
        '</radialGradient>'
        f'<radialGradient id="sunDisc-{season}" gradientUnits="userSpaceOnUse" cx="{cx - radius * 0.16}" cy="{cy - radius * 0.18}" r="{radius * 1.28}">'
        f'<stop offset="0" stop-color="{colors[0]}"/>'
        f'<stop offset=".58" stop-color="{colors[1]}"/>'
        f'<stop offset=".92" stop-color="{colors[2]}"/>'
        f'<stop offset="1" stop-color="{mix_hex(colors[2], pal["sun_glow"], 0.35)}"/>'
        '</radialGradient>'
        f'<radialGradient id="sunCore-{season}" cx=".42" cy=".38" r=".62">'
        f'<stop offset="0" stop-color="{colors[0]}" stop-opacity=".85"/>'
        f'<stop offset="1" stop-color="{colors[0]}" stop-opacity="0"/>'
        '</radialGradient></defs>',
        f'<circle cx="{cx}" cy="{cy}" r="{glow_r}" fill="url(#sunGlow-{season})"/>',
    ]
    if season == "monsoon":
        cloud_mid = pal["cloud"][1]
        out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{radius * 2.3:.1f}" ry="{radius * 1.15:.1f}" fill="{cloud_mid}" opacity=".18"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="url(#sunDisc-{season})"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="url(#sunCore-{season})"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{radius - 0.5}" fill="none" stroke="{colors[0]}" stroke-width="1.4" opacity=".32"/>')
    if season in ("summer", "spring", "autumn"):
        rays = 14
        for i in range(rays):
            angle = i * math.tau / rays + 0.16
            start = radius + 10 + (i % 3) * 4
            end = start + 9 + (i % 4) * 5
            x0 = cx + math.cos(angle) * start
            y0 = cy + math.sin(angle) * start
            x1 = cx + math.cos(angle) * end
            y1 = cy + math.sin(angle) * end
            out.append(
                f'<path d="M {x0:.1f} {y0:.1f} L {x1:.1f} {y1:.1f}" stroke="{colors[1]}" stroke-width="{1.2 + (i % 3) * 0.6:.1f}" stroke-linecap="round" opacity=".28"/>'
            )
    if season == "winter":
        for i, (dx, dy, rx, ry, opacity) in enumerate([
            (-16, -10, 34, 9, 0.3),
            (8, 8, 42, 8, 0.22),
            (-2, 24, 28, 6, 0.18),
        ]):
            out.append(f'<ellipse cx="{cx + dx}" cy="{cy + dy}" rx="{rx}" ry="{ry}" fill="{pal["cloud"][0]}" opacity="{opacity}"/>')
        for i, (dx, dy) in enumerate([(-20, -16), (14, -6), (-6, 18), (24, 20)]):
            out.append(f'<circle cx="{cx + dx}" cy="{cy + dy}" r="{1.6 + (i % 2) * 0.8}" fill="#ffffff" opacity=".55"/>')
    return "".join(out)


def _cloud_ribbon(x, y, w, thickness, tilt, phase, seed, fill, opacity=1.0):
    """A tapered, feathered streamer of high cloud."""
    steps = 12
    spine = []
    for j in range(steps + 1):
        t = j / steps
        cy = y + tilt * (t - 0.5) + math.sin(t * 4.6 + phase) * 4.5
        cy += math.sin(t * 10.3 + seed) * 1.2
        spine.append((x + t * w, cy, thickness * math.sin(math.pi * t) ** 0.72 * (0.78 + 0.42 * hash01(j, seed, 911))))
    top = [(sx, sy - max(1.2, th) / 2) for sx, sy, th in spine]
    bottom = [(sx, sy + max(1.2, th) / 2) for sx, sy, th in reversed(spine)]
    path = smooth_path(top + bottom, closed=True)
    alpha = f' opacity="{opacity:.2f}"' if opacity < 1 else ""
    return f'<path d="{path}" fill="{fill}"{alpha}/>'


def draw_cirrus(season, pal):
    """Fine high cloud, drawn as feathered ribbons."""
    out = []
    body = mix_hex(pal["cloud"][0], pal["sky"][2], 0.28)
    light = mix_hex(pal["cloud"][0], "#ffffff", 0.3)
    shade = mix_hex(pal["cloud"][2], pal["sky"][2], 0.24)
    for i in range(13):
        x = 12 + hash01(i, 1, 421) * (W - 320)
        y = 38 + hash01(i, 2, 422) * 190
        w = 150 + hash01(i, 3, 423) * 250
        thickness = 6 + hash01(i, 4, 425) * 10
        tilt = (hash01(i, 5, 426) - 0.5) * 26
        phase = hash01(i, 6, 427) * 6
        out.append(_cloud_ribbon(x + 3, y + 4, w, thickness * 1.05, tilt, phase, i + 31, shade, 0.16))
        out.append(_cloud_ribbon(x, y, w, thickness, tilt, phase, i + 51, body, 0.23 + hash01(i, 7, 428) * 0.16))
        out.append(_cloud_ribbon(x + w * 0.08, y - 2.5, w * 0.82, thickness * 0.4, tilt * 0.8, phase, i + 71, light, 0.34))
    # Two low, quiet wisps catch the horizon light.
    for i in range(2):
        x = 660 + i * 360
        y = 228 + i * 36
        out.append(_cloud_ribbon(x, y, 220 + i * 40, 3.4, -2 + i * 3, 2.2 + i, 91 + i, light, 0.16))
        out.append(_cloud_ribbon(x + 30, y + 7, 150, 2.4, 3 - i * 2, 1.1, 93 + i, shade, 0.12))
    return "".join(out)


def smooth_continue(points):
    """Append a smooth curve to the current path without moving first."""
    pts = [(float(x), float(y)) for x, y in points]
    if len(pts) < 2:
        return ""
    extended = [pts[0]] + pts + [pts[-1]]
    d = ""
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = extended[i], extended[i + 1], extended[i + 2], extended[i + 3]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6.0, p1[1] + (p2[1] - p0[1]) / 6.0)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6.0, p2[1] - (p3[1] - p1[1]) / 6.0)
        d += f"C {c1[0]:.2f} {c1[1]:.2f} {c2[0]:.2f} {c2[1]:.2f} {p2[0]:.2f} {p2[1]:.2f} "
    return d


def _ribbon_outline(top, bottom):
    d = smooth_path(top)
    d += f"L {bottom[-1][0]:.2f} {bottom[-1][1]:.2f} "
    d += smooth_continue(list(reversed(bottom)))
    return d + "Z"


def draw_stars(season):
    if season != "winter":
        return ""
    out = []
    for i in range(150):
        x = 8 + hash01(i, 1, 431) * (W - 16)
        y = 8 + hash01(i, 2, 432) ** 1.35 * 430
        if y > 390 and hash01(i, 3, 433) > 0.4:
            continue
        size = 0.65 + hash01(i, 4, 434) ** 2 * 1.7
        opacity = 0.28 + hash01(i, 5, 435) * 0.62
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{size:.2f}" fill="#f4f9ff" opacity="{opacity:.2f}"/>')
        if i % 19 == 0 and size > 1.4:
            out.append(
                f'<path d="M {x - 5:.1f} {y:.1f} H {x + 5:.1f} M {x:.1f} {y - 5:.1f} V {y + 5:.1f}" '
                'stroke="#f4f9ff" stroke-width=".7" stroke-linecap="round" opacity=".35"/>'
            )
    # A faint drift of stardust across the upper sky.
    for i in range(36):
        x = 40 + hash01(i, 6, 436) * (W - 80)
        y = 40 + hash01(i, 7, 437) * 310
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r=".5" fill="#dfeeff" opacity=".22"/>')
    return "".join(out)


def draw_aurora(season, pal):
    if season != "winter":
        return ""
    ribbons = [
        (70, "#6fd6b0", 0.34, 0.8, 74),
        (128, "#7faee6", 0.24, 2.7, 58),
        (38, "#b59ad9", 0.2, 4.4, 48),
    ]
    out = [
        f'<defs><linearGradient id="aurora-fade" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="300">'
        '<stop offset="0" stop-color="#ffffff" stop-opacity="0"/>'
        '<stop offset=".22" stop-color="#ffffff" stop-opacity=".9"/>'
        '<stop offset=".62" stop-color="#ffffff" stop-opacity=".5"/>'
        '<stop offset="1" stop-color="#ffffff" stop-opacity="0"/>'
        '</linearGradient>'
        '<mask id="aurora-mask"><rect width="1440" height="800" fill="url(#aurora-fade)"/></mask></defs>'
    ]
    for band, (base, color, opacity, phase, height) in enumerate(ribbons):
        top = []
        bottom = []
        for x in range(-20, W + 41, 24):
            curve = base + 34 * math.sin(x / 190 + phase) + 13 * math.sin(x / 61 + phase * 2.1)
            thick = height + 26 * math.sin(x / 108 + phase * 1.4) + 12 * math.sin(x / 233 + band)
            top.append((x, curve))
            bottom.append((x, curve + max(18, thick)))
        d = _ribbon_outline(top, bottom)
        out.append(f'<path d="{d}" fill="{color}" opacity="{opacity}" mask="url(#aurora-mask)"/>')
        # A paler crown gives the ribbon a soft upper edge.
        crown_bottom = [(x, y + 9 + 3 * math.sin(x / 71 + phase)) for x, y in top]
        dc = _ribbon_outline(top, crown_bottom)
        out.append(f'<path d="{dc}" fill="{mix_hex(color, "#ffffff", 0.42)}" opacity="{opacity * 0.55:.2f}" mask="url(#aurora-mask)"/>')
    return "".join(out)

def ridge_points(base, amp, phase, seed, step=22):
    points = []
    for x in range(-22, W + 45, step):
        wave = (
            0.55 * math.sin(x / 151 + phase)
            + 0.27 * math.sin(x / 63 + phase * 1.7)
            + 0.12 * math.sin(x / 29 + seed)
            + 0.05 * math.sin(x / 11 + seed * 2.1)
        )
        y = base - amp * wave
        y += (hash01(int(x), seed, 441) - 0.5) * 3.2
        points.append((x, y))
    return points


def ridge_y(points, x):
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if x0 <= x <= x1:
            if x1 == x0:
                return y0
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return points[-1][1]


def pine(x, y, scale, color, snow=None, seed=0):
    """A layered conifer with drooping boughs and a soft silhouette."""
    c = scale
    cx = x + 10 * c
    top = y
    trunk = darken(color, 0.22)
    out = [
        f'<path d="M {cx:.1f} {top + 6 * c:.1f} L {cx:.1f} {top + 36 * c:.1f}" stroke="{trunk}" stroke-width="{max(1.1, 2.2 * c):.1f}" stroke-linecap="round"/>'
    ]
    for i in range(4):
        ty = top + i * 7.4 * c
        half = (3.4 + i * 2.55) * c
        bottom = ty + (10.5 + i * 1.6) * c
        lean = (hash01(seed, i, 942) - 0.5) * 1.6 * c
        shade = mix_hex(color, "#07110c", 0.1 + i * 0.045)
        d = (
            f"M {cx + lean:.1f} {ty:.1f} "
            f"C {cx - half * 0.32:.1f} {ty + 2.2 * c:.1f} {cx - half * 0.86:.1f} {bottom - 3.2 * c:.1f} {cx - half:.1f} {bottom:.1f} "
            f"Q {cx:.1f} {bottom - 2.6 * c:.1f} {cx + half:.1f} {bottom:.1f} "
            f"C {cx + half * 0.86:.1f} {bottom - 3.2 * c:.1f} {cx + half * 0.32:.1f} {ty + 2.2 * c:.1f} {cx + lean:.1f} {ty:.1f} Z"
        )
        out.append(f'<path d="{d}" fill="{shade}"/>')
        if snow and c > 0.45:
            side = -1 if i % 2 == 0 else 1
            sx = cx + side * half
            cap = (
                f"M {cx + side * half * 0.08:.1f} {ty + 1.2 * c:.1f} "
                f"Q {cx + side * half * 0.62:.1f} {bottom - 4.2 * c:.1f} {sx:.1f} {bottom - 1.4 * c:.1f}"
            )
            out.append(f'<path d="{cap}" fill="none" stroke="#ffffff" stroke-width="{max(1.2, 2.1 * c):.1f}" stroke-linecap="round" opacity=".88"/>')
    if snow and c > 0.45:
        out.append(f'<ellipse cx="{cx:.1f}" cy="{top + 0.6 * c:.1f}" rx="{2.1 * c:.1f}" ry="{1.2 * c:.1f}" fill="#ffffff" opacity=".95"/>')
    return "".join(out)


def mountain_profile(base, peaks, seed, step=18):
    """A soft skyline made of broad Gaussian peaks."""
    points = []
    for x in range(-40, W + 61, step):
        y = base
        for px, height, width in peaks:
            y -= height * math.exp(-((x - px) / width) ** 2)
        y += 3.0 * math.sin(x / 71 + seed) + 1.6 * math.sin(x / 27 + seed * 1.7)
        y += (hash01(int(x), int(seed * 100), 438) - 0.5) * 2.2
        points.append((x, y))
    return points


def broadleaf_tree(x, y, scale, color, seed, snow=False):
    """A round-crowned tree, small enough to read as ridge texture."""
    out = [
        f'<path d="M {x:.1f} {y:.1f} L {x + 1.2 * scale:.1f} {y - 9 * scale:.1f}" stroke="{darken(color, 0.3)}" stroke-width="{max(0.7, 1.5 * scale):.1f}" stroke-linecap="round"/>'
    ]
    for i in range(4):
        cx = x + (hash01(seed, i, 946) - 0.5) * 9 * scale
        cy = y - (10 + hash01(seed, i + 9, 947) * 7) * scale
        rx = (4.2 + hash01(seed, i + 18, 948) * 2.6) * scale
        ry = (3.4 + hash01(seed, i + 27, 949) * 2.2) * scale
        tone = color if i % 2 == 0 else lighten(color, 0.1 + hash01(seed, i, 950) * 0.12)
        out.append(f'<path d="{organic_blob(cx, cy, rx, ry, 4100 + seed * 7 + i, 10, 0.14, 4)}" fill="{tone}" opacity=".94"/>')
    if snow:
        out.append(f'<ellipse cx="{x + 1:.1f}" cy="{y - 17 * scale:.1f}" rx="{3.8 * scale:.1f}" ry="{1.4 * scale:.1f}" fill="#ffffff" opacity=".85"/>')
    return "".join(out)


def ridge_folds(points, color, seed, count=15, reach=(26, 82), width=(1.0, 3.2), opacity=0.12):
    """Brush shadows running down the mountain face from the skyline."""
    out = []
    for i in range(count):
        x = 24 + hash01(i, seed, 951) * (W - 48)
        y0 = ridge_y(points, x)
        length = reach[0] + hash01(i, seed + 1, 952) * (reach[1] - reach[0])
        bow = (hash01(i, seed + 2, 953) - 0.5) * 18
        w = width[0] + hash01(i, seed + 3, 954) * (width[1] - width[0])
        d = f"M {x:.1f} {y0 + 1:.1f} Q {x + bow:.1f} {y0 + length * 0.55:.1f} {x + bow * 0.35:.1f} {y0 + length:.1f}"
        out.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w:.1f}" stroke-linecap="round" opacity="{opacity * (0.55 + hash01(i, seed + 4, 955) * 0.45):.2f}"/>')
    return "".join(out)


def draw_horizon_clouds(season, pal):
    """Low banks of cloud resting behind the first ranges."""
    base = mix_hex(pal["cloud"][1], pal["sky"][3], 0.32)
    light = mix_hex(pal["cloud"][0], pal["sun_glow"], 0.3 if season in ("autumn", "spring") else 0.12)
    shade = mix_hex(pal["cloud"][2], pal["hill_far"], 0.24)
    if season == "winter":
        base = mix_hex(pal["cloud"][1], pal["sky"][2], 0.38)
        light = mix_hex(pal["cloud"][0], pal["sky"][4], 0.2)
        shade = mix_hex(pal["cloud"][2], pal["hill_mid"], 0.3)
    if season == "monsoon":
        base = mix_hex(pal["cloud"][1], pal["hill_far"], 0.3)
        light = mix_hex(pal["cloud"][0], pal["sky"][3], 0.28)
        shade = mix_hex(pal["cloud"][2], "#223a42", 0.24)
    spots = [
        (300, 330, 120, 13, 0.2),
        (662, 306, 168, 15, 0.24),
        (1030, 340, 148, 13, 0.21),
        (1252, 362, 96, 10, 0.16),
        (500, 384, 84, 8, 0.12),
    ]
    out = []
    for i, (cx, cy, rx, ry, op) in enumerate(spots):
        out.append(f'<path d="{organic_blob(cx + 8, cy + 8, rx * 0.85, ry * 0.9, 4400 + i, 13, 0.16, 5)}" fill="{shade}" opacity="{op * 0.6:.2f}"/>')
        out.append(f'<path d="{organic_blob(cx, cy, rx, ry, 4410 + i, 14, 0.14, 5)}" fill="{base}" opacity="{op * 1.7:.2f}"/>')
        out.append(f'<path d="{organic_blob(cx - rx * 0.18, cy - ry * 0.5, rx * 0.56, ry * 0.55, 4420 + i, 12, 0.15, 4)}" fill="{light}" opacity="{op * 1.1:.2f}"/>')
        out.append(f'<path d="{organic_blob(cx + rx * 0.5, cy + ry * 0.2, rx * 0.4, ry * 0.6, 4430 + i, 10, 0.2, 4)}" fill="{base}" opacity="{op * 0.9:.2f}"/>')
        if season == "monsoon":
            # A soft curtain of rain hangs beneath the darkest bank.
            for k in range(3):
                dx = cx - rx * 0.4 + k * rx * 0.4
                out.append(f'<path d="M {dx:.1f} {cy + ry:.1f} q 3 18 0 36" fill="none" stroke="{light}" stroke-width="1" stroke-linecap="round" opacity=".12"/>')
    return "".join(out)


FUJI = {"cx": 930, "peak_y": 202, "base_y": 562, "half": 452}

FUJI_SNOWLINE = {
    "summer": 268,
    "winter": 444,
    "monsoon": 320,
    "autumn": 296,
    "spring": 284,
}


def fuji_profile(season):
    """A broad stratovolcano: a rounded summit and flanks that flare at the base."""
    cx, peak_y, base_y, half = FUJI.values()
    left = []
    for i in range(33):
        u = 1 - i / 32
        v = u ** 0.8
        y = peak_y + (base_y - peak_y) * (1 - math.cos(math.pi * v)) / 2
        x = cx - half * u - 6 * math.sin(u * 4.8 + 0.4) * u
        left.append((x, y))
    right = []
    for i in range(33):
        u = i / 32
        v = u ** 0.8
        y = peak_y + (base_y - peak_y) * (1 - math.cos(math.pi * v)) / 2
        x = cx + half * u * (1.0 + 0.02 * u) + 5 * math.sin(u * 5.2) * u
        right.append((x, y))
    return left + right[1:]


def snow_dip(t):
    """Irregular snowline height at a fraction t across the cone."""
    notches = [
        (0.08, 0.055, 15), (0.26, 0.06, 27), (0.45, 0.065, 18),
        (0.62, 0.055, 32), (0.8, 0.06, 21), (0.93, 0.045, 13),
    ]
    dip = 0.0
    for c, w, depth in notches:
        dip += depth * math.exp(-((t - c) / w) ** 2)
    dip += 4.5 * math.sin(t * 15.0 + 1.1) + 2.2 * math.sin(t * 33.0 + 0.3)
    dip += 8 * (t - 0.5)
    return dip


def draw_fuji(season, pal):
    cx, peak_y, base_y, half = FUJI.values()
    points = fuji_profile(season)
    body = smooth_path(points) + f" L {cx + half + 90:.1f} {base_y + 50:.1f} L {cx - half - 90:.1f} {base_y + 50:.1f} Z"
    rock_tones = {
        "summer": ("#34495e", "#4e657a", "#5e7688"),
        "autumn": ("#5e3230", "#7a4540", "#7a5147"),
        "winter": ("#465b70", "#667d92", "#6f879c"),
        "spring": ("#4c637b", "#6c8095", "#7a8595"),
        "monsoon": ("#334f4d", "#57706c", "#5d746f"),
    }
    rock, top, foot = rock_tones[season]
    blush, blush_op = {
        "summer": ("#e8907a", 0.22),
        "autumn": ("#f09a6c", 0.26),
        "winter": ("#d9a0a8", 0.12),
        "spring": ("#f0a0b0", 0.18),
        "monsoon": ("#c9a090", 0.1),
    }[season]
    base_haze = mix_hex(pal["sky"][-1], "#ffffff", 0.18)
    snow = {
        "summer": "#f7f4e8",
        "winter": "#f2f8fd",
        "monsoon": "#dde7e4",
        "autumn": "#ffead2",
        "spring": "#fff6f7",
    }[season]
    snow_shade = mix_hex(snow, rock, 0.28)
    snow_deep = mix_hex(snow, rock, 0.46)
    snowline = FUJI_SNOWLINE[season]
    edge = []
    for i in range(56):
        t = i / 55
        x = cx - half * 1.12 + half * 2.24 * t
        edge.append((x, snowline + snow_dip(t) + (hash01(i, 3, 7100) - 0.5) * 3))
    cap = smooth_path(edge) + f" L {cx + half * 1.12:.1f} {peak_y - 60:.1f} L {cx - half * 1.12:.1f} {peak_y - 60:.1f} Z"
    grad_id = f"fuji-{season}"
    snow_grad = f"fuji-snow-{season}"
    cap_shade = f"fuji-capshade-{season}"
    shade_grad = f"fuji-shade-{season}"
    blush_grad = f"fuji-blush-{season}"
    base_fade = f"fuji-base-{season}"
    clip_id = f"fuji-clip-{season}"
    cap_clip = f"fuji-capclip-{season}"
    out = [
        f'<defs><linearGradient id="{grad_id}" gradientUnits="userSpaceOnUse" x1="0" y1="{peak_y}" x2="0" y2="{base_y}">'
        f'<stop offset="0" stop-color="{top}"/>'
        f'<stop offset=".62" stop-color="{rock}"/>'
        f'<stop offset="1" stop-color="{foot}"/>'
        '</linearGradient>'
        f'<linearGradient id="{snow_grad}" gradientUnits="userSpaceOnUse" x1="0" y1="{peak_y}" x2="0" y2="{snowline + 70}">'
        f'<stop offset="0" stop-color="{lighten(snow, 0.05 if season == "winter" else 0.22)}"/>'
        f'<stop offset="{0.42 if season == "winter" else 0.5}" stop-color="{snow}"/>'
        f'<stop offset="{0.76 if season == "winter" else 0.82}" stop-color="{mix_hex(snow, snow_shade, 0.55)}"/>'
        f'<stop offset="1" stop-color="{snow_shade}"/>'
        '</linearGradient>'
        f'<linearGradient id="{cap_shade}" gradientUnits="userSpaceOnUse" x1="{cx - 90:.1f}" y1="0" x2="{cx + half:.1f}" y2="0">'
        f'<stop offset="0" stop-color="{mix_hex(rock, "#3a4a5c", 0.35)}" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="{mix_hex(rock, "#3a4a5c", 0.35)}" stop-opacity="{0.1 if season == "winter" else 0.07}"/>'
        f'<stop offset="1" stop-color="{mix_hex(rock, "#3a4a5c", 0.35)}" stop-opacity="{0.32 if season == "winter" else 0.26}"/>'
        '</linearGradient>'
        f'<linearGradient id="{shade_grad}" gradientUnits="userSpaceOnUse" x1="{cx - 30:.1f}" y1="0" x2="{cx + half:.1f}" y2="0">'
        f'<stop offset="0" stop-color="{mix_hex(rock, "#202b36", 0.4)}" stop-opacity="0"/>'
        f'<stop offset=".55" stop-color="{mix_hex(rock, "#202b36", 0.4)}" stop-opacity=".04"/>'
        f'<stop offset="1" stop-color="{mix_hex(rock, "#202b36", 0.4)}" stop-opacity=".32"/>'
        '</linearGradient>'
        f'<linearGradient id="{blush_grad}" gradientUnits="userSpaceOnUse" x1="{cx - half:.1f}" y1="{peak_y - 20:.1f}" x2="{cx + half:.1f}" y2="{base_y:.1f}">'
        f'<stop offset="0" stop-color="{blush}" stop-opacity="0"/>'
        f'<stop offset=".42" stop-color="{blush}" stop-opacity="0"/>'
        f'<stop offset=".76" stop-color="{blush}" stop-opacity="{blush_op * 0.55:.3f}"/>'
        f'<stop offset="1" stop-color="{lighten(blush, 0.18)}" stop-opacity="{blush_op:.3f}"/>'
        '</linearGradient>'
        f'<linearGradient id="{base_fade}" gradientUnits="userSpaceOnUse" x1="0" y1="{base_y - 110:.1f}" x2="0" y2="{base_y + 10:.1f}">'
        f'<stop offset="0" stop-color="{base_haze}" stop-opacity="0"/>'
        f'<stop offset=".62" stop-color="{base_haze}" stop-opacity=".14"/>'
        f'<stop offset="1" stop-color="{base_haze}" stop-opacity=".36"/>'
        '</linearGradient>'
        f'<clipPath id="{clip_id}"><path d="{body}"/></clipPath>'
        f'<clipPath id="{cap_clip}"><path d="{cap}"/></clipPath></defs>',
        f'<path d="{body}" fill="url(#{grad_id})"/>',
        f'<g clip-path="url(#{clip_id})">',
        f'<path d="{cap}" fill="url(#{snow_grad})"/>',
        f'<path d="{smooth_path(edge)}" fill="none" stroke="{mix_hex(snow_deep, rock, 0.22)}" stroke-width="5" stroke-linecap="round" opacity=".18"/>',
        f'<g clip-path="url(#{cap_clip})"><rect x="{cx - 120:.1f}" y="{peak_y - 10:.1f}" width="{half + 130:.1f}" height="{snowline + 100 - peak_y:.1f}" fill="url(#{cap_shade})"/>',
    ]
    # A few pale ribs suggest the rock skeleton under the snow.
    cap_rib = mix_hex(rock, snow_deep, 0.3)
    if season != "winter":
        for i in range(3):
            t = 0.22 + i * 0.2
            x0 = cx - half * 0.34 + half * 0.68 * t
            y0 = peak_y + 20 + hash01(i, 21, 7300) * 24
            length = 34 + hash01(i, 22, 7301) * 50
            x1 = cx + (x0 - cx) * (y0 + length - peak_y) / max(1.0, y0 - peak_y)
            out.append(f'<path d="M {x0:.1f} {y0:.1f} Q {(x0 + x1) / 2 - 4:.1f} {(y0 + length) * 0.5:.1f} {x1:.1f} {y0 + length:.1f}" fill="none" stroke="{cap_rib}" stroke-width="{3.5 + i * 1.6:.1f}" stroke-linecap="round" opacity=".08"/>')
    out.append('</g>')
    # Broad, soft shading rolls across the eastern flank.
    out.append(f'<rect x="{cx - 60:.1f}" y="{peak_y - 10:.1f}" width="{half + 90:.1f}" height="{base_y - peak_y + 40:.1f}" fill="url(#{shade_grad})"/>')
    # Long rock gullies and ridges run from the summit toward the piedmont.
    dark_rib = mix_hex(rock, "#121a22", 0.36)
    for i in range(10):
        t = i / 9
        x = cx - half * 0.78 + half * 1.56 * t
        tf = (x - (cx - half * 0.78)) / max(1.0, half * 1.56)
        y0 = snowline + snow_dip(tf) - 2 + hash01(i, 1, 7109) * 18
        length = 52 + hash01(i, 1, 7110) * 88
        bow = (hash01(i, 2, 7111) - 0.5) * 34
        out.append(f'<path d="M {x:.1f} {y0:.1f} q {bow:.1f} {length * 0.52:.1f} {bow * 0.4:.1f} {length:.1f}" fill="none" stroke="{dark_rib}" stroke-width="{1 + hash01(i, 3, 7112) * 1.8:.1f}" stroke-linecap="round" opacity="{0.1 + hash01(i, 4, 7113) * 0.1:.2f}"/>')
    # Broad shadow bands give the cone its weathered, painterly volume.
    band_count = 0 if season == "winter" else 7
    band_alpha = 0.05
    for i in range(band_count):
        t = 0.1 + i * (0.8 / max(1, band_count - 1))
        x = cx - half * 0.7 + half * 1.4 * t
        y0 = peak_y + 44 + hash01(i, 9, 7130) * 70
        length = 100 + hash01(i, 10, 7131) * 170
        bend = (hash01(i, 11, 7132) - 0.5) * 38
        out.append(f'<path d="M {x:.1f} {y0:.1f} Q {x + bend:.1f} {y0 + length * 0.55:.1f} {x + bend * 0.5:.1f} {y0 + length:.1f}" fill="none" stroke="{dark_rib}" stroke-width="{8 + hash01(i, 12, 7133) * 12:.1f}" stroke-linecap="round" opacity="{band_alpha + hash01(i, 13, 7134) * band_alpha:.3f}"/>')
    # Horizontal strata and old lava shelves wrap the lower cone.
    for i in range(7):
        y = snowline + 48 + i * 25
        span = half * (0.26 + i * 0.08)
        d = f"M {cx - span:.1f} {y + 5:.1f} Q {cx:.1f} {y + 11:.1f} {cx + span:.1f} {y - 5:.1f}"
        out.append(f'<path d="{d}" fill="none" stroke="{dark_rib}" stroke-width="{1.1 + (i % 3) * 0.5:.1f}" stroke-linecap="round" opacity="{0.07 + (i % 2) * 0.035:.3f}"/>')
    # Snow spills down a handful of broad gullies and fades into the rock.
    if season != "winter":
        for i in range(5):
            t = 0.12 + i * 0.185 + (hash01(i, 30, 7310) - 0.5) * 0.02
            x0 = cx - half * 1.0 + half * 2.0 * t
            y0 = snowline + snow_dip(t) - 4
            length = 20 + hash01(i, 5, 7120) * 34
            if t > 0.55:
                length *= 1.25
            wid = 5.4 + hash01(i, 6, 7121) * 5.4
            left = []
            right = []
            for k in range(4):
                f = k / 3
                y = y0 + length * f
                xc = cx + (x0 - cx) * (y - peak_y) / max(1.0, y0 - peak_y)
                w = wid * (1 - 0.62 * f)
                left.append((xc - w + (hash01(i * 7 + k, 7, 7122) - 0.5) * 1.4, y))
                right.append((xc + w + (hash01(i * 7 + k, 8, 7123) - 0.5) * 1.4, y))
            tip = (cx + (x0 - cx) * (y0 + length - peak_y) / max(1.0, y0 - peak_y), y0 + length + 2)
            d = smooth_path(left + [tip] + list(reversed(right)), closed=True)
            out.append(f'<path d="{d}" fill="{snow}" opacity="{0.28 + hash01(i, 9, 7124) * 0.2:.2f}"/>')
    # A few small snowfields linger below the cap in shaded hollows.
    if season != "winter":
        for i in range(3):
            t = 0.2 + i * 0.22
            x = cx - half * 0.45 + half * t
            y = snowline + 30 + hash01(i, 14, 7140) * 26
            w = 7 + hash01(i, 15, 7141) * 10
            h = 2.4 + hash01(i, 16, 7142) * 2.4
            out.append(f'<path d="{organic_blob(x, y, w, h, 7150 + i, 10, 0.16, 4)}" fill="{snow}" opacity="{0.16 + hash01(i, 17, 7143) * 0.14:.2f}"/>')
    # Wind-carved folds keep the white cap from reading as one flat sheet.
    for i in range(5):
        t = 0.16 + i * 0.17
        x0 = cx - half * 0.52 + half * 1.04 * t
        y0 = peak_y + 14 + hash01(i, 41, 7350) * 16
        length = (snowline - peak_y) * (0.42 + hash01(i, 42, 7351) * 0.28)
        y1 = y0 + length
        x1 = cx + (x0 - cx) * (y1 - peak_y) / max(1.0, y0 - peak_y)
        shade = mix_hex(snow_shade, rock, 0.12)
        fold_op = (0.16 if season == "winter" else 0.10) + hash01(i, 44, 7353) * (0.09 if season == "winter" else 0.06)
        out.append(f'<path d="M {x0:.1f} {y0:.1f} Q {(x0 + x1) / 2 + 8:.1f} {(y0 + y1) / 2:.1f} {x1:.1f} {y1:.1f}" fill="none" stroke="{shade}" stroke-width="{2.6 + hash01(i, 43, 7352) * 2.2:.1f}" stroke-linecap="round" opacity="{fold_op:.2f}"/>')
        out.append(f'<path d="M {x0 - 3:.1f} {y0 + 2:.1f} Q {(x0 + x1) / 2 + 4:.1f} {(y0 + y1) / 2 - 2:.1f} {x1 - 4:.1f} {y1 - 3:.1f}" fill="none" stroke="{lighten(snow, 0.12)}" stroke-width="{1.4 + hash01(i, 45, 7354) * 1.4:.1f}" stroke-linecap="round" opacity="{0.16 + hash01(i, 46, 7355) * 0.08:.2f}"/>')
    if season == "winter":
        # Wind-combed snow grain and long blue shadows give the white cap
        # a surface instead of a flat paper cut-out.
        cap_shadow = mix_hex(snow_shade, "#7f9bb2", 0.38)
        for i in range(42):
            y = peak_y + 20 + hash01(i, 51, 7400) * (snowline - peak_y - 34)
            frac = (y - peak_y) / max(1.0, snowline - peak_y)
            span = half * frac
            x = cx + (hash01(i, 52, 7401) - 0.5) * span * 1.55
            length = 8 + hash01(i, 53, 7402) * 20
            lean = (cx - x) * 0.018
            tone = "#ffffff" if i % 4 == 0 else cap_shadow
            op = (0.20 if i % 4 == 0 else 0.13) + hash01(i, 54, 7403) * 0.11
            out.append(f'<path d="M {x:.1f} {y:.1f} Q {x + lean:.1f} {y + length * 0.52:.1f} {x + lean * 1.7:.1f} {y + length:.1f}" fill="none" stroke="{tone}" stroke-width="{1.3 + hash01(i, 55, 7404) * 2.0:.1f}" stroke-linecap="round" opacity="{op:.2f}"/>')
        out.append(f'<path d="{organic_blob(cx + half * 0.30, snowline - 52, half * 0.30, 42, 7420, 14, 0.18, 5)}" fill="{cap_shadow}" opacity=".26"/>')
        out.append(f'<path d="{organic_blob(cx + half * 0.12, snowline - 86, half * 0.22, 26, 7421, 12, 0.16, 4)}" fill="{cap_shadow}" opacity=".18"/>')
    # A shallow crater lip and a soft shadow inside the summit.
    out.append(f'<ellipse cx="{cx + 1:.1f}" cy="{peak_y + 3:.1f}" rx="27" ry="5" fill="{snow_shade}" opacity=".5"/>')
    out.append(f'<ellipse cx="{cx + 1:.1f}" cy="{peak_y + 1:.1f}" rx="18" ry="2.8" fill="{mix_hex(snow, snow_deep, 0.45)}" opacity=".55"/>')
    out.append(f'<path d="M {cx - 30:.1f} {peak_y - 1:.1f} Q {cx:.1f} {peak_y - 8:.1f} {cx + 32:.1f} {peak_y - 1:.1f}" fill="none" stroke="{lighten(snow, 0.25)}" stroke-width="2.4" stroke-linecap="round" opacity=".8"/>')
    out.append('</g>')
    # Dawn colour blooms across the sunward face, warmest at the summit.
    out.append(f'<g clip-path="url(#{clip_id})">')
    out.append(f'<rect x="{cx - half - 20:.1f}" y="{peak_y - 30:.1f}" width="{half * 2 + 40:.1f}" height="{base_y - peak_y + 60:.1f}" fill="url(#{blush_grad})"/>')
    out.append(f'<rect x="{cx - half - 20:.1f}" y="{base_y - 110:.1f}" width="{half * 2 + 40:.1f}" height="140" fill="url(#{base_fade})"/>')
    out.append('</g>')
    # A warm rim catches the sun along the summit and western shoulder.
    warm = mix_hex(pal["sun_glow"], "#ffffff", 0.3)
    rim_pts = [p for p in points if p[1] < snowline + 6]
    rim_op = {"summer": 0.62, "autumn": 0.68, "winter": 0.4, "spring": 0.54, "monsoon": 0.34}[season]
    if len(rim_pts) > 2:
        out.append(f'<path d="{smooth_path(rim_pts)}" fill="none" stroke="{warm}" stroke-width="2" stroke-linecap="round" opacity="{rim_op:.2f}"/>')
    left_rim = [p for p in points if p[0] <= cx and p[1] <= snowline + 30]
    if len(left_rim) > 2:
        out.append(f'<path d="{smooth_path(left_rim)}" fill="none" stroke="{mix_hex(warm, "#ffffff", 0.35)}" stroke-width="2.4" stroke-linecap="round" opacity=".42"/>')
    # Thin cloud banners cross the waist of the cone, a classic painted
    # mountain device that gives Fuji scale and pushes it into the air.
    waist_light = mix_hex(pal["cloud"][0], pal["sky"][3], 0.35)
    out.append(_cloud_ribbon(cx - 360, 330, 470, 6.5, 3, 5.2, 7600, waist_light, 0.16))
    out.append(_cloud_ribbon(cx - 110, 352, 410, 5.0, -2, 6.1, 7610, waist_light, 0.12))
    out.append(_cloud_ribbon(cx + 90, 312, 320, 4.2, 2, 4.4, 7620, "#ffffff", 0.10))
    if season == "winter":
        # A cold summit rim separates the white peak from the white sun.
        summit_rim = [p for p in points if p[1] <= peak_y + 150]
        if len(summit_rim) > 2:
            out.append(f'<path d="{smooth_path(summit_rim)}" fill="none" stroke="{mix_hex("#cfe0ee", "#7f9bb2", 0.32)}" stroke-width="2.2" stroke-linecap="round" opacity=".55"/>')
        # Deeper blue folds on the visible eastern face.
        cap_shadow = mix_hex(snow_shade, "#7f9bb2", 0.38)
        out.append(f'<path d="{organic_blob(cx + half * 0.20, peak_y + 82, half * 0.24, 32, 7430, 14, 0.16, 5)}" fill="{cap_shadow}" opacity=".16"/>')
        out.append(f'<path d="{organic_blob(cx + half * 0.34, peak_y + 142, half * 0.22, 38, 7431, 14, 0.16, 5)}" fill="{cap_shadow}" opacity=".14"/>')
        for i in range(4):
            x0 = cx + (hash01(i, 61, 7440) - 0.5) * half * 0.42
            y0 = peak_y + 14 + hash01(i, 62, 7441) * 26
            length = 66 + hash01(i, 63, 7442) * 96
            x1 = cx + (x0 - cx) * (y0 + length - peak_y) / max(1.0, y0 - peak_y)
            out.append(f'<path d="M {x0:.1f} {y0:.1f} Q {(x0 + x1) / 2 + 8:.1f} {(y0 + length) * 0.52:.1f} {x1:.1f} {y0 + length:.1f}" fill="none" stroke="{cap_shadow}" stroke-width="{4.0 + i * 1.4:.1f}" stroke-linecap="round" opacity=".12"/>')
    # A torn banner of snow streams from the winter summit into the sky.
    if season == "winter":
        plume_col = mix_hex("#ffffff", pal["sky"][-1], 0.2)
        out.append(_cloud_ribbon(cx + 16, peak_y + 17, 196, 10, 7, 1.6, 7500, plume_col, 0.42))
        out.append(_cloud_ribbon(cx + 34, peak_y + 25, 156, 4.6, 4, 2.4, 7510, "#ffffff", 0.34))
        out.append(_cloud_ribbon(cx + 92, peak_y + 37, 108, 2.6, 2, 3.1, 7520, plume_col, 0.22))
    return "".join(out)


def draw_cloud_sea(season, pal):
    """A low sea of morning cloud pools against Fuji's foot."""
    if season == "winter":
        light, mid, shade = "#f6fbff", "#dce9f3", "#b3c8d8"
    elif season == "monsoon":
        light, mid, shade = "#eef4f2", "#c9d6d5", "#93a6a7"
    elif season == "autumn":
        light, mid, shade = "#fff6e4", "#f3ddbf", "#cbaa88"
    elif season == "spring":
        light, mid, shade = "#fffafd", "#f7e4ec", "#d8bccb"
    else:
        light, mid, shade = "#ffffff", "#eef8fb", "#c3dbe4"
    out = [f'<g opacity="{0.72 if season not in ("monsoon", "winter") else 0.62}">']
    # The far bank of vapour is barely more than tinted air.
    for i in range(9):
        x = 540 + i * 82 + (hash01(i, 1, 7210) - 0.5) * 44
        y = 380 + (hash01(i, 2, 7211) - 0.5) * 12
        w = 120 + hash01(i, 3, 7212) * 70
        out.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{w / 2:.1f}" ry="{9 + hash01(i, 4, 7213) * 7:.1f}" fill="{mid}" opacity=".34"/>')
    # Rounded puffs gather a little lower and catch the light on top.
    for i in range(14):
        x = 560 + hash01(i, 5, 7220) * 700
        y = 401 + hash01(i, 6, 7221) * 18
        w = 72 + hash01(i, 7, 7222) * 86
        h = 8 + hash01(i, 8, 7223) * 8
        out.append(f'<ellipse cx="{x:.1f}" cy="{y + h * 0.5:.1f}" rx="{w / 2:.1f}" ry="{h * 0.5:.1f}" fill="{shade}" opacity=".22"/>')
        out.append(f'<ellipse cx="{x - 2:.1f}" cy="{y:.1f}" rx="{w / 2:.1f}" ry="{h:.1f}" fill="{mid}" opacity=".52"/>')
        out.append(f'<ellipse cx="{x - w * 0.08:.1f}" cy="{y - h * 0.34:.1f}" rx="{w * 0.38:.1f}" ry="{h * 0.48:.1f}" fill="{light}" opacity=".62"/>')
    # A few ragged banners peel away toward the valley.
    for i, (x, y, w, thick, tilt, op) in enumerate([
        (150, 412, 420, 8, -2, 0.14),
        (760, 424, 520, 6, 3, 0.1),
        (520, 434, 380, 5, -3, 0.08),
    ]):
        out.append(_cloud_ribbon(x, y, w, thick, tilt, 2.4 + i, 7250 + i, light, op))
    out.append('</g>')
    return "".join(out)


def draw_golden_light(season, pal):
    """Shafts of low sun spill between the ranges and warm the valley air."""
    sx, sy, _ = SUN_POS[season]
    if season == "monsoon":
        warm, strength = mix_hex(pal["sun_glow"], "#cfe4de", 0.55), 0.05
    elif season == "winter":
        warm, strength = "#ffe3d2", 0.08
    elif season == "autumn":
        warm, strength = "#ffc978", 0.2
    elif season == "spring":
        warm, strength = "#ffe2bd", 0.13
    else:
        warm, strength = "#ffe7a6", 0.15
    beams = [
        (sx - 26, sy + 16, 640, 630, 34, 150, 1.0, 0.22),
        (sx + 10, sy + 22, 986, 660, 24, 112, 0.72, 0.3),
        (sx + 38, sy + 26, 1290, 610, 18, 84, 0.5, 0.34),
    ]
    soft = f"golden-soft-{season}"
    out = [
        f'<defs><filter id="{soft}" x="-25%" y="-25%" width="150%" height="150%">'
        '<feGaussianBlur stdDeviation="7"/></filter></defs>'
    ]
    for i, (x0, y0, x1, y1, w0, w1, k, peak) in enumerate(beams):
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy)
        nx, ny = -dy / length, dx / length
        d = (f"M {x0 - nx * w0:.1f} {y0 - ny * w0:.1f} "
             f"L {x0 + nx * w0:.1f} {y0 + ny * w0:.1f} "
             f"L {x1 + nx * w1:.1f} {y1 + ny * w1:.1f} "
             f"L {x1 - nx * w1:.1f} {y1 - ny * w1:.1f} Z")
        gid = f"golden-beam-{season}-{i}"
        op = strength * k
        out.append(
            f'<defs><linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}">'
            f'<stop offset="0" stop-color="{warm}" stop-opacity="0"/>'
            f'<stop offset="{peak:.2f}" stop-color="{warm}" stop-opacity="{op:.3f}"/>'
            f'<stop offset=".7" stop-color="{warm}" stop-opacity="{op * 0.55:.3f}"/>'
            f'<stop offset="1" stop-color="{warm}" stop-opacity="0"/>'
            '</linearGradient></defs>'
            f'<path d="{d}" fill="url(#{gid})" filter="url(#{soft})"/>'
        )
    # A warm bloom settles where the shafts meet the far valley floor.
    out.append(soft_wash(season, "golden-floor", 490, 640,
                         mix_hex(warm, pal["hill_near"], 0.28),
                         0.04 + strength * 0.55))
    return "".join(out)


def draw_ridges(season, pal):
    back = ridge_points(420, 52, 2.2, 3)
    far = ridge_points(455, 46, 0.9, 7)
    mid = ridge_points(505, 38, 1.5, 11)
    near = ridge_points(548, 28, 0.4, 17)
    back_color = mix_hex(pal["hill_far"], pal["sky"][-1], 0.56)
    # Two ranges of high country sit behind the old ridge line. Their peaks
    # are broad and asymmetric, the way a hazy skyline reads at distance.
    high_far = mountain_profile(452, [
        (120, 72, 150), (360, 102, 128), (590, 58, 108),
        (820, 92, 150), (1090, 66, 120), (1310, 88, 156),
    ], 4.1)
    high_near = mountain_profile(470, [
        (220, 82, 108), (510, 120, 94), (720, 54, 115),
        (940, 98, 112), (1190, 72, 95), (1390, 96, 128),
    ], 8.7)
    far_peak_color = mix_hex(pal["hill_far"], pal["sky"][-1], 0.56)
    near_peak_color = mix_hex(pal["hill_far"], pal["sky"][-1], 0.33)
    layers = [
        ("high-far", high_far, far_peak_color, 660, mix_hex(pal["hill_far_rim"], pal["sky"][-1], 0.38), 0.26),
        ("high-near", high_near, near_peak_color, 660, mix_hex(pal["hill_far_rim"], pal["sky"][-1], 0.2), 0.38),
        ("back", back, back_color, 660, pal["hill_far_rim"], 0.24),
        ("far", far, pal["hill_far"], 680, pal["hill_far_rim"], 0.48),
        ("mid", mid, pal["hill_mid"], 700, pal["hill_mid_rim"], 0.55),
        ("near", near, pal["hill_near"], 720, pal["hill_near_rim"], 0.55),
    ]
    out = []
    for name, points, color, bottom, rim, rim_opacity in layers:
        if name == "back":
            out.append(draw_fuji(season, pal))
        top_y = min(y for _, y in points)
        gradient_id = f"ridge-{season}-{name}"
        out.append(
            f'<defs><linearGradient id="{gradient_id}" gradientUnits="userSpaceOnUse" x1="0" y1="{top_y - 10:.1f}" x2="0" y2="{bottom}">'
            f'<stop offset="0" stop-color="{mix_hex(color, rim, 0.38)}"/>'
            f'<stop offset=".38" stop-color="{color}"/>'
            f'<stop offset="1" stop-color="{darken(color, 0.16)}"/>'
            '</linearGradient></defs>'
        )
        d = smooth_path(points)
        d += f" L {W + 60} {bottom} L -60 {bottom} Z"
        out.append(f'<path d="{d}" fill="url(#{gradient_id})"/>')
        rim_path = smooth_path(points)
        out.append(f'<path d="{rim_path}" fill="none" stroke="{rim}" stroke-width="22" opacity="{rim_opacity * 0.16:.2f}"/>')
        out.append(f'<path d="{rim_path}" fill="none" stroke="{rim}" stroke-width="7" opacity="{rim_opacity * 0.5:.2f}"/>')
        out.append(f'<path d="{rim_path}" fill="none" stroke="{mix_hex(rim, "#ffffff", 0.24)}" stroke-width="2" opacity="{rim_opacity * 0.7:.2f}"/>')
        if name in ("high-far", "high-near"):
            out.append(ridge_folds(points, darken(color, 0.22), 200 + len(name), 28, (62, 158), (2.0, 5.6), 0.34))
            forest_color = mix_hex(pal["pine"], color, 0.58)
            for i in range(46):
                x = 6 + hash01(i, 41, 961) * (W - 20)
                y = ridge_y(points, x) - 5
                out.append(pine(x, y - 9, 0.17 + hash01(i, 42, 962) * 0.1, forest_color, seed=2400 + i))
            for i in range(28):
                x = 14 + hash01(i, 43, 963) * (W - 28)
                y = ridge_y(points, x) - 4
                out.append(broadleaf_tree(x, y - 8, 0.2 + hash01(i, 44, 964) * 0.1, forest_color, 2500 + i))
            if name in ("high-far", "high-near"):
                # Snow and pale rock linger in the folds just below the crowns.
                ordered = sorted(points, key=lambda p: p[1])
                chosen = []
                for x, y in ordered:
                    if all(abs(x - cx) > 118 for cx, _ in chosen):
                        chosen.append((x, y))
                    if len(chosen) == (3 if name == "high-far" else 4):
                        break
                for i, (px, py) in enumerate(chosen):
                    w = 30 + hash01(i, 45, 965) * 22
                    snow = mix_hex("#f8f5ec", pal["sky"][-1], 0.14 if name == "high-far" else 0.04)
                    d = (f"M {px - w * 0.52:.1f} {py + 21:.1f} "
                         f"Q {px - w * 0.3:.1f} {py + 8:.1f} {px - w * 0.06:.1f} {py + 11:.1f} "
                         f"Q {px + w * 0.2:.1f} {py + 9:.1f} {px + w * 0.5:.1f} {py + 19:.1f} "
                         f"Q {px + w * 0.28:.1f} {py + 25:.1f} {px + w * 0.05:.1f} {py + 23:.1f} "
                         f"Q {px - w * 0.2:.1f} {py + 28:.1f} {px - w * 0.52:.1f} {py + 21:.1f} Z")
                    out.append(f'<path d="{d}" fill="{snow}" opacity="{0.2 if name == "high-far" else 0.38}"/>')
                    # Snow fingers run down the gullies, and dark rock shows through.
                    for k in range(3):
                        fx = px - w * 0.26 + k * w * 0.26
                        fl = 12 + hash01(i * 3 + k, 46, 966) * 18
                        out.append(f'<path d="M {fx:.1f} {py + 21:.1f} Q {fx - 2:.1f} {py + 21 + fl * 0.55:.1f} {fx - 0.5:.1f} {py + 21 + fl:.1f}" fill="none" stroke="{snow}" stroke-width="{1.5 + k * 0.5:.1f}" stroke-linecap="round" opacity="{0.14 if name == "high-far" else 0.28}"/>')
                    out.append(f'<path d="M {px - w * 0.4:.1f} {py + 25:.1f} Q {px:.1f} {py + 32:.1f} {px + w * 0.44:.1f} {py + 24:.1f}" fill="none" stroke="{darken(color, 0.3)}" stroke-width="1.4" stroke-linecap="round" opacity=".16"/>')
                    out.append(f'<path d="M {px - w * 0.16:.1f} {py + 26:.1f} Q {px - w * 0.1:.1f} {py + 35:.1f} {px - w * 0.14:.1f} {py + 44:.1f}" fill="none" stroke="{darken(color, 0.24)}" stroke-width="1.4" stroke-linecap="round" opacity=".26"/>')
        elif name in ("back", "far", "mid", "near"):
            out.append(ridge_folds(points, darken(color, 0.18), 300 + len(name), 18, (26, 76), (1.0, 2.8), 0.16))
        if name == "back":
            out.append(draw_cloud_sea(season, pal))
    # Valley haze separates the four planes without touching the foreground.
    out.append(soft_wash(season, "valley-far", 500, 565, mix_hex(pal["sky"][-1], pal["hill_far"], 0.34), 0.11))
    out.append(soft_wash(season, "valley-near", 548, 610, mix_hex(pal["sky"][-1], pal["hill_near"], 0.2), 0.08))
    # Four tree lines, each softer and smaller as they recede into the haze.
    for i in range(38):
        x = 10 + hash01(i, 31, 457) * (W - 60)
        y = ridge_y(back, x) - 8
        out.append(pine(x, y - 18, 0.32 + hash01(i, 32, 458) * 0.16, mix_hex(pal["pine"], pal["hill_far"], 0.66), seed=1000 + i))
    # A denser wooded belt gathers at Fuji's foot and breaks the ridge line.
    foot_color = mix_hex(pal["pine"], pal["hill_far"], 0.56)
    foot_light = mix_hex(foot_color, pal["grass_dark"], 0.35)
    for i in range(30):
        x = 620 + hash01(i, 61, 7150) * 620
        y = ridge_y(back, x) - 8
        scale = 0.33 + hash01(i, 62, 7151) * 0.22
        color = foot_color if i % 3 else foot_light
        out.append(pine(x, y - 20, scale, color, snow=(season == "winter"), seed=2800 + i))
    for i in range(20):
        x = 650 + hash01(i, 63, 7152) * 570
        y = ridge_y(back, x) - 6
        out.append(broadleaf_tree(x, y - 14, 0.3 + hash01(i, 64, 7153) * 0.18, foot_light, 2900 + i, snow=(season == "winter")))
    for i in range(34):
        x = 14 + hash01(i, 33, 459) * (W - 68)
        y = ridge_y(far, x) - 8
        out.append(pine(x, y - 20, 0.42 + hash01(i, 34, 460) * 0.2, mix_hex(pal["pine"], pal["hill_far"], 0.38), seed=1100 + i))
    for i in range(28):
        x = 12 + hash01(i, 1, 451) * (W - 60)
        y = ridge_y(mid, x) - 10
        out.append(pine(x, y - 22, 0.55 + hash01(i, 2, 452) * 0.25, mix_hex(pal["pine"], pal["hill_mid"], 0.38), snow=(season == "winter"), seed=1200 + i))
    for i in range(24):
        x = 22 + hash01(i, 3, 453) * (W - 80)
        y = ridge_y(near, x) - 10
        out.append(pine(x, y - 22, 0.7 + hash01(i, 4, 454) * 0.35, pal["pine"], snow=(season == "winter"), seed=1300 + i))
    # Rounded broadleaf trees break up the conifer rhythm. They are tiny at
    # this distance, but the mixed silhouette is what makes the hills read.
    for i in range(20):
        x = 30 + hash01(i, 4, 455) * (W - 70)
        y = ridge_y(back, x) - 4
        out.append(broadleaf_tree(x, y - 12, 0.24 + hash01(i, 5, 456) * 0.12, mix_hex(pal["pine"], pal["hill_far"], 0.55), 1500 + i))
    for i in range(18):
        x = 24 + hash01(i, 6, 457) * (W - 60)
        y = ridge_y(far, x) - 5
        out.append(broadleaf_tree(x, y - 14, 0.3 + hash01(i, 7, 458) * 0.14, mix_hex(pal["pine"], pal["hill_far"], 0.35), 1600 + i))
    for i in range(15):
        x = 36 + hash01(i, 8, 459) * (W - 72)
        y = ridge_y(mid, x) - 6
        out.append(broadleaf_tree(x, y - 16, 0.38 + hash01(i, 9, 460) * 0.16, mix_hex(pal["pine"], pal["hill_mid"], 0.3), 1700 + i, snow=(season == "winter")))
    for i in range(12):
        x = 44 + hash01(i, 10, 461) * (W - 88)
        y = ridge_y(near, x) - 7
        out.append(broadleaf_tree(x, y - 18, 0.46 + hash01(i, 11, 462) * 0.2, pal["pine"], 1800 + i, snow=(season == "winter")))
    if season == "winter":
        for ridge in (far, mid, near):
            for i in range(1, len(ridge) - 1):
                x, y = ridge[i]
                peak = y < ridge[i - 1][1] - 1.5 and y < ridge[i + 1][1] - 1.5
                if peak and hash01(round(x), round(y), 456) > 0.2:
                    cap = smooth_path([ridge[i - 1], ridge[i], ridge[i + 1]])
                    out.append(f'<path d="{cap}" fill="none" stroke="#f4faff" stroke-width="9" stroke-linecap="round" opacity=".88"/>')
                    out.append(f'<path d="{cap}" fill="none" stroke="#dcebf8" stroke-width="4" stroke-linecap="round" opacity=".55" transform="translate(0,5)"/>')
                elif hash01(round(x), round(y), 455) > 0.86:
                    out.append(f'<ellipse cx="{x:.1f}" cy="{y - 2:.1f}" rx="13" ry="4" fill="#f4faff" opacity=".65"/>')
        out.append(soft_wash(season, "winter-air", 410, 500, "#dcebf8", 0.12))
    if season == "monsoon":
        out.append(soft_wash(season, "monsoon-haze", 470, 580, "#d8ece4", 0.1))
    if season == "spring":
        for i in range(11):
            x = 70 + hash01(i, 5, 456) * (W - 180)
            y = ridge_y(mid, x) - 12
            for dx, dy in [(-6, 0), (1, -5), (7, 1), (0, 6), (-9, 4)]:
                out.append(f'<circle cx="{x + dx:.1f}" cy="{y + dy:.1f}" r="{2.5 + (i % 3)}" fill="{pal["canopy"][3]}" opacity=".62"/>')
    # Long, loose veils of mist catch between the high peaks. They are drawn
    # last so the ranges recede through them instead of sitting flat.
    mist = mix_hex(pal["sky"][-1], "#ffffff", 0.45)
    for i, (x, y, w, thickness, tilt, op) in enumerate([
        (120, 356, 560, 7.0, -4, 0.18),
        (560, 372, 780, 5.4, -3, 0.12),
        (620, 398, 740, 6.0, 3, 0.15),
        (690, 416, 620, 4.4, 2, 0.1),
        (210, 438, 520, 5.0, -2, 0.13),
        (760, 468, 640, 4.6, 4, 0.11),
    ]):
        out.append(_cloud_ribbon(x, y, w, thickness, tilt, 1.2 + i, 970 + i, mist, op))
    out.append(soft_wash(season, "peak-glow", 320, 470, mix_hex(pal["sun_glow"], pal["sky"][-1], 0.4), 0.06))
    out.append(draw_golden_light(season, pal))
    return "".join(out)


LAND_TOP = [
    (x, 578 + 13 * math.sin(x / 122 + 0.4) + 7 * math.sin(x / 41 + 1.7))
    for x in range(-20, W + 41, 20)
]


def land_path():
    d = smooth_path(LAND_TOP)
    d += f" L {W + 40} {H} L -40 {H} Z"
    return d

POND_KEYS = [
    (608, 566, 714),
    (640, 488, 776),
    (680, 433, 903),
    (704, 414, 990),
    (720, 418, 1044),
    (744, 451, 1108),
    (776, 543, 1165),
    (800, 660, 1181),
]
POND_STEP = 6


def pond_edges(y):
    for (y0, a0, b0), (y1, a1, b1) in zip(POND_KEYS, POND_KEYS[1:]):
        if y0 <= y <= y1:
            t = (y - y0) / (y1 - y0)
            t = t * t * (3 - 2 * t)
            a = a0 + (a1 - a0) * t + math.sin(y / 41) * 4
            b = b0 + (b1 - b0) * t + math.sin(y / 53 + 1.3) * 3
            return round(a / 2) * 2, round(b / 2) * 2
    return POND_KEYS[-1][1], POND_KEYS[-1][2]


POND_ROWS = [(y, *pond_edges(y)) for y in range(608, 801, POND_STEP)]


def in_pond(x, y):
    for py, x1, x2 in POND_ROWS:
        if py - 5 <= y < py + 10 and x1 - 10 <= x <= x2 + 10:
            return True
    return False


def draw_meadow_drifts(season, pal):
    """Broad, low-contrast light pools and the tree's shadow."""
    if season == "winter":
        light = "#ffffff"
        shade = "#9db8c9"
    else:
        light = pal["grass_light"]
        shade = darken(pal["grass_dark"], 0.12)
    drifts = [
        (282, 610, 250, 36, light, 0.07),
        (760, 604, 250, 32, light, 0.06),
        (1168, 612, 230, 38, light, 0.08),
        (1266, 706, 170, 44, light, 0.06),
        (72, 666, 220, 48, shade, 0.06),
        (600, 690, 230, 48, shade, 0.05),
        (1010, 666, 190, 50, shade, 0.06),
        (1288, 756, 150, 34, shade, 0.05),
    ]
    out = []
    for cx, cy, rx, ry, color, opacity in drifts:
        out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{color}" opacity="{opacity}"/>')
    # The crown casts a long, soft pool of shade onto the bank.
    shadow = "#7d98a8" if season == "winter" else darken(pal["grass"], 0.3)
    out.append(f'<ellipse cx="305" cy="622" rx="245" ry="38" fill="{shadow}" opacity=".09"/>')
    out.append(f'<ellipse cx="390" cy="646" rx="140" ry="22" fill="{shadow}" opacity=".05"/>')
    return "".join(out)


def flower_cluster(cx, cy, pal, colors, count, seed):
    out = []
    for i in range(count):
        x = cx + (hash01(i, seed, 661) - 0.5) * 58
        y = cy + (hash01(i, seed + 1, 662) - 0.5) * 26
        out.append(flower(x, y, pal, colors[i % len(colors)], 6 + (i % 2) * 2))
    return "".join(out)


def draw_path(season, pal):
    """A worn trail from the lower-right corner down to the pond bank."""
    if season == "winter":
        base = "#dfeaf2"
        light = "#f4faff"
        dark = "#bfd3e2"
        edge = "#9fb8c9"
    else:
        base = mix_hex(pal["soil"], pal["shore"], 0.46)
        light = lighten(base, 0.14)
        dark = darken(base, 0.2)
        edge = mix_hex(base, pal["grass_dark"], 0.55)
    keys = [(800, 1244, 24), (760, 1204, 22), (732, 1168, 20),
            (712, 1130, 18), (692, 1084, 17), (676, 1036, 15), (660, 992, 12)]
    left = []
    right = []
    centers = []
    for y in range(652, 810, 6):
        for (y0, c0, w0), (y1, c1, w1) in zip(keys, keys[1:]):
            if y0 >= y >= y1:
                t = (y0 - y) / (y0 - y1)
                t = t * t * (3 - 2 * t)
                cx = c0 + (c1 - c0) * t + math.sin(y / 34) * 4.5
                half = w0 + (w1 - w0) * t
                break
        else:
            continue
        half *= 1.02 + 0.14 * math.sin(y / 21)
        half += (hash01(y, 1, 671) - 0.5) * 3.5 + 2
        left.append((cx - half, y))
        right.append((cx + half, y))
        centers.append((cx, y))
    ribbon = smooth_path(left + list(reversed(right)), closed=True)
    out = [
        f'<path d="{ribbon}" fill="{edge}" opacity=".8"/>',
        f'<path d="{smooth_path([ (x, y - 1) for x, y in (left + list(reversed(right))) ])}" fill="{base}"/>',
    ]
    # The crown of the trail catches more light than the rutted edges.
    out.append(f'<path d="{smooth_path(centers)}" fill="none" stroke="{light}" stroke-width="9" stroke-linecap="round" opacity=".24"/>')
    out.append(f'<path d="{smooth_path([(x, y + 2) for x, y in centers])}" fill="none" stroke="{dark}" stroke-width="2" stroke-linecap="round" opacity=".2"/>')
    # Packed earth, pebbles, and grass worrying the edges.
    for i in range(54):
        y = 666 + hash01(i, 2, 672) * 132
        for (y0, c0, w0), (y1, c1, w1) in zip(keys, keys[1:]):
            if y0 >= y >= y1:
                t = (y0 - y) / (y0 - y1)
                cx = c0 + (c1 - c0) * t
                half = (w0 + (w1 - w0) * t) * 0.9
                break
        else:
            continue
        x = cx + (hash01(i, 3, 673) - 0.5) * half * 1.5
        w = 3 + hash01(i, 4, 674) * 12
        color = light if i % 3 else dark
        d = f"M {x - w / 2:.1f} {y:.1f} Q {x:.1f} {y - 1.6 - hash01(i, 5, 675) * 2:.1f} {x + w / 2:.1f} {y:.1f}"
        out.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{1 + hash01(i, 6, 676) * 1.6:.1f}" stroke-linecap="round" opacity="{0.18 + hash01(i, 7, 677) * 0.2:.2f}"/>')
        if i % 5 == 0:
            out.append(f'<ellipse cx="{x:.1f}" cy="{y + 2:.1f}" rx="{2.4 + hash01(i, 8, 678) * 2.2:.1f}" ry="{1.1 + hash01(i, 9, 679) * 1.1:.1f}" fill="{dark}" opacity=".32"/>')
    for i in range(30):
        y = 668 + hash01(i, 10, 680) * 132
        side = -1 if i % 2 else 1
        for (y0, c0, w0), (y1, c1, w1) in zip(keys, keys[1:]):
            if y0 >= y >= y1:
                t = (y0 - y) / (y0 - y1)
                cx = c0 + (c1 - c0) * t
                half = (w0 + (w1 - w0) * t) / 2
                break
        else:
            continue
        gx = cx + side * (half + 2 + hash01(i, 11, 681) * 6)
        h = 8 + hash01(i, 12, 682) * 12
        lean = side * (4 + hash01(i, 13, 683) * 5)
        color = pal["grass"] if i % 3 else pal["grass_dark"]
        out.append(f'<path d="M {gx:.1f} {y:.1f} Q {gx + lean * 0.3:.1f} {y - h * 0.6:.1f} {gx + lean:.1f} {y - h:.1f}" fill="none" stroke="{color}" stroke-width="1.6" stroke-linecap="round" opacity=".7"/>')
    if season == "winter":
        # Boot prints and a few exposed stones keep the trail legible in snow.
        for i in range(13):
            y = 674 + i * 10.5
            for (y0, c0, w0), (y1, c1, w1) in zip(keys, keys[1:]):
                if y0 >= y >= y1:
                    t = (y0 - y) / (y0 - y1)
                    cx = c0 + (c1 - c0) * t
                    break
            else:
                continue
            foot = -5 if i % 2 else 5
            out.append(f'<ellipse cx="{cx + foot:.1f}" cy="{y:.1f}" rx="3.4" ry="1.7" fill="#9fb8c9" opacity=".4" transform="rotate(-18 {cx + foot:.1f} {y:.1f})"/>')
        for i in range(7):
            x = 1010 + hash01(i, 14, 684) * 180
            y = 686 + hash01(i, 15, 685) * 100
            out.append(f'<path d="{organic_blob(x, y, 6 + hash01(i, 16, 686) * 3, 3.4, 1400 + i, 9, 0.2, 4)}" fill="#b9cedc" opacity=".55"/>')
            out.append(f'<ellipse cx="{x - 1:.1f}" cy="{y - 1:.1f}" rx="3" ry="1.4" fill="#ffffff" opacity=".35"/>')
    return "".join(out)


def draw_bank_hedge(season, pal):
    """A low, hazy hedge rings the field and separates it from the hills."""
    if season == "winter":
        colors = ["#c7dbe8", "#dbeaf3", "#eef7fc"]
    else:
        colors = [
            mix_hex(pal["canopy"][0], pal["grass_dark"], 0.35),
            mix_hex(pal["canopy"][1], pal["grass"], 0.28),
            mix_hex(pal["canopy"][2], pal["grass_light"], 0.2),
        ]
    out = []
    for i in range(34):
        x = 870 + hash01(i, 1, 681) * 560
        y = 594 + hash01(i, 2, 682) * 38
        if x > 1116 and y > 586:
            continue
        w = 42 + hash01(i, 3, 683) * 54
        h = 20 + hash01(i, 4, 684) * 22
        out.append(f'<path d="{organic_blob(x, y - h / 2, w / 2, h / 2, 1200 + i, 13, 0.15, 4)}" fill="{colors[0]}" opacity=".5"/>')
        out.append(f'<path d="{organic_blob(x - w * 0.08, y - h * 0.62, w * 0.34, h * 0.4, 1300 + i, 12, 0.18, 5)}" fill="{colors[1]}" opacity=".38"/>')
        if i % 3 == 0:
            out.append(f'<ellipse cx="{x + w * 0.08:.1f}" cy="{y - h * 0.88:.1f}" rx="{w * 0.16:.1f}" ry="{h * 0.14:.1f}" fill="{colors[2]}" opacity=".3"/>')
    return "".join(out)


def draw_terraces(season, pal):
    """Rice terraces step down the near hill toward the pond shelf."""
    out = []
    wet = season in ("spring", "monsoon")
    gold = season == "autumn"
    snow = season == "winter"
    band_colors = [
        mix_hex(pal["grass"], pal["hill_near"], 0.16),
        mix_hex(pal["grass"], pal["grass_light"], 0.14),
        mix_hex(pal["grass"], pal["hill_near"], 0.28),
        mix_hex(pal["grass"], pal["grass_light"], 0.24),
        mix_hex(pal["grass"], pal["hill_near"], 0.4),
    ]
    dike = mix_hex(pal["shore"], pal["grass_dark"], 0.35)
    if snow:
        dike = mix_hex(pal["hill_far_rim"], "#8fa8bb", 0.35)
    bands = [
        (1036, 1444, 474, 11, 0.0),
        (1014, 1444, 489, 12, 0.6),
        (994, 1444, 504, 13, 1.2),
        (972, 1444, 520, 14, 1.8),
        (952, 1444, 537, 15, 2.4),
    ]
    for i, (x0, x1, y, h, phase) in enumerate(bands):
        top = [f"M {x0} {y + 1.5 * math.sin(phase):.1f}"]
        steps = 6
        for k in range(1, steps + 1):
            t = k / steps
            x = x0 + (x1 - x0) * t
            yy = y - 3.4 * math.sin(t * 3.4 + phase) - 1.5 * math.sin(t * 10 + i)
            top.append(f"L {x:.1f} {yy:.1f}")
        top_d = " ".join(top)
        fill = band_colors[i]
        if gold:
            fill = mix_hex(fill, pal["canopy"][3], 0.26 + i * 0.04)
        if snow:
            fill = mix_hex(mix_hex(pal["grass"], pal["hill_far"], 0.2), "#ffffff", 0.4 + i * 0.04)
        bottom = [f"L {x1} {y + h:.1f}"]
        for k in range(steps, -1, -1):
            t = k / steps
            x = x0 + (x1 - x0) * t
            yy = y + h + 1.6 * math.sin(t * 2.6 + phase + 0.8)
            bottom.append(f"L {x:.1f} {yy:.1f}")
        out.append(f'<path d="{top_d} {" ".join(bottom)} Z" fill="{fill}"/>')
        # The dike catches a pale line, and its grassy lip darkens below.
        out.append(f'<path d="{top_d}" fill="none" stroke="{dike}" stroke-width="1.6" stroke-linecap="round" opacity=".7"/>')
        out.append(f'<path d="M {x0 + 6} {y + h + 1:.1f} Q {(x0 + x1) / 2:.1f} {y + h + 3:.1f} {x1} {y + h + 0.5:.1f}" fill="none" stroke="{pal["grass_dark"]}" stroke-width="1.2" opacity=".35"/>')
        if wet:
            # A thin sheet of water mirrors the sky in the upper paddies.
            for k in range(3):
                gx = x0 + 30 + hash01(i * 3 + k, 1, 3800) * (x1 - x0 - 80)
                gw = 26 + hash01(i * 3 + k, 2, 3801) * 46
                out.append(f'<ellipse cx="{gx:.1f}" cy="{y + h * 0.48:.1f}" rx="{gw:.1f}" ry="1.1" fill="{pal["water_light"]}" opacity=".24"/>')
        elif season == "summer":
            # Tidy rows of green rice run across each terrace.
            for k in range(5):
                gy = y + 3.4 + k * (h - 4) / 5
                out.append(f'<path d="M {x0 + 14} {gy:.1f} Q {(x0 + x1) / 2:.1f} {gy - 1.4:.1f} {x1 - 14} {gy:.1f}" fill="none" stroke="{mix_hex(pal["grass_dark"], pal["canopy"][2], 0.35)}" stroke-width="1" stroke-dasharray="3 3" opacity=".55"/>')
        elif gold:
            for k in range(22):
                gx = x0 + 12 + hash01(i * 22 + k, 3, 3802) * (x1 - x0 - 24)
                gy = y + 2 + hash01(i * 22 + k, 4, 3803) * (h - 3)
                out.append(f'<path d="M {gx:.1f} {gy:.1f} l 0 -2.2" stroke="{pal["canopy"][4]}" stroke-width="1" stroke-linecap="round" opacity=".55"/>')
        # Tufts soften the long dike lines.
        for k in range(7):
            gx = x0 + 18 + hash01(i * 7 + k, 5, 3810) * (x1 - x0 - 36)
            gt = (gx - x0) / (x1 - x0)
            gy = y - 3.4 * math.sin(gt * 3.4 + phase) - 1.5 * math.sin(gt * 10 + i) + 1
            color = pal["grass_dark"] if not snow else mix_hex(pal["hill_far"], "#ffffff", 0.2)
            out.append(f'<path d="M {gx:.1f} {gy:.1f} q {1.2 if k % 2 else -1.2:.1f} -2.6 {2.4 if k % 2 else -2.2:.1f} -4" fill="none" stroke="{color}" stroke-width="1" stroke-linecap="round" opacity=".45"/>')
        if snow:
            out.append(f'<path d="{top_d}" fill="none" stroke="#ffffff" stroke-width="2" stroke-linecap="round" opacity=".72"/>')
            out.append(f'<path d="{top_d}" fill="none" stroke="{mix_hex(pal["hill_far"], "#7d96aa", 0.4)}" stroke-width="0.8" stroke-linecap="round" opacity=".5" transform="translate(0 2.4)"/>')
    # Clipped tea hedges contour the upper shelves around the pagoda.
    tea_base = {
        "summer": mix_hex("#315c36", pal["grass_dark"], 0.16),
        "autumn": mix_hex("#385c34", pal["grass_dark"], 0.18),
        "winter": mix_hex("#4d685d", pal["hill_far_rim"], 0.24),
        "spring": mix_hex("#3b663f", pal["grass_dark"], 0.15),
        "monsoon": mix_hex("#3c6147", pal["grass_dark"], 0.18),
    }[season]
    tea_light = lighten(tea_base, 0.2)
    tea_shadow = darken(tea_base, 0.3)
    for i in (0, 1, 2):
        x0, x1, y, h, phase = bands[i]
        start = 1112 if i < 2 else 1172
        for r in range(2):
            row_y = y + 3.6 + r * 4.8
            x = start + (r % 2) * 3.2
            idx = 0
            while x < x1 - 9:
                t = (x - x0) / (x1 - x0)
                yy = row_y - 3.4 * math.sin(t * 3.4 + phase) - 1.5 * math.sin(t * 10 + i)
                out.append(f'<ellipse cx="{x:.1f}" cy="{yy + 0.9:.1f}" rx="{4.3:.1f}" ry="{2.1:.1f}" fill="{tea_shadow}" opacity=".48"/>')
                out.append(f'<ellipse cx="{x:.1f}" cy="{yy:.1f}" rx="{4.0:.1f}" ry="{2.2:.1f}" fill="{tea_base}" opacity=".92"/>')
                out.append(f'<ellipse cx="{x - 0.9:.1f}" cy="{yy - 0.7:.1f}" rx="{2.1:.1f}" ry="{1.05:.1f}" fill="{tea_light}" opacity=".5"/>')
                if snow:
                    out.append(f'<path d="M {x - 2.8:.1f} {yy - 1.2:.1f} Q {x:.1f} {yy - 2.6:.1f} {x + 2.8:.1f} {yy - 1.2:.1f}" fill="none" stroke="#ffffff" stroke-width="1.3" stroke-linecap="round" opacity=".78"/>')
                x += 6.6
                idx += 1
    # A tiny field hut with a steep roof sits on the middle shelf.
    hx, hy = 1208, 490
    out.append(f'<path d="M {hx} {hy} l 0 -13 l 12 0 l 0 13 Z" fill="{mix_hex(pal["soil"], pal["grass_dark"], 0.15)}"/>')
    out.append(f'<path d="M {hx - 7} {hy - 12} L {hx + 6} {hy - 23} L {hx + 19} {hy - 12} Z" fill="{pal["trunk_dark"] if not snow else "#dbe9f2"}"/>')
    out.append(f'<path d="M {hx + 3} {hy} l 0 -8 l 6 0 l 0 8 Z" fill="{mix_hex(pal["soil_dark"], "#000000", 0.1)}" opacity=".8"/>')
    if snow:
        out.append(f'<path d="M {hx - 8} {hy - 14} L {hx + 7} {hy - 27} L {hx + 22} {hy - 14} L {hx + 18} {hy - 12} L {hx + 7} {hy - 23} L {hx - 4} {hy - 12} Z" fill="#ffffff" opacity=".9"/>')
    return "".join(out)


def draw_land(season, pal):
    out = [f'<path d="{land_path()}" fill="{pal["grass"]}"/>']
    edge = smooth_path(LAND_TOP)
    out.append(f'<path d="{edge}" fill="none" stroke="{pal["grass_light"]}" stroke-width="14" opacity=".22"/>')
    out.append(f'<path d="{edge}" fill="none" stroke="{pal["grass_light"]}" stroke-width="4" opacity=".5"/>')
    # A dark lip anchors the bottom of the frame while the tree keeps a soil bed.
    out.append(f'<path d="M 0 780 Q {W / 2} 774 {W} 780 L {W} {H} L 0 {H} Z" fill="{darken(pal["grass"], 0.38)}" opacity=".92"/>')
    out.append(f'<ellipse cx="306" cy="742" rx="236" ry="62" fill="{pal["soil"]}" opacity=".88"/>')
    out.append(f'<ellipse cx="330" cy="754" rx="174" ry="42" fill="{mix_hex(pal["soil"], pal["soil_dark"], 0.4)}" opacity=".5"/>')
    out.append(f'<ellipse cx="238" cy="726" rx="96" ry="30" fill="{pal["soil_dark"]}" opacity=".22"/>')
    # Broad light and shade patches keep the meadow from reading as one color.
    patches = [
        (60, 610, 250, 70, pal["grass_light"], 0.14),
        (380, 592, 220, 55, pal["grass_light"], 0.1),
        (690, 600, 230, 60, pal["grass_dark"], 0.12),
        (120, 700, 300, 80, pal["grass_dark"], 0.1),
        (700, 730, 240, 60, pal["grass_light"], 0.08),
        (1180, 604, 250, 70, pal["grass_light"], 0.11),
        (1240, 684, 190, 90, pal["grass_dark"], 0.09),
        (1320, 580, 110, 50, pal["grass_light"], 0.08),
    ]
    for x, y, w, h, color, opacity in patches:
        out.append(f'<ellipse cx="{x + w / 2}" cy="{y + h / 2}" rx="{w / 2}" ry="{h / 2}" fill="{color}" opacity="{opacity}"/>')
    if season == "winter":
        out.append(f'<path d="{land_path()}" fill="#ffffff" opacity=".3"/>')
        for i in range(26):
            x = hash01(i, 21, 643) * (W - 80)
            y = 598 + hash01(i, 22, 644) * 140
            w = 44 + hash01(i, 23, 645) * 90
            out.append(f'<ellipse cx="{x + w / 2:.1f}" cy="{y:.1f}" rx="{w / 2:.1f}" ry="{5 + hash01(i, 24, 646) * 4:.1f}" fill="#c3d8e6" opacity=".45"/>')
        out.append(f'<ellipse cx="220" cy="704" rx="110" ry="22" fill="#bfd5e4" opacity=".42"/>')
    out.append(draw_meadow_drifts(season, pal))
    out.append(draw_bank_hedge(season, pal))
    out.append(draw_grass_texture(season, pal))
    out.append(draw_path(season, pal))
    return "".join(out)


def draw_grass_texture(season, pal):
    out = []
    for i in range(300):
        x = hash01(i, 1, 461) * (W - 20)
        y = 590 + hash01(i, 2, 462) * 192
        if y > 780 or in_pond(x, y):
            continue
        color = pal["grass_light"] if hash01(i, 3, 463) > 0.55 else pal["grass_dark"]
        h = 8 + hash01(i, 4, 464) * 22
        lean = (hash01(i, 5, 465) - 0.5) * 13
        width = 1.1 + hash01(i, 6, 466) * 1.5
        d = f"M {x:.1f} {y:.1f} Q {x + lean * 0.4:.1f} {y - h * 0.58:.1f} {x + lean:.1f} {y - h:.1f}"
        out.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width:.1f}" stroke-linecap="round" opacity=".5"/>')
        if i % 7 == 0:
            h2 = h * 0.62
            d2 = f"M {x + 2:.1f} {y:.1f} Q {x - lean * 0.2:.1f} {y - h2 * 0.6:.1f} {x - lean * 0.75 + 2:.1f} {y - h2:.1f}"
            out.append(f'<path d="{d2}" fill="none" stroke="{darken(color, 0.12)}" stroke-width="{width * 0.8:.1f}" stroke-linecap="round" opacity=".35"/>')
    return "".join(out)


def draw_island(season, pal):
    out = [
        f'<path d="{organic_blob(832, 708, 76, 19, 1501, 18, 0.09, 5)}" fill="{pal["shore"]}" opacity=".95"/>',
        f'<path d="{organic_blob(832, 700, 68, 15, 1502, 18, 0.08, 6)}" fill="{pal["grass"]}"/>',
        f'<ellipse cx="820" cy="696" rx="42" ry="7" fill="{pal["grass_light"]}" opacity=".4"/>',
        f'<ellipse cx="858" cy="706" rx="34" ry="5" fill="{pal["grass_dark"]}" opacity=".4"/>',
    ]
    # A small leaning sapling.
    out.append(f'<path d="M 828 698 Q 824 672 822 650" fill="none" stroke="{pal["trunk"]}" stroke-width="6" stroke-linecap="round"/>')
    out.append(f'<path d="M 826 676 Q 834 664 841 656" fill="none" stroke="{pal["trunk"]}" stroke-width="3.4" stroke-linecap="round"/>')
    out.append(f'<path d="M 826 690 Q 823 670 823 656" fill="none" stroke="{pal["trunk_light"]}" stroke-width="1.4" stroke-linecap="round" opacity=".5"/>')
    for i, (cx, cy, rx, ry, color) in enumerate([
        (812, 638, 24, 17, pal["canopy"][2]),
        (844, 644, 20, 15, pal["canopy"][2]),
        (828, 624, 22, 16, pal["canopy"][3]),
        (810, 650, 15, 10, pal["canopy"][1]),
        (850, 656, 13, 9, pal["canopy"][1]),
    ]):
        out.append(f'<path d="{organic_blob(cx, cy, rx, ry, 1510 + i, 14, 0.13, 5)}" fill="{color}" opacity=".96"/>')
    for i in range(8):
        lx = 800 + hash01(i, 1, 1518) * 56
        ly = 622 + hash01(i, 2, 1519) * 34
        out.append(f'<ellipse cx="{lx:.1f}" cy="{ly:.1f}" rx="{2.4 + hash01(i, 3, 1520) * 2.2:.1f}" ry="1.5" fill="{pal["canopy"][4]}" opacity=".55" transform="rotate({-30 + i * 9} {lx:.1f} {ly:.1f})"/>')
    out.append(f'<path d="{organic_blob(854, 706, 14, 9, 1521, 10, 0.18, 4)}" fill="{pal["rock_dark"]}"/>')
    out.append(f'<path d="{organic_blob(852, 703, 11, 7, 1522, 10, 0.16, 4)}" fill="{pal["rock"]}"/>')
    out.append(f'<ellipse cx="850" cy="701" rx="5" ry="2.2" fill="#ffffff" opacity=".22"/>')
    if season != "winter":
        for i, (x, y) in enumerate([(762, 704), (878, 708), (778, 716), (866, 718), (790, 698)]):
            h = 22 + i * 3
            color = pal["reed"] if i % 2 else pal["grass_dark"]
            lean = (hash01(i, 4, 1523) - 0.5) * 8
            out.append(f'<path d="M {x} {y + 3} Q {x + lean * 0.4:.1f} {y - h * 0.55:.1f} {x + lean:.1f} {y - h:.1f}" fill="none" stroke="{color}" stroke-width="2.2" stroke-linecap="round" opacity=".8"/>')
            if i % 3 == 0:
                out.append(f'<path d="M {x - 3} {y - h + 7} Q {x} {y - h + 2} {x + 3} {y - h + 7}" fill="none" stroke="{color}" stroke-width="1.6" stroke-linecap="round" opacity=".6"/>')
    if season == "winter":
        out.append(f'<path d="M 796 690 Q 832 680 870 692 Q 848 698 820 696 Q 806 695 796 690 Z" fill="#ffffff" opacity=".9"/>')
        out.append(f'<path d="M 772 708 Q 832 700 896 710 Q 860 716 812 714 Q 790 713 772 708 Z" fill="#ffffff" opacity=".75"/>')
        out.append(f'<path d="M 822 648 Q 816 636 816 626" fill="none" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round" opacity=".85"/>')
        out.append(f'<ellipse cx="852" cy="700" rx="11" ry="4" fill="#ffffff" opacity=".8"/>')
    return "".join(out)

def pond_outline(inset=0):
    rows = POND_ROWS[::2] + [(812, 700, 1180)]
    left = [(x1 + inset, y) for y, x1, x2 in rows]
    right = [(x2 - inset, y) for y, x1, x2 in reversed(rows)]
    return smooth_path(left + right, closed=True)


def draw_pond(season, pal):
    outer = pond_outline(-14)
    shoreline = pond_outline(-7)
    water_edge = pond_outline(0)
    rim_dark = mix_hex(pal["shore"], pal["soil"], 0.22)
    rim_light = mix_hex(pal["shore"], "#ffffff", 0.2)
    out = [
        f'<path d="{outer}" fill="{rim_dark}"/>',
        f'<path d="{shoreline}" fill="{pal["shore"]}"/>',
        f'<defs><linearGradient id="pond-{season}" gradientUnits="userSpaceOnUse" x1="0" y1="608" x2="0" y2="812">'
        f'<stop offset="0" stop-color="{mix_hex(pal["water"], pal["water_light"], 0.42)}"/>'
        f'<stop offset=".38" stop-color="{pal["water"]}"/>'
        f'<stop offset="1" stop-color="{pal["water_deep"]}"/>'
        '</linearGradient></defs>',
        f'<path d="{water_edge}" fill="url(#pond-{season})"/>',
        f'<path d="{water_edge}" fill="none" stroke="{rim_light}" stroke-width="2.5" opacity=".55"/>',
        f'<path d="{shoreline}" fill="none" stroke="{mix_hex(pal["shore"], "#ffffff", 0.42)}" stroke-width="4" opacity=".3"/>',
    ]
    # Broad ripple bands carry the light across the water.
    for i in range(58):
        y = 616 + hash01(i, 1, 481) * 184
        x1, x2 = pond_edges(min(800, y))
        width = 16 + hash01(i, 2, 482) * 96
        x = x1 + 18 + hash01(i, 3, 483) * max(8, x2 - x1 - 40 - width)
        color = pal["water_light"] if i % 3 else pal["water_deep"]
        opacity = 0.08 + hash01(i, 4, 484) * 0.16
        out.append(f'<ellipse cx="{x + width / 2:.1f}" cy="{y:.1f}" rx="{width / 2:.1f}" ry="{0.9 + hash01(i, 5, 485) * 1.8:.1f}" fill="{color}" opacity="{opacity:.2f}"/>')
    # The sun path is a broken ladder of pale glints.
    for i in range(18):
        y = 628 + i * 8.6
        x1, x2 = pond_edges(min(800, y))
        width = max(14, 62 - i * 2.8)
        x = 958 - width / 2 + math.sin(i * 0.9) * 10
        if x < x1 + 12 or x + width > x2 - 12:
            continue
        out.append(f'<ellipse cx="{x + width / 2:.1f}" cy="{y:.1f}" rx="{width / 2:.1f}" ry="1.7" fill="{pal["water_light"]}" opacity="{0.5 - i * 0.022:.2f}"/>')
        out.append(f'<ellipse cx="{x + width / 2 + 6:.1f}" cy="{y + 4:.1f}" rx="{max(5, width / 3):.1f}" ry="1" fill="{pal["water_light"]}" opacity="{0.28 - i * 0.012:.2f}"/>')
    # The old tree owns the left shoulder of the water. Broad soft shapes
    # underneath, then broken highlights on top, read as a moving reflection.
    for i in range(40):
        y = 654 + hash01(i, 6, 490) * 138
        x1, _ = pond_edges(min(800, y))
        x = x1 + 16 + hash01(i, 7, 491) * 128
        width = 22 + hash01(i, 8, 492) * 48
        color = mix_hex(pal["canopy"][0 if i % 3 else 1], pal["water_deep"], 0.46)
        out.append(f'<ellipse cx="{x + width / 2:.1f}" cy="{y:.1f}" rx="{width / 2:.1f}" ry="{1.6 + hash01(i, 9, 493) * 1.4:.1f}" fill="{color}" opacity="{0.11 + hash01(i, 10, 494) * 0.11:.2f}"/>')
    for i in range(26):
        y = 664 + hash01(i, 11, 495) * 124
        x1, _ = pond_edges(min(800, y))
        x = x1 + 28 + hash01(i, 12, 496) * 96
        width = 14 + hash01(i, 13, 497) * 34
        color = mix_hex(pal["canopy"][3], pal["water_light"], 0.4)
        out.append(f'<ellipse cx="{x + width / 2:.1f}" cy="{y:.1f}" rx="{width / 2:.1f}" ry="1.1" fill="{color}" opacity="{0.13 + hash01(i, 14, 498) * 0.12:.2f}"/>')
    # Trunk reflection hugs the near-left bank.
    for i in range(12):
        y = 690 + i * 9
        x1, _ = pond_edges(min(800, y))
        x = x1 + 26 + math.sin(i * 0.8) * 5
        d = f"M {x:.1f} {y:.1f} Q {x + 6:.1f} {y + 5:.1f} {x + 2:.1f} {y + 10:.1f}"
        out.append(f'<path d="{d}" fill="none" stroke="{mix_hex(pal["trunk"], pal["water_deep"], 0.42)}" stroke-width="{9 + (i % 3) * 3}" stroke-linecap="round" opacity="{0.14 + (i % 3) * 0.03:.2f}"/>')
    # A little reflected shore and a soft sheen far out.
    for i in range(16):
        y = 620 + i * 6
        x1, x2 = pond_edges(min(800, y))
        out.append(f'<ellipse cx="{x1 + 30 + hash01(i, 15, 500) * 60:.1f}" cy="{y:.1f}" rx="{18 + hash01(i, 16, 501) * 24:.1f}" ry="1.2" fill="{pal["water_light"]}" opacity="{0.07 + hash01(i, 17, 502) * 0.08:.2f}"/>')
    out.append(draw_koi(season, pal))
    out.append(floating_leaves(season, pal))
    out.append(draw_island(season, pal))
    out.append(draw_water_sparkle(season, pal))
    if season == "winter":
        out.append(f'<path d="{water_edge}" fill="#eef8ff" opacity=".2"/>')
        for i in range(26):
            y = 616 + hash01(i, 18, 503) * 178
            x1, x2 = pond_edges(min(800, y))
            side = i % 2
            x = x1 + 10 + hash01(i, 19, 504) * 32 if side else x2 - 42 - hash01(i, 20, 505) * 32
            out.append(f'<ellipse cx="{x + 16:.1f}" cy="{y:.1f}" rx="{16 + hash01(i, 21, 506) * 16:.1f}" ry="{1.8 + hash01(i, 22, 507) * 1.6:.1f}" fill="#ffffff" opacity=".5"/>')
        cracks = [
            [(552, 666), (600, 670), (646, 678), (690, 674)],
            [(672, 690), (676, 720), (670, 752), (678, 784)],
            [(726, 708), (770, 712), (818, 706), (856, 712)],
            [(594, 744), (634, 750), (672, 744), (704, 750)],
            [(846, 738), (880, 764), (912, 780)],
            [(932, 690), (960, 700), (992, 696)],
        ]
        for i, pts in enumerate(cracks):
            out.append(f'<path d="{smooth_path(pts)}" fill="none" stroke="#ffffff" stroke-width="1.5" stroke-linecap="round" opacity=".55"/>')
            if i % 2 == 0:
                mid = pts[len(pts) // 2]
                out.append(f'<path d="M {mid[0]} {mid[1]} l -10 -6 M {mid[0]} {mid[1]} l 8 8" stroke="#ffffff" stroke-width="1.1" stroke-linecap="round" opacity=".4"/>')
        out.append(f'<ellipse cx="790" cy="632" rx="36" ry="5" fill="#f4faff" opacity=".55"/>')
        out.append(f'<ellipse cx="514" cy="630" rx="28" ry="4" fill="#f4faff" opacity=".5"/>')
    else:
        out.append(draw_lilies(season, pal))
    out.append(draw_pond_life(season, pal))
    out.append(draw_pond_rocks(season, pal))
    # Grassy overhang softens the rim.
    for i in range(42):
        y = 612 + hash01(i, 23, 490) * 176
        x1, x2 = pond_edges(min(800, y))
        side = i % 2
        x = x1 - 6 if side == 0 else x2 + 0
        h = 6 + hash01(i, 24, 491) * 12
        lean = -6 - hash01(i, 25, 492) * 7 if side == 0 else 6 + hash01(i, 25, 492) * 7
        color = pal["grass_dark"] if i % 3 else pal["grass"]
        d = f"M {x:.1f} {y + 4:.1f} Q {x + lean * 0.3:.1f} {y - h * 0.5:.1f} {x + lean:.1f} {y - h:.1f}"
        out.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{1.4 + hash01(i, 26, 493):.1f}" stroke-linecap="round" opacity=".72"/>')
    out.append(draw_rowboat(season, pal))
    return "".join(out)


def draw_koi(season, pal):
    """A few carp loitering under the lily pads, seen through the water."""
    if season == "winter":
        return ""
    orange = mix_hex("#e8792f", pal["sun_glow"], 0.12)
    pale = mix_hex("#f2e2bd", pal["water_light"], 0.16)
    dark = mix_hex(orange, pal["water_deep"], 0.55)
    fin = mix_hex(orange, pal["water_light"], 0.35)
    fish = [
        (836, 742, 1.0, -8, 0.66),
        (744, 770, 0.78, 22, 0.52),
        (944, 724, 0.66, -26, 0.44),
    ]
    out = []
    for idx, (x, y, sc, ang, alpha) in enumerate(fish):
        if season == "monsoon":
            alpha *= 0.7
        out.append(f'<g transform="translate({x} {y}) rotate({ang}) scale({sc})" opacity="{alpha:.2f}">')
        out.append(f'<ellipse cx="0" cy="4" rx="24" ry="5" fill="{pal["water_deep"]}" opacity=".3"/>')
        # Tail fan, then the tapered body.
        out.append(f'<path d="M -18 0 Q -28 -8 -34 -7 Q -31 0 -34 7 Q -28 6 -18 0 Z" fill="{fin}" opacity=".8"/>')
        out.append(f'<path d="M 17 0 C 12 -7 2 -9 -6 -7 C -13 -5 -17 -2 -18 0 C -17 2 -13 5 -6 7 C 2 9 12 7 17 0 Z" fill="{orange}"/>')
        out.append(f'<path d="M 14 1 C 9 5 1 7 -7 5 C -2 6 8 5 14 2 Z" fill="{dark}" opacity=".55"/>')
        # A pale saddle and a soft edge make the koi read through ripples.
        out.append(f'<path d="M 4 -6 C 7 -3 7 3 4 6 C 1 3 1 -3 4 -6 Z" fill="{pale}" opacity=".85"/>')
        out.append(f'<path d="M -10 -1 Q -6 -7 0 -6" fill="none" stroke="{pale}" stroke-width="2.4" stroke-linecap="round" opacity=".55"/>')
        out.append(f'<path d="M 2 -7 Q -2 -12 -6 -12" fill="none" stroke="{fin}" stroke-width="2.6" stroke-linecap="round" opacity=".75"/>')
        out.append(f'<path d="M 2 7 Q -2 12 -6 12" fill="none" stroke="{fin}" stroke-width="2.2" stroke-linecap="round" opacity=".65"/>')
        out.append(f'<circle cx="12" cy="-2" r="1.1" fill="#2b241d"/>')
        out.append(f'<path d="M 17 0 Q 20 0 21 -1" fill="none" stroke="{dark}" stroke-width=".9" stroke-linecap="round" opacity=".7"/>')
        out.append('</g>')
    # Broken water lines cross the fish so they sit inside the pond.
    for i, (x0, y0, x1, y1) in enumerate([(716, 748, 780, 752), (812, 728, 862, 730), (920, 760, 980, 758)]):
        out.append(f'<path d="M {x0} {y0} Q {(x0 + x1) / 2:.1f} {y0 - 3:.1f} {x1} {y1}" fill="none" stroke="{pal["water_light"]}" stroke-width="1.2" stroke-linecap="round" opacity=".2"/>')
    return "".join(out)


def floating_leaves(season, pal):
    """Petals, leaves, and seed fluff riding the pond surface."""
    if season == "winter":
        return ""
    out = []
    if season == "spring":
        color = pal["canopy"][4]
        for i in range(16):
            y = 622 + hash01(i, 1, 3610) * 172
            x1, x2 = pond_edges(min(800, y))
            x = x1 + 24 + hash01(i, 2, 3611) * max(8, x2 - x1 - 48)
            out.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{2.2 + hash01(i, 3, 3612) * 1.6:.1f}" ry="1.1" fill="{color}" opacity=".72" transform="rotate({i * 37} {x:.1f} {y:.1f})"/>')
    elif season == "autumn":
        for i in range(14):
            y = 622 + hash01(i, 4, 3613) * 174
            x1, x2 = pond_edges(min(800, y))
            x = x1 + 20 + hash01(i, 5, 3614) * max(8, x2 - x1 - 40)
            color = pal["canopy"][1 + i % 4]
            out.append(f'<path d="M {x:.1f} {y:.1f} Q {x + 3:.1f} {y - 2:.1f} {x + 6:.1f} {y:.1f} Q {x + 3:.1f} {y + 2:.1f} {x:.1f} {y:.1f} Z" fill="{color}" opacity=".78" transform="rotate({i * 41} {x + 3:.1f} {y:.1f})"/>')
            out.append(f'<path d="M {x + 1:.1f} {y:.1f} L {x + 5:.1f} {y:.1f}" stroke="{pal["canopy"][0]}" stroke-width=".5" opacity=".55"/>')
        for i in range(6):
            y = 700 + hash01(i, 6, 3615) * 90
            x1, x2 = pond_edges(min(800, y))
            x = x1 + 40 + hash01(i, 7, 3616) * max(8, x2 - x1 - 80)
            out.append(f'<path d="M {x:.1f} {y:.1f} q 5 -4 10 -1 q 3 3 -1 5 q -6 1 -9 -4 Z" fill="{pal["canopy"][0]}" opacity=".38"/>')
            out.append(f'<path d="M {x + 1:.1f} {y - 2:.1f} q 6 -3 12 1" fill="none" stroke="{pal["water_light"]}" stroke-width="1" opacity=".3"/>')
    else:
        for i in range(8):
            y = 628 + hash01(i, 8, 3617) * 166
            x1, x2 = pond_edges(min(800, y))
            x = x1 + 30 + hash01(i, 9, 3618) * max(8, x2 - x1 - 60)
            out.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{1.6 + hash01(i, 10, 3619):.1f}" ry=".8" fill="{pal["water_light"]}" opacity=".4"/>')
    return "".join(out)


def draw_rowboat(season, pal):
    out = [
        f'<ellipse cx="1036" cy="786" rx="52" ry="5" fill="{pal["water_deep"]}" opacity=".35"/>',
        f'<path d="M 980 748 Q 988 770 1016 773 L 1064 773 Q 1092 769 1102 748 Q 1040 757 980 748 Z" fill="#4a3020"/>',
        f'<path d="M 992 751 Q 1000 766 1020 769 L 1060 769 Q 1084 765 1094 751 Q 1040 758 992 751 Z" fill="#8a5a2b"/>',
        f'<path d="M 980 748 Q 1040 758 1102 748 Q 1094 746 1066 747 Q 1040 750 1014 747 Q 992 745 980 748 Z" fill="#b07a3e"/>',
        f'<path d="M 1000 756 Q 1040 762 1082 756" fill="none" stroke="#6b4a2f" stroke-width="1.6" opacity=".7"/>',
        f'<path d="M 1006 763 Q 1040 768 1076 763" fill="none" stroke="#5f3a1b" stroke-width="1.4" opacity=".6"/>',
        f'<path d="M 1022 752 Q 1034 759 1046 752" fill="none" stroke="#4a3020" stroke-width="2.2" stroke-linecap="round"/>',
        f'<path d="M 982 750 L 948 758" stroke="#6b4a2f" stroke-width="2.4" stroke-linecap="round"/>',
        f'<path d="M 1100 750 L 1136 758" stroke="#6b4a2f" stroke-width="2.4" stroke-linecap="round"/>',
        f'<ellipse cx="1020" cy="782" rx="34" ry="2.6" fill="{pal["water_light"]}" opacity=".28"/>',
    ]
    if season == "winter":
        out += [
            f'<path d="M 980 747 Q 1040 756 1102 747 Q 1092 742 1060 744 Q 1020 748 992 744 Q 984 744 980 747 Z" fill="#ffffff" opacity=".92"/>',
            f'<path d="M 1004 751 Q 1040 756 1076 751" fill="none" stroke="#ffffff" stroke-width="1.8" stroke-linecap="round" opacity=".75"/>',
            f'<ellipse cx="1036" cy="784" rx="44" ry="3" fill="#e8f5ff" opacity=".45"/>',
        ]
    return "".join(out)

def lily_pad(cx, cy, rx, ry, notch=0.22):
    nx = cx + rx * notch
    return (
        f"M {cx:.1f} {cy:.1f} L {nx:.1f} {cy - ry:.1f} "
        f"A {rx:.1f} {ry:.1f} 0 1 1 {nx:.1f} {cy + ry:.1f} Z"
    )


def draw_lilies(season, pal):
    out = []
    pads = [
        (596, 692, 38), (664, 732, 46), (748, 706, 36), (540, 748, 30),
        (812, 760, 33), (610, 772, 25), (866, 710, 31), (930, 756, 36),
        (1008, 744, 28), (1092, 772, 26), (1146, 742, 22),
    ]
    for i, (x, y, w) in enumerate(pads):
        rx = w / 2
        ry = 4.2 + (i % 3) * 0.8
        out.append(f'<path d="{lily_pad(x + rx, y, rx, ry, 0.2 + (i % 3) * 0.04)}" fill="{pal["lily"]}" opacity=".96"/>')
        out.append(f'<path d="M {x + rx * 0.32:.1f} {y - ry * 0.7:.1f} A {rx * 0.82:.1f} {ry * 0.82:.1f} 0 0 1 {x + rx * 1.34:.1f} {y + ry * 0.1:.1f}" fill="none" stroke="{lighten(pal["lily"], 0.25)}" stroke-width="1.2" stroke-linecap="round" opacity=".45"/>')
        if season in ("spring", "summer"):
            fx = x + rx * 0.78
            fy = y - 3
            for p in range(6):
                angle = p * math.tau / 6 + i * 0.3
                px = fx + math.cos(angle) * 3.6
                py = fy + math.sin(angle) * 2.8
                out.append(f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="3" ry="2" fill="{pal["lily_flower"]}" transform="rotate({p * 60} {px:.1f} {py:.1f})" opacity=".95"/>')
            out.append(f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="1.8" fill="#fff6d8"/>')
    return "".join(out)

def draw_water_sparkle(season, pal):
    """Pinpricks of sun dancing on the pond surface."""
    if season == "monsoon":
        tone, star_count, dot_count, strength = "#e6f2ee", 6, 5, 0.4
    elif season == "winter":
        tone, star_count, dot_count, strength = "#ecf8ff", 9, 7, 0.55
    elif season == "autumn":
        tone, star_count, dot_count, strength = "#ffe1a4", 13, 9, 0.78
    elif season == "spring":
        tone, star_count, dot_count, strength = "#fff4f6", 11, 8, 0.68
    else:
        tone, star_count, dot_count, strength = "#fff6cf", 15, 10, 0.86
    out = ['<g class="water-sparkle">']
    # Most glints gather in the broken ladder under the sun.
    for i in range(star_count):
        y = 622 + hash01(i, 81, 8900) * 170
        x1, x2 = pond_edges(min(800, y))
        if i % 3 == 0:
            x = x1 + 22 + hash01(i, 82, 8901) * max(8, x2 - x1 - 44)
        else:
            x = 958 + (hash01(i, 83, 8902) - 0.5) * 190
        if not (x1 + 14 <= x <= x2 - 14) or (752 < x < 912 and 676 < y < 734):
            continue
        r = 2.4 + hash01(i, 84, 8903) * 4.0
        op = strength * (0.45 + hash01(i, 85, 8904) * 0.5)
        out.append(f'<path d="M {x:.1f} {y - r:.1f} Q {x + 0.5:.1f} {y - 0.5:.1f} {x + r:.1f} {y:.1f} Q {x + 0.5:.1f} {y + 0.5:.1f} {x:.1f} {y + r:.1f} Q {x - 0.5:.1f} {y + 0.5:.1f} {x - r:.1f} {y:.1f} Q {x - 0.5:.1f} {y - 0.5:.1f} {x:.1f} {y - r:.1f} Z" fill="{tone}" opacity="{op:.2f}"/>')
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 0.8:.1f}" fill="{tone}" opacity="{op * 0.12:.2f}"/>')
    for i in range(dot_count):
        y = 630 + hash01(i, 86, 8905) * 158
        x1, x2 = pond_edges(min(800, y))
        x = x1 + 20 + hash01(i, 87, 8906) * max(8, x2 - x1 - 40)
        if not (x1 + 12 <= x <= x2 - 12):
            continue
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{0.7 + hash01(i, 88, 8907) * 1.2:.1f}" fill="{tone}" opacity="{strength * (0.4 + hash01(i, 89, 8908) * 0.4):.2f}"/>')
    out.append('</g>')
    return "".join(out)


def draw_pond_life(season, pal):
    """A turtle on the island stone and a carp breaking the surface."""
    if season == "winter":
        return ""
    out = []
    # A basking turtle, its shell still wet from the climb.
    shell = mix_hex("#6d6034", pal["soil"], 0.24)
    shell_dark = darken(shell, 0.34)
    shell_light = lighten(shell, 0.24)
    skin = mix_hex("#8f8a4c", pal["grass"], 0.24)
    out.append(f'<ellipse cx="852" cy="704" rx="8.4" ry="2.4" fill="{pal["water_deep"]}" opacity=".28"/>')
    out.append(f'<path d="M 843 702 Q 843 694 852 693 Q 861 694 861 702 Q 861 705 852 705 Q 843 705 843 702 Z" fill="{shell}" stroke="{shell_dark}" stroke-width="0.7"/>')
    out.append(f'<path d="M 845 699 Q 849 696 853 697 Q 857 697 859 700" fill="none" stroke="{shell_light}" stroke-width="1.1" stroke-linecap="round" opacity=".7"/>')
    out.append(f'<path d="M 850 693.4 L 852 697 L 856 695.4 M 846.5 697 L 849.5 699.5" fill="none" stroke="{shell_dark}" stroke-width="0.55" opacity=".65"/>')
    # Head stretches toward the water, one eye catching the light.
    out.append(f'<path d="M 860 699 Q 866 697 867 700 Q 867 702 862 702 Z" fill="{skin}"/>')
    out.append(f'<circle cx="865" cy="699.3" r="0.75" fill="#2c2a1c"/>')
    out.append(f'<path d="M 844 702 Q 841 704 842 705 M 858 702 Q 862 704 861 705" fill="none" stroke="{skin}" stroke-width="1.5" stroke-linecap="round"/>')
    if season == "monsoon":
        out.append(f'<path d="M 845 694 Q 852 691 860 694" fill="none" stroke="#ffffff" stroke-width="1" stroke-linecap="round" opacity=".45"/>')
    out.append(draw_leaping_carp(season, pal))
    return "".join(out)


def draw_leaping_carp(season, pal):
    """A small carp arcs out of the water beside the boat, scattering drops."""
    cx, cy = 628, 714
    body = mix_hex("#e7c98b", pal["sun_glow"], 0.28)
    back = mix_hex(body, "#8d5b32", 0.45)
    belly = lighten(body, 0.34)
    out = [f'<g class="leaping-carp">']
    # Splash rings and flung droplets.
    for i, (rx, ry, op) in enumerate(((20, 5.2, 0.34), (13, 3.4, 0.26), (7, 1.9, 0.18))):
        out.append(f'<ellipse cx="{cx}" cy="{cy + 14}" rx="{rx}" ry="{ry}" fill="none" stroke="{pal["water_light"]}" stroke-width="{1.2 - i * 0.2:.1f}" opacity="{op:.2f}"/>')
    drops = [(-16, 9, 1.7), (-8, 2, 1.2), (10, 2, 1.5), (17, 8, 1.9), (4, 12, 1.1), (-2, -6, 1.0)]
    for i, (dx, dy, r) in enumerate(drops):
        out.append(f'<circle cx="{cx + dx}" cy="{cy + dy + 8}" r="{r}" fill="{pal["water_light"]}" opacity="{0.42 + (i % 3) * 0.1:.2f}"/>')
    out.append(f'<path d="M {cx - 21} {cy + 20} Q {cx - 12} {cy + 16} {cx - 2} {cy + 17} M {cx + 3} {cy + 17} Q {cx + 13} {cy + 16} {cx + 21} {cy + 19}" fill="none" stroke="{pal["water_light"]}" stroke-width="1" stroke-linecap="round" opacity=".28"/>')
    # The fish itself, arcing up and to the right.
    out.append(f'<g transform="translate({cx} {cy}) rotate(-24)">')
    out.append(f'<path d="M -11 0 C -7 -4.4 3 -4.6 8 -1.4 C 10 -0.4 10 0.6 8 1.4 C 3 4.4 -7 4.6 -11 0 Z" fill="{body}"/>')
    out.append(f'<path d="M -8 -1.8 C -3 -4.4 4 -4.4 8 -1.6 C 3 -2.6 -3 -2.8 -8 -1.8 Z" fill="{back}" opacity=".85"/>')
    out.append(f'<path d="M -8 1.8 C -3 4.2 3 4.2 7 1.6 C 2 2.7 -3 2.8 -8 1.8 Z" fill="{belly}" opacity=".9"/>')
    out.append(f'<path d="M -11 0 L -17.5 -4.4 L -16.4 0 L -17.5 4.4 Z" fill="{mix_hex(body, pal["water_light"], 0.25)}" opacity=".92"/>')
    out.append(f'<path d="M -2 -4.2 Q 1 -7.4 5 -5.6" fill="none" stroke="{back}" stroke-width="1.6" stroke-linecap="round" opacity=".8"/>')
    out.append(f'<path d="M -1 2.6 Q 0 4.6 2 3.4" fill="none" stroke="{back}" stroke-width="1" stroke-linecap="round" opacity=".55"/>')
    out.append(f'<circle cx="6.2" cy="-1.2" r="0.85" fill="#2f2a1e"/>')
    out.append(f'<path d="M 0 -3.6 Q 4 -5 7 -2.6" fill="none" stroke="#fff8e6" stroke-width="0.9" stroke-linecap="round" opacity=".6"/>')
    out.append('</g>')
    out.append('</g>')
    return "".join(out)


def draw_pond_rocks(season, pal):
    out = []
    spots = [(516, 646), (494, 704), (892, 682), (920, 738), (536, 786), (884, 796), (724, 610), (990, 612), (1148, 620)]
    for i, (x, y) in enumerate(spots):
        cx, cy = x + 16, y + 8
        if season == "winter":
            out.append(f'<ellipse cx="{cx}" cy="{y - 2}" rx="20" ry="4" fill="#f4faff" opacity=".88"/>')
        out.append(f'<path d="{organic_blob(cx, cy + 3, 18, 8, 1600 + i, 10, 0.14, 4)}" fill="{pal["rock_dark"]}"/>')
        out.append(f'<path d="{organic_blob(cx - 2, cy, 13, 5.5, 1620 + i, 10, 0.13, 5)}" fill="{pal["rock"]}"/>')
        out.append(f'<ellipse cx="{cx - 4}" cy="{cy - 1.5}" rx="5" ry="2" fill="#ffffff" opacity=".24"/>')
    return "".join(out)

TRUNK_ROWS = [
    (748, 182, 362),
    (734, 190, 366),
    (720, 200, 368),
    (706, 212, 370),
    (692, 222, 370),
    (678, 232, 370),
    (660, 240, 369),
    (640, 246, 368),
    (620, 250, 368),
    (600, 254, 367),
    (580, 257, 366),
    (560, 260, 365),
    (540, 262, 365),
    (520, 264, 364),
    (500, 266, 363),
    (480, 268, 362),
    (460, 271, 361),
    (440, 274, 360),
    (420, 278, 359),
    (400, 282, 358),
    (380, 286, 357),
    (360, 291, 356),
    (340, 296, 355),
    (320, 302, 353),
    (300, 310, 351),
    (285, 318, 347),
]

BRANCHES = [
    # left low arm
    ([(320, 452), (275, 444), (230, 434), (185, 422), (145, 408), (112, 394)], 44, 22, True),
    # left high arm
    ([(320, 412), (280, 392), (240, 366), (202, 340), (170, 312), (148, 286)], 38, 18, True),
    # upper left
    ([(320, 370), (288, 340), (256, 308), (222, 276), (194, 244), (176, 214)], 34, 16, True),
    # up left
    ([(320, 344), (307, 306), (297, 266), (289, 224), (282, 188)], 30, 14, True),
    # center crown
    ([(320, 330), (334, 292), (344, 252), (352, 210), (360, 172)], 30, 14, True),
    # upper right
    ([(320, 330), (358, 300), (398, 270), (434, 238), (468, 206)], 32, 15, True),
    # right high arm
    ([(320, 352), (378, 342), (438, 326), (498, 310), (558, 292), (618, 272)], 40, 18, True),
    # swing arm, long and low
    ([(320, 398), (390, 390), (460, 380), (530, 368), (600, 356), (670, 346), (740, 338), (820, 332)], 46, 22, True),
    # right low arm
    ([(320, 428), (378, 422), (438, 414), (498, 404), (555, 392)], 36, 16, True),
    # far left low
    ([(320, 478), (276, 474), (232, 466), (190, 456), (152, 444)], 32, 14, True),
]

FRONT_BRANCHES = [
    ([(238, 398), (218, 380), (204, 358)], 14, 7),
    ([(248, 366), (232, 344), (226, 322)], 12, 6),
    ([(268, 306), (252, 286), (244, 266)], 12, 6),
    ([(292, 268), (284, 246), (280, 226)], 11, 5),
    ([(344, 248), (354, 228), (362, 208)], 11, 5),
    ([(394, 272), (410, 254), (420, 236)], 12, 6),
    ([(452, 326), (466, 308), (476, 288)], 12, 6),
    ([(500, 310), (516, 294), (526, 276)], 11, 5),
    ([(540, 368), (558, 352), (570, 334)], 14, 7),
    ([(604, 356), (620, 340), (632, 322)], 14, 7),
    ([(682, 346), (700, 332), (712, 316)], 12, 6),
    ([(390, 390), (408, 374), (420, 356)], 14, 7),
    ([(438, 414), (456, 400), (468, 382)], 12, 6),
    ([(198, 422), (184, 438), (176, 454)], 11, 5),
    ([(176, 312), (160, 326), (150, 342)], 11, 5),
    ([(282, 188), (274, 170), (270, 152)], 10, 5),
    ([(360, 172), (364, 154), (368, 138)], 10, 5),
    ([(468, 206), (482, 190), (492, 174)], 10, 5),
    ([(558, 292), (572, 276), (582, 258)], 11, 5),
    ([(740, 338), (756, 326), (768, 312)], 10, 5),
]

CANOPY_CLUMPS = [
    (328, 180, 145, 82, 0),
    (190, 238, 120, 85, -1),
    (462, 245, 128, 80, 1),
    (85, 305, 95, 78, -1),
    (250, 310, 120, 82, 0),
    (390, 325, 115, 78, 1),
    (535, 305, 92, 70, 1),
    (640, 342, 72, 52, 2),
    (320, 378, 138, 72, 0),
    (170, 402, 88, 58, -1),
    (432, 414, 92, 58, 1),
    (58, 235, 58, 48, -1),
    (560, 215, 66, 50, 1),
    (118, 335, 64, 46, 0),
    (222, 158, 74, 48, -1),
    (370, 132, 80, 48, 1),
    (486, 172, 66, 46, 1),
    (330, 108, 80, 38, 0),
    (110, 440, 62, 38, -1),
    (248, 462, 62, 34, 0),
    (382, 468, 58, 30, 1),
    (510, 448, 52, 30, 1),
    (566, 145, 55, 40, 1),
    (420, 105, 55, 35, 1),
    (154, 172, 66, 46, -1),
    (262, 124, 58, 40, 0),
    (346, 96, 50, 34, 0),
    (438, 120, 56, 38, 1),
    (522, 166, 52, 40, 1),
    (596, 226, 44, 34, 1),
    (636, 300, 36, 28, 2),
    (92, 386, 50, 34, -1),
    (290, 500, 66, 24, 0),
    (420, 496, 58, 24, 1),
    (550, 470, 48, 22, 2),
    (700, 356, 34, 22, 2),
]


def _branch_surface(points, w0, w1, pal, season, seed):
    """A branch drawn as a soft tapering solid with grain and a lit edge."""
    out = []
    shade, _ = tapered_limb([(x + 2, y + 5) for x, y in points], w0 + 7, w1 + 3, seed=seed)
    core, center = tapered_limb(points, w0, w1, seed=seed)
    out.append(f'<path d="{shade}" fill="{darken(pal["trunk"], 0.22)}" opacity=".9"/>')
    out.append(f'<path d="{core}" fill="{pal["trunk"]}"/>')
    # A lighter ridge sits above the middle, as if the light came from the left.
    ridge = []
    samples = resample(points, steps=12)
    for i, (x, y) in enumerate(samples):
        t = i / max(1, len(samples) - 1)
        width = (w0 + (w1 - w0) * t) * 0.72
        before = samples[max(0, i - 1)]
        after = samples[min(len(samples) - 1, i + 1)]
        dx = after[0] - before[0]
        dy = after[1] - before[1]
        length = math.hypot(dx, dy) or 1.0
        ridge.append((x - dy / length * width * 0.3, y + dx / length * width * 0.3))
    out.append(f'<path d="{smooth_path(ridge)}" fill="none" stroke="{pal["trunk_light"]}" stroke-width="{max(2.0, w0 * 0.12):.1f}" stroke-linecap="round" opacity=".32"/>')
    # Short curved grain strokes follow the branch instead of crossing it.
    for i in range(max(3, int(len(points) * 1.6))):
        t = 0.12 + hash01(i, 1, seed) * 0.78
        idx = min(len(samples) - 2, int(t * (len(samples) - 1)))
        x, y = samples[idx]
        width = (w0 + (w1 - w0) * t) * 0.48
        angle = math.atan2(points[-1][1] - points[0][1], points[-1][0] - points[0][0])
        ox = -math.sin(angle) * (hash01(i, 2, seed) - 0.5) * width
        oy = math.cos(angle) * (hash01(i, 2, seed) - 0.5) * width
        length = 6 + hash01(i, 3, seed) * 16
        d = f"M {x + ox - length / 2:.1f} {y + oy:.1f} Q {x + ox:.1f} {y + oy - 2:.1f} {x + ox + length / 2:.1f} {y + oy + 0.6:.1f}"
        color = pal["trunk_light"] if i % 3 else pal["trunk_dark"]
        out.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{1 + hash01(i, 4, seed) * 1.4:.1f}" stroke-linecap="round" opacity="{0.18 + hash01(i, 5, seed) * 0.2:.2f}"/>')
    # The odd knot or old branch scar.
    for i in range(2):
        if hash01(i, 6, seed) < 0.35:
            continue
        idx = int((0.25 + hash01(i, 7, seed) * 0.55) * (len(samples) - 1))
        x, y = samples[idx]
        t = idx / max(1, len(samples) - 1)
        r = max(2.4, (w0 + (w1 - w0) * t) * 0.16)
        out.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r:.1f}" ry="{r * 1.3:.1f}" fill="{pal["trunk_dark"]}" opacity=".65"/>')
        out.append(f'<ellipse cx="{x - r * 0.25:.1f}" cy="{y - r * 0.3:.1f}" rx="{r * 0.42:.1f}" ry="{r * 0.55:.1f}" fill="{pal["trunk_light"]}" opacity=".35"/>')
    if season == "winter":
        # Snow rests on the upper edge in one broken, rounded line.
        top = []
        for i, (x, y) in enumerate(samples):
            t = i / max(1, len(samples) - 1)
            width = (w0 + (w1 - w0) * t) * 0.5
            before = samples[max(0, i - 1)]
            after = samples[min(len(samples) - 1, i + 1)]
            dx = after[0] - before[0]
            dy = after[1] - before[1]
            length = math.hypot(dx, dy) or 1.0
            top.append((x - dy / length * width, y + dx / length * width - 2))
        out.append(f'<path d="{smooth_path(top)}" fill="none" stroke="#ffffff" stroke-width="{max(2.4, w1 * 0.5):.1f}" stroke-linecap="round" opacity=".9"/>')
        for i in range(4):
            t = 0.2 + hash01(i, 8, seed) * 0.6
            x, y = samples[int(t * (len(samples) - 1))]
            width = (w0 + (w1 - w0) * t) * 0.5
            out.append(f'<ellipse cx="{x:.1f}" cy="{y - width - 1:.1f}" rx="{3 + hash01(i, 9, seed) * 5:.1f}" ry="{1.6 + hash01(i, 10, seed) * 1.4:.1f}" fill="#ffffff" opacity=".9"/>')
    return "".join(out)


def draw_branch(points, width0, width1, pal, season, seed=0):
    out = [_branch_surface(points, width0, width1, pal, season, seed)]
    # Short stubs of old limbs break the silhouette without becoming sticks.
    for i in range(2):
        if hash01(i, 11, seed) < 0.4:
            continue
        t = 0.32 + hash01(i, 12, seed) * 0.5
        idx = min(len(points) - 2, int(t * (len(points) - 1)))
        x = points[idx][0] + (points[idx + 1][0] - points[idx][0]) * 0.5
        y = points[idx][1] + (points[idx + 1][1] - points[idx][1]) * 0.5
        angle = math.atan2(points[-1][1] - points[0][1], points[-1][0] - points[0][0]) - 0.9 - hash01(i, 13, seed) * 0.8
        length = 10 + hash01(i, 14, seed) * 16
        ex = x + math.cos(angle) * length
        ey = y + math.sin(angle) * length
        stub, _ = tapered_limb([(x, y), (ex, ey)], max(4, width1 * 0.5), 2.2, seed=seed + i)
        out.append(f'<path d="{stub}" fill="{pal["trunk"]}"/>')
        if season == "winter":
            out.append(f'<path d="M {x:.1f} {y - 3:.1f} Q {(x + ex) / 2:.1f} {min(y, ey) - 4:.1f} {ex:.1f} {ey - 2:.1f}" fill="none" stroke="#ffffff" stroke-width="2" stroke-linecap="round" opacity=".8"/>')
    return "".join(out)


def winter_twig(x, y, angle, length, width, depth, pal, seed, snow=True):
    """A forked bare twig, now grown from smooth tapering limbs."""
    out = []
    pts = [(x, y)]
    cx, cy = x, y
    for i in range(3):
        angle = angle * 0.72 + (-math.pi / 2) * 0.28
        angle += (hash01(seed, i, 671) - 0.5) * 0.7
        length_i = length * (0.78 if i else 1.0)
        cx += math.cos(angle) * length_i
        cy += math.sin(angle) * length_i
        pts.append((cx, cy))
    core, center = tapered_limb(pts, width, max(1.8, width * 0.42), seed=seed)
    out.append(f'<path d="{core}" fill="{pal["trunk"]}"/>')
    out.append(f'<path d="{center}" fill="none" stroke="{pal["trunk_light"]}" stroke-width="{max(1.2, width * 0.22):.1f}" stroke-linecap="round" opacity=".35"/>')
    if depth > 0:
        for k in range(2):
            bx, by = pts[1 + k]
            child = angle + (k * 2 - 1) * (0.55 + hash01(seed, k, 672) * 0.3)
            out.append(winter_twig(
                bx, by, child, length * 0.52, max(2, width - 2), depth - 1,
                pal, seed * 3 + k + 1, snow,
            ))
    if snow and width >= 4:
        top = [(px - 1, py - width * 0.5 - 1) for px, py in pts]
        out.append(f'<path d="{smooth_path(top)}" fill="none" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round" opacity=".78"/>')
        out.append(f'<ellipse cx="{cx:.1f}" cy="{cy - width * 0.4:.1f}" rx="{3 + hash01(seed, 9, 673) * 3:.1f}" ry="1.8" fill="#ffffff" opacity=".85"/>')
    return "".join(out)


def draw_winter_twigs(pal):
    out = []
    for bi, branch in enumerate(BRANCHES):
        points, w0, w1, _ = branch
        # The swing arm keeps its profile; twigs there would tangle the ropes.
        if points[-1][0] > 800:
            continue
        total = sum(math.dist(a, b) for a, b in zip(points, points[1:]))
        for k, frac in enumerate((0.58, 0.72, 0.84, 0.94)):
            target = total * frac
            walked = 0.0
            for start, end in zip(points, points[1:]):
                seg = math.dist(start, end)
                if walked + seg >= target:
                    t = (target - walked) / max(1.0, seg)
                    x = start[0] + (end[0] - start[0]) * t
                    y = start[1] + (end[1] - start[1]) * t
                    base = math.atan2(end[1] - start[1], end[0] - start[0])
                    seed = 900 + bi * 31 + k * 7
                    out.append(winter_twig(x, y, base - 0.35, 38 - k * 3, 5 if frac < 0.8 else 4, 1, pal, seed))
                    break
                walked += seg
    return "".join(out)


def draw_branches(season, pal, back=True):
    source = BRANCHES if back else FRONT_BRANCHES
    out = []
    for i, branch in enumerate(source):
        points, w0, w1 = branch[:3]
        out.append(draw_branch(points, w0, w1, pal, season, seed=1800 + i * 17))
    if season == "winter":
        out.append(draw_winter_twigs(pal))
    elif season in ("spring", "summer"):
        # A few soft leaf tufts sit right on the limbs.
        for i, branch in enumerate(source):
            points, w0, w1 = branch[:3]
            if i % 3 != 0:
                continue
            x, y = points[len(points) // 2]
            out.append(leaf_clump(x, y - 4, 20 + (i % 3) * 4, 11 + (i % 2) * 3, pal, 2600 + i))
    return "".join(out)


def trunk_outline(rows):
    left = [(left + 1, y) for y, left, right in rows]
    right = [(right - 1, y) for y, left, right in reversed(rows)]
    return smooth_path(left + right, closed=True)


def trunk_bounds(y):
    for (y0, l0, r0), (y1, l1, r1) in zip(TRUNK_ROWS, TRUNK_ROWS[1:]):
        if y0 >= y >= y1:
            t = (y0 - y) / (y0 - y1)
            return l0 + (l1 - l0) * t, r0 + (r1 - r0) * t
    return TRUNK_ROWS[-1][1], TRUNK_ROWS[-1][2]


def draw_roots(season, pal):
    roots = [
        ([(300, 736), (254, 758), (206, 772), (154, 776), (108, 768)], 50),
        ([(300, 736), (350, 758), (400, 774), (452, 778), (502, 768)], 46),
        ([(258, 750), (226, 770), (196, 782)], 32),
        ([(348, 752), (380, 772), (412, 784)], 30),
        ([(206, 770), (178, 786)], 24),
        ([(430, 774), (458, 790)], 22),
        ([(300, 736), (282, 766), (270, 790)], 30),
        ([(300, 736), (318, 768), (330, 792)], 28),
    ]
    out = []
    for i, (pts, width) in enumerate(roots):
        dark, _ = tapered_limb(pts, width + 10, width * 0.45, seed=1700 + i)
        core, center = tapered_limb(pts, width, width * 0.4, seed=1720 + i)
        out.append(f'<path d="{dark}" fill="{darken(pal["trunk"], 0.3)}"/>')
        out.append(f'<path d="{core}" fill="{pal["trunk"]}"/>')
        out.append(f'<path d="{center}" fill="none" stroke="{pal["trunk_light"]}" stroke-width="{max(2, width * 0.16):.1f}" stroke-linecap="round" opacity=".4" transform="translate(-2,-4)"/>')
        out.append(f'<path d="{center}" fill="none" stroke="{pal["trunk_dark"]}" stroke-width="{max(2, width * 0.2):.1f}" stroke-linecap="round" opacity=".42" transform="translate(2,5)"/>')
        if season == "winter":
            snow = [(x, y - 7) for x, y in pts]
            out.append(f'<path d="{smooth_path(snow)}" fill="none" stroke="#ffffff" stroke-width="{max(5, width * 0.3):.1f}" stroke-linecap="round" opacity=".92"/>')
    out.append(fern(238, 782, 0.62, mix_hex(pal["grass_dark"], pal["canopy"][0], 0.25), snow=season == "winter"))
    out.append(fern(372, 786, 0.5, mix_hex(pal["grass"], pal["canopy"][1], 0.2), snow=season == "winter"))
    # Grass and snow tuck the root tips into the bank.
    for i in range(20):
        x = 112 + hash01(i, 1, 641) * 390
        y = 762 + hash01(i, 2, 642) * 36
        h = 12 + hash01(i, 3, 643) * 17
        lean = (hash01(i, 4, 644) - 0.5) * 9
        color = pal["grass_dark"] if i % 2 else pal["grass"]
        out.append(f'<path d="M {x:.1f} {y:.1f} Q {x + lean * 0.4:.1f} {y - h * 0.55:.1f} {x + lean:.1f} {y - h:.1f}" fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" opacity=".8"/>')
        if season == "winter":
            out.append(f'<ellipse cx="{x + lean:.1f}" cy="{y - h - 2:.1f}" rx="4" ry="2" fill="#ffffff" opacity=".8"/>')
    return "".join(out)


def draw_trunk(season, pal):
    outline = trunk_outline(TRUNK_ROWS)
    bark_dark = darken(pal["trunk_dark"], 0.08)
    bark_warm = mix_hex(pal["trunk"], pal["trunk_light"], 0.35)
    out = [
        f'<defs><linearGradient id="trunk-light-{season}" gradientUnits="userSpaceOnUse" x1="190" y1="0" x2="370" y2="0">'
        f'<stop offset="0" stop-color="{pal["trunk_light"]}"/>'
        f'<stop offset=".2" stop-color="{bark_warm}"/>'
        f'<stop offset=".52" stop-color="{pal["trunk"]}"/>'
        f'<stop offset=".82" stop-color="{darken(pal["trunk"], 0.08)}"/>'
        f'<stop offset="1" stop-color="{pal["trunk_dark"]}"/>'
        '</linearGradient>'
        f'<linearGradient id="trunk-shade-{season}" gradientUnits="userSpaceOnUse" x1="0" y1="470" x2="0" y2="750">'
        '<stop offset="0" stop-color="#07110c" stop-opacity=".14"/>'
        '<stop offset=".55" stop-color="#07110c" stop-opacity=".02"/>'
        '<stop offset="1" stop-color="#07110c" stop-opacity=".22"/>'
        '</linearGradient></defs>',
        f'<path d="{outline}" fill="url(#trunk-light-{season})"/>',
        f'<path d="{outline}" fill="url(#trunk-shade-{season})"/>',
    ]
    # Long bark grain. Each stroke wanders a little, so the trunk reads as one
    # living surface instead of a stack of plates.
    for i in range(76):
        y = 468 + hash01(i, 1, 730) * 258
        left, right = trunk_bounds(y)
        x = left + 10 + hash01(i, 2, 731) * max(8, right - left - 24)
        length = 24 + hash01(i, 3, 732) * 88
        y2 = min(746, y + length)
        sway = (hash01(i, 4, 733) - 0.5) * 9
        d = f"M {x:.1f} {y:.1f} C {x + sway:.1f} {y + length * 0.3:.1f} {x - sway * 0.7:.1f} {y + length * 0.7:.1f} {x + sway * 0.4:.1f} {y2:.1f}"
        color = pal["trunk_light"] if i % 3 else bark_dark
        alpha = 0.16 + hash01(i, 5, 734) * 0.22
        width = 1.1 + hash01(i, 6, 735) * 2.2
        out.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width:.1f}" stroke-linecap="round" opacity="{alpha:.2f}"/>')
    # Deep vertical cracks with a lit left lip.
    for i in range(10):
        row_start = 482 + hash01(i, 7, 736) * 190
        left, right = trunk_bounds(row_start)
        x = left + 24 + hash01(i, 8, 737) * max(8, right - left - 74)
        length = 46 + hash01(i, 9, 738) * 100
        pts = []
        for j in range(4):
            pts.append((x + math.sin(j * 1.7 + i) * 4, min(744, row_start + length * j / 3)))
        out.append(f'<path d="{smooth_path(pts)}" fill="none" stroke="{bark_dark}" stroke-width="{1.4 + hash01(i, 10, 739) * 2:.1f}" stroke-linecap="round" opacity="{0.3 + hash01(i, 11, 740) * 0.22:.2f}"/>')
        if i % 2 == 0:
            lip = [(px - 2, py) for px, py in pts[:3]]
            out.append(f'<path d="{smooth_path(lip)}" fill="none" stroke="{pal["trunk_light"]}" stroke-width="1.3" stroke-linecap="round" opacity=".22"/>')
    # Horizontal checks cross the grain here and there.
    for i in range(9):
        y = 560 + hash01(i, 12, 741) * 170
        left, right = trunk_bounds(y)
        x = left + 18 + hash01(i, 13, 742) * max(8, right - left - 84)
        w = 16 + hash01(i, 14, 743) * 34
        d = f"M {x:.1f} {y:.1f} Q {x + w * 0.5:.1f} {y - 2:.1f} {x + w:.1f} {y + 0.5:.1f}"
        out.append(f'<path d="{d}" fill="none" stroke="{bark_dark}" stroke-width="1.5" stroke-linecap="round" opacity=".35"/>')
    # Old knots: rings, a warm heart, and a split.
    for i, (kx, ky, rx, ry) in enumerate([(306, 590, 13, 17), (330, 528, 11, 14), (288, 664, 14, 16), (336, 706, 12, 14), (276, 738, 10, 12)]):
        out.append(f'<ellipse cx="{kx}" cy="{ky}" rx="{rx + 3}" ry="{ry + 3}" fill="{bark_dark}" opacity=".85"/>')
        out.append(f'<ellipse cx="{kx}" cy="{ky}" rx="{rx}" ry="{ry}" fill="{mix_hex(pal["trunk"], pal["trunk_dark"], 0.5)}"/>')
        out.append(f'<ellipse cx="{kx}" cy="{ky}" rx="{rx * 0.55:.1f}" ry="{ry * 0.55:.1f}" fill="{pal["trunk_dark"]}" opacity=".85"/>')
        out.append(f'<path d="M {kx - rx * 0.7:.1f} {ky - ry * 0.35:.1f} Q {kx - rx * 0.2:.1f} {ky - ry:.1f} {kx + rx * 0.35:.1f} {ky - ry * 0.6:.1f}" fill="none" stroke="{pal["trunk_light"]}" stroke-width="1.4" stroke-linecap="round" opacity=".4"/>')
        out.append(f'<path d="M {kx + 1} {ky - ry * 0.7:.1f} Q {kx + 3:.1f} {ky:.1f} {kx - 1} {ky + ry * 0.8:.1f}" fill="none" stroke="{bark_dark}" stroke-width="1.6" stroke-linecap="round" opacity=".55"/>')
    # Deep hollow with a lit lip and a warmer inner wall.
    out.append(f'<path d="{organic_blob(297, 573, 21, 29, 1751, 14, 0.1, 5)}" fill="{bark_dark}" opacity=".96"/>')
    out.append(f'<path d="{organic_blob(298, 574, 16, 23, 1752, 13, 0.12, 5)}" fill="#1c120b"/>')
    out.append(f'<path d="M 284 553 Q 292 546 300 549" fill="none" stroke="{pal["trunk_light"]}" stroke-width="3" stroke-linecap="round" opacity=".35"/>')
    out.append(f'<path d="M 302 558 Q 307 572 303 590" fill="none" stroke="{mix_hex(pal["trunk"], bark_dark, 0.3)}" stroke-width="3.4" stroke-linecap="round" opacity=".6"/>')
    # Broad bark plates break the long vertical grain into living ridges.
    for i in range(14):
        y = 520 + hash01(i, 33, 770) * 210
        left, right = trunk_bounds(y)
        x = left + 14 + hash01(i, 34, 771) * max(8, right - left - 46)
        h = 16 + hash01(i, 35, 772) * 38
        w = 5 + hash01(i, 36, 773) * 11
        plate = organic_blob(x, y, w, h, 1770 + i, 9, 0.14, 4)
        out.append(f'<path d="{plate}" fill="{pal["trunk_light"] if i % 2 else bark_dark}" opacity="{0.1 + hash01(i, 37, 774) * 0.1:.2f}"/>')
        out.append(f'<path d="M {x - w * 0.4:.1f} {y - h * 0.6:.1f} Q {x - w * 0.8:.1f} {y:.1f} {x - w * 0.3:.1f} {y + h * 0.6:.1f}" fill="none" stroke="{pal["trunk_light"]}" stroke-width="1.1" stroke-linecap="round" opacity=".2"/>')
    # Pale lichen rosettes favour the shaded lower trunk and the old roots.
    lichen = mix_hex("#c9d2b6", pal["grass_light"], 0.3)
    lichen_rim = mix_hex(lichen, "#ffffff", 0.32)
    if season == "winter":
        lichen = mix_hex(lichen, pal["sky"][2], 0.28)
        lichen_rim = mix_hex(lichen, "#ffffff", 0.42)
    for i in range(30):
        y = 548 + hash01(i, 38, 780) * 200
        left, right = trunk_bounds(y)
        x = left + 8 + hash01(i, 39, 781) * max(8, right - left - 18)
        r = 1.6 + hash01(i, 40, 782) * 3.6
        if i % 3 == 0:
            out.append(f'<path d="{organic_blob(x, y, r * 1.5, r * 0.75, 1780 + i, 11, 0.18, 4)}" fill="{lichen}" opacity="{0.22 + hash01(i, 41, 783) * 0.16:.2f}"/>')
            out.append(f'<path d="M {x - r:.1f} {y:.1f} Q {x:.1f} {y - r * 0.7:.1f} {x + r:.1f} {y:.1f}" fill="none" stroke="{lichen_rim}" stroke-width=".7" stroke-linecap="round" opacity=".5"/>')
        else:
            out.append(f'<path d="{organic_blob(x, y, r, r * 0.8, 1780 + i, 10, 0.16, 4)}" fill="{lichen}" opacity="{0.18 + hash01(i, 42, 784) * 0.14:.2f}"/>')
            out.append(f'<circle cx="{x + r * 0.2:.1f}" cy="{y - r * 0.15:.1f}" r="{max(0.6, r * 0.22):.1f}" fill="{lichen_rim}" opacity=".55"/>')
    # A few shelf fungi step out of the eastern side of the trunk.
    shelf = mix_hex("#c99a62", pal["trunk_light"], 0.28)
    shelf_light = lighten(shelf, 0.22)
    shelf_dark = darken(shelf, 0.28)
    for i, (sy, sw) in enumerate([(632, 17), (672, 13), (700, 20)]):
        left, right = trunk_bounds(sy)
        sx = right - 6
        out.append(f'<path d="M {sx - 4:.1f} {sy:.1f} Q {sx + sw * 0.4:.1f} {sy - 5:.1f} {sx + sw:.1f} {sy + 1:.1f} Q {sx + sw * 0.55:.1f} {sy + 7:.1f} {sx - 3:.1f} {sy + 5:.1f} Z" fill="{shelf_dark}"/>')
        out.append(f'<path d="M {sx - 3:.1f} {sy + 0.5:.1f} Q {sx + sw * 0.4:.1f} {sy - 3.4:.1f} {sx + sw * 0.9:.1f} {sy + 1.4:.1f} Q {sx + sw * 0.5:.1f} {sy + 4.4:.1f} {sx - 3:.1f} {sy + 3:.1f} Z" fill="{shelf}"/>')
        out.append(f'<path d="M {sx - 2:.1f} {sy + 1.2:.1f} Q {sx + sw * 0.42:.1f} {sy - 1.6:.1f} {sx + sw * 0.78:.1f} {sy + 1.3:.1f}" fill="none" stroke="{shelf_light}" stroke-width="1" stroke-linecap="round" opacity=".55"/>')
        for k in range(2):
            out.append(f'<path d="M {sx + 2 + k * 4:.1f} {sy + 3.4:.1f} Q {sx + 4 + k * 4:.1f} {sy + 5.2:.1f} {sx + 1 + k * 4:.1f} {sy + 4.6:.1f}" fill="none" stroke="{shelf_dark}" stroke-width=".7" opacity=".55"/>')
        if season == "winter":
            out.append(f'<path d="M {sx - 2:.1f} {sy - 1.2:.1f} Q {sx + sw * 0.4:.1f} {sy - 4.4:.1f} {sx + sw * 0.88:.1f} {sy:.1f}" fill="none" stroke="#ffffff" stroke-width="1.8" stroke-linecap="round" opacity=".85"/>')
    # Moss cushions at the foot, with fine spore stalks in the wet seasons.
    moss = mix_hex("#6f8f45", pal["grass_dark"], 0.3)
    moss_light = mix_hex(moss, pal["grass_light"], 0.5)
    for i, (my, mw) in enumerate([(706, 19), (724, 15), (684, 12), (742, 23)]):
        left, right = trunk_bounds(my)
        mx = left + 4 + hash01(i, 43, 790) * 12
        out.append(f'<path d="{organic_blob(mx, my, mw, 7, 1790 + i, 11, 0.18, 5)}" fill="{moss}" opacity=".62"/>')
        out.append(f'<path d="{organic_blob(mx - 2, my - 3, mw * 0.6, 3.4, 1794 + i, 9, 0.2, 4)}" fill="{moss_light}" opacity=".4"/>')
        if season != "winter":
            for k in range(4):
                sx2 = mx - mw * 0.5 + k * (mw * 0.32)
                sh = 3.4 + hash01(i * 4 + k, 44, 791) * 4.6
                out.append(f'<path d="M {sx2:.1f} {my - 3:.1f} Q {sx2 + 0.8:.1f} {my - 3 - sh * 0.6:.1f} {sx2 + 0.4:.1f} {my - 3 - sh:.1f}" fill="none" stroke="{moss_light}" stroke-width=".65" stroke-linecap="round" opacity=".7"/>')
                out.append(f'<ellipse cx="{sx2 + 0.4:.1f}" cy="{my - 3 - sh:.1f}" rx=".9" ry="1.3" fill="{mix_hex(moss_light, "#d8c98a", 0.5)}" opacity=".75"/>')
    # Dappled light leaking through the leaves.
    for i in range(16):
        x = 216 + hash01(i, 15, 744) * 120
        y = 512 + hash01(i, 16, 745) * 190
        if x < trunk_bounds(y)[0] + 4 or x > trunk_bounds(y)[1] - 8:
            continue
        out.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{2 + (i % 3) * 1.4:.1f}" ry="{1.4 + (i % 2) * 0.8:.1f}" fill="{pal["trunk_light"]}" opacity="{0.12 + hash01(i, 17, 746) * 0.14:.2f}"/>')
    # Moss gathers on the shaded, lower-left side.
    if season != "winter":
        for i in range(38):
            y = 606 + hash01(i, 18, 747) * 138
            left, right = trunk_bounds(y)
            x = left + 3 + hash01(i, 19, 748) * (right - left) * 0.55
            rx = 3 + hash01(i, 20, 749) * 8
            ry = 2 + hash01(i, 21, 750) * 5
            color = pal["grass_light"] if hash01(i, 22, 751) > 0.58 else pal["grass_dark"]
            out.append(f'<path d="{organic_blob(x, y, rx, ry, 1760 + i, 9, 0.2, 4)}" fill="{color}" opacity="{0.24 + hash01(i, 23, 752) * 0.18:.2f}"/>')
            if i % 4 == 0:
                out.append(f'<ellipse cx="{x + 2:.1f}" cy="{y - 2:.1f}" rx="2.6" ry="1.1" fill="{pal["grass_light"]}" opacity=".32"/>')
    if season == "winter":
        # Snow clings to the windward edge in a broken, soft line.
        edge = []
        for i, (y, left, right) in enumerate(TRUNK_ROWS):
            if y >= 490:
                edge.append((left + 3 + (hash01(i, 24, 753) - 0.5) * 3, y))
        out.append(f'<path d="{smooth_path(edge)}" fill="none" stroke="#ffffff" stroke-width="6" stroke-linecap="round" opacity=".55"/>')
        for i in range(14):
            y = 512 + hash01(i, 25, 754) * 220
            left, right = trunk_bounds(y)
            w = 3 + hash01(i, 26, 755) * 8
            out.append(f'<ellipse cx="{left + w / 2 + 2:.1f}" cy="{y:.1f}" rx="{w / 2:.1f}" ry="{2 + hash01(i, 27, 756) * 2:.1f}" fill="#ffffff" opacity="{0.45 + hash01(i, 28, 757) * 0.3:.2f}"/>')
        for i in range(5):
            x = 222 + hash01(i, 29, 758) * 118
            y = 600 + hash01(i, 30, 759) * 138
            out.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{7 + hash01(i, 31, 760) * 9:.1f}" ry="{2.2 + hash01(i, 32, 761) * 2:.1f}" fill="#ffffff" opacity=".6"/>')
        out.append(f'<ellipse cx="270" cy="740" rx="58" ry="7" fill="#ffffff" opacity=".7"/>')
    return "".join(out)

def _canopy_index(base, tint):
    return max(0, min(4, base + tint))


def _leaf_mark(x, y, length, width, angle, fill, opacity=0.92):
    return (
        f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{length:.1f}" ry="{width:.1f}" '
        f'transform="rotate({angle:.0f} {x:.1f} {y:.1f})" fill="{fill}" opacity="{opacity:.2f}"/>'
    )


def _inside_other_clump(x, y, skip):
    """True when a rim point falls inside a neighbouring canopy mass."""
    for j, (cx, cy, rx, ry, tint) in enumerate(CANOPY_CLUMPS):
        if j == skip:
            continue
        px = cx + rx * 0.03
        py = cy + ry * 0.08
        if ((x - px) / (rx * 0.99)) ** 2 + ((y - py) / (ry * 0.95)) ** 2 < 0.96:
            return True
    return False


def canopy(season, pal):
    if season == "winter":
        return ""
    colors = pal["canopy"]
    out = [f'<defs>']
    # One silhouette clip means the light can wash across the whole crown
    # instead of repeating a separate sphere inside every clump.
    out.append(f'<clipPath id="canopy-shape-{season}">')
    for i, (cx, cy, rx, ry, tint) in enumerate(CANOPY_CLUMPS):
        blob = organic_blob(cx + rx * 0.03, cy + ry * 0.08, rx * 0.99, ry * 0.95, 2100 + i, 18, 0.085, 6)
        out.append(f'<path d="{blob}"/>')
    out.append('</clipPath>')
    sunward = mix_hex(colors[4], "#fff3b0", 0.36)
    canopy_hi = mix_hex(colors[4], colors[3], 0.28)
    canopy_hi_light = lighten(canopy_hi, 0.08)
    out.append(
        f'<linearGradient id="canopy-body-{season}" gradientUnits="userSpaceOnUse" x1="700" y1="70" x2="40" y2="540">'
        f'<stop offset="0" stop-color="{canopy_hi_light}"/>'
        f'<stop offset=".20" stop-color="{canopy_hi}"/>'
        f'<stop offset=".46" stop-color="{colors[3]}"/>'
        f'<stop offset=".73" stop-color="{colors[2]}"/>'
        f'<stop offset="1" stop-color="{mix_hex(colors[0], colors[1], 0.45)}"/>'
        '</linearGradient>'
        f'<radialGradient id="canopy-sun-{season}" gradientUnits="userSpaceOnUse" cx="620" cy="190" r="440">'
        f'<stop offset="0" stop-color="{sunward}" stop-opacity=".26"/>'
        f'<stop offset=".52" stop-color="{colors[4]}" stop-opacity=".08"/>'
        f'<stop offset="1" stop-color="{colors[4]}" stop-opacity="0"/>'
        '</radialGradient>'
        f'<radialGradient id="canopy-shade-{season}" gradientUnits="userSpaceOnUse" cx="90" cy="480" r="450">'
        f'<stop offset="0" stop-color="{colors[0]}" stop-opacity=".38"/>'
        f'<stop offset=".56" stop-color="{colors[0]}" stop-opacity=".12"/>'
        f'<stop offset="1" stop-color="{colors[0]}" stop-opacity="0"/>'
        '</radialGradient></defs>'
    )
    out.append(f'<g class="canopy-sway">')
    # A solid base closes the silhouette beneath the painted light.
    for i, (cx, cy, rx, ry, tint) in enumerate(CANOPY_CLUMPS):
        blob = organic_blob(cx + rx * 0.03, cy + ry * 0.08, rx * 0.99, ry * 0.95, 2100 + i, 18, 0.085, 6)
        out.append(f'<path d="{blob}" fill="{colors[1]}" opacity=".98"/>')
    out.append(f'<g clip-path="url(#canopy-shape-{season})">')
    out.append(f'<rect x="0" y="60" width="770" height="480" fill="url(#canopy-body-{season})"/>')
    out.append(f'<rect x="0" y="60" width="770" height="480" fill="url(#canopy-sun-{season})"/>')
    out.append(f'<rect x="0" y="60" width="770" height="480" fill="url(#canopy-shade-{season})"/>')
    # A few broad blooms and shadow pools keep the wash from feeling synthetic.
    for i, (cx, cy, rx, ry, tint) in enumerate(CANOPY_CLUMPS):
        if cy > 360:
            continue
        x = cx + rx * 0.18
        y = cy - ry * 0.22
        blob = organic_blob(x, y, rx * 0.62, ry * 0.42, 2650 + i, 14, 0.16, 5)
        out.append(f'<path d="{blob}" fill="{sunward}" opacity=".10"/>')
    for i, (cx, cy, rx, ry, tint) in enumerate(CANOPY_CLUMPS):
        if cy < 220:
            continue
        x = cx - rx * 0.10
        y = cy + ry * 0.36
        blob = organic_blob(x, y, rx * 0.82, ry * 0.40, 2750 + i, 14, 0.16, 5)
        out.append(f'<path d="{blob}" fill="{colors[0]}" opacity=".10"/>')
    # Soft interior blooms and pockets suggest leaf masses without putting a
    # separate little sphere inside every clump.
    for i, (cx, cy, rx, ry, tint) in enumerate(CANOPY_CLUMPS):
        x = cx + rx * 0.22
        y = cy - ry * 0.24
        blob = organic_blob(x, y, rx * 0.52, ry * 0.34, 2900 + i, 13, 0.16, 4)
        out.append(f'<path d="{blob}" fill="{colors[3]}" opacity=".055"/>')
        x = cx - rx * 0.16
        y = cy + ry * 0.30
        blob = organic_blob(x, y, rx * 0.68, ry * 0.34, 3000 + i, 13, 0.16, 4)
        out.append(f'<path d="{blob}" fill="{colors[1]}" opacity=".05"/>')
    out.append('</g>')
    # Leafy fringe: small leaves follow each mass edge and break the outline.
    for i, (cx, cy, rx, ry, tint) in enumerate(CANOPY_CLUMPS):
        count = 16 if i < 12 else 12
        for j in range(count):
            angle = j / count * math.tau + hash01(i, j, 2201) * 0.45
            wobble = 0.91 + hash01(i, j, 2202) * 0.14
            x = cx + math.cos(angle) * rx * wobble
            y = cy + math.sin(angle) * ry * wobble
            if _inside_other_clump(x, y, i):
                continue
            length = (5.8 + hash01(i, j, 2203) * 5.8) * (0.84 if i > 12 else 1)
            width = 2.6 + hash01(i, j, 2204) * 1.9
            if math.cos(angle) > 0.25 and math.sin(angle) < 0.2:
                fill = colors[_canopy_index(4, tint)]
                opacity = 0.86
            elif math.sin(angle) > 0.35:
                fill = colors[_canopy_index(1, tint)]
                opacity = 0.8
            else:
                fill = colors[_canopy_index(3, tint)]
                opacity = 0.72
            out.append(_leaf_mark(x, y, length, width, math.degrees(angle) + 90, fill, opacity))
            if j % 2 == 0:
                out.append(_leaf_mark(
                    x - math.cos(angle) * 3.2,
                    y - math.sin(angle) * 2.4,
                    length * 0.72,
                    width * 0.78,
                    math.degrees(angle) + 108,
                    fill,
                    opacity * 0.78,
                ))
    # A dense veil of small painted leaves gives the crown its surface
    # texture and breaks up the broad light wash.
    for i, (cx, cy, rx, ry, tint) in enumerate(CANOPY_CLUMPS):
        for j in range(12):
            angle = hash01(i, j, 2810) * math.tau
            r = math.sqrt(hash01(i, j, 2811)) * 0.94
            x = cx + math.cos(angle) * rx * r
            y = cy + math.sin(angle) * ry * r
            lit = math.cos(angle) > -0.15 and math.sin(angle) < 0.2
            fill = colors[_canopy_index(3 if lit else 2, tint)] if season in ("spring", "autumn") else colors[_canopy_index(4 if lit else 3, tint)]
            out.append(_leaf_mark(
                x, y,
                1.6 + hash01(i, j, 2812) * 4.4,
                0.8 + hash01(i, j, 2813) * 1.4,
                hash01(i, j, 2814) * 180,
                fill,
                (0.035 if lit else 0.03) + hash01(i, j, 2815) * 0.04,
            ))
    # A few deep pockets settle under the lowest masses.
    for i, (cx, cy, rx, ry, tint) in enumerate(CANOPY_CLUMPS):
        if cy < 330:
            continue
        x = cx - rx * 0.10
        y = cy + ry * 0.55
        out.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx * 0.56:.1f}" ry="{ry * 0.25:.1f}" fill="{colors[_canopy_index(0, tint)]}" opacity=".14"/>')
    out.append("</g>")
    return "".join(out)


def leaf_clump(cx, cy, rx, ry, pal, seed, tint=0):
    """A small painted leaf cluster for the limbs and low branches."""
    colors = pal["canopy"]
    out = []
    layers = [
        (0.02, 0.08, 1.0, 0.96, 0, 0.95),
        (-0.06, -0.1, 0.82, 0.76, 1, 0.9),
        (-0.2, -0.26, 0.52, 0.46, 2, 0.8),
    ]
    for level, (ox, oy, sx, sy, base, opacity) in enumerate(layers):
        x = cx + rx * ox
        y = cy + ry * oy
        fill = colors[_canopy_index(base, tint)]
        out.append(f'<path d="{organic_blob(x, y, rx * sx, ry * sy, seed + level * 13, 13, 0.11, 5)}" fill="{fill}" opacity="{opacity}"/>')
    for j in range(8):
        angle = j / 8 * math.tau + hash01(seed, j, 2301) * 0.4
        x = cx + math.cos(angle) * rx * 0.94
        y = cy + math.sin(angle) * ry * 0.94
        fill = colors[_canopy_index(3, tint)] if math.sin(angle) < 0.3 else colors[_canopy_index(1, tint)]
        out.append(_leaf_mark(x, y, 3.2 + hash01(seed, j, 2302) * 3.2, 1.5, math.degrees(angle) + 90, fill, 0.85))
    return "".join(out)


def _petal(cx, cy, rx, ry, angle, fill, opacity=0.9):
    return (
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
        f'transform="rotate({angle:.0f} {cx:.1f} {cy:.1f})" fill="{fill}" opacity="{opacity:.2f}"/>'
    )


def _leaf_blade(x, y, length, width, angle, fill, opacity=0.9):
    """A curved, pointed leaf growing from (x, y) at the given angle."""
    dx = math.cos(angle)
    dy = math.sin(angle)
    nx = -dy
    ny = dx
    tip_x = x + dx * length
    tip_y = y + dy * length
    c1x = x + dx * length * 0.45 + nx * width
    c1y = y + dy * length * 0.45 + ny * width
    c2x = x + dx * length * 0.45 - nx * width
    c2y = y + dy * length * 0.45 - ny * width
    d = (
        f"M {x:.1f} {y:.1f} Q {c1x:.1f} {c1y:.1f} {tip_x:.1f} {tip_y:.1f} "
        f"Q {c2x:.1f} {c2y:.1f} {x:.1f} {y:.1f} Z"
    )
    return f'<path d="{d}" fill="{fill}" opacity="{opacity:.2f}"/>'


def blossom_cluster(cx, cy, scale, pal, seed):
    """A froth of small blossoms, soft enough to sit inside the crown."""
    out = []
    for i in range(5):
        angle = i / 5 * math.tau + hash01(seed, i, 3101) * 0.7
        dist = (2.6 + hash01(seed, i, 3102) * 2.4) * scale
        px = cx + math.cos(angle) * dist
        py = cy + math.sin(angle) * dist * 0.7
        fill = "#ffd9e8" if i % 2 else "#ffeaf2"
        out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{(2.5 + hash01(seed, i, 3103) * 1.5) * scale:.1f}" fill="{fill}" opacity=".92"/>')
        if i % 2 == 0:
            out.append(f'<circle cx="{px - 0.8 * scale:.1f}" cy="{py - 0.8 * scale:.1f}" r="{1.1 * scale:.1f}" fill="#fff8fb" opacity=".9"/>')
    out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{3.2 * scale:.1f}" fill="#ffd0e2" opacity=".85"/>')
    out.append(f'<circle cx="{cx - 0.8 * scale:.1f}" cy="{cy - 0.6 * scale:.1f}" r="{1.4 * scale:.1f}" fill="#fff2f7" opacity=".9"/>')
    return "".join(out)


def draw_foliage_life(season, pal):
    if season == "winter":
        return ""
    out = []
    if season == "spring":
        # Blossoms sit in loose sprays along the lit edge of the crown.
        spots = [
            (150, 196, 1.0), (196, 172, 1.15), (248, 148, 0.9),
            (318, 120, 1.1), (382, 108, 0.85), (448, 124, 1.0),
            (516, 160, 1.1), (566, 198, 0.9), (610, 250, 0.8),
            (96, 288, 0.85), (130, 372, 0.9), (60, 344, 0.7),
            (300, 508, 0.8), (392, 486, 0.75),
        ]
        for i, (x, y, sc) in enumerate(spots):
            out.append(blossom_cluster(x, y, sc, pal, 3200 + i))
            for j in range(2):
                ox = (hash01(i, j, 3201) - 0.5) * 22
                oy = (hash01(i, j, 3202) - 0.5) * 16
                out.append(_petal(x + ox, y + oy, 3.4 * sc, 2.4 * sc, hash01(i, j, 3203) * 180, "#ffe1ee", 0.8))
        # Petals come loose and drift toward the meadow.
        for i in range(26):
            x = 84 + hash01(i, 1, 3210) * 590
            y = 210 + hash01(i, 2, 3211) * 330
            drift = 3.5 + hash01(i, 3, 3212) * 5
            out.append(_petal(x, y, drift, drift * 0.58, hash01(i, 4, 3213) * 180, "#ffdcea" if i % 3 else "#ffe9f2", 0.72 + hash01(i, 5, 3214) * 0.2))
    elif season == "summer":
        # Sun catches the waxy top leaves in short, pale arcs.
        for i in range(30):
            x = 74 + hash01(i, 6, 3220) * 590
            y = 120 + hash01(i, 7, 3221) * 340
            length = 4 + hash01(i, 8, 3222) * 9
            d = f"M {x:.1f} {y:.1f} Q {x + length * 0.5:.1f} {y - 2.4:.1f} {x + length:.1f} {y + 0.4:.1f}"
            out.append(f'<path d="{d}" fill="none" stroke="{pal["canopy"][4]}" stroke-width="{1.1 + hash01(i, 9, 3223) * 1.2:.1f}" stroke-linecap="round" opacity="{0.18 + hash01(i, 10, 3224) * 0.2:.2f}"/>')
        for i in range(7):
            x = 180 + hash01(i, 11, 3225) * 430
            y = 200 + hash01(i, 12, 3226) * 200
            out.append(blossom_cluster(x, y, 0.55, pal, 3230 + i))
    elif season == "autumn":
        # A dry fringe hangs from the underside of the crown.
        for i in range(34):
            cx = 110 + hash01(i, 13, 3240) * 560
            base_y = 410 + math.sin(cx / 90) * 26 + hash01(i, 14, 3241) * 26
            length = 3 + hash01(i, 15, 3242) * 6
            lean = (hash01(i, 16, 3243) - 0.5) * 10
            color = pal["canopy"][2 + (i % 3)]
            tip_x = cx + lean
            tip_y = base_y + length
            out.append(f'<path d="M {cx:.1f} {base_y:.1f} L {tip_x:.1f} {tip_y:.1f}" fill="none" stroke="{mix_hex(color, pal["trunk"], 0.3)}" stroke-width="1.1" stroke-linecap="round" opacity=".55"/>')
            out.append(_petal(tip_x + lean * 0.25, tip_y + 1.2, 4.6 + hash01(i, 17, 3244) * 2.2, 2.4, 30 + lean * 4, color, 0.88))
        # Loose leaves tumble down through the clearing.
        for i in range(20):
            x = 120 + hash01(i, 18, 3250) * 600
            y = 280 + hash01(i, 19, 3251) * 360
            angle = hash01(i, 20, 3252) * 360
            fill = pal["canopy"][1 + (i % 3)]
            out.append(_petal(x, y, 4.4 + hash01(i, 21, 3253) * 2.6, 2.4, angle, fill, 0.78))
    elif season == "monsoon":
        # Wet leaf backs flash pale where the rain has polished them.
        for i in range(26):
            x = 92 + hash01(i, 22, 3260) * 560
            y = 140 + hash01(i, 23, 3261) * 330
            length = 5 + hash01(i, 24, 3262) * 10
            d = f"M {x:.1f} {y:.1f} Q {x + length:.1f} {y - 2.6:.1f} {x + length * 1.6:.1f} {y + 1:.1f}"
            out.append(f'<path d="{d}" fill="none" stroke="#d9f1ea" stroke-width="{1.2 + hash01(i, 25, 3263) * 1.4:.1f}" stroke-linecap="round" opacity="{0.2 + hash01(i, 26, 3264) * 0.22:.2f}"/>')
        # Heavy drips leave the lowest leaves in ones and twos.
        for i in range(16):
            x = 150 + hash01(i, 27, 3270) * 470
            y = 330 + hash01(i, 28, 3271) * 150
            length = 7 + hash01(i, 29, 3272) * 13
            out.append(f'<path d="M {x:.1f} {y:.1f} Q {x + 1:.1f} {y + length * 0.6:.1f} {x:.1f} {y + length:.1f}" fill="none" stroke="#e7f7f1" stroke-width="1.6" stroke-linecap="round" opacity="{0.32 + hash01(i, 30, 3273) * 0.24:.2f}"/>')
            out.append(f'<ellipse cx="{x:.1f}" cy="{y + length + 1:.1f}" rx="1.5" ry="2.1" fill="#e7f7f1" opacity=".55"/>')
    return "".join(out)


def draw_vines(season, pal):
    if season == "winter":
        return ""
    out = []
    vines = [
        (398, 374, 44, 0, 0.8), (466, 370, 58, 1, -0.5), (548, 362, 38, 0, 0.6),
        (620, 352, 52, 1, -0.7), (704, 344, 30, 0, 0.4), (760, 336, 24, 1, -0.3),
    ]
    for i, (x, y, length, side, sway) in enumerate(vines):
        d = f"M {x} {y} C {x + sway * 4:.1f} {y + length * 0.3:.1f} {x - sway * 3:.1f} {y + length * 0.68:.1f} {x + sway * 1.5:.1f} {y + length}"
        out.append(f'<path d="{d}" fill="none" stroke="{pal["grass_dark"]}" stroke-width="2.2" stroke-linecap="round" opacity=".82"/>')
        out.append(f'<path d="{d}" fill="none" stroke="{pal["grass_light"]}" stroke-width=".9" stroke-linecap="round" opacity=".3"/>')
        steps = max(2, length // 13)
        for j in range(1, steps + 1):
            t = j / (steps + 1)
            vx = x + sway * 4 * 3 * t * (1 - t) + sway * 1.5 * t * t
            vy = y + length * t
            direction = 1 if (j + side) % 2 else -1
            lx = vx + direction * (4.6 + hash01(i, j, 3280) * 3)
            ly = vy + 1.4
            out.append(_petal(lx, ly, 4.2 + hash01(i, j, 3281) * 2.4, 2.1, 24 * direction + sway * 14, pal["canopy"][2 + (j % 3)], 0.72))
    return "".join(out)


def draw_tree(season, pal):
    back = draw_roots(season, pal) + draw_branches(season, pal, back=True) + draw_trunk(season, pal)
    # The old limb carrying the swing stays visible in front of the leaves.
    limb = [(330, 396), (388, 382), (450, 384), (512, 372), (574, 374), (636, 358), (700, 350), (762, 340), (820, 336)]
    over = draw_branch(limb, 42, 16, pal, season)
    for start, end in [
        ((452, 384), (462, 356)),
        ((574, 374), (586, 344)),
        ((700, 350), (716, 322)),
        ((762, 340), (778, 310)),
        ((512, 372), (522, 400)),
        ((636, 358), (648, 386)),
    ]:
        over += draw_branch([start, end], 12, 5, pal, season)
    # Leaf shelves break up the long limb and give it weight. Several small
    # clumps overlap each other so the foliage wraps the branch instead of
    # sitting on it as one box.
    if season != "winter":
        shelves = [
            (420, 374, 30, 18), (446, 370, 26, 16),
            (516, 366, 28, 17), (540, 362, 24, 15),
            (604, 358, 26, 16), (626, 354, 22, 14),
            (694, 348, 24, 15), (714, 344, 20, 13),
            (768, 338, 20, 13), (786, 334, 16, 11),
        ]
        for i, (cx, cy, rx, ry) in enumerate(shelves):
            over += leaf_clump(cx, cy, rx * 1.24, ry * 1.24, pal, 701 + i, 0)
            if i % 2 == 0:
                over += leaf_clump(cx - 8, cy + 5, rx * 0.82, ry * 0.92, pal, 720 + i, -1)
        # Tuck the bare upward stubs into a chain of small leaf caps so no
        # brown lollipop stems are left poking out of the foliage.
        for i, (cx, cy) in enumerate([(462, 352), (586, 340), (716, 320), (778, 308)]):
            over += leaf_clump(cx, cy, 16, 10, pal, 760 + i, 0)
            over += leaf_clump(cx - 6, cy + 16, 13, 9, pal, 770 + i, 0)
        # A few clusters hang below the limb, connected by short twigs.
        for i, (cx, cy, rx, ry) in enumerate([
            (470, 402, 18, 11), (556, 394, 16, 10),
            (648, 386, 15, 9), (738, 376, 14, 9),
        ]):
            twig, _ = tapered_limb([(cx, cy - 14), (cx + 1.5, cy - 4)], 3.2, 1.8, seed=790 + i)
            over += f'<path d="{twig}" fill="{pal["trunk"]}" opacity=".75"/>'
            over += leaf_clump(cx, cy, rx, ry, pal, 780 + i, -1)
        for i in range(22):
            x = 360 + hash01(i, 11, 702) * 430
            y = 344 + hash01(i, 12, 703) * 50
            color = pal["canopy"][3] if i % 2 else pal["canopy"][1]
            over += _petal(x, y, 3.2 + hash01(i, 13, 704) * 2.4, 1.6, hash01(i, 14, 705) * 180, color, 0.5)
        # Break the long lit stripe along the top of the limb with bark marks.
        for i, (x, y, w) in enumerate([(392, 384, 16), (486, 374, 12), (584, 364, 14), (680, 352, 12), (756, 342, 10)]):
            d = f"M {x} {y - 8} Q {x + w * 0.5:.1f} {y - 10:.1f} {x + w} {y - 7.5:.1f}"
            over += f'<path d="{d}" fill="none" stroke="{pal["trunk_dark"]}" stroke-width="1.6" stroke-linecap="round" opacity=".5"/>'
    over += draw_vines(season, pal)
    return back, over


def flower(x, y, pal, color, size=10):
    """A small wildflower with a leaning stem and five soft petals."""
    cx = x + size / 2
    base_y = y + size + 8
    lean = (hash01(int(x), int(y), 3400) - 0.5) * size * 0.5
    bloom_y = y + size * 0.5
    out = [
        f'<path d="M {cx:.1f} {base_y:.1f} Q {cx + lean * 0.4:.1f} {(base_y + bloom_y) / 2:.1f} {cx + lean:.1f} {bloom_y + 1:.1f}" fill="none" stroke="{pal["grass_dark"]}" stroke-width="{max(1.1, size * 0.16):.1f}" stroke-linecap="round" opacity=".85"/>'
    ]
    for i in range(2):
        side = -1 if i else 1
        ly = base_y - (base_y - bloom_y) * (0.28 + i * 0.22)
        out.append(_petal(cx + side * size * 0.22 + lean * 0.3, ly, size * 0.24, size * 0.1, side * 38, pal["grass_light"], 0.72))
    petal = lighten(color, 0.18)
    for i in range(5):
        angle = i / 5 * math.tau + hash01(int(x), int(y), 3401) * 0.6
        px = cx + lean + math.cos(angle) * size * 0.3
        py = bloom_y + math.sin(angle) * size * 0.22
        out.append(_petal(px, py, size * 0.34, size * 0.21, math.degrees(angle), petal if i % 2 else color, 0.95))
    out.append(f'<circle cx="{cx + lean:.1f}" cy="{bloom_y:.1f}" r="{size * 0.16:.1f}" fill="#fff4cf"/>')
    return "".join(out)


def mushroom(x, y, pal):
    cx = x + 8
    base_y = y + 17
    out = [
        f'<path d="M {cx - 1.6:.1f} {y + 6:.1f} Q {cx - 2.6:.1f} {y + 12:.1f} {cx - 2.2:.1f} {base_y:.1f}" fill="none" stroke="#efe3ce" stroke-width="4.6" stroke-linecap="round"/>',
        f'<path d="{organic_blob(cx, y + 5, 9.4, 6.6, 3410 + x, 12, 0.14, 4)}" fill="{darken(pal["mushroom"], 0.2)}"/>',
        f'<path d="{organic_blob(cx - 0.4, y + 3.4, 8.4, 5.2, 3420 + x, 12, 0.15, 4)}" fill="{pal["mushroom"]}"/>',
        f'<ellipse cx="{cx - 3:.1f}" cy="{y + 2.6:.1f}" rx="3" ry="1.4" fill="{pal["mushroom_dot"]}" opacity=".9" transform="rotate(-18 {cx - 3:.1f} {y + 2.6:.1f})"/>',
        f'<ellipse cx="{cx + 3.4:.1f}" cy="{y + 4.2:.1f}" rx="2" ry="1.1" fill="{pal["mushroom_dot"]}" opacity=".8" transform="rotate(14 {cx + 3.4:.1f} {y + 4.2:.1f})"/>',
    ]
    return "".join(out)


def rock(x, y, pal, scale=1.0):
    cx = x + 15 * scale
    cy = y + 12 * scale
    seed = int(x + y)
    return "".join([
        f'<ellipse cx="{cx:.1f}" cy="{cy + 5 * scale:.1f}" rx="{16 * scale:.1f}" ry="{5 * scale:.1f}" fill="{darken(pal["rock_dark"], 0.2)}" opacity=".55"/>',
        f'<path d="{organic_blob(cx, cy, 16 * scale, 9 * scale, 3430 + seed, 11, 0.12, 4)}" fill="{pal["rock_dark"]}"/>',
        f'<path d="{organic_blob(cx - 1.6 * scale, cy - 1.4 * scale, 12 * scale, 6.4 * scale, 3440 + seed, 11, 0.13, 5)}" fill="{pal["rock"]}"/>',
        f'<ellipse cx="{cx - 4 * scale:.1f}" cy="{cy - 2.6 * scale:.1f}" rx="{4.6 * scale:.1f}" ry="{1.8 * scale:.1f}" fill="#ffffff" opacity=".26"/>',
    ])


def draw_sapling(cx, base_y, scale, pal, season, seed):
    out = []
    height = 46 * scale
    top = (cx + (hash01(seed, 1, 3500) - 0.5) * 9 * scale, base_y - height)
    mid = (cx + (top[0] - cx) * 0.3, base_y - height * 0.55)
    core, center = tapered_limb([(cx, base_y), mid, top], 6.4 * scale, 2.2 * scale, seed=seed)
    out.append(f'<path d="{core}" fill="{pal["trunk"]}"/>')
    out.append(f'<path d="{center}" fill="none" stroke="{pal["trunk_light"]}" stroke-width="{max(1.0, 1.4 * scale):.1f}" stroke-linecap="round" opacity=".4"/>')
    if season == "winter":
        for i, (angle, length) in enumerate([(-2.5, 17), (-0.7, 20), (-1.9, 14)]):
            bx = cx + (top[0] - cx) * (0.45 + i * 0.18)
            by = base_y - height * (0.5 + i * 0.16)
            out.append(winter_twig(bx, by, angle, length * scale, max(2, 3 * scale), 1, pal, seed + i * 7))
    else:
        branches = [
            (mid[0], mid[1], -2.5, 15 * scale),
            (mid[0] + 1.5, mid[1] - 3, -0.7, 18 * scale),
            (top[0], top[1] + 3, -1.85, 12 * scale),
        ]
        for i, (bx, by, angle, length) in enumerate(branches):
            ex = bx + math.cos(angle) * length
            ey = by + math.sin(angle) * length
            limb, _ = tapered_limb([(bx, by), (ex, ey)], max(2.6, 3.4 * scale), 1.4, seed=seed + i)
            out.append(f'<path d="{limb}" fill="{pal["trunk"]}" opacity=".95"/>')
        out.append(leaf_clump(top[0], top[1] + 4, 25 * scale, 17 * scale, pal, seed, 0))
        out.append(leaf_clump(top[0] - 12 * scale, top[1] + 13 * scale, 15 * scale, 10 * scale, pal, seed + 3, -1))
        out.append(leaf_clump(top[0] + 13 * scale, top[1] + 12 * scale, 14 * scale, 9 * scale, pal, seed + 5, 1))
        if season == "spring":
            for i in range(3):
                out.append(blossom_cluster(top[0] - 10 + i * 10 * scale, top[1] + 2 + (i % 2) * 7, 0.7 * scale, pal, seed + 20 + i))
    # Grass tucks the stem into the ground.
    for i in range(4):
        lean = (i - 1.5) * 3.4 * scale
        out.append(f'<path d="M {cx + lean * 0.4:.1f} {base_y:.1f} Q {cx + lean * 0.7:.1f} {base_y - 9 * scale:.1f} {cx + lean:.1f} {base_y - 16 * scale:.1f}" fill="none" stroke="{pal["grass_dark"] if i % 2 else pal["grass"]}" stroke-width="{1.3 * scale:.1f}" stroke-linecap="round" opacity=".8"/>')
    if season == "winter":
        out.append(f'<ellipse cx="{cx:.1f}" cy="{base_y - 1:.1f}" rx="{16 * scale:.1f}" ry="{3.4 * scale:.1f}" fill="#ffffff" opacity=".7"/>')
    return "".join(out)


def draw_bush(cx, cy, pal, season, scale=1.0):
    out = []
    if season == "winter":
        colors = ["#b9d2e2", "#d9e8f3", "#eef7fc"]
        blobs = [
            (cx, cy - 2, 58, 26, 0),
            (cx - 22, cy - 14, 34, 20, 1),
            (cx + 24, cy - 12, 30, 18, 1),
            (cx + 3, cy - 22, 26, 16, 2),
        ]
        for i, (bx, by, rx, ry, tint) in enumerate(blobs):
            out.append(f'<path d="{organic_blob(bx, by, rx * scale, ry * scale, 3600 + i + int(cx), 14, 0.12, 5)}" fill="{colors[tint]}" opacity=".96"/>')
        for i in range(4):
            bx = cx - 24 + i * 15
            by = cy - 26 - (i % 2) * 5
            out.append(f'<path d="M {bx:.1f} {by + 8:.1f} Q {bx + 2:.1f} {by - 3:.1f} {bx + 5:.1f} {by - 11:.1f}" fill="none" stroke="{mix_hex(pal["trunk"], "#8fa8ba", 0.45)}" stroke-width="1.6" stroke-linecap="round" opacity=".65"/>')
        out.append(f'<path d="{organic_blob(cx - 4, cy - 30, 34 * scale, 7 * scale, 3610 + int(cx), 12, 0.16, 4)}" fill="#ffffff" opacity=".9"/>')
        out.append(f'<ellipse cx="{cx:.1f}" cy="{cy + 22:.1f}" rx="{46 * scale:.1f}" ry="{7 * scale:.1f}" fill="#7d98a8" opacity=".28"/>')
        return "".join(out)
    colors = pal["canopy"]
    out.append(f'<ellipse cx="{cx:.1f}" cy="{cy + 22 * scale:.1f}" rx="{52 * scale:.1f}" ry="{8 * scale:.1f}" fill="{darken(pal["grass"], 0.35)}" opacity=".3"/>')
    blobs = [
        (cx, cy, 58, 28, 0),
        (cx - 26, cy - 12, 34, 22, 1),
        (cx + 24, cy - 14, 32, 21, 1),
        (cx + 2, cy - 24, 30, 18, 2),
        (cx - 10, cy - 8, 26, 17, 3),
    ]
    for i, (bx, by, rx, ry, tint) in enumerate(blobs):
        fill = colors[max(0, min(4, tint))]
        out.append(f'<path d="{organic_blob(bx + hash01(i, 1, 3620) * 4, by, rx * scale, ry * scale, 3620 + i + int(cx), 15, 0.1, 5)}" fill="{fill}" opacity=".96"/>')
    for i in range(18):
        angle = i / 18 * math.tau + hash01(i, 2, 3630) * 0.4
        x = cx + math.cos(angle) * 56 * scale
        y = cy + math.sin(angle) * 27 * scale
        fill = colors[4] if math.sin(angle) < -0.2 else colors[1]
        out.append(_petal(x, y, 4.6 * scale, 2.3 * scale, math.degrees(angle) + 90, fill, 0.7))
    for i in range(3):
        out.append(_petal(cx - 18 + i * 17, cy - 30 - (i % 2) * 5, 5 * scale, 2.6 * scale, 14 + i * 37, colors[3], 0.35))
    if season in ("summer", "spring"):
        for i in range(4):
            x = cx - 30 + i * 20
            out.append(flower(x, cy - 20 - (i % 2) * 5, pal, pal["flower"][i % len(pal["flower"])], 7 * scale))
    return "".join(out)


def draw_dock(season, pal):
    out = [
        f'<ellipse cx="510" cy="758" rx="100" ry="8" fill="#07110c" opacity=".18"/>',
        f'<path d="M 424 712 L 596 712 L 601 727 L 419 727 Z" fill="#8a5a2b"/>',
        f'<path d="M 419 727 L 601 727 L 601 734 L 419 734 Z" fill="#6b4a2f"/>',
        f'<path d="M 424 712 L 596 712 L 597 716 L 423 716 Z" fill="#b07a3e"/>',
        f'<path d="M 419 727 L 601 727 L 601 730 L 419 730 Z" fill="#4a3020" opacity=".8"/>',
    ]
    for i in range(8):
        x = 432 + i * 21
        out.append(f'<path d="M {x} 714 Q {x + 2} 721 {x + 1} 727" fill="none" stroke="#6b4a2f" stroke-width="1.2" opacity=".5"/>')
    for x in (430, 586):
        out.append(f'<path d="M {x} 727 L {x + 1} 758" stroke="#4a3020" stroke-width="7" stroke-linecap="round"/>')
        out.append(f'<path d="M {x - 1} 729 L {x} 754" stroke="#6b4a2f" stroke-width="2.4" stroke-linecap="round" opacity=".8"/>')
    out.append(f'<path d="M 500 712 L 500 704" stroke="#4a3020" stroke-width="4" stroke-linecap="round"/>')
    if season == "winter":
        out += [
            f'<path d="M 424 711 L 596 711 L 597 716 L 423 716 Z" fill="#ffffff" opacity=".95"/>',
            f'<path d="M 419 726 L 601 726 L 601 731 L 419 731 Z" fill="#e8f5ff" opacity=".7"/>',
            f'<ellipse cx="430" cy="726" rx="7" ry="4" fill="#ffffff" opacity=".85"/>',
            f'<ellipse cx="586" cy="726" rx="7" ry="4" fill="#ffffff" opacity=".85"/>',
        ]
    return "".join(out)

def butterfly(x, y, color, accent="#fff6d8"):
    """Four soft wings, a curved body, and two antennae."""
    cx = x + 6
    cy = y + 2
    wing = lighten(color, 0.2)
    out = []
    for side in (-1, 1):
        out.append(_petal(cx + side * 4.4, cy - 2.6, 5.4, 3.6, side * -28, wing if side < 0 else color, 0.9))
        out.append(_petal(cx + side * 3.8, cy + 2.8, 3.8, 2.8, side * 22, color, 0.88))
        out.append(_petal(cx + side * 4.2, cy - 2.8, 2.3, 1.7, side * -24, accent, 0.85))
    out.append(f'<path d="M {cx:.1f} {cy - 4.6:.1f} Q {cx + 0.8:.1f} {cy:.1f} {cx:.1f} {cy + 5:.1f}" fill="none" stroke="#3a2a2a" stroke-width="1.6" stroke-linecap="round"/>')
    for side in (-1, 1):
        out.append(f'<path d="M {cx:.1f} {cy - 4.2:.1f} Q {cx + side * 2.6:.1f} {cy - 7:.1f} {cx + side * 4.2:.1f} {cy - 6.4:.1f}" fill="none" stroke="#3a2a2a" stroke-width="0.9" stroke-linecap="round" opacity=".8"/>')
    return "".join(out)


def dragonfly(x, y):
    cx = x + 7
    out = [
        f'<path d="M {cx:.1f} {y + 4:.1f} Q {cx + 1.4:.1f} {y + 12:.1f} {cx:.1f} {y + 21:.1f}" fill="none" stroke="#2d4654" stroke-width="2.4" stroke-linecap="round"/>',
        f'<path d="M {cx:.1f} {y + 6:.1f} Q {cx + 1.2:.1f} {y + 13:.1f} {cx + 0.4:.1f} {y + 19:.1f}" fill="none" stroke="#5c7d8c" stroke-width="1" stroke-linecap="round" opacity=".8"/>',
        f'<ellipse cx="{cx:.1f}" cy="{y + 2:.1f}" rx="2.6" ry="3.4" fill="#2d4654"/>',
        f'<circle cx="{cx - 0.6:.1f}" cy="{y - 1.2:.1f}" r="2.2" fill="#3d6070"/>',
        f'<circle cx="{cx - 1.2:.1f}" cy="{y - 1.8:.1f}" r="0.9" fill="#d8eef4"/>',
    ]
    for i, side in enumerate((-1, 1)):
        out.append(_petal(cx + side * 9, y + 4.4, 9.4, 2.5, side * -12, "#bfe0e8", 0.62))
        out.append(_petal(cx + side * 8.4, y + 9.6, 8.2, 2.1, side * 10, "#d4ecf2", 0.5))
        out.append(f'<path d="M {cx + side * 1.6:.1f} {y + 3.6:.1f} Q {cx + side * 8:.1f} {y + 2.2:.1f} {cx + side * 16:.1f} {y + 3.6:.1f}" fill="none" stroke="#ffffff" stroke-width="0.8" stroke-linecap="round" opacity=".5"/>')
    return "".join(out)


def goose(x, y, scale, color):
    """A flying goose: held wings, long neck, and a small dark head."""
    c = scale
    out = [
        f'<ellipse cx="{x + 2 * c:.1f}" cy="{y:.1f}" rx="{7.6 * c:.1f}" ry="{3.2 * c:.1f}" fill="{color}"/>',
        f'<path d="M {x - 3 * c:.1f} {y - 1 * c:.1f} Q {x - 11 * c:.1f} {y - 12 * c:.1f} {x - 19 * c:.1f} {y - 8 * c:.1f} Q {x - 12 * c:.1f} {y - 4 * c:.1f} {x - 3 * c:.1f} {y + 2.4 * c:.1f} Z" fill="{color}"/>',
        f'<path d="M {x + 5 * c:.1f} {y - 1 * c:.1f} Q {x + 13 * c:.1f} {y - 13 * c:.1f} {x + 21 * c:.1f} {y - 9 * c:.1f} Q {x + 14 * c:.1f} {y - 4 * c:.1f} {x + 6 * c:.1f} {y + 2.4 * c:.1f} Z" fill="{color}"/>',
        f'<path d="M {x + 6 * c:.1f} {y - 1.2 * c:.1f} Q {x + 13 * c:.1f} {y - 5.2 * c:.1f} {x + 16 * c:.1f} {y - 4.4 * c:.1f}" fill="none" stroke="{color}" stroke-width="{2.3 * c:.1f}" stroke-linecap="round"/>',
        f'<circle cx="{x + 17 * c:.1f}" cy="{y - 4.8 * c:.1f}" r="{2.0 * c:.1f}" fill="{color}"/>',
        f'<path d="M {x + 18.8 * c:.1f} {y - 4.8 * c:.1f} L {x + 22.6 * c:.1f} {y - 3.8 * c:.1f} L {x + 18.8 * c:.1f} {y - 3.4 * c:.1f} Z" fill="#c98a3a"/>',
        f'<circle cx="{x + 17.3 * c:.1f}" cy="{y - 5.4 * c:.1f}" r="{0.6 * c:.1f}" fill="#1e1a18"/>',
        f'<path d="M {x - 17 * c:.1f} {y - 8 * c:.1f} Q {x - 11 * c:.1f} {y - 10 * c:.1f} {x - 5 * c:.1f} {y - 2 * c:.1f}" fill="none" stroke="{lighten(color, 0.25)}" stroke-width="{0.9 * c:.1f}" stroke-linecap="round" opacity=".4"/>',
    ]
    return "".join(out)


def japanese_house(season, pal):
    """A small plaster-and-timber farmhouse with a deep tiled roof."""
    plaster = mix_hex("#efe3c4", pal["grass_light"], 0.16)
    if season == "winter":
        plaster = mix_hex(plaster, "#e2edf3", 0.42)
    elif season == "monsoon":
        plaster = mix_hex(plaster, pal["sky"][2], 0.16)
    timber = mix_hex(pal["trunk_dark"], "#3a2a20", 0.32)
    timber_light = lighten(timber, 0.24)
    stone = mix_hex(pal["rock"], "#8d8a7c", 0.4)
    stone_dark = darken(stone, 0.25)
    roof = mix_hex(pal["hill_near"], "#2e3534", 0.62)
    roof_light = lighten(roof, 0.26)
    roof_dark = darken(roof, 0.24)
    paper = mix_hex("#f7e8c4", plaster, 0.24)
    glow = "#ffd17a"
    indigo = mix_hex("#2d4d68", pal["water"], 0.2)
    timber_warm = mix_hex("#8a5b35", pal["trunk"], 0.28)
    out = ['<g class="japanese-house" transform="translate(1240 706) scale(1.02)">']
    # Soft ground shadow and the stone footing.
    out.append(f'<ellipse cx="0" cy="7" rx="88" ry="11" fill="{darken(pal["grass_dark"], 0.3)}" opacity=".28"/>')
    out.append(f'<path d="M -78 -3 Q -68 -9 -54 -6 L 56 -6 Q 70 -9 80 -2 L 78 6 Q 32 11 -10 10 Q -54 10 -78 6 Z" fill="{stone_dark}"/>')
    out.append(f'<path d="M -74 -2 Q -62 -6 -50 -4 L 54 -4 Q 66 -6 76 -1 L 74 4 Q 24 8 -18 7 Q -56 7 -74 4 Z" fill="{stone}"/>')
    # Veranda planks and the posts that carry the eave.
    out.append(f'<path d="M -74 -10 Q -4 -15 74 -10 L 74 -2 Q 0 3 -74 -2 Z" fill="{timber_warm}"/>')
    out.append(f'<path d="M -70 -9 Q 0 -13 70 -9 L 70 -6 Q 0 -2 -70 -6 Z" fill="{lighten(timber_warm, 0.18)}" opacity=".7"/>')
    for px in (-66, -34, 34, 66):
        out.append(f'<path d="M {px} -10 L {px} -47" stroke="{timber}" stroke-width="4.2" stroke-linecap="round"/>')
        out.append(f'<path d="M {px - 1.2} -10 L {px - 1.2} -46" stroke="{timber_light}" stroke-width="1.2" stroke-linecap="round" opacity=".55"/>')
    # Plaster body, with a dark interior behind the open doorway.
    out.append(f'<path d="M -62 -10 L -62 -73 Q 0 -79 62 -73 L 62 -10 Z" fill="{plaster}"/>')
    out.append(f'<path d="M -62 -10 L -62 -73 Q 0 -79 62 -73 L 62 -10 Z" fill="none" stroke="{timber}" stroke-width="4"/>')
    out.append(f'<path d="M -14 -14 L -14 -64 L 14 -64 L 14 -14 Z" fill="#33241b"/>')
    out.append(f'<ellipse cx="0" cy="-38" rx="11" ry="18" fill="{glow}" opacity=".2"/>')
    out.append(f'<path d="M -58 -64 L 58 -64" stroke="{timber}" stroke-width="4" stroke-linecap="round"/>')
    out.append(f'<path d="M -58 -38 L 58 -38" stroke="{timber}" stroke-width="3" stroke-linecap="round" opacity=".9"/>')
    # Shoji panels: paper, fine mullions, and a soft interior light.
    for i, x0 in enumerate((-56, -34, 16, 38)):
        x1 = x0 + 18
        y0, y1 = -61, -16
        out.append(f'<path d="M {x0} {y0} L {x1} {y0} L {x1} {y1} L {x0} {y1} Z" fill="{paper}" opacity=".94"/>')
        out.append(f'<path d="M {x0} {y0} L {x1} {y0} L {x1} {y1} L {x0} {y1} Z" fill="none" stroke="{timber}" stroke-width="2.1"/>')
        out.append(f'<path d="M {x0 + 9} {y0} L {x0 + 9} {y1} M {x0} {y0 + 15} L {x1} {y0 + 15} M {x0} {y0 + 30} L {x1} {y0 + 30}" stroke="{timber}" stroke-width="1" opacity=".7"/>')
        out.append(f'<path d="M {x0 + 2} {y0 + 2} L {x1 - 2} {y0 + 2} L {x1 - 2} {y0 + 13} L {x0 + 2} {y0 + 13} Z" fill="{glow}" opacity=".24"/>')
    # Noren curtain over the doorway, with a simple family crest.
    out.append(f'<path d="M -21 -65 Q 0 -68 21 -65 L 21 -37 Q 12 -34 7 -37 L 6 -57 L 1 -37 Q -2 -34 -6 -37 L -7 -57 L -12 -37 Q -17 -34 -21 -37 Z" fill="{indigo}" opacity=".96"/>')
    out.append(f'<circle cx="0" cy="-51" r="5.4" fill="{mix_hex(paper, "#ffffff", 0.4)}" opacity=".9"/>')
    out.append(f'<circle cx="0" cy="-51" r="3.1" fill="none" stroke="{indigo}" stroke-width="1.1" opacity=".8"/>')
    # Gable wall and round attic window.
    out.append(f'<path d="M -54 -72 L 0 -112 L 54 -72 Z" fill="{plaster}"/>')
    out.append(f'<path d="M -54 -72 L 0 -112 L 54 -72" fill="none" stroke="{timber}" stroke-width="4" stroke-linejoin="round"/>')
    out.append(f'<path d="M -20 -79 L 0 -101 L 20 -79" fill="none" stroke="{timber}" stroke-width="2.4" opacity=".8"/>')
    out.append(f'<circle cx="0" cy="-88" r="8" fill="{glow}" opacity=".42"/>')
    out.append(f'<circle cx="0" cy="-88" r="8" fill="none" stroke="{timber}" stroke-width="2.4"/>')
    out.append(f'<path d="M -8 -88 H 8 M 0 -96 V -80" stroke="{timber}" stroke-width="1.4"/>')
    # Deep, swooping roof. The gradient keeps the tiles from going flat.
    out.append(f'<defs><linearGradient id="house-roof-{season}" gradientUnits="userSpaceOnUse" x1="0" y1="-128" x2="0" y2="-62">'
               f'<stop offset="0" stop-color="{roof_light}"/>'
               f'<stop offset=".52" stop-color="{roof}"/>'
               f'<stop offset="1" stop-color="{roof_dark}"/></linearGradient></defs>')
    out.append(f'<path d="M -106 -66 C -94 -80 -76 -78 -56 -83 L -22 -111 L -10 -124 Q 0 -128 10 -124 L 22 -111 L 56 -83 C 76 -78 94 -80 106 -66 C 90 -56 72 -59 54 -66 L 0 -97 L -54 -66 C -72 -59 -90 -56 -106 -66 Z" fill="{roof_dark}" transform="translate(0 4)"/>')
    out.append(f'<path d="M -106 -66 C -94 -80 -76 -78 -56 -83 L -22 -111 L -10 -124 Q 0 -128 10 -124 L 22 -111 L 56 -83 C 76 -78 94 -80 106 -66 C 90 -56 72 -59 54 -66 L 0 -97 L -54 -66 C -72 -59 -90 -56 -106 -66 Z" fill="url(#house-roof-{season})"/>')
    # The sunward slope catches a thin, warm edge.
    out.append(f'<path d="M 10 -124 L 22 -111 L 56 -83 C 76 -78 94 -80 106 -66" fill="none" stroke="{mix_hex(roof_light, pal["sun_glow"], 0.28)}" stroke-width="2.2" stroke-linecap="round" opacity=".44"/>')
    # Tile courses run down the slope; a few cross courses catch the light.
    for i in range(-4, 5):
        t = i / 4
        tx = t * 23
        bx = t * 96
        ty = -121 + abs(t) * 5
        by = -67 - abs(t) * 2
        cx = t * 48
        out.append(f'<path d="M {tx:.1f} {ty:.1f} Q {cx:.1f} {(ty + by) / 2:.1f} {bx:.1f} {by:.1f}" fill="none" stroke="{roof_light}" stroke-width="1.1" opacity=".22"/>')
    for j in range(3):
        y0 = -74 - j * 10
        out.append(f'<path d="M {-82 + j * 12} {y0 - 2} Q 0 {y0 + 8 - j * 4} {82 - j * 12} {y0 - 2}" fill="none" stroke="{roof_dark}" stroke-width="1.1" opacity=".3"/>')
    # A short ridge beam caps the roof; small scrolls finish each end.
    out.append(f'<path d="M -16 -123 Q 0 -128 16 -123" fill="none" stroke="{roof_dark}" stroke-width="6" stroke-linecap="round"/>')
    out.append(f'<path d="M -13 -125 Q 0 -129 13 -125" fill="none" stroke="{roof_light}" stroke-width="1.8" stroke-linecap="round" opacity=".55"/>')
    for sx in (-17, 17):
        sgn = -1 if sx > 0 else 1
        out.append(f'<path d="M {sx} -123 Q {sx + sgn * 5} -128 {sx + sgn * 9} -123" fill="none" stroke="{roof_dark}" stroke-width="2.6" stroke-linecap="round"/>')
    # Pale eave board and the warm paper lantern hanging from it.
    out.append(f'<path d="M -104 -65 Q 0 -57 104 -65" fill="none" stroke="{timber_warm}" stroke-width="4" stroke-linecap="round"/>')
    out.append(f'<path d="M -100 -63 Q 0 -55 100 -63" fill="none" stroke="{lighten(timber_warm, 0.2)}" stroke-width="1.2" stroke-linecap="round" opacity=".6"/>')
    out.append(f'<path d="M 57 -61 L 57 -48" stroke="{timber}" stroke-width="1.2"/>')
    out.append(f'<ellipse cx="57" cy="-41" rx="4.6" ry="7.6" fill="{glow}" opacity=".28"/>')
    out.append(f'<path d="M 52 -46 Q 57 -49 62 -46 L 61 -34 Q 57 -31 53 -34 Z" fill="#f6dfae"/>')
    out.append(f'<path d="M 53 -43 L 61 -43 M 53 -40 L 61 -40 M 53 -37 L 61 -37" stroke="#c98f4d" stroke-width=".7" opacity=".7"/>')
    out.append(f'<path d="M 57 -49 L 57 -46 M 57 -34 L 57 -31" stroke="{timber}" stroke-width="1.2"/>')
    # Stone lantern beside the veranda.
    out.append(f'<path d="M 88 -1 Q 82 -4 84 -10 L 94 -10 Q 98 -4 92 -1 Z" fill="{stone_dark}"/>')
    out.append(f'<path d="M 86 -10 L 88 -31 L 92 -31 L 94 -10 Z" fill="{stone}"/>')
    out.append(f'<path d="M 84 -31 L 96 -31 L 94 -38 L 86 -38 Z" fill="{stone_dark}"/>')
    out.append(f'<path d="M 85 -38 L 95 -38 L 95 -46 L 85 -46 Z" fill="{stone}"/>')
    out.append(f'<path d="M 87 -42 L 93 -42 L 93 -45 L 87 -45 Z" fill="{glow}" opacity=".55"/>')
    out.append(f'<path d="M 80 -46 Q 90 -50 100 -46 L 97 -51 L 83 -51 Z" fill="{stone_dark}"/>')
    out.append(f'<circle cx="90" cy="-54" r="2.6" fill="{stone}"/>')
    out.append(f'<path d="M 90 -56 Q 89 -60 91 -62" fill="none" stroke="{stone_dark}" stroke-width="1.4" stroke-linecap="round"/>')
    # A cat sleeps on the warm boards of the veranda.
    cat = mix_hex("#f0ddbd", pal["sun_glow"], 0.08)
    cat_patch = mix_hex("#c98245", pal["trunk"], 0.16)
    cat_line = mix_hex(cat_patch, "#4a3122", 0.45)
    out.append('<g class="veranda-cat">')
    out.append(f'<ellipse cx="33" cy="-7.7" rx="10.2" ry="2.2" fill="{pal["trunk_dark"]}" opacity=".2"/>')
    out.append(f'<path d="M 25 -13 Q 26 -17 31 -16 Q 37.6 -15.2 40 -11 Q 40 -8 35 -8 L 27 -8 Q 24 -9 25 -13 Z" fill="{cat}" stroke="{cat_line}" stroke-width=".6" opacity=".98"/>')
    out.append(f'<circle cx="28.6" cy="-11.4" r="3.8" fill="{cat}" stroke="{cat_line}" stroke-width=".5"/>')
    out.append(f'<path d="M 25 -9 Q 20 -8 20 -12 Q 20 -15 24 -14" fill="none" stroke="{cat}" stroke-width="2.6" stroke-linecap="round"/>')
    out.append(f'<path d="M 25 -9 Q 20 -8 20 -12 Q 20 -15 24 -14" fill="none" stroke="{cat_line}" stroke-width=".5" stroke-linecap="round" opacity=".5"/>')
    out.append(f'<circle cx="39.5" cy="-12.8" r="3.5" fill="{cat}" stroke="{cat_line}" stroke-width=".6"/>')
    out.append(f'<path d="M 36.9 -15.1 L 37.2 -18.1 L 39.4 -15.6 Z" fill="{cat}" stroke="{cat_line}" stroke-width=".45"/>')
    out.append(f'<path d="M 40.5 -15.9 L 42.1 -18.2 L 42.5 -15.1 Z" fill="{cat}" stroke="{cat_line}" stroke-width=".45"/>')
    out.append(f'<path d="M 29 -15 Q 32.2 -17 35 -14.4 Q 33 -12 29 -13.4 Z" fill="{cat_patch}" opacity=".82"/>')
    out.append(f'<circle cx="40.4" cy="-14.2" r="1.2" fill="{cat_patch}" opacity=".72"/>')
    out.append(f'<ellipse cx="40.3" cy="-11.5" rx="1.7" ry="1.1" fill="#fff8ec" opacity=".92"/>')
    out.append(f'<path d="M 38.7 -13.2 Q 39.4 -12.6 40.1 -13.2" fill="none" stroke="{cat_line}" stroke-width=".55" stroke-linecap="round"/>')
    out.append(f'<circle cx="40.9" cy="-12" r=".38" fill="#b07a5a"/>')
    out.append(f'<ellipse cx="35.2" cy="-8.5" rx="2.1" ry=".85" fill="{cat}"/>')
    out.append('</g>')
    # Potted ferns and a broom make the veranda edge feel used.
    for i, (px, py, sc) in enumerate([(66, -9, 1.0), (74.5, -8, 0.82)]):
        pot = mix_hex("#a9603a", pal["trunk"], 0.2)
        out.append(f'<path d="M {px - 3.4 * sc:.1f} {py + 1:.1f} L {px + 3.4 * sc:.1f} {py + 1:.1f} L {px + 2.2 * sc:.1f} {py - 5 * sc:.1f} L {px - 2.2 * sc:.1f} {py - 5 * sc:.1f} Z" fill="{pot}"/>')
        out.append(f'<path d="M {px - 2.8 * sc:.1f} {py - 4.4 * sc:.1f} L {px + 2.8 * sc:.1f} {py - 4.4 * sc:.1f}" stroke="{lighten(pot, 0.2)}" stroke-width="1" opacity=".6"/>')
        for k in range(5):
            a = -1.9 + k * 0.75
            out.append(_leaf_blade(px + math.cos(a) * 2.4 * sc, py - 5 * sc + math.sin(a) * 1.2 * sc, 7 * sc, 3.2 * sc, a, pal["canopy"][2] if season != "winter" else "#9fb6bd", 0.9))
    out.append(f'<path d="M -72 -8 L -68 -38" stroke="{mix_hex("#a98a5a", pal["trunk"], 0.25)}" stroke-width="2.4" stroke-linecap="round"/>')
    out.append(f'<path d="M -70 -10 L -76 -2 M -69 -8 L -64 0 M -71 -6 L -78 0 M -70 0 L -66 2" stroke="{pal["grass_dark"] if season != "winter" else "#b9c9d3"}" stroke-width="1.1" stroke-linecap="round" opacity=".78"/>')
    # Geta wait by the door.
    for gx in (17.5, 21.5):
        out.append(f'<path d="M {gx} -2.6 l 4.4 0.6 l 0 1.4 l -4.4 -0.6 Z" fill="{mix_hex(pal["trunk_dark"], "#7a5a3a", 0.25)}"/>')
        out.append(f'<path d="M {gx + 0.8} -2.4 l 0 -1.6 M {gx + 3.2} -1.9 l 0 -1.6" stroke="{pal["trunk_dark"]}" stroke-width=".7"/>')
    # A clipped garden pine softens the left corner.
    out.append(f'<path d="M -90 0 Q -96 -20 -88 -36 Q -82 -48 -73 -54" fill="none" stroke="{pal["trunk_dark"]}" stroke-width="5" stroke-linecap="round"/>')
    for i, (cx, cy, rx, ry) in enumerate([(-80, -52, 18, 7), (-94, -42, 20, 8), (-73, -34, 16, 6), (-86, -24, 15, 6)]):
        out.append(f'<path d="{organic_blob(cx, cy, rx, ry, 2600 + i, 13, 0.14, 4)}" fill="{mix_hex(pal["pine"], pal["canopy"][2], 0.25)}" opacity=".95"/>')
        out.append(f'<ellipse cx="{cx - 3:.1f}" cy="{cy - 3:.1f}" rx="{rx * 0.45:.1f}" ry="{ry * 0.32:.1f}" fill="{lighten(pal["canopy"][3], 0.12)}" opacity=".35"/>')
    if season == "winter":
        out.append(f'<path d="M -104 -67 C -92 -80 -74 -78 -56 -83 L -22 -111 L -10 -124 Q 0 -128 10 -124 L 22 -111 L 56 -83 C 74 -78 92 -80 104 -67 C 84 -65 68 -67 54 -72 L 0 -101 L -54 -72 C -68 -67 -86 -64 -104 -67 Z" fill="#ffffff" opacity=".9"/>')
        out.append(f'<path d="M -85 -46 Q -80 -49 -75 -46" fill="none" stroke="#ffffff" stroke-width="3" stroke-linecap="round"/>')
        out.append(f'<path d="M 84 -47 Q 90 -50 96 -47" fill="none" stroke="#ffffff" stroke-width="3" stroke-linecap="round"/>')
        out.append(f'<ellipse cx="90" cy="-52" rx="6" ry="2.2" fill="#ffffff" opacity=".9"/>')
    out.append(house_seasonal_dressing(season, pal))
    out.append(house_light(season, pal))
    out.append('</g>')
    return "".join(out)


WALL_Y = 526
WALL_X0 = 822
WALL_X1 = 1448


def draw_hillside_wall(season, pal):
    """A dry-stone terrace wall holds the upper meadow above the hamlet."""
    y = WALL_Y
    x0, x1 = WALL_X0, WALL_X1
    out = []
    # A dry-stone retaining wall carries the shelf above the meadow.
    stone = mix_hex(pal["rock"], pal["shore"], 0.3)
    stone_light = lighten(stone, 0.2)
    stone_dark = darken(stone, 0.26)
    if season == "winter":
        stone = mix_hex(stone, pal["sky"][2], 0.28)
        stone_light = mix_hex(stone, "#ffffff", 0.34)
        stone_dark = mix_hex(stone, "#4f687b", 0.35)
    wall_top = y + 17
    wall_bottom = y + 41
    out.append(f'<path d="M {x0 + 6} {wall_top} Q 1110 {wall_top + 4} {x1} {wall_top + 1} L {x1} {wall_bottom} Q 1110 {wall_bottom + 3} {x0 + 6} {wall_bottom - 2} Z" fill="{stone_dark}"/>')
    for row in range(3):
        yy = wall_top + row * 8.2
        xx = x0 + 8 - (row % 2) * 9
        k = 0
        while xx < x1 - 2:
            w = 14 + hash01(row * 40 + k, 1, 3110) * 12
            h = 6.4 + hash01(row * 40 + k, 2, 3111) * 2.6
            bow = (hash01(row * 40 + k, 3, 3112) - 0.5) * 2
            top = yy - 1.2 * math.sin((xx - x0) / 90 + row)
            d = (f"M {xx + 0.8:.1f} {top + 0.8:.1f} "
                 f"Q {xx + w * 0.45:.1f} {top - 1.4:.1f} {xx + w - 0.6:.1f} {top + 0.4:.1f} "
                 f"L {xx + w - 1.4:.1f} {top + h + bow:.1f} "
                 f"Q {xx + w * 0.4:.1f} {top + h + 1.2 + bow:.1f} {xx + 0.8:.1f} {top + h - 0.4:.1f} Z")
            fill = stone_light if (row + k) % 4 == 0 else stone
            out.append(f'<path d="{d}" fill="{fill}" stroke="{stone_dark}" stroke-width=".7" opacity=".97"/>')
            if (row * 7 + k) % 5 == 0 and season != "winter":
                out.append(f'<path d="{organic_blob(xx + w * 0.5, top + h - 0.6, w * 0.3, 1.8, 3200 + row * 40 + k, 8, 0.22, 4)}" fill="{pal["grass_dark"]}" opacity=".45"/>')
            if season == "winter" and row == 0:
                out.append(f'<path d="M {xx + 1:.1f} {top + 0.6:.1f} Q {xx + w * 0.45:.1f} {top - 1.8:.1f} {xx + w - 0.8:.1f} {top + 0.2:.1f}" fill="none" stroke="#ffffff" stroke-width="1.5" stroke-linecap="round" opacity=".78"/>')
            xx += w + 1.4
            k += 1
    # A short flight of worn steps climbs from the meadow to the line.
    sx = 906
    for i in range(8):
        sy = wall_top + 0.5 + i * 7.2
        half = 10 + i * 2.15
        out.append(f'<path d="M {sx - half - 1.2:.1f} {sy - 1:.1f} L {sx + half + 1.2:.1f} {sy - 1:.1f} L {sx + half + 2.6:.1f} {sy + 5.8:.1f} L {sx - half - 2.6:.1f} {sy + 5.8:.1f} Z" fill="{stone_dark}"/>')
        out.append(f'<path d="M {sx - half + 1:.1f} {sy + 0.3:.1f} L {sx + half - 1:.1f} {sy + 0.3:.1f} L {sx + half + 0.8:.1f} {sy + 3.9:.1f} L {sx - half - 0.8:.1f} {sy + 3.9:.1f} Z" fill="{stone_light if i % 2 else stone}"/>')
        out.append(f'<path d="M {sx - half + 2:.1f} {sy + 0.9:.1f} Q {sx:.1f} {sy - 0.8:.1f} {sx + half - 2:.1f} {sy + 0.9:.1f}" fill="none" stroke="{mix_hex(stone_light, "#ffffff", 0.25)}" stroke-width=".8" stroke-linecap="round" opacity=".55"/>')
        if season == "winter":
            out.append(f'<path d="M {sx - half + 2:.1f} {sy + 0.4:.1f} L {sx + half - 2:.1f} {sy + 0.4:.1f}" stroke="#ffffff" stroke-width="1.6" stroke-linecap="round" opacity=".85"/>')
    # The lowest treads settle into a worn patch of ground.
    out.append(f'<path d="M {sx - 28:.1f} {wall_top + 58.5:.1f} Q {sx:.1f} {wall_top + 54:.1f} {sx + 28:.1f} {wall_top + 58.5:.1f} Q {sx + 24:.1f} {wall_top + 63:.1f} {sx:.1f} {wall_top + 64:.1f} Q {sx - 24:.1f} {wall_top + 63:.1f} {sx - 28:.1f} {wall_top + 58.5:.1f} Z" fill="{mix_hex(pal["soil"], stone, 0.45)}" opacity=".8"/>')
    # Weeds and snow gather along the foot of the wall.
    for i in range(34):
        gx = x0 + 14 + hash01(i, 4, 3120) * (x1 - x0 - 28)
        gy = wall_bottom - 0.5 + math.sin((gx - x0) / 70) * 1.6
        if season == "winter":
            out.append(f'<ellipse cx="{gx:.1f}" cy="{gy:.1f}" rx="{5 + hash01(i, 5, 3121) * 10:.1f}" ry="{1.8 + hash01(i, 6, 3122) * 1.6:.1f}" fill="#ffffff" opacity=".8"/>')
        else:
            h = 5 + hash01(i, 7, 3123) * 9
            color = pal["grass_dark"] if i % 3 else pal["grass"]
            out.append(f'<path d="M {gx:.1f} {gy:.1f} q {-1.4 + hash01(i, 8, 3124) * 2.8:.1f} {-h * 0.5:.1f} {0.6 + hash01(i, 9, 3125) * 2.4:.1f} {-h:.1f}" fill="none" stroke="{color}" stroke-width="1.2" stroke-linecap="round" opacity=".65"/>')
    # A low fringe of grasses and shrubs crowns the old wall.
    if season == "winter":
        out.append(f'<path d="M {x0 + 8} {wall_top - 1} Q 1110 {wall_top + 2} {x1 - 4} {wall_top - 1}" fill="none" stroke="#ffffff" stroke-width="3.2" stroke-linecap="round" opacity=".9"/>')
        for i in range(18):
            gx = x0 + 16 + hash01(i, 4, 3430) * (x1 - x0 - 32)
            out.append(f'<ellipse cx="{gx:.1f}" cy="{wall_top - 1 - hash01(i, 5, 3431) * 2:.1f}" rx="{5 + hash01(i, 6, 3432) * 9:.1f}" ry="{1.8 + hash01(i, 7, 3433) * 1.4:.1f}" fill="#ffffff" opacity=".85"/>')
    else:
        for i in range(30):
            gx = x0 + 14 + hash01(i, 4, 3440) * (x1 - x0 - 28)
            gh = 6 + hash01(i, 5, 3441) * 12
            lean = (hash01(i, 6, 3442) - 0.5) * 4
            color = pal["grass"] if i % 4 else pal["grass_light"]
            out.append(f'<path d="M {gx:.1f} {wall_top - 1:.1f} q {lean * 0.5:.1f} {-gh * 0.55:.1f} {lean:.1f} {-gh:.1f}" fill="none" stroke="{color}" stroke-width="1.2" stroke-linecap="round" opacity=".8"/>')
        for i in range(5):
            bx = x0 + 60 + i * 112 + hash01(i, 8, 3443) * 26
            by = wall_top - 4 - hash01(i, 9, 3444) * 3
            rx = 12 + hash01(i, 10, 3445) * 10
            ry = 5 + hash01(i, 11, 3446) * 3
            out.append(f'<path d="{organic_blob(bx, by, rx, ry, 3450 + i, 12, 0.18, 4)}" fill="{pal["canopy"][1] if season == "autumn" else pal["grass_dark"]}" opacity=".85"/>')
            out.append(f'<path d="{organic_blob(bx - rx * 0.15, by - ry * 0.55, rx * 0.6, ry * 0.55, 3460 + i, 11, 0.2, 4)}" fill="{pal["canopy"][2] if season == "autumn" else pal["grass"]}" opacity=".8"/>')
            if season in ("spring", "summer"):
                for k in range(3):
                    fx = bx - rx * 0.5 + k * rx * 0.5
                    fy = by - ry - 1
                    out.append(f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="1.5" fill="{pal["canopy"][4] if season == "spring" else pal["canopy"][-1]}" opacity=".85"/>')
    return "".join(out)


def house_seasonal_dressing(season, pal):
    """Small seasonal cues around the farmhouse, all in local coordinates."""
    out = []
    glow = "#ffd17a"
    if season == "spring":
        # A blossom branch leans over the roof from the pond side.
        branch = "M -126 6 Q -120 -30 -108 -62 Q -94 -98 -74 -124 Q -58 -145 -38 -153"
        out.append(f'<path d="{branch}" fill="none" stroke="{pal["trunk_dark"]}" stroke-width="4.2" stroke-linecap="round"/>')
        for i, (x0, y0, x1, y1) in enumerate([
            (-94, -104, -112, -128), (-78, -128, -58, -146), (-55, -144, -34, -160),
            (-104, -78, -122, -92), (-88, -88, -72, -104),
        ]):
            out.append(f'<path d="M {x0} {y0} Q {(x0 + x1) / 2:.1f} {y0 - 8:.1f} {x1} {y1}" fill="none" stroke="{pal["trunk_dark"]}" stroke-width="2.2" stroke-linecap="round"/>')
        for i, (bx, by, sc) in enumerate([
            (-34, -158, 0.75), (-56, -146, 0.8), (-74, -128, 0.7), (-94, -106, 0.65),
            (-112, -88, 0.55), (-124, -66, 0.48), (-60, -128, 0.55),
        ]):
            out.append(blossom_cluster(bx, by, sc, pal, 3300 + i))
        for i in range(12):
            px = -100 + hash01(i, 1, 3301) * 110
            py = -66 - hash01(i, 2, 3302) * 55
            out.append(f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{1.5 + hash01(i, 3, 3303):.1f}" ry="1" fill="{pal["canopy"][4]}" opacity=".55" transform="rotate({i * 27} {px:.1f} {py:.1f})"/>')
    elif season == "summer":
        # Morning glories climb a bamboo trellis at the sunny corner.
        for px in (60, 78):
            out.append(f'<path d="M {px} 4 Q {px - 1} -26 {px - 3} -58" fill="none" stroke="#8f7445" stroke-width="2.2" stroke-linecap="round"/>')
            out.append(f'<path d="M {px - 0.7} 2 Q {px - 1.7} -26 {px - 3.7} -57" fill="none" stroke="#c3a76c" stroke-width="0.8" stroke-linecap="round" opacity=".55"/>')
        out.append(f'<path d="M 58 -40 Q 69 -44 80 -39" fill="none" stroke="#8f7445" stroke-width="1.8" stroke-linecap="round"/>')
        vine = "M 66 6 Q 55 -16 58 -38 Q 62 -54 52 -66 Q 45 -74 50 -82"
        out.append(f'<path d="{vine}" fill="none" stroke="{pal["grass_dark"]}" stroke-width="1.5" stroke-linecap="round"/>')
        for i in range(9):
            t = i / 8
            vx = 66 - 16 * math.sin(t * math.pi * 1.4)
            vy = 6 - t * 88
            out.append(_leaf_blade(vx, vy, 6.5, 3.4, -0.7 + i * 0.22, pal["canopy"][2], 0.88))
        for i, (fx, fy) in enumerate([(54, -64), (49, -79), (62, -50), (58, -32), (69, -44)]):
            for k in range(5):
                a = k * math.tau / 5 + i * 0.2
                out.append(f'<ellipse cx="{fx + math.cos(a) * 2.8:.1f}" cy="{fy + math.sin(a) * 2.8:.1f}" rx="2" ry="2.9" fill="{pal["water"]}" opacity=".92" transform="rotate({math.degrees(a) + 90:.1f} {fx + math.cos(a) * 2.8:.1f} {fy + math.sin(a) * 2.8:.1f})"/>')
            out.append(f'<circle cx="{fx}" cy="{fy}" r="1.5" fill="#f7f1d8"/>')
        # A glass wind chime under the eave.
        out.append(f'<path d="M 30 -66 L 30 -59" stroke="{pal["trunk_dark"]}" stroke-width="0.9"/>')
        out.append(f'<path d="M 26 -59 Q 30 -62 34 -59 L 33 -52 Q 30 -49 27 -52 Z" fill="{mix_hex(pal["water_light"], "#ffffff", 0.2)}" opacity=".75"/>')
        out.append(f'<path d="M 30 -50 L 30 -42" stroke="{pal["trunk_dark"]}" stroke-width="0.7"/>')
        out.append(f'<path d="M 28 -42 L 32 -42 L 31 -35 L 29 -35 Z" fill="#f6edcf" opacity=".9"/>')
    elif season == "autumn":
        # A persimmon branch hangs over the storehouse, and fruit dries under the eave.
        out.append(f'<path d="M 126 0 Q 122 -36 110 -66 Q 102 -86 84 -104" fill="none" stroke="{pal["trunk_dark"]}" stroke-width="3.4" stroke-linecap="round"/>')
        out.append(f'<path d="M 112 -56 Q 102 -70 88 -76 M 106 -78 Q 118 -90 126 -100" fill="none" stroke="{pal["trunk_dark"]}" stroke-width="1.8" stroke-linecap="round"/>')
        for i, (fx, fy, r) in enumerate([(85, -102, 5.4), (95, -86, 5), (107, -70, 5.6), (119, -100, 4.6), (112, -52, 4.8)]):
            out.append(f'<circle cx="{fx}" cy="{fy}" r="{r}" fill="{pal["canopy"][3]}"/>')
            out.append(f'<circle cx="{fx - 1.4}" cy="{fy - 1.6}" r="{r * 0.58:.1f}" fill="{lighten(pal["canopy"][4], 0.1)}" opacity=".55"/>')
            out.append(f'<path d="M {fx - 3} {fy - r + 1} L {fx} {fy - r - 2} L {fx + 3} {fy - r + 1}" fill="none" stroke="{pal["canopy"][0]}" stroke-width="1.1" stroke-linecap="round"/>')
        for i, hx in enumerate((36, 45, 54)):
            out.append(f'<path d="M {hx} -64 L {hx} -47" stroke="#7a5a3a" stroke-width="0.8"/>')
            out.append(f'<circle cx="{hx}" cy="-44" r="4.2" fill="{pal["canopy"][3]}"/>')
            out.append(f'<circle cx="{hx - 1}" cy="-45.2" r="2.2" fill="{lighten(pal["canopy"][4], 0.12)}" opacity=".55"/>')
        for i in range(10):
            lx = -82 + hash01(i, 6, 3310) * 180
            ly = -70 + hash01(i, 7, 3311) * 18
            out.append(f'<ellipse cx="{lx:.1f}" cy="{ly:.1f}" rx="{2.2 + hash01(i, 8, 3312) * 1.6:.1f}" ry="1.1" fill="{pal["canopy"][2]}" opacity=".6" transform="rotate({i * 31} {lx:.1f} {ly:.1f})"/>')
    elif season == "monsoon":
        # Rain chains spill from the eaves; hydrangeas drink at the corner.
        for i, rx in enumerate((-44, 22)):
            out.append(f'<path d="M {rx} -64 L {rx} -61" stroke="{darken(pal["rock"], 0.2)}" stroke-width="1"/>')
            for k in range(10):
                cy = -59 + k * 4.9
                out.append(f'<ellipse cx="{rx + math.sin(k * 0.7) * 0.8:.1f}" cy="{cy:.1f}" rx="2.2" ry="1.2" fill="{mix_hex(pal["rock"], "#d6b46a", 0.45)}" stroke="{darken(pal["rock"], 0.25)}" stroke-width="0.4"/>')
            out.append(f'<ellipse cx="{rx}" cy="1" rx="9" ry="2.6" fill="{pal["water"]}" opacity=".45"/>')
            out.append(f'<ellipse cx="{rx}" cy="1" rx="5" ry="1.4" fill="none" stroke="{pal["water_light"]}" stroke-width="0.7" opacity=".55"/>')
        for i, (hx, hy, sc) in enumerate([(92, -2, 1.0), (112, 2, 0.8), (-86, 2, 0.7)]):
            for k in range(3):
                cx = hx + (k - 1) * 8 * sc
                cy = hy - 8 * sc + (k % 2) * 4
                out.append(f'<path d="{organic_blob(cx, cy, 8 * sc, 6 * sc, 3320 + i * 5 + k, 12, 0.16, 5)}" fill="{mix_hex(pal["canopy"][2], pal["water"], 0.35)}" opacity=".85"/>')
                for j in range(6):
                    a = j * math.tau / 6
                    out.append(f'<circle cx="{cx + math.cos(a) * 4.4 * sc:.1f}" cy="{cy + math.sin(a) * 3.4 * sc:.1f}" r="{1.6 * sc:.1f}" fill="{mix_hex(pal["water_light"], pal["canopy"][4], 0.3)}" opacity=".85"/>')
        out.append(f'<path d="M -104 -65 Q 0 -58 104 -65" fill="none" stroke="{mix_hex(pal["water_light"], "#ffffff", 0.2)}" stroke-width="1.2" opacity=".3"/>')
    elif season == "winter":
        # Icicles and a warmer glow behind the paper screens.
        for i, ix in enumerate((-86, -62, -20, 16, 60, 92)):
            length = 7 + (i % 3) * 4
            out.append(f'<path d="M {ix} -59 Q {ix + 1:.1f} {-59 + length * 0.6:.1f} {ix} {-59 + length:.1f} Q {ix - 1:.1f} {-59 + length * 0.55:.1f} {ix} -59 Z" fill="#d8edf8" opacity=".85"/>')
        out.append(f'<path d="M -56 -16 L -56 -61 L -34 -61 L -34 -16 Z M 16 -16 L 16 -61 L 38 -61 L 38 -16 Z" fill="{glow}" opacity=".16"/>')
        out.append(f'<ellipse cx="90" cy="-46" rx="6" ry="2" fill="#ffffff" opacity=".85"/>')
        out.append(f'<path d="M 84 -58 Q 90 -61 96 -58" fill="none" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round" opacity=".8"/>')
    return "".join(out)


def house_light(season, pal):
    """Warm light leaking from the paper screens, strongest after dark."""
    out = []
    strength = {"winter": 1.0, "monsoon": 0.72, "autumn": 0.48, "spring": 0.3, "summer": 0.24}[season]
    glow = "#ffd27a"
    warm = mix_hex(glow, "#fff2c8", 0.4)
    # A soft halo cups the front of the house.
    for i, (rx, ry, op) in enumerate([(94, 58, 0.055), (72, 42, 0.07), (52, 28, 0.09)]):
        out.append(f'<ellipse cx="0" cy="-38" rx="{rx}" ry="{ry}" fill="{warm}" opacity="{op * strength:.3f}"/>')
    # Light falls from each shoji panel onto the veranda boards.
    for i, x0 in enumerate((-56, -34, 16, 38)):
        x1 = x0 + 18
        spread = 7 + i % 2 * 2
        op = 0.14 * strength
        out.append(f'<path d="M {x0 + 1} -16 L {x1 - 1} -16 L {x1 + spread} 2 L {x0 - spread} 2 Z" fill="{warm}" opacity="{op:.3f}"/>')
        out.append(f'<path d="M {x0 + 3} -14 L {x1 - 3} -14 L {x1 + spread * 0.6:.1f} -2 L {x0 - spread * 0.6:.1f} -2 Z" fill="{glow}" opacity="{op * 0.7:.3f}"/>')
    # The paper lantern and stone lantern carry small halos.
    out.append(f'<circle cx="57" cy="-41" r="13" fill="{warm}" opacity="{0.12 * strength:.3f}"/>')
    out.append(f'<circle cx="57" cy="-41" r="7" fill="{glow}" opacity="{0.16 * strength:.3f}"/>')
    out.append(f'<circle cx="90" cy="-42" r="17" fill="{warm}" opacity="{0.08 * strength:.3f}"/>')
    # A warm rim traces the sunward eave at golden hour.
    rim_op = {"autumn": 0.5, "spring": 0.3, "summer": 0.24, "monsoon": 0.12, "winter": 0.2}[season]
    out.append(f'<path d="M 6 -122 L 22 -111 L 56 -83 C 74 -78 92 -80 104 -67" fill="none" stroke="{mix_hex(warm, "#ffffff", 0.25)}" stroke-width="2.6" stroke-linecap="round" opacity="{rim_op:.2f}"/>')
    return "".join(out)


def storehouse(season, pal):
    """A little white kura tucked behind the farmhouse."""
    plaster = mix_hex("#f0e5ca", pal["grass_light"], 0.12)
    if season == "winter":
        plaster = mix_hex(plaster, "#e4eef4", 0.38)
    timber = mix_hex(pal["trunk_dark"], "#3a2a20", 0.32)
    roof = mix_hex(pal["hill_near"], "#303737", 0.64)
    roof_light = lighten(roof, 0.24)
    roof_dark = darken(roof, 0.24)
    stone = mix_hex(pal["rock"], "#8d8a7c", 0.42)
    out = ['<g class="storehouse" transform="translate(1352 686) scale(.64)">']
    out.append(f'<ellipse cx="0" cy="7" rx="58" ry="8" fill="{darken(pal["grass_dark"], 0.3)}" opacity=".25"/>')
    out.append(f'<path d="M -54 -2 Q -40 -7 46 -4 L 52 1 Q 50 6 38 6 L -48 5 Q -56 3 -54 -2 Z" fill="{stone}"/>')
    out.append(f'<path d="M -50 -4 L -50 -68 L 50 -68 L 50 -4 Z" fill="{plaster}"/>')
    out.append(f'<path d="M -50 -4 L -50 -68 L 50 -68 L 50 -4 Z" fill="none" stroke="{timber}" stroke-width="4"/>')
    out.append(f'<path d="M -46 -62 L 46 -62" stroke="{timber}" stroke-width="3" stroke-linecap="round"/>')
    out.append(f'<path d="M -30 -62 L -30 -5 M 30 -62 L 30 -5" stroke="{timber}" stroke-width="2.4" opacity=".9"/>')
    # Heavy plastered door and a tiny barred window.
    out.append(f'<path d="M -18 -58 L 18 -58 L 18 -5 L -18 -5 Z" fill="{mix_hex(plaster, "#ffffff", 0.12)}"/>')
    out.append(f'<path d="M -18 -58 L 18 -58 L 18 -5 L -18 -5 Z" fill="none" stroke="{timber}" stroke-width="2.6"/>')
    out.append(f'<path d="M 0 -56 L 0 -7 M -16 -30 L 16 -30" stroke="{timber}" stroke-width="1.2" opacity=".55"/>')
    out.append(f'<path d="M -40 -48 L -28 -48 L -28 -34 L -40 -34 Z" fill="#3a2b20"/>')
    for bx in (-36, -32):
        out.append(f'<path d="M {bx} -47 L {bx} -35" stroke="{mix_hex(plaster, "#ffffff", 0.2)}" stroke-width="1.1" opacity=".7"/>')
    # Tile roof with a snow cap in winter.
    out.append(f'<path d="M -72 -62 C -58 -72 -44 -71 -32 -78 L -10 -98 Q 0 -104 10 -98 L 32 -78 C 44 -71 58 -72 72 -62 C 58 -55 44 -58 30 -64 L 0 -86 L -30 -64 C -44 -58 -58 -55 -72 -62 Z" fill="{roof_dark}" transform="translate(0 3)"/>')
    out.append(f'<path d="M -72 -62 C -58 -72 -44 -71 -32 -78 L -10 -98 Q 0 -104 10 -98 L 32 -78 C 44 -71 58 -72 72 -62 C 58 -55 44 -58 30 -64 L 0 -86 L -30 -64 C -44 -58 -58 -55 -72 -62 Z" fill="{roof}"/>')
    for i in range(-3, 4):
        t = i / 3
        out.append(f'<path d="M {t * 12:.1f} {-98 + abs(t) * 6:.1f} Q {t * 32:.1f} {-83:.1f} {t * 62:.1f} {-63:.1f}" fill="none" stroke="{roof_light}" stroke-width="1" opacity=".2"/>')
    out.append(f'<path d="M -24 -94 Q 0 -99 24 -94" fill="none" stroke="{roof_dark}" stroke-width="6" stroke-linecap="round"/>')
    out.append(f'<path d="M -68 -60 Q 0 -53 68 -60" fill="none" stroke="{mix_hex(timber, "#a06c3e", 0.2)}" stroke-width="3" stroke-linecap="round"/>')
    if season == "winter":
        out.append(f'<path d="M -72 -62 C -58 -72 -44 -71 -32 -78 L -10 -98 Q 0 -104 10 -98 L 32 -78 C 44 -71 58 -72 72 -62 C 56 -59 42 -61 30 -66 L 0 -88 L -30 -66 C -42 -61 -56 -59 -72 -62 Z" fill="#ffffff" opacity=".9"/>')
    out.append('</g>')
    return "".join(out)


def bamboo_fence(x, y, width, height, season, pal, seed=0):
    """A low bamboo fence with lashed joints."""
    bamboo = mix_hex("#a68b54", pal["grass_dark"], 0.25)
    dark = darken(bamboo, 0.22)
    light = lighten(bamboo, 0.18)
    out = []
    # Two rails behind the uprights.
    for i, ry in enumerate((y - height * 0.72, y - height * 0.3)):
        out.append(f'<path d="M {x} {ry:.1f} Q {x + width / 2:.1f} {ry - 2:.1f} {x + width:.1f} {ry:.1f}" fill="none" stroke="{dark}" stroke-width="2.8" stroke-linecap="round"/>')
        out.append(f'<path d="M {x + 2} {ry - 1:.1f} Q {x + width / 2:.1f} {ry - 3:.1f} {x + width - 2:.1f} {ry - 1:.1f}" fill="none" stroke="{light}" stroke-width="1" stroke-linecap="round" opacity=".55"/>')
    step = 8.4
    count = max(2, int(width / step))
    for i in range(count + 1):
        px = x + i * width / count
        lean = (hash01(i, seed, 2800) - 0.5) * 1.6
        top = y - height + abs(i - count / 2) * 0.7
        out.append(f'<path d="M {px:.1f} {y:.1f} Q {px + lean:.1f} {y - height * 0.55:.1f} {px + lean:.1f} {top:.1f}" fill="none" stroke="{bamboo}" stroke-width="2.4" stroke-linecap="round"/>')
        out.append(f'<path d="M {px - 0.6:.1f} {y - 2:.1f} Q {px + lean - 0.6:.1f} {y - height * 0.55:.1f} {px + lean - 0.6:.1f} {top + 2:.1f}" fill="none" stroke="{light}" stroke-width="0.8" stroke-linecap="round" opacity=".45"/>')
        if i % 3 == 1:
            out.append(f'<path d="M {px - 3:.1f} {y - height * 0.72:.1f} L {px + 3:.1f} {y - height * 0.78:.1f} M {px - 3:.1f} {y - height * 0.66:.1f} L {px + 3:.1f} {y - height * 0.72:.1f}" stroke="{dark}" stroke-width="1" stroke-linecap="round" opacity=".8"/>')
    if season == "winter":
        out.append(f'<path d="M {x} {y - height + 2:.1f} Q {x + width / 2:.1f} {y - height - 3:.1f} {x + width:.1f} {y - height + 2:.1f}" fill="none" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round" opacity=".82"/>')
    return "".join(out)


def house_garden(season, pal):
    # Stepping stones lead from the trail to the veranda.
    out = []
    for i, (x, y, rx, ry) in enumerate([
        (1196, 724, 9, 4.2), (1212, 718, 8, 3.8), (1227, 713, 7.4, 3.4),
        (1178, 727, 7.5, 3.2), (1241, 709, 6.4, 3.0),
    ]):
        out.append(f'<path d="{organic_blob(x, y, rx, ry, 2900 + i, 12, 0.2, 4)}" fill="{mix_hex(pal["rock"], pal["grass_dark"], 0.2)}" opacity=".9"/>')
        out.append(f'<ellipse cx="{x - 1.5:.1f}" cy="{y - 1.4:.1f}" rx="{rx * 0.58:.1f}" ry="{ry * 0.4:.1f}" fill="{lighten(pal["rock"], 0.18)}" opacity=".35"/>')
    # A tsukubai basin with a bamboo spout.
    out.append(f'<path d="{organic_blob(1156, 716, 14, 7, 2910, 12, 0.14, 4)}" fill="{darken(pal["rock"], 0.18)}"/>')
    out.append(f'<path d="{organic_blob(1155, 713, 11, 5, 2911, 12, 0.12, 4)}" fill="{pal["rock"]}"/>')
    out.append(f'<ellipse cx="1155" cy="711.6" rx="7.4" ry="2.8" fill="{mix_hex(pal["water"], "#ffffff", 0.25)}" opacity=".85"/>')
    out.append(f'<path d="M 1134 700 L 1150 704 L 1152 711" fill="none" stroke="{mix_hex("#a68b54", pal["grass_dark"], 0.2)}" stroke-width="3" stroke-linecap="round"/>')
    out.append(f'<path d="M 1152 707 Q 1155 705 1155 710" fill="none" stroke="{pal["water_light"]}" stroke-width="1.2" stroke-linecap="round" opacity=".65"/>')
    # Low azaleas frame the veranda without swallowing it.
    for i, (bx, by, scale) in enumerate([(1122, 714, 0.9), (1374, 717, 0.8), (1410, 700, 0.62)]):
        out.append(draw_bush(bx, by, pal, season, scale))
    return "".join(out)


def hamlet_life(season, pal):
    out = []
    # A thin thread of hearth smoke climbs from the roof vent.
    strength = {"winter": 0.3, "monsoon": 0.24, "autumn": 0.18, "spring": 0.13, "summer": 0.1}[season]
    smoke = mix_hex(pal["cloud"][0], pal["sun_glow"], 0.12)
    for i in range(7):
        t = i / 6
        cx = 1270 + t * 22 + math.sin(t * 4.2) * 5
        cy = 568 - t * 74
        rx = 5 + t * 11
        ry = 4 + t * 7
        out.append(f'<path d="{organic_blob(cx, cy, rx, ry, 5600 + i, 11, 0.2, 4)}" fill="{smoke}" opacity="{strength * (1 - t * 0.45):.2f}"/>')
        if i % 2 == 0:
            out.append(f'<path d="{organic_blob(cx + 5, cy - 4, rx * 0.6, ry * 0.7, 5610 + i, 9, 0.22, 4)}" fill="{mix_hex(smoke, "#ffffff", 0.3)}" opacity="{strength * 0.55:.2f}"/>')
    # Warm light spills from the veranda onto the path and snow.
    spill = {"winter": 0.2, "monsoon": 0.14, "autumn": 0.08, "spring": 0.05, "summer": 0.04}[season]
    out.append(f'<ellipse cx="1258" cy="724" rx="92" ry="15" fill="#ffd27a" opacity="{spill:.2f}"/>')
    out.append(f'<ellipse cx="1258" cy="722" rx="62" ry="9" fill="#ffe4a8" opacity="{spill * 0.75:.2f}"/>')
    # Rice straw left stacked by the storehouse after the harvest.
    if season in ("autumn", "winter"):
        straw = mix_hex("#c9a55e", pal["sun_glow"], 0.18)
        straw_dark = darken(straw, 0.24)
        for i, (sx, sy, sw, sh) in enumerate([(1398, 706, 20, 9), (1420, 706, 17, 8), (1408, 697, 18, 8)]):
            out.append(f'<path d="{organic_blob(sx, sy, sw, sh, 5620 + i, 11, 0.09, 4)}" fill="{straw_dark}"/>')
            out.append(f'<path d="{organic_blob(sx - 1, sy - 1.4, sw * 0.88, sh * 0.7, 5630 + i, 10, 0.08, 4)}" fill="{straw}"/>')
            for k in range(4):
                out.append(f'<path d="M {sx - sw * 0.7 + k * sw * 0.42:.1f} {sy - sh * 0.5:.1f} l 0 {sh * 0.9:.1f}" stroke="{straw_dark}" stroke-width=".7" opacity=".55"/>')
            if season == "winter":
                out.append(f'<ellipse cx="{sx}" cy="{sy - sh * 0.8:.1f}" rx="{sw * 0.8:.1f}" ry="1.8" fill="#ffffff" opacity=".85"/>')
    return "".join(out)


def pagoda(x, base_y, scale, season, pal):
    """A five-story pagoda on the eastern ridge, seen against the sky."""
    tones = {
        "summer": ("#3e4652", "#eee2c6", "#7a4733"),
        "autumn": ("#493b3a", "#f0d9b0", "#8a4a30"),
        "winter": ("#5a6b7d", "#dfe8ef", "#5f3d2e"),
        "spring": ("#48505e", "#f7e8ea", "#8a4a40"),
        "monsoon": ("#3c4a4a", "#d8ddd2", "#5c3c2e"),
    }
    roof, wall, wood = tones[season]
    snow = season == "winter"
    out = []
    w = 78 * scale
    y = base_y
    # A stone podium grounds the tower on the terrace.
    out.append(f'<rect x="{x - w * 0.4:.1f}" y="{y - 5:.1f}" width="{w * 0.8:.1f}" height="5" fill="{mix_hex(pal["rock_dark"], "#3d3a34", 0.25)}"/>')
    out.append(f'<rect x="{x - w * 0.34:.1f}" y="{y - 8:.1f}" width="{w * 0.68:.1f}" height="4" fill="{mix_hex(pal["rock"], "#8a857a", 0.3)}"/>')
    y -= 8
    for i in range(5):
        body_h = (21 - i * 2.4) * scale
        bw = w * (0.56 - i * 0.072)
        # Body, with a lit left edge and a shadowed right edge.
        out.append(f'<rect x="{x - bw / 2:.1f}" y="{y - body_h:.1f}" width="{bw:.1f}" height="{body_h:.1f}" fill="{wall}"/>')
        out.append(f'<rect x="{x + bw * 0.24:.1f}" y="{y - body_h:.1f}" width="{bw * 0.26:.1f}" height="{body_h:.1f}" fill="{mix_hex(wall, roof, 0.18)}" opacity=".7"/>')
        for px in (-bw * 0.3, 0, bw * 0.3):
            out.append(f'<path d="M {x + px:.1f} {y - body_h:.1f} L {x + px:.1f} {y:.1f}" stroke="{wood}" stroke-width="{1.3 * scale:.1f}" opacity=".8"/>')
        # A small dark window sits between the pillars.
        wh = body_h * 0.42
        out.append(f'<rect x="{x - bw * 0.1:.1f}" y="{y - body_h + body_h * 0.28:.1f}" width="{bw * 0.2:.1f}" height="{wh:.1f}" fill="{mix_hex(wood, "#241a18", 0.4)}" opacity=".85"/>')
        # Balcony rail.
        out.append(f'<rect x="{x - bw * 0.62:.1f}" y="{y - 2.2 * scale:.1f}" width="{bw * 1.24:.1f}" height="{1.6 * scale:.1f}" fill="{wood}"/>')
        # The broad roof with upturned eaves.
        rw = w * (0.98 - i * 0.13)
        top = y - body_h - 9 * scale
        bot = y - body_h + 1.5 * scale
        left = x - rw / 2 - 4 * scale
        right = x + rw / 2 + 4 * scale
        roof_fill = "#f4f9fc" if snow else roof
        out.append(
            f'<path d="M {left:.1f} {bot:.1f} '
            f'Q {x - rw * 0.3:.1f} {top + 3 * scale:.1f} {x - rw * 0.13:.1f} {top:.1f} '
            f'L {x + rw * 0.13:.1f} {top:.1f} '
            f'Q {x + rw * 0.3:.1f} {top + 3 * scale:.1f} {right:.1f} {bot:.1f} '
            f'Q {x + rw * 0.3:.1f} {bot + 2 * scale:.1f} {x + rw * 0.16:.1f} {bot + 1.4 * scale:.1f} '
            f'L {x - rw * 0.16:.1f} {bot + 1.4 * scale:.1f} '
            f'Q {x - rw * 0.3:.1f} {bot + 2 * scale:.1f} {left:.1f} {bot:.1f} Z" '
            f'fill="{roof_fill}"/>'
        )
        out.append(
            f'<path d="M {left:.1f} {bot:.1f} Q {x - rw * 0.3:.1f} {bot + 2 * scale:.1f} {x - rw * 0.16:.1f} {bot + 1.4 * scale:.1f} '
            f'L {x + rw * 0.16:.1f} {bot + 1.4 * scale:.1f} Q {x + rw * 0.3:.1f} {bot + 2 * scale:.1f} {right:.1f} {bot:.1f}" '
            f'fill="none" stroke="{mix_hex(roof, "#12161c", 0.4)}" stroke-width="{1.5 * scale:.1f}" stroke-linecap="round" opacity=".7"/>'
        )
        if snow:
            out.append(f'<path d="M {x - rw * 0.14:.1f} {top + 1:.1f} L {x + rw * 0.14:.1f} {top + 1:.1f}" stroke="#ffffff" stroke-width="{2.4 * scale:.1f}" stroke-linecap="round"/>')
        y = top - 1.5 * scale
    # The sorin finial: a mast with nine rings.
    mast_top = y - 24 * scale
    out.append(f'<path d="M {x:.1f} {y:.1f} L {x:.1f} {mast_top:.1f}" stroke="{mix_hex(wood, "#2c221c", 0.3)}" stroke-width="{2 * scale:.1f}" stroke-linecap="round"/>')
    for i in range(5):
        ry = y - 4 * scale - i * 3.6 * scale
        out.append(f'<ellipse cx="{x:.1f}" cy="{ry:.1f}" rx="{4.4 * scale - i * 0.35 * scale:.1f}" ry="{1.3 * scale:.1f}" fill="none" stroke="{mix_hex("#b78a4a", roof, 0.25)}" stroke-width="{1.1 * scale:.1f}" opacity=".9"/>')
    out.append(f'<circle cx="{x:.1f}" cy="{mast_top - 2 * scale:.1f}" r="{2.2 * scale:.1f}" fill="#c9a05a"/>')
    return "".join(out)


def draw_shrine_gate(season, pal):
    """A small vermilion torii and stone lantern beside the pond path."""
    x, base_y, c = 1052.0, 680.0, 1.12
    reds = {
        "summer": ("#c6482e", "#e07450", "#80291c"),
        "autumn": ("#c0432b", "#dc6b46", "#79281b"),
        "winter": ("#b04334", "#cf6a53", "#6f2820"),
        "spring": ("#c94a38", "#e37862", "#872b22"),
        "monsoon": ("#ab4838", "#c86651", "#6b2a21"),
    }
    red, light, dark = reds[season]
    ink = mix_hex(dark, "#211716", 0.4)
    stone = mix_hex(pal["rock"], "#7d7b70", 0.28)
    stone_dark = darken(stone, 0.24)
    stone_light = lighten(stone, 0.18)
    snow = season == "winter"
    y0 = base_y - 62 * c
    out = []
    # A soft pool of shade grounds the gate on the path.
    out.append(f'<ellipse cx="{x:.1f}" cy="{base_y + 2:.1f}" rx="{39 * c:.1f}" ry="{5.4 * c:.1f}" fill="{darken(pal["grass_dark"], 0.28)}" opacity=".24"/>')
    # Worn slabs lead under the gate and on toward the water.
    for i, (sx, sy, rx, ry) in enumerate([
        (x - 1, base_y - 15, 6.4, 2.3), (x + 4, base_y - 8, 7.2, 2.5),
        (x - 2, base_y - 1, 7.8, 2.7), (x + 5, base_y + 6, 8.6, 2.9),
        (x + 1, base_y + 14, 9.4, 3.1),
    ]):
        out.append(f'<path d="{organic_blob(sx, sy, rx * c, ry * c, 7700 + i, 11, 0.18, 4)}" fill="{stone_dark}" opacity=".88"/>')
        out.append(f'<ellipse cx="{sx - 0.8:.1f}" cy="{sy - 1:.1f}" rx="{rx * c * 0.64:.1f}" ry="{ry * c * 0.52:.1f}" fill="{stone_light}" opacity=".42"/>')
        if snow:
            out.append(f'<ellipse cx="{sx:.1f}" cy="{sy - 1.4:.1f}" rx="{rx * c * 0.8:.1f}" ry="{ry * c * 0.7:.1f}" fill="#ffffff" opacity=".8"/>')
    # Two footings, then the tapered pillars.
    for sgn in (-1, 1):
        bx = x + sgn * 20 * c
        tx = x + sgn * 14.5 * c
        out.append(f'<ellipse cx="{bx:.1f}" cy="{base_y + 0.6:.1f}" rx="{6.6 * c:.1f}" ry="{2.9 * c:.1f}" fill="{stone_dark}"/>')
        out.append(f'<path d="M {bx - 5 * c:.1f} {base_y + 0.2:.1f} L {bx - 4 * c:.1f} {base_y - 3 * c:.1f} L {bx + 4 * c:.1f} {base_y - 3 * c:.1f} L {bx + 5 * c:.1f} {base_y + 0.2:.1f} Z" fill="{stone}"/>')
        out.append(f'<path d="M {bx - 3.4 * c:.1f} {base_y - 3 * c:.1f} L {tx - 2.7 * c:.1f} {y0 + 9 * c:.1f} L {tx + 2.7 * c:.1f} {y0 + 9 * c:.1f} L {bx + 3.4 * c:.1f} {base_y - 3 * c:.1f} Z" fill="{red}"/>')
        out.append(f'<path d="M {bx - 2.5 * c:.1f} {base_y - 5 * c:.1f} L {tx - 1.8 * c:.1f} {y0 + 10 * c:.1f}" stroke="{light}" stroke-width="{1.3 * c:.1f}" stroke-linecap="round" opacity=".62"/>')
        out.append(f'<path d="M {bx + 2.7 * c:.1f} {base_y - 5 * c:.1f} L {tx + 2 * c:.1f} {y0 + 10 * c:.1f}" stroke="{dark}" stroke-width="{1.2 * c:.1f}" stroke-linecap="round" opacity=".7"/>')
        if snow:
            out.append(f'<ellipse cx="{bx:.1f}" cy="{base_y - 0.5:.1f}" rx="{6.8 * c:.1f}" ry="{3.2 * c:.1f}" fill="#ffffff" opacity=".85"/>')
    # Nuki tie beam, proud of the pillars.
    out.append(f'<path d="M {x - 27 * c:.1f} {y0 + 25 * c:.1f} Q {x:.1f} {y0 + 23.4 * c:.1f} {x + 27 * c:.1f} {y0 + 25 * c:.1f} L {x + 27 * c:.1f} {y0 + 28.4 * c:.1f} Q {x:.1f} {y0 + 26.8 * c:.1f} {x - 27 * c:.1f} {y0 + 28.4 * c:.1f} Z" fill="{red}"/>')
    out.append(f'<path d="M {x - 26 * c:.1f} {y0 + 28 * c:.1f} Q {x:.1f} {y0 + 26.6 * c:.1f} {x + 26 * c:.1f} {y0 + 28 * c:.1f}" fill="none" stroke="{dark}" stroke-width="{1.2 * c:.1f}" stroke-linecap="round" opacity=".75"/>')
    out.append(f'<path d="M {x - 25 * c:.1f} {y0 + 25.2 * c:.1f} Q {x:.1f} {y0 + 23.8 * c:.1f} {x + 25 * c:.1f} {y0 + 25.2 * c:.1f}" fill="none" stroke="{light}" stroke-width="1" stroke-linecap="round" opacity=".6"/>')
    # The black plaque with a gold border and two painted characters.
    out.append(f'<rect x="{x - 3.8 * c:.1f}" y="{y0 + 14.4 * c:.1f}" width="{7.6 * c:.1f}" height="{8.6 * c:.1f}" rx="{0.8 * c:.1f}" fill="{ink}" stroke="#c9a05a" stroke-width="{0.8 * c:.1f}"/>')
    for i in range(2):
        cy = y0 + 16.6 * c + i * 2.8 * c
        out.append(f'<path d="M {x - 1.8 * c:.1f} {cy:.1f} L {x + 1.8 * c:.1f} {cy:.1f} M {x - 1.3 * c:.1f} {cy - 1.3 * c:.1f} L {x + 1.3 * c:.1f} {cy - 1.3 * c:.1f}" stroke="#e5c47e" stroke-width="{0.6 * c:.1f}" stroke-linecap="round" opacity=".9"/>')
    # Shimaki, then the broad kasagi with lightly upturned tips.
    out.append(f'<path d="M {x - 27 * c:.1f} {y0 + 10.8 * c:.1f} Q {x:.1f} {y0 + 13.2 * c:.1f} {x + 27 * c:.1f} {y0 + 10.8 * c:.1f} L {x + 27 * c:.1f} {y0 + 14 * c:.1f} Q {x:.1f} {y0 + 16.4 * c:.1f} {x - 27 * c:.1f} {y0 + 14 * c:.1f} Z" fill="{mix_hex(red, dark, 0.2)}"/>')
    out.append(f'<path d="M {x - 26 * c:.1f} {y0 + 11.2 * c:.1f} Q {x:.1f} {y0 + 13.5 * c:.1f} {x + 26 * c:.1f} {y0 + 11.2 * c:.1f}" fill="none" stroke="{light}" stroke-width="{1 * c:.1f}" stroke-linecap="round" opacity=".55"/>')
    kasagi = (
        f'<path d="M {x - 34 * c:.1f} {y0 + 2 * c:.1f} '
        f'Q {x - 26 * c:.1f} {y0 + 4.4 * c:.1f} {x - 16 * c:.1f} {y0 + 4.8 * c:.1f} '
        f'L {x + 16 * c:.1f} {y0 + 4.8 * c:.1f} '
        f'Q {x + 26 * c:.1f} {y0 + 4.4 * c:.1f} {x + 34 * c:.1f} {y0 + 2 * c:.1f} '
        f'L {x + 34 * c:.1f} {y0 + 7.2 * c:.1f} '
        f'Q {x + 26 * c:.1f} {y0 + 9.2 * c:.1f} {x + 16 * c:.1f} {y0 + 9.4 * c:.1f} '
        f'L {x - 16 * c:.1f} {y0 + 9.4 * c:.1f} '
        f'Q {x - 26 * c:.1f} {y0 + 9.2 * c:.1f} {x - 34 * c:.1f} {y0 + 7.2 * c:.1f} Z" '
        f'fill="{red}" stroke="{mix_hex(dark, ink, 0.35)}" stroke-width="{0.8 * c:.1f}" stroke-opacity=".55"/>'
    )
    out.append(kasagi)
    out.append(f'<path d="M {x - 31 * c:.1f} {y0 + 3.2 * c:.1f} Q {x - 25 * c:.1f} {y0 + 5 * c:.1f} {x - 16 * c:.1f} {y0 + 5.4 * c:.1f} L {x + 16 * c:.1f} {y0 + 5.4 * c:.1f} Q {x + 25 * c:.1f} {y0 + 5 * c:.1f} {x + 31 * c:.1f} {y0 + 3.2 * c:.1f}" fill="none" stroke="{light}" stroke-width="{1.4 * c:.1f}" stroke-linecap="round" opacity=".7"/>')
    out.append(f'<path d="M {x - 32 * c:.1f} {y0 + 7.4 * c:.1f} Q {x - 24 * c:.1f} {y0 + 9 * c:.1f} {x - 15 * c:.1f} {y0 + 9.1 * c:.1f} L {x + 15 * c:.1f} {y0 + 9.1 * c:.1f} Q {x + 24 * c:.1f} {y0 + 9 * c:.1f} {x + 32 * c:.1f} {y0 + 7.4 * c:.1f}" fill="none" stroke="{dark}" stroke-width="{1 * c:.1f}" stroke-linecap="round" opacity=".7"/>')
    if snow:
        out.append(f'<path d="M {x - 32 * c:.1f} {y0 + 2.3 * c:.1f} Q {x - 25 * c:.1f} {y0 + 4.5 * c:.1f} {x - 16 * c:.1f} {y0 + 4.9 * c:.1f} L {x + 16 * c:.1f} {y0 + 4.9 * c:.1f} Q {x + 25 * c:.1f} {y0 + 4.5 * c:.1f} {x + 32 * c:.1f} {y0 + 2.3 * c:.1f}" fill="none" stroke="#ffffff" stroke-width="{2.8 * c:.1f}" stroke-linecap="round" opacity=".92"/>')
        out.append(f'<path d="M {x - 25 * c:.1f} {y0 + 11.3 * c:.1f} Q {x:.1f} {y0 + 13.6 * c:.1f} {x + 25 * c:.1f} {y0 + 11.3 * c:.1f} M {x - 25 * c:.1f} {y0 + 24.6 * c:.1f} Q {x:.1f} {y0 + 23 * c:.1f} {x + 25 * c:.1f} {y0 + 24.6 * c:.1f}" fill="none" stroke="#ffffff" stroke-width="{2 * c:.1f}" stroke-linecap="round" opacity=".88"/>')
    # A twisted shimenawa and three paper streamers consecrate the gate.
    rope = mix_hex("#cdb27a", pal["sun_glow"], 0.14)
    rope_dark = darken(rope, 0.3)
    rope_light = lighten(rope, 0.24)
    ry = y0 + 31.0 * c
    out.append(f'<path d="M {x - 23.5 * c:.1f} {ry - 1.4 * c:.1f} Q {x:.1f} {ry + 3.8 * c:.1f} {x + 23.5 * c:.1f} {ry - 1.4 * c:.1f}" fill="none" stroke="{rope_dark}" stroke-width="{3.1 * c:.1f}" stroke-linecap="round" opacity=".9"/>')
    out.append(f'<path d="M {x - 23.5 * c:.1f} {ry - 2.1 * c:.1f} Q {x:.1f} {ry + 3.1 * c:.1f} {x + 23.5 * c:.1f} {ry - 2.1 * c:.1f}" fill="none" stroke="{rope}" stroke-width="{2.5 * c:.1f}" stroke-linecap="round"/>')
    out.append(f'<path d="M {x - 22 * c:.1f} {ry - 2.7 * c:.1f} Q {x:.1f} {ry + 2.4 * c:.1f} {x + 22 * c:.1f} {ry - 2.7 * c:.1f}" fill="none" stroke="{rope_light}" stroke-width="{0.7 * c:.1f}" stroke-linecap="round" opacity=".55"/>')
    for i in range(7):
        t = (i + 0.5) / 7
        px = x - 23.5 * c + 47 * c * t
        py = ry - 1.7 * c + 4.4 * c * (4 * t * (1 - t))
        out.append(f'<path d="M {px - 1.1 * c:.1f} {py - 0.9 * c:.1f} Q {px + 0.4 * c:.1f} {py + 1 * c:.1f} {px + 1.7 * c:.1f} {py + 0.1 * c:.1f}" fill="none" stroke="{rope_dark}" stroke-width="{0.65 * c:.1f}" stroke-linecap="round" opacity=".55"/>')
    # The central knot and three zigzag streamers.
    out.append(f'<path d="M {x - 2.2 * c:.1f} {ry + 1.4 * c:.1f} Q {x - 4 * c:.1f} {ry + 3.4 * c:.1f} {x - 1.6 * c:.1f} {ry + 3.9 * c:.1f} Q {x:.1f} {ry + 2.4 * c:.1f} {x + 1.6 * c:.1f} {ry + 3.9 * c:.1f} Q {x + 4 * c:.1f} {ry + 3.4 * c:.1f} {x + 2.2 * c:.1f} {ry + 1.4 * c:.1f}" fill="{rope}" stroke="{rope_dark}" stroke-width="{0.6 * c:.1f}"/>')
    for sx in (-13.5, 0, 13.5):
        out.append(f'<path d="M {x + sx * c:.1f} {ry + 1.3 * c:.1f} L {x + (sx + 2.2) * c:.1f} {ry + 3.9 * c:.1f} L {x + (sx - 1.8) * c:.1f} {ry + 5.4 * c:.1f} L {x + (sx + 1.8) * c:.1f} {ry + 7.5 * c:.1f} L {x + (sx - 1.4) * c:.1f} {ry + 9.1 * c:.1f} L {x + (sx + 0.9) * c:.1f} {ry + 11 * c:.1f}" fill="none" stroke="#f6f1df" stroke-width="{2.5 * c:.1f}" stroke-linejoin="miter" stroke-linecap="butt"/>')
        out.append(f'<path d="M {x + sx * c:.1f} {ry + 1.8 * c:.1f} L {x + (sx + 1.8) * c:.1f} {ry + 4 * c:.1f} L {x + (sx - 1.4) * c:.1f} {ry + 5.5 * c:.1f} L {x + (sx + 1.4) * c:.1f} {ry + 7.6 * c:.1f} L {x + (sx - 1) * c:.1f} {ry + 9.2 * c:.1f}" fill="none" stroke="{mix_hex(pal["rock"], "#9b927e", 0.35)}" stroke-width="{0.55 * c:.1f}" stroke-linejoin="miter" stroke-linecap="butt" opacity=".5"/>')
    if snow:
        out.append(f'<path d="M {x - 21 * c:.1f} {ry - 3.2 * c:.1f} Q {x:.1f} {ry + 2 * c:.1f} {x + 21 * c:.1f} {ry - 3.2 * c:.1f}" fill="none" stroke="#ffffff" stroke-width="{1.7 * c:.1f}" stroke-linecap="round" opacity=".85"/>')
    # A weathered stone lantern keeps the gate company on the water side.
    lx = x - 45 * c
    ly = base_y + 1 * c
    out.append(f'<ellipse cx="{lx:.1f}" cy="{ly + 0.8:.1f}" rx="{7.2 * c:.1f}" ry="{3.2 * c:.1f}" fill="{stone_dark}"/>')
    out.append(f'<path d="M {lx - 4.2 * c:.1f} {ly - 1 * c:.1f} L {lx - 3.1 * c:.1f} {ly - 8 * c:.1f} L {lx + 3.1 * c:.1f} {ly - 8 * c:.1f} L {lx + 4.2 * c:.1f} {ly - 1 * c:.1f} Z" fill="{stone}"/>')
    out.append(f'<path d="M {lx - 2.4 * c:.1f} {ly - 2 * c:.1f} L {lx - 1.6 * c:.1f} {ly - 8 * c:.1f}" stroke="{stone_light}" stroke-width="{0.9 * c:.1f}" stroke-linecap="round" opacity=".6"/>')
    out.append(f'<rect x="{lx - 4.6 * c:.1f}" y="{ly - 13.6 * c:.1f}" width="{9.2 * c:.1f}" height="{5.8 * c:.1f}" rx="{0.8 * c:.1f}" fill="{stone}"/>')
    out.append(f'<rect x="{lx - 2.5 * c:.1f}" y="{ly - 12.6 * c:.1f}" width="{5 * c:.1f}" height="{3.8 * c:.1f}" fill="#f2d79c" opacity=".66"/>')
    out.append(f'<path d="M {lx - 6.8 * c:.1f} {ly - 13.6 * c:.1f} Q {lx - 6 * c:.1f} {ly - 17 * c:.1f} {lx - 2.5 * c:.1f} {ly - 16.4 * c:.1f} L {lx + 2.5 * c:.1f} {ly - 16.4 * c:.1f} Q {lx + 6 * c:.1f} {ly - 17 * c:.1f} {lx + 6.8 * c:.1f} {ly - 13.6 * c:.1f} L {lx + 5.2 * c:.1f} {ly - 12.8 * c:.1f} L {lx - 5.2 * c:.1f} {ly - 12.8 * c:.1f} Z" fill="{stone_dark}"/>')
    out.append(f'<circle cx="{lx:.1f}" cy="{ly - 18.4 * c:.1f}" r="{1.9 * c:.1f}" fill="{stone}"/>')
    out.append(f'<path d="M {lx:.1f} {ly - 20.6 * c:.1f} Q {lx - 1.2 * c:.1f} {ly - 23.2 * c:.1f} {lx + 0.6 * c:.1f} {ly - 24.4 * c:.1f}" fill="none" stroke="{stone_dark}" stroke-width="{1.1 * c:.1f}" stroke-linecap="round"/>')
    out.append(f'<circle cx="{lx:.1f}" cy="{ly - 10.7 * c:.1f}" r="{6.6 * c:.1f}" fill="{pal["sun_glow"]}" opacity=".09"/>')
    if snow:
        out.append(f'<path d="M {lx - 6.4 * c:.1f} {ly - 16.2 * c:.1f} Q {lx:.1f} {ly - 18.6 * c:.1f} {lx + 6.4 * c:.1f} {ly - 16.2 * c:.1f}" fill="none" stroke="#ffffff" stroke-width="{2.2 * c:.1f}" stroke-linecap="round" opacity=".9"/>')
        out.append(f'<ellipse cx="{lx:.1f}" cy="{ly + 0.2:.1f}" rx="{7 * c:.1f}" ry="{3 * c:.1f}" fill="#ffffff" opacity=".82"/>')
    # A mossy stone fox watches the gate from the far side of the path.
    fx, fy = x + 36 * c, base_y + 4
    fox_stone = mix_hex(stone, "#d8cfb4", 0.35)
    fox_dark = darken(fox_stone, 0.24)
    fox_light = lighten(fox_stone, 0.22)
    out.append(f'<ellipse cx="{fx:.1f}" cy="{fy + 1:.1f}" rx="{8.2 * c:.1f}" ry="{2.7 * c:.1f}" fill="{darken(pal["grass_dark"], 0.3)}" opacity=".32"/>')
    out.append(f'<path d="{organic_blob(fx, fy - 0.6, 6.8 * c, 2.6 * c, 7780, 11, 0.16, 4)}" fill="{stone_dark}"/>')
    out.append(f'<path d="{organic_blob(fx - 0.4, fy - 2.2, 6.0 * c, 1.9 * c, 7781, 10, 0.14, 4)}" fill="{stone_light}"/>')
    # Curling tail, seated body, and a narrow head turned toward the gate.
    out.append(f'<path d="M {fx + 1.4 * c:.1f} {fy - 4 * c:.1f} Q {fx + 8 * c:.1f} {fy - 4.4 * c:.1f} {fx + 8.6 * c:.1f} {fy - 11.4 * c:.1f} Q {fx + 8.4 * c:.1f} {fy - 14.2 * c:.1f} {fx + 5.6 * c:.1f} {fy - 14.8 * c:.1f} Q {fx + 7.2 * c:.1f} {fy - 11.6 * c:.1f} {fx + 5.6 * c:.1f} {fy - 9.4 * c:.1f} Q {fx + 3.6 * c:.1f} {fy - 7.6 * c:.1f} {fx + 1.4 * c:.1f} {fy - 7.4 * c:.1f} Z" fill="{fox_stone}" stroke="{fox_dark}" stroke-width="{0.55 * c:.1f}" stroke-linejoin="round"/>')
    out.append(f'<ellipse cx="{fx - 0.6 * c:.1f}" cy="{fy - 8.4 * c:.1f}" rx="{4.5 * c:.1f}" ry="{6.2 * c:.1f}" fill="{fox_stone}" stroke="{fox_dark}" stroke-width="{0.55 * c:.1f}"/>')
    out.append(f'<ellipse cx="{fx - 1.8 * c:.1f}" cy="{fy - 8.8 * c:.1f}" rx="{2.4 * c:.1f}" ry="{3.8 * c:.1f}" fill="{fox_light}" opacity=".45"/>')
    out.append(f'<circle cx="{fx - 3.4 * c:.1f}" cy="{fy - 15.4 * c:.1f}" r="{3.5 * c:.1f}" fill="{fox_stone}" stroke="{fox_dark}" stroke-width="{0.55 * c:.1f}"/>')
    # Ears, snout, and a dark eye.
    out.append(f'<path d="M {fx - 5.9 * c:.1f} {fy - 17.3 * c:.1f} L {fx - 7 * c:.1f} {fy - 21.1 * c:.1f} L {fx - 3.6 * c:.1f} {fy - 18.2 * c:.1f} Z" fill="{fox_stone}" stroke="{fox_dark}" stroke-width="{0.45 * c:.1f}" stroke-linejoin="round"/>')
    out.append(f'<path d="M {fx - 2.2 * c:.1f} {fy - 18.4 * c:.1f} L {fx - 0.6 * c:.1f} {fy - 21.6 * c:.1f} L {fx + 1.4 * c:.1f} {fy - 17.9 * c:.1f} Z" fill="{fox_stone}" stroke="{fox_dark}" stroke-width="{0.45 * c:.1f}" stroke-linejoin="round"/>')
    out.append(f'<path d="M {fx - 6.7 * c:.1f} {fy - 15.8 * c:.1f} L {fx - 10.6 * c:.1f} {fy - 14.3 * c:.1f} L {fx - 6.5 * c:.1f} {fy - 12.9 * c:.1f} Z" fill="{fox_stone}" stroke="{fox_dark}" stroke-width="{0.45 * c:.1f}" stroke-linejoin="round"/>')
    out.append(f'<circle cx="{fx - 4.6 * c:.1f}" cy="{fy - 16.1 * c:.1f}" r="{0.55 * c:.1f}" fill="{mix_hex(fox_dark, "#2b2620", 0.5)}"/>')
    # The red bib and front paws.
    out.append(f'<path d="M {fx - 5.1 * c:.1f} {fy - 12.4 * c:.1f} Q {fx - 3.2 * c:.1f} {fy - 10.3 * c:.1f} {fx - 1.2 * c:.1f} {fy - 12.4 * c:.1f} L {fx - 2 * c:.1f} {fy - 14.1 * c:.1f} Q {fx - 3.2 * c:.1f} {fy - 12.9 * c:.1f} {fx - 4.3 * c:.1f} {fy - 14.1 * c:.1f} Z" fill="#b64a3a" opacity=".92"/>')
    out.append(f'<path d="M {fx - 3.8 * c:.1f} {fy - 2.3 * c:.1f} L {fx - 3.6 * c:.1f} {fy - 1.1 * c:.1f} M {fx - 0.6 * c:.1f} {fy - 2.2 * c:.1f} L {fx - 0.9 * c:.1f} {fy - 1 * c:.1f}" stroke="{fox_dark}" stroke-width="{0.8 * c:.1f}" stroke-linecap="round"/>')
    if snow:
        out.append(f'<path d="M {fx - 6.4 * c:.1f} {fy - 17.9 * c:.1f} Q {fx - 3.4 * c:.1f} {fy - 19.6 * c:.1f} {fx - 0.5 * c:.1f} {fy - 17.9 * c:.1f}" fill="none" stroke="#ffffff" stroke-width="{1.8 * c:.1f}" stroke-linecap="round" opacity=".92"/>')
        out.append(f'<path d="M {fx - 5 * c:.1f} {fy - 4.8 * c:.1f} Q {fx - 1 * c:.1f} {fy - 6.8 * c:.1f} {fx + 3.8 * c:.1f} {fy - 5.2 * c:.1f}" fill="none" stroke="#ffffff" stroke-width="{1.8 * c:.1f}" stroke-linecap="round" opacity=".85"/>')
        out.append(f'<ellipse cx="{fx:.1f}" cy="{fy - 2.4 * c:.1f}" rx="{6.2 * c:.1f}" ry="{2.2 * c:.1f}" fill="#ffffff" opacity=".8"/>')
    # Moss gathers at the pedestal.
    for i in range(3):
        out.append(f'<ellipse cx="{fx - 5 * c + i * 4.2 * c:.1f}" cy="{fy - 1.1 * c:.1f}" rx="{1.8 * c:.1f}" ry="{0.8 * c:.1f}" fill="{pal["grass_dark"]}" opacity=".45"/>')
    # A few petals or leaves catch on the stone.
    if season in ("spring", "autumn"):
        color = pal["canopy"][4] if season == "spring" else pal["canopy"][2]
        for i, (px, py) in enumerate([(x - 12, base_y + 7), (x + 9, base_y + 12), (x - 20, base_y + 3)]):
            out.append(f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{1.8 * c:.1f}" ry="{1.1 * c:.1f}" fill="{color}" opacity=".78" transform="rotate({-24 + i * 21} {px:.1f} {py:.1f})"/>')
    return "".join(out)


def draw_hamlet(season, pal):
    out = [
        pagoda(1318, 478, 1.0, season, pal),
        draw_shrine_gate(season, pal),
        draw_hillside_wall(season, pal),
        bamboo_fence(1364, 692, 66, 38, season, pal, seed=3),
        storehouse(season, pal),
        japanese_house(season, pal),
        hamlet_life(season, pal),
        house_garden(season, pal),
    ]
    return "".join(out)


def draw_seasonal_life(season, pal):
    out = []
    if season == "spring":
        for i, (x, y) in enumerate([(392, 566), (968, 648), (1266, 730), (186, 700)]):
            color = pal["flower"][i % len(pal["flower"])]
            out.append(butterfly(x, y + (i % 2) * 8, color))
    if season == "summer":
        out.append(dragonfly(700, 646))
        for i, (x, y) in enumerate([(340, 610), (1180, 700)]):
            out.append(butterfly(x, y, pal["flower"][(i + 1) % len(pal["flower"])]))
    if season == "autumn":
        color = "#4a2f33"
        for i, (x, y, sc) in enumerate([(1020, 118, 0.9), (1060, 142, 0.8), (1100, 118, 0.9), (1140, 142, 0.75), (1180, 118, 0.8)]):
            out.append(goose(x, y, sc, color))
    if season == "winter":
        # Icicles hang from the old limb and the dock, thin and glassy.
        for i, (x, y, length) in enumerate([(438, 400, 18), (512, 390, 13), (606, 378, 22), (700, 366, 15), (784, 354, 11)]):
            out.append(f'<ellipse cx="{x:.1f}" cy="{y - 2:.1f}" rx="4.4" ry="2.2" fill="#ffffff" opacity=".92"/>')
            d = f"M {x:.1f} {y:.1f} Q {x + 1.6:.1f} {y + length * 0.62:.1f} {x:.1f} {y + length:.1f} Q {x - 1.6:.1f} {y + length * 0.58:.1f} {x:.1f} {y:.1f} Z"
            out.append(f'<path d="{d}" fill="#d6ecf8" opacity=".88"/>')
            out.append(f'<path d="M {x - 0.8:.1f} {y + 2:.1f} Q {x + 0.2:.1f} {y + length * 0.6:.1f} {x - 0.2:.1f} {y + length - 2:.1f}" fill="none" stroke="#ffffff" stroke-width="0.9" stroke-linecap="round" opacity=".75"/>')
        for i, (x, length) in enumerate([(438, 10), (470, 7), (506, 12), (540, 8), (578, 11)]):
            d = f"M {x:.1f} 744 Q {x + 1.2:.1f} {744 + length * 0.6:.1f} {x:.1f} {744 + length:.1f} Q {x - 1.2:.1f} {744 + length * 0.55:.1f} {x:.1f} 744 Z"
            out.append(f'<path d="{d}" fill="#d6ecf8" opacity=".82"/>')
        # Tracks follow the path toward the pond.
        for i in range(9):
            y = 662 + i * 8.4
            cx = 1004 + (y - 662) * 0.9
            side = 4 if i % 2 else -4
            out.append(f'<ellipse cx="{cx + side:.1f}" cy="{y:.1f}" rx="2.6" ry="1.9" fill="#8aa3b4" opacity=".62" transform="rotate(-8 {cx + side:.1f} {y:.1f})"/>')
            for t in range(3):
                out.append(f'<circle cx="{cx + side - 1.6 + t * 1.5:.1f}" cy="{y - 2.2:.1f}" r="0.8" fill="#8aa3b4" opacity=".6"/>')
        # A snow hare sits above the tall grass, ears up.
        out.append('<path d="M 1238 696 Q 1236 682 1249 680 Q 1263 678 1267 688 Q 1269 697 1257 698 Q 1245 699 1238 696 Z" fill="#b9c9d3"/>')
        out.append('<ellipse cx="1263" cy="681" rx="6.4" ry="5.4" fill="#c4d3dc"/>')
        out.append('<ellipse cx="1260" cy="671" rx="2.1" ry="8.6" fill="#b9c9d3" transform="rotate(-12 1260 671)"/>')
        out.append('<ellipse cx="1267" cy="669.5" rx="2.2" ry="9.4" fill="#b9c9d3" transform="rotate(7 1267 669.5)"/>')
        out.append('<ellipse cx="1260" cy="672" rx="0.9" ry="5.6" fill="#e0bcc4" opacity=".5" transform="rotate(-12 1260 672)"/>')
        out.append('<circle cx="1265" cy="679" r="1.1" fill="#3c4b54"/>')
        out.append('<path d="M 1269 683 Q 1271 684 1269 685" fill="none" stroke="#7d8f99" stroke-width="0.8" stroke-linecap="round"/>')
        out.append('<ellipse cx="1240" cy="690" rx="4.4" ry="3.2" fill="#e8f2f8" opacity=".95"/>')
        out.append('<path d="M 1241 697 Q 1240 700 1242 701 M 1249 698 Q 1248 701 1250 702 M 1256 697 Q 1256 700 1258 701" fill="none" stroke="#b9c9d3" stroke-width="1.8" stroke-linecap="round"/>')
        out.append('<ellipse cx="1252" cy="700" rx="18" ry="2.2" fill="#7d98a8" opacity=".35"/>')
    if season == "monsoon":
        # Broken oval rings where the rain meets the pond.
        for i, (cx, cy, w, h) in enumerate([
            (610, 676, 22, 7), (700, 718, 28, 8), (790, 690, 18, 6),
            (880, 750, 30, 9), (980, 704, 24, 7), (1060, 768, 34, 9),
            (690, 768, 20, 6), (930, 676, 16, 5),
        ]):
            op = 0.16 + (i % 3) * 0.05
            out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{w / 2:.1f}" ry="{h / 2:.1f}" fill="none" stroke="{pal["water_light"]}" stroke-width="1.2" stroke-dasharray="{w * 0.32:.0f} {w * 0.22:.0f}" opacity="{op:.2f}"/>')
            out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{w * 0.28:.1f}" ry="{h * 0.24:.1f}" fill="none" stroke="{pal["water_light"]}" stroke-width="0.8" opacity="{op * 0.7:.2f}"/>')
        # A frog rests on a lily pad.
        frog = "#6f9e4a"
        out.append('<ellipse cx="890" cy="702" rx="7.2" ry="4.4" fill="#6f9e4a"/>')
        out.append('<path d="M 883 699 Q 885 692 890 692 Q 895 692 897 699 Z" fill="#7cae55"/>')
        for ex in (885.6, 894.4):
            out.append(f'<circle cx="{ex}" cy="694" r="2.2" fill="#7cae55"/>')
            out.append(f'<circle cx="{ex}" cy="693.8" r="1" fill="#26301f"/>')
            out.append(f'<circle cx="{ex - 0.3}" cy="693.5" r="0.35" fill="#ffffff" opacity=".8"/>')
        out.append('<path d="M 884 705 Q 881 708 886 708 M 896 705 Q 899 708 894 708" fill="none" stroke="#5d8a3d" stroke-width="1.8" stroke-linecap="round"/>')
        out.append('<path d="M 887 699 Q 890 697 893 699" fill="none" stroke="#9cc973" stroke-width="1" stroke-linecap="round" opacity=".8"/>')
    return "".join(out)


def wildflower_drift(season, pal, cx, cy, rx, ry, count, seed):
    """Loose painterly drifts of tiny blossoms across the meadow."""
    if season == "winter":
        return ""
    out = []
    if season == "spring":
        colors = [pal["flower"][0], pal["flower"][2], mix_hex(pal["canopy"][4], "#ffffff", 0.2)]
    elif season == "summer":
        colors = [pal["flower"][0], pal["flower"][1], pal["flower"][2]]
    else:
        colors = [pal["flower"][1], pal["flower"][2], pal["canopy"][4]]
    for i in range(count):
        a = hash01(i, 1, seed) * math.tau
        r = math.sqrt(hash01(i, 2, seed + 1))
        x = cx + math.cos(a) * rx * r
        y = cy + math.sin(a) * ry * r
        if in_pond(x, y):
            continue
        scale = 0.55 + hash01(i, 3, seed + 2) * 0.7
        color = colors[i % len(colors)]
        if season == "summer" and i % 5 == 0:
            # A few taller seed heads lift above the low drift.
            out.append(blade(x, y + 5, 8 + hash01(i, 4, seed + 3) * 9, 1, pal["grass_dark"], lean=-2 + i % 5, opacity=0.6))
        for p in range(4):
            ang = p * math.tau / 4 + i * 0.5
            px = x + math.cos(ang) * 1.5 * scale
            py = y + math.sin(ang) * 1.1 * scale
            out.append(f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{1.15 * scale:.1f}" ry="{0.85 * scale:.1f}" fill="{color}" opacity=".85"/>')
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{0.6 * scale:.1f}" fill="{pal["flower"][1] if season != "autumn" else "#f2e0a8"}"/>')
    return "".join(out)


def draw_gold_motes(season, pal):
    """Pollen and fine dust catch the late light in front of the valley."""
    if season == "monsoon":
        return ""
    if season == "winter":
        tone, count, alpha = "#eef4ff", 10, 0.3
    else:
        tone = mix_hex(pal["sun_glow"], "#fff2c8", 0.55)
        count = 22 if season in ("summer", "autumn") else 16
        alpha = 0.45 if season != "autumn" else 0.5
    out = ['<g class="gold-motes">']
    for i in range(count):
        x = 620 + hash01(i, 71, 8810) * 760
        y = 498 + hash01(i, 72, 8811) * 292
        r = 0.6 + hash01(i, 73, 8812) * 1.2
        o = alpha * (0.3 + hash01(i, 74, 8813) * 0.5)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{tone}" opacity="{o:.2f}"/>')
        if i % 8 == 0:
            # Now and then a seed hangs in the air inside a faint halo.
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 3.4:.1f}" fill="{tone}" opacity="{o * 0.12:.2f}"/>')
    out.append('</g>')
    return "".join(out)


def draw_details(season, pal):
    out = []
    spots = [
        (92, 690), (170, 726), (248, 690), (70, 640), (150, 612),
        (824, 646), (866, 716), (712, 748), (884, 612), (560, 590),
        (470, 742), (438, 704), (512, 764), (588, 616), (640, 646),
        (1108, 604), (1168, 622), (1052, 596), (1144, 660),
        (1228, 630), (1272, 706), (1328, 618), (1372, 744),
        (1408, 668), (1246, 760), (1292, 580), (1344, 690),
    ]
    for i, (x, y) in enumerate(spots):
        if in_pond(x, y) or (x > 1120 and y > 590):
            continue
        if season == "winter":
            out.append(f'<ellipse cx="{x + 10}" cy="{y + 3}" rx="{10 + hash01(i, 1, 660) * 5:.1f}" ry="{2.6 + hash01(i, 2, 661) * 1.6:.1f}" fill="#ffffff" opacity=".78"/>')
            if i % 3 == 0:
                out.append(rock(x, y - 10, pal, 0.7))
            continue
        if i % 4 == 0:
            out.append(rock(x, y, pal, 0.8))
        elif i % 4 == 1:
            out.append(mushroom(x, y - 10, pal))
        else:
            out.append(flower(x, y, pal, pal["flower"][i % len(pal["flower"])]))
    if season != "winter":
        clusters = [
            (108, 726, 4), (236, 620, 3), (548, 606, 3), (742, 662, 4),
            (1016, 688, 3), (1240, 628, 4), (1362, 742, 3), (878, 760, 3),
        ]
        for i, (x, y, count) in enumerate(clusters):
            if in_pond(x, y):
                continue
            out.append(flower_cluster(x, y, pal, pal["flower"], count, 760 + i * 7))
    drifts = [
        (166, 648, 64, 26, 26, 4110), (238, 714, 58, 20, 20, 4120),
        (548, 640, 40, 16, 16, 4130), (930, 764, 58, 18, 22, 4140),
        (1084, 736, 48, 16, 18, 4150), (1190, 672, 44, 18, 16, 4160),
        (72, 700, 46, 18, 18, 4170),
    ]
    for cx, cy, rx, ry, count, seed in drifts:
        out.append(wildflower_drift(season, pal, cx, cy, rx, ry, count, seed))
    out.append(draw_sapling(1138, 650, 0.9, pal, season, 731))
    out.append(draw_sapling(1046, 626, 0.52, pal, season, 732))
    out.append(draw_sapling(1392, 700, 0.65, pal, season, 734))
    out.append(draw_bush(132, 610, pal, season, 0.9))
    out.append(draw_bush(858, 606, pal, season, 0.8))
    out.append(draw_bush(56, 560, pal, season, 0.6))
    out.append(draw_bush(1090, 612, pal, season, 0.7))
    # Midground grass softens the tree base and pond rim.
    for i in range(40):
        x = 150 + hash01(i, 24, 646) * 380
        if in_pond(x, 756):
            continue
        h = 14 + hash01(i, 25, 647) * 24
        color = pal["grass_dark"] if i % 2 else pal["grass"]
        out.append(blade(x, 776, h, 2.2 + hash01(i, 26, 648) * 1.6, color, lean=(hash01(i, 27, 649) - 0.5) * 12, opacity=0.72))
    # A handful of reeds and cattails mark the pond edge.
    reeds = [(534, 640), (512, 688), (900, 648), (922, 706), (500, 744), (872, 780), (630, 608)]
    for i, (x, y) in enumerate(reeds):
        h = 34 + (i % 3) * 12
        if i % 3 == 0:
            out.append(cattail(x, y, h, pal["reed"], darken(pal["reed"], 0.38)))
        else:
            out.append(blade(x, y, h, 2.6, pal["reed"], lean=(i % 3 - 1) * 5, opacity=0.85))
            out.append(f'<ellipse cx="{x + (i % 3 - 1) * 5:.1f}" cy="{y - h + 1:.1f}" rx="1.6" ry="4.2" fill="{lighten(pal["reed"], 0.15)}" opacity=".7"/>')
        if season == "winter":
            out.append(f'<ellipse cx="{x:.1f}" cy="{y - h - 4:.1f}" rx="4" ry="1.8" fill="#ffffff" opacity=".9"/>')
    out.append(draw_seasonal_life(season, pal))
    out.append(draw_foliage_life(season, pal))
    out.append(draw_gold_motes(season, pal))
    return "".join(out)


def blade(x, base_y, height, width, color, lean=0, opacity=0.9):
    """A single curved grass blade, wide at the root and drawn to a tip."""
    tip_x = x + lean
    tip_y = base_y - height
    d = (
        f"M {x - width / 2:.1f} {base_y:.1f} "
        f"C {x - width * 0.45 + lean * 0.18:.1f} {base_y - height * 0.42:.1f} "
        f"{x + lean * 0.45:.1f} {base_y - height * 0.78:.1f} "
        f"{tip_x:.1f} {tip_y:.1f} "
        f"C {x + lean * 0.35 + width * 0.55:.1f} {base_y - height * 0.62:.1f} "
        f"{x + width * 0.72:.1f} {base_y - height * 0.28:.1f} "
        f"{x + width / 2:.1f} {base_y:.1f} Z"
    )
    out = [f'<path d="{d}" fill="{color}" opacity="{opacity}"/>']
    ridge = f"M {x:.1f} {base_y - 2:.1f} Q {x + lean * 0.35:.1f} {base_y - height * 0.55:.1f} {tip_x - 0.6:.1f} {tip_y + 2:.1f}"
    out.append(f'<path d="{ridge}" fill="none" stroke="{lighten(color, 0.22)}" stroke-width="{max(0.8, width * 0.14):.1f}" stroke-linecap="round" opacity="{opacity * 0.4:.2f}"/>')
    return "".join(out)


def fern(x, y, scale, color, snow=False):
    """An arching frond with paired pinnae instead of stacked bars."""
    out = []
    inward = 1 if x < W / 2 else -1
    height = 82 * scale
    tip = (x + inward * 42 * scale, y - height)
    ctrl = (x + inward * 6 * scale, y - height * 0.55)
    stem = f"M {x:.1f} {y:.1f} Q {ctrl[0]:.1f} {ctrl[1]:.1f} {tip[0]:.1f} {tip[1]:.1f}"
    out.append(f'<path d="{stem}" fill="none" stroke="{darken(color, 0.12)}" stroke-width="{max(1.3, 2.0 * scale):.1f}" stroke-linecap="round" opacity=".9"/>')
    count = 12
    for i in range(count):
        t = 0.12 + i * 0.074
        px = (1 - t) ** 2 * x + 2 * (1 - t) * t * ctrl[0] + t * t * tip[0]
        py = (1 - t) ** 2 * y + 2 * (1 - t) * t * ctrl[1] + t * t * tip[1]
        span = (10 + 24 * math.sin(math.pi * t)) * scale
        for side in (-1, 1):
            # Pinnae sweep up and overlap, so the frond reads as a feather.
            angle = (-0.38 if side > 0 else math.pi + 0.38) + side * 0.02
            out.append(_leaf_blade(px, py + 1.2 * scale, span, 3.1 * scale, angle, color, 0.88))
            if snow and i % 3 == 0:
                out.append(_leaf_blade(px, py - 0.2 * scale, span * 0.86, 1.2 * scale, angle, "#ffffff", 0.72))
    out.append(f'<ellipse cx="{tip[0]:.1f}" cy="{tip[1] + 2:.1f}" rx="{2.4 * scale:.1f}" ry="{1.2 * scale:.1f}" fill="{color}" opacity=".9"/>')
    return "".join(out)


def cattail(x, y, height, color, head):
    out = []
    tip_x = x + (hash01(int(x), int(y), 3700) - 0.5) * 10
    d = f"M {x:.1f} {y:.1f} Q {x + (tip_x - x) * 0.25:.1f} {y - height * 0.55:.1f} {tip_x:.1f} {y - height:.1f}"
    out.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="3.4" stroke-linecap="round"/>')
    out.append(f'<path d="{d}" fill="none" stroke="{lighten(color, 0.28)}" stroke-width="1.1" stroke-linecap="round" opacity=".45" transform="translate(-1,0)"/>')
    # A broad leaf or two rises with the stem.
    for i, side in enumerate((-1, 1)):
        lh = height * (0.42 + i * 0.14)
        ld = f"M {x + side * 2:.1f} {y:.1f} Q {x + side * 12:.1f} {y - lh * 0.5:.1f} {x + side * (10 + i * 4):.1f} {y - lh:.1f}"
        out.append(f'<path d="{ld}" fill="none" stroke="{color}" stroke-width="{3 - i:.1f}" stroke-linecap="round" opacity=".78"/>')
    hy = y - height + 10
    out.append(f'<path d="{organic_blob(tip_x, hy, 5.2, 11.5, 3710 + int(x), 11, 0.1, 4)}" fill="{head}"/>')
    out.append(f'<path d="{organic_blob(tip_x - 1, hy - 1.4, 3.4, 8.4, 3720 + int(x), 11, 0.1, 4)}" fill="{lighten(head, 0.18)}" opacity=".55"/>')
    out.append(f'<path d="M {tip_x:.1f} {y - height - 1:.1f} L {tip_x + 1:.1f} {hy - 12:.1f}" fill="none" stroke="{head}" stroke-width="1.8" stroke-linecap="round" opacity=".9"/>')
    return "".join(out)


def pampas_clump(x, base_y, scale, pal, season, seed):
    """A susuki clump: arching blades and soft, backlit seed plumes."""
    out = []
    dry = season in ("autumn", "winter")
    blade_color = mix_hex(pal["grass_dark"], pal["grass"], 0.4 if dry else 0.2)
    if season == "winter":
        blade_color = mix_hex(pal["grass_dark"], "#cfdce4", 0.36)
    edge_color = mix_hex(pal["grass_light"], pal["sun_glow"], 0.22)
    for i in range(16):
        bx = x + (hash01(i, 1, seed) - 0.5) * 54 * scale
        h = (52 + hash01(i, 2, seed + 1) * 72) * scale
        lean = (bx - x) * 0.9 + (hash01(i, 3, seed + 2) - 0.5) * 26 * scale
        w = (2.2 + hash01(i, 4, seed + 3) * 2.6) * scale
        color = edge_color if i % 4 == 0 else blade_color
        out.append(blade(bx, base_y, h, w, color, lean=lean, opacity=0.7 + hash01(i, 5, seed + 4) * 0.22))
    if season == "spring":
        return "".join(out)
    plume_color = {
        "summer": mix_hex("#e9e4c4", pal["grass_light"], 0.2),
        "autumn": mix_hex("#f0d9a6", pal["sun_glow"], 0.24),
        "winter": mix_hex("#d8c9b4", pal["sky"][2], 0.18),
        "monsoon": mix_hex("#cfc7a8", pal["grass_light"], 0.16),
    }[season]
    plume_shade = mix_hex(plume_color, pal["soil"], 0.34)
    plume_light = mix_hex(plume_color, "#ffffff", 0.38)
    for i in range(5):
        sx = x + (hash01(i, 6, seed + 10) - 0.5) * 34 * scale
        h = (94 + hash01(i, 7, seed + 11) * 74) * scale
        lean = (hash01(i, 8, seed + 12) - 0.5) * 34 * scale
        top_x = sx + lean
        top_y = base_y - h
        d = f"M {sx:.1f} {base_y:.1f} Q {sx + lean * 0.25:.1f} {base_y - h * 0.55:.1f} {top_x:.1f} {top_y:.1f}"
        out.append(f'<path d="{d}" fill="none" stroke="{mix_hex(plume_shade, blade_color, 0.4)}" stroke-width="{1.1 * scale:.1f}" stroke-linecap="round" opacity=".85"/>')
        for k in range(13):
            t = k / 12
            py = top_y + t * 27 * scale
            spread = (9 - abs(t - 0.42) * 14) * scale
            side = 1 if k % 2 else -1
            tipx = top_x + side * max(2, spread) * (0.6 + hash01(i * 13 + k, 9, seed + 13) * 0.5)
            tipy = py + (hash01(i * 13 + k, 10, seed + 14) - 0.5) * 5 * scale
            out.append(f'<path d="M {top_x:.1f} {py:.1f} Q {top_x + side * spread * 0.4:.1f} {py - 2 * scale:.1f} {tipx:.1f} {tipy:.1f}" fill="none" stroke="{plume_color if k % 3 else plume_light}" stroke-width="{0.8 * scale:.1f}" stroke-linecap="round" opacity=".8"/>')
        out.append(f'<ellipse cx="{top_x:.1f}" cy="{top_y + 10 * scale:.1f}" rx="{5.5 * scale:.1f}" ry="{13 * scale:.1f}" fill="{plume_light}" opacity=".18"/>')
    if season in ("autumn", "winter"):
        for i in range(6):
            fx = x + (hash01(i, 15, seed + 20) - 0.5) * 130 * scale
            fy = base_y - (80 + hash01(i, 16, seed + 21) * 80) * scale
            out.append(f'<path d="M {fx:.1f} {fy:.1f} q 2 -2 4 0 M {fx + 2:.1f} {fy + 1:.1f} l 1 3" fill="none" stroke="{plume_color}" stroke-width=".7" stroke-linecap="round" opacity=".55"/>')
    return "".join(out)


def draw_foreground(season, pal):
    out = []
    dry = season == "winter"
    back_color = mix_hex(pal["grass_dark"], pal["grass"], 0.35)
    dark_color = darken(pal["grass_dark"], 0.2)
    # Layered banks of grass frame the bottom corners. Each blade grows from
    # its own point, so the clump has a soft, wind-combed edge.
    for i in range(64):
        x = 2 + hash01(i, 13, 631) * 330
        base_y = 804 + hash01(i, 14, 632) * 8
        h = 38 + hash01(i, 15, 633) * 78
        w = 3.4 + hash01(i, 16, 634) * 5.2
        lean = -14 + hash01(i, 17, 635) * 18
        out.append(blade(x, base_y, h, w, back_color, lean=lean, opacity=0.72 + hash01(i, 18, 636) * 0.22))
    for i in range(38):
        x = 0 + hash01(i, 19, 637) * 260
        base_y = 810 + hash01(i, 20, 638) * 6
        h = 48 + hash01(i, 21, 639) * 74
        w = 4.6 + hash01(i, 22, 640) * 4.6
        lean = -10 + hash01(i, 23, 641) * 16
        out.append(blade(x, base_y, h, w, dark_color, lean=lean, opacity=0.9))
    # The right bank gets its own tufts so the wide frame still feels framed.
    for i in range(30):
        x = 1090 + hash01(i, 26, 648) * 180
        base_y = 806 + hash01(i, 27, 649) * 8
        h = 32 + hash01(i, 28, 650) * 58
        w = 3.4 + hash01(i, 29, 651) * 4.4
        lean = -8 + hash01(i, 30, 652) * 16
        out.append(blade(x, base_y, h, w, back_color, lean=lean, opacity=0.7 + hash01(i, 31, 653) * 0.22))
    for i in range(24):
        x = 1130 + hash01(i, 32, 654) * 220
        base_y = 812 + hash01(i, 33, 655) * 6
        h = 44 + hash01(i, 34, 656) * 60
        w = 4.6 + hash01(i, 35, 657) * 5.4
        lean = -6 + hash01(i, 36, 658) * 16
        out.append(blade(x, base_y, h, w, dark_color, lean=lean, opacity=0.88))
    # A looser, wilder fringe on the far right.
    for i in range(36):
        x = 1230 + hash01(i, 37, 659) * (W - 1234)
        base_y = 806 + hash01(i, 38, 660) * 8
        h = 26 + hash01(i, 39, 661) * 54
        w = 3 + hash01(i, 40, 662) * 4.6
        lean = -8 + hash01(i, 41, 663) * 14
        out.append(blade(x, base_y, h, w, back_color, lean=lean, opacity=0.68 + hash01(i, 42, 664) * 0.2))
    if dry:
        for i in range(22):
            x = hash01(i, 43, 665) * 360
            base_y = 810
            h = 26 + hash01(i, 44, 666) * 34
            out.append(blade(x, base_y, h, 2.6, "#8fa4b4", lean=6, opacity=0.7))
            out.append(f'<ellipse cx="{x + 6:.1f}" cy="{base_y - h - 1:.1f}" rx="{2.6 + hash01(i, 45, 667) * 2.4:.1f}" ry="1.6" fill="#ffffff" opacity=".75"/>')
    out.append(fern(58, 770, 1.25, dark_color, snow=dry))
    out.append(fern(922, 790, 1.0, dark_color, snow=dry))
    out.append(fern(238, 806, 0.8, back_color, snow=dry))
    out.append(fern(1178, 806, 0.9, dark_color, snow=dry))
    out.append(fern(1248, 792, 0.8, back_color, snow=dry))
    out.append(fern(1398, 806, 0.75, dark_color, snow=dry))
    # Cattails around the near edge of the pond.
    reeds = [(902, 786, 96), (926, 796, 118), (952, 784, 84), (876, 800, 72), (1118, 800, 102), (1152, 808, 126), (1188, 800, 90), (1220, 808, 108), (1268, 800, 86)]
    for i, (x, y, h) in enumerate(reeds):
        color = "#8a6a4a" if dry else pal["reed"]
        head = "#7a5a3a" if dry else "#5a3a22"
        out.append(cattail(x, y, h, color, head))
        if dry:
            out.append(f'<ellipse cx="{x:.1f}" cy="{y - h - 6:.1f}" rx="4.6" ry="2" fill="#ffffff" opacity=".8"/>')
    # A darker lip along the bottom edge.
    out.append(f'<path d="M 0 792 Q {W / 2} 786 {W} 792 L {W} {H} L 0 {H} Z" fill="{darken(pal["grass_dark"], 0.38)}" opacity=".8"/>')
    # Tall susuki frame the near corners, their plumes catching the sky.
    out.append(pampas_clump(34, 814, 1.05, pal, season, 5200))
    out.append(pampas_clump(1412, 818, 1.1, pal, season, 5210))
    out.append(pampas_clump(1054, 820, 0.72, pal, season, 5220))
    out.append(pampas_clump(196, 820, 0.66, pal, season, 5230))
    return "".join(out)


def draw_horizon_wash(season, pal):
    if season == "summer":
        return soft_wash(season, "horizon-wash", 430, 600, "#f5d79a", 0.05)
    if season == "spring":
        return soft_wash(season, "horizon-wash", 420, 590, "#ffd7e7", 0.08)
    if season == "autumn":
        return soft_wash(season, "horizon-wash", 390, 580, "#ff9b45", 0.1)
    if season == "winter":
        return soft_wash(season, "horizon-wash", 410, 580, "#bcd9ff", 0.08)
    if season == "monsoon":
        return soft_wash(season, "horizon-wash", 420, 580, "#cfe8e2", 0.06)
    return ""


def draw_painterly_grade(season, pal):
    """A last pass of sun bloom, cool air, and loose brush marks."""
    sx, sy, _ = SUN_POS[season]
    warm, cool = {
        "summer": ("#ffe08a", "#2f607a"),
        "winter": ("#ffd9c8", "#3f5a78"),
        "monsoon": ("#e8d7a8", "#2f4a4c"),
        "autumn": ("#ffb85e", "#4b3a63"),
        "spring": ("#ffe0c0", "#3f6f8f"),
    }[season]
    out = [
        f'<defs><radialGradient id="grade-sun-{season}" gradientUnits="userSpaceOnUse" cx="{sx}" cy="{sy}" r="680">'
        f'<stop offset="0" stop-color="{warm}" stop-opacity=".10"/>'
        f'<stop offset=".38" stop-color="{warm}" stop-opacity=".045"/>'
        f'<stop offset="1" stop-color="{warm}" stop-opacity="0"/>'
        '</radialGradient>'
        f'<linearGradient id="grade-split-{season}" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{W}" y2="{H}">'
        f'<stop offset="0" stop-color="{warm}" stop-opacity=".035"/>'
        f'<stop offset=".55" stop-color="{warm}" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="{cool}" stop-opacity=".05"/>'
        '</linearGradient></defs>'
        f'<rect width="{W}" height="{H}" fill="url(#grade-sun-{season})"/>'
        f'<rect width="{W}" height="{H}" fill="url(#grade-split-{season})"/>'
    ]
    # Loose horizontal sky strokes break the gradient into paint.
    sky_a = mix_hex(pal["sky"][2], "#ffffff", 0.2)
    sky_b = mix_hex(pal["sky"][1], warm, 0.16)
    for i in range(64):
        x = 20 + hash01(i, 51, 9100) * (W - 120)
        y = 30 + hash01(i, 52, 9101) * 330
        length = 24 + hash01(i, 53, 9102) * 104
        color = sky_a if i % 3 else sky_b
        out.append(f'<path d="M {x:.1f} {y:.1f} Q {x + length * 0.5:.1f} {y - 2:.1f} {x + length:.1f} {y + 0.6:.1f}" fill="none" stroke="{color}" stroke-width="{1.2 + hash01(i, 54, 9103) * 2.2:.1f}" stroke-linecap="round" opacity="{0.03 + hash01(i, 55, 9104) * 0.04:.2f}"/>')
    # Short dabs of meadow light and shade settle the near ground.
    for i in range(120):
        x = 24 + hash01(i, 61, 9200) * (W - 48)
        y = 570 + hash01(i, 62, 9201) * 214
        if in_pond(x, y):
            continue
        length = 4 + hash01(i, 63, 9202) * 12
        color = pal["grass_light"] if i % 3 else darken(pal["grass_dark"], 0.08)
        out.append(f'<path d="M {x:.1f} {y:.1f} Q {x + length * 0.5:.1f} {y - 1.6:.1f} {x + length:.1f} {y + 0.4:.1f}" fill="none" stroke="{color}" stroke-width="{0.8 + hash01(i, 64, 9203) * 1.2:.1f}" stroke-linecap="round" opacity="{0.04 + hash01(i, 65, 9204) * 0.05:.2f}"/>')
    return "".join(out)


def build_season_layer(season, pal, with_tree=True, with_details=True, group=True):
    parts = [
        draw_sky(season, pal),
        draw_horizon_wash(season, pal),
        draw_cirrus(season, pal),
        draw_aurora(season, pal),
        draw_stars(season),
        draw_sun(season, pal),
        draw_horizon_clouds(season, pal),
        draw_ridges(season, pal),
        soft_wash(season, "depth-haze", 390, 590, mix_hex(pal["sky"][-1], "#ffffff", 0.18), 0.14),
        draw_terraces(season, pal),
        draw_land(season, pal),
        draw_pond(season, pal),
    ]
    if with_tree:
        back, over = draw_tree(season, pal)
        parts.extend([back, canopy(season, pal), over, draw_dock(season, pal)])
    if with_details:
        parts.append(draw_details(season, pal))
    parts.append(draw_hamlet(season, pal))
    parts.append(draw_foreground(season, pal))
    parts.append(draw_painterly_grade(season, pal))
    body = "".join(parts)
    if not group:
        return body
    return f'<g class="season s-{season}">{body}</g>'


