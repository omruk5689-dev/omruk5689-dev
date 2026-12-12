#!/usr/bin/env python3
"""Build the painted Fuji lake card: still water, cherry blossom, spring sky."""

import argparse
import math
from pathlib import Path

from art_common import hash01, mix_hex, organic_blob, petal, smooth_path, tapered_limb

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT = ROOT / "assets" / "fuji-lake.svg"

W, H = 1440, 960
HORIZON = 648
CX = 620
PEAK_Y = 352
BASE_Y = HORIZON
HALF = 445
SNOWLINE = 476
# The snowline runs wider than the cone at that height so the jagged edge is
# always cut by the silhouette instead of stopping short of it.
SNOW_HALF = 222

SKY_TOP = "#3a83c4"
SKY_MID = "#79b2d6"
SKY_PALE = "#c4dce8"
SKY_WARM = "#f2d3d7"
SKY_HORIZON = "#fbe8e3"


def draw_sky():
    return "".join([
        f'<defs>'
        f'<linearGradient id="sky" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="{HORIZON}">'
        f'<stop offset="0" stop-color="{SKY_TOP}"/>'
        f'<stop offset=".34" stop-color="{SKY_MID}"/>'
        f'<stop offset=".68" stop-color="{SKY_PALE}"/>'
        f'<stop offset=".88" stop-color="{SKY_WARM}"/>'
        f'<stop offset="1" stop-color="{SKY_HORIZON}"/>'
        f'</linearGradient>'
        f'<radialGradient id="horizon-glow" gradientUnits="userSpaceOnUse" cx="{CX}" cy="{HORIZON - 20}" r="640">'
        f'<stop offset="0" stop-color="#fff3e8" stop-opacity=".34"/>'
        f'<stop offset=".5" stop-color="#ffe3df" stop-opacity=".13"/>'
        f'<stop offset="1" stop-color="#ffe3df" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<radialGradient id="zenith-cool" gradientUnits="userSpaceOnUse" cx="{CX}" cy="-60" r="760">'
        f'<stop offset="0" stop-color="#2b6fa5" stop-opacity=".28"/>'
        f'<stop offset=".62" stop-color="#2b6fa5" stop-opacity=".08"/>'
        f'<stop offset="1" stop-color="#2b6fa5" stop-opacity="0"/>'
        f'</radialGradient>'
        f'</defs>'
        f'<rect x="0" y="0" width="{W}" height="{HORIZON}" fill="url(#sky)"/>'
        f'<rect x="0" y="0" width="{W}" height="{HORIZON}" fill="url(#zenith-cool)"/>'
        f'<rect x="0" y="0" width="{W}" height="{HORIZON}" fill="url(#horizon-glow)"/>'
    ])


def cloud_bank(cx, cy, scale, seed, light, mid, shade, opacity=1.0):
    """A soft cumulus cluster built from overlapping painted lobes."""
    out = [
        f'<g opacity="{opacity:.2f}">',
        f'<path d="{organic_blob(cx, cy + 25 * scale, 188 * scale, 42 * scale, seed + 1, 14, 0.16, 4)}" fill="{shade}" opacity=".55"/>',
    ]
    base = [
        (-152, 8, 54, 34), (-120, -4, 72, 46), (-72, -14, 82, 54),
        (-18, -22, 92, 60), (38, -18, 88, 56), (92, -6, 76, 48),
        (138, 10, 54, 32), (172, 18, 38, 22),
    ]
    for i, (dx, dy, rx, ry) in enumerate(base):
        wobble = 0.9 + hash01(i, seed, 1200) * 0.18
        out.append(
            f'<path d="{organic_blob(cx + dx * scale, cy + dy * scale, rx * scale * wobble, ry * scale * wobble, seed * 13 + i, 13, 0.12, 5)}" '
            f'fill="{mid}" opacity=".94"/>'
        )
    crown = [
        (-112, -28, 56, 38), (-58, -42, 64, 46), (4, -48, 70, 50),
        (62, -40, 62, 44), (112, -24, 48, 32),
    ]
    for i, (dx, dy, rx, ry) in enumerate(crown):
        out.append(
            f'<path d="{organic_blob(cx + dx * scale, cy + dy * scale, rx * scale, ry * scale, seed * 17 + i, 12, 0.1, 4)}" '
            f'fill="{light}" opacity=".9"/>'
        )
    for i in range(5):
        x = cx + (-96 + i * 48) * scale
        y = cy - (36 + hash01(i, seed, 1201) * 14) * scale
        out.append(
            f'<path d="{organic_blob(x, y, (24 + hash01(i, seed, 1202) * 24) * scale, (10 + hash01(i, seed, 1203) * 8) * scale, seed * 31 + i, 10, 0.12, 4)}" '
            f'fill="#ffffff" opacity=".38"/>'
        )
    out.append(
        f'<path d="{organic_blob(cx + 30 * scale, cy + 38 * scale, 150 * scale, 20 * scale, seed + 9, 13, 0.15, 4)}" fill="{shade}" opacity=".22"/>'
    )
    out.append("</g>")
    return "".join(out)


def cloud_ribbon(x, y, w, thickness, seed, fill, opacity=1.0):
    top = []
    bottom = []
    for i in range(9):
        t = i / 8
        xx = x + w * t
        yy = y + math.sin(t * math.pi * 2 + seed) * thickness * 0.24
        top.append((xx, yy - thickness * (0.3 + 0.7 * math.sin(t * math.pi))))
        bottom.append((xx, yy + thickness * (0.18 + 0.5 * math.sin(t * math.pi))))
    return f'<path d="{smooth_path(top + list(reversed(bottom)), closed=True)}" fill="{fill}" opacity="{opacity:.2f}"/>'


def draw_clouds():
    out = [
        cloud_bank(1128, 286, 1.18, 4100, "#fff8f3", "#f6d8d9", "#d8aebc", 0.95),
        cloud_bank(318, 178, 0.5, 4200, "#fffdfb", "#f8e6e6", "#e5ccd5", 0.72),
        cloud_bank(1178, 356, 0.42, 4300, "#fffaf6", "#f7e3e3", "#e3c5cf", 0.52),
        cloud_ribbon(880, 392, 500, 15, 1.4, "#fbe4e2", 0.18),
        cloud_ribbon(1040, 438, 340, 9, 2.2, "#fff0e9", 0.22),
        cloud_ribbon(70, 118, 360, 10, 0.6, "#f7e6ea", 0.12),
        # Thin high streaks keep the upper sky from reading as a flat wash.
        cloud_ribbon(848, 86, 540, 12, 2.4, "#fdeef1", 0.15),
        cloud_ribbon(474, 322, 250, 8, 1.2, "#eef6fb", 0.13),
        cloud_ribbon(96, 300, 300, 9, 3.4, "#f6ecf3", 0.10),
        cloud_bank(1338, 452, 0.3, 4400, "#fffdfb", "#f9e9e9", "#e8d2d8", 0.45),
        cloud_bank(1246, 176, 0.34, 4500, "#fffdfc", "#f7e7ea", "#e4ccd6", 0.40),
    ]
    return "".join(out)


# Fuji's silhouette measured from the summit (0) to the waterline (1). The x
# value is the fraction of the base half-width; the y value is the fraction of
# the drop from summit to base. Keeping it fractional lets the whole cone
# rescale when the horizon moves.
MOUNTAIN_PROFILE = [
    (0.00, 0.000),
    (0.10, 0.085),
    (0.24, 0.246),
    (0.44, 0.417),
    (0.64, 0.593),
    (0.82, 0.744),
    (0.94, 0.859),
    (1.00, 1.000),
]


def mountain_points():
    base_y = BASE_Y + 14
    drop = base_y - PEAK_Y
    left = [(CX - HALF * xf, PEAK_Y + drop * yf) for xf, yf in reversed(MOUNTAIN_PROFILE)]
    right = [(CX + HALF * xf, PEAK_Y + drop * yf) for xf, yf in MOUNTAIN_PROFILE[1:]]
    return left + right


def mountain_path():
    # Close the silhouette with a flat base so the Catmull-Rom curve cannot
    # balloon the foot of the cone into a skirt.
    return (
        smooth_path(mountain_points())
        + f" L {CX + HALF:.2f} {BASE_Y + 14:.2f} L {CX - HALF:.2f} {BASE_Y + 14:.2f} Z"
    )


def draw_fuji_body():
    body = mountain_path()
    return "".join([
        f'<defs>'
        f'<linearGradient id="fuji-rock" gradientUnits="userSpaceOnUse" x1="0" y1="{PEAK_Y}" x2="0" y2="{BASE_Y + 14}">'
        f'<stop offset="0" stop-color="#46698f"/>'
        f'<stop offset=".42" stop-color="#4a6f98"/>'
        f'<stop offset=".76" stop-color="#5a83a8"/>'
        f'<stop offset="1" stop-color="#7197b6"/>'
        f'</linearGradient>'
        f'<linearGradient id="fuji-east" gradientUnits="userSpaceOnUse" x1="{CX - 40}" y1="0" x2="{CX + HALF}" y2="0">'
        f'<stop offset="0" stop-color="#1b3450" stop-opacity="0"/>'
        f'<stop offset=".55" stop-color="#1b3450" stop-opacity=".04"/>'
        f'<stop offset="1" stop-color="#1b3450" stop-opacity=".20"/>'
        f'</linearGradient>'
        f'<linearGradient id="fuji-foot" gradientUnits="userSpaceOnUse" x1="0" y1="{BASE_Y - 132}" x2="0" y2="{BASE_Y + 10}">'
        f'<stop offset="0" stop-color="#f8e1dc" stop-opacity="0"/>'
        f'<stop offset=".64" stop-color="#f8e1dc" stop-opacity=".20"/>'
        f'<stop offset="1" stop-color="#fbe7e0" stop-opacity=".58"/>'
        f'</linearGradient>'
        f'<clipPath id="fuji-clip"><path d="{body}"/></clipPath>'
        f'</defs>'
        f'<path d="{body}" fill="url(#fuji-rock)"/>'
        f'<g clip-path="url(#fuji-clip)">'
        f'<rect x="{CX - 80}" y="{PEAK_Y - 20}" width="{HALF + 120}" height="{BASE_Y - PEAK_Y + 50}" fill="url(#fuji-east)"/>'
    ] + [
        f'<path d="M {CX + (hash01(i, 21, 3100) - 0.5) * HALF * 1.25:.1f} {PEAK_Y + 96 + hash01(i, 22, 3101) * 120:.1f} '
        f'q {(hash01(i, 23, 3102) - 0.5) * 30:.1f} 120 {(hash01(i, 24, 3103) - 0.5) * 44:.1f} 240" '
        f'fill="none" stroke="#2d4c6b" stroke-width="{1.2 + hash01(i, 25, 3104) * 2.2:.1f}" '
        f'stroke-linecap="round" opacity="{0.06 + hash01(i, 26, 3105) * 0.07:.2f}"/>'
        for i in range(12)
    ] + [
        f'<rect x="{CX - HALF}" y="{BASE_Y - 132}" width="{HALF * 2}" height="152" fill="url(#fuji-foot)"/>'
        f'</g>'
        f'<path d="{body}" fill="none" stroke="#7d9bb9" stroke-width="1.4" opacity=".18"/>'
    ])


def snow_edge():
    edge = []
    notches = [
        (0.06, 0.055, 10), (0.21, 0.06, 16), (0.38, 0.07, 11),
        (0.54, 0.055, 19), (0.70, 0.06, 14), (0.86, 0.05, 17),
        (0.96, 0.04, 7),
    ]
    for i in range(64):
        t = i / 63
        dip = 0.0
        for c, w, depth in notches:
            dip += depth * math.exp(-((t - c) / w) ** 2)
        dip += 3.6 * math.sin(t * 17.0 + 0.7) + 1.6 * math.sin(t * 37.0 + 0.2)
        x = CX - SNOW_HALF + 2 * SNOW_HALF * t
        y = SNOWLINE + 10 - 20 * t + dip + (hash01(i, 4, 3200) - 0.5) * 2.4
        edge.append((x, y))
    return edge


def snow_cap_path():
    return (
        smooth_path(snow_edge())
        + f" L {CX + SNOW_HALF:.1f} {PEAK_Y - 40:.1f} L {CX - SNOW_HALF:.1f} {PEAK_Y - 40:.1f} Z"
    )


def draw_snow():
    edge = snow_edge()
    cap = snow_cap_path()
    cap_h = SNOWLINE - PEAK_Y
    return "".join([
        f'<defs>'
        f'<linearGradient id="snow" gradientUnits="userSpaceOnUse" x1="0" y1="{PEAK_Y}" x2="0" y2="{SNOWLINE + 40}">'
        f'<stop offset="0" stop-color="#ffffff"/>'
        f'<stop offset=".42" stop-color="#f9fcff"/>'
        f'<stop offset=".78" stop-color="#e3eef8"/>'
        f'<stop offset="1" stop-color="#c6d9e9"/>'
        f'</linearGradient>'
        f'<linearGradient id="snow-east" gradientUnits="userSpaceOnUse" x1="{CX - 40}" y1="0" x2="{CX + SNOW_HALF}" y2="0">'
        f'<stop offset="0" stop-color="#8aa9c1" stop-opacity="0"/>'
        f'<stop offset=".48" stop-color="#8aa9c1" stop-opacity=".10"/>'
        f'<stop offset="1" stop-color="#718ea8" stop-opacity=".46"/>'
        f'</linearGradient>'
        f'<clipPath id="snow-clip"><path d="{cap}"/></clipPath>'
        f'</defs>'
        f'<g clip-path="url(#fuji-clip)">'
        f'<path d="{cap}" fill="url(#snow)"/>'
        f'<g clip-path="url(#snow-clip)">'
        f'<rect x="{CX - 40}" y="{PEAK_Y - 30}" width="{HALF + 80}" height="{cap_h + 80}" fill="url(#snow-east)"/>'
    ] + [
        f'<path d="M {CX + (i / 8 - 0.5) * 261:.1f} {PEAK_Y + 13 + hash01(i, 31, 3300) * 11:.1f} '
        f'Q {CX + (i / 8 - 0.5) * 210:.1f} {PEAK_Y + cap_h * 0.635:.1f} '
        f'{CX + (i / 8 - 0.5) * 333:.1f} {SNOWLINE - 10 - hash01(i, 32, 3301) * 14:.1f}" '
        f'fill="none" stroke="#a5bfd5" stroke-width="{1.8 + hash01(i, 33, 3302) * 2.0:.1f}" stroke-linecap="round" opacity="{0.10 + hash01(i, 34, 3303) * 0.08:.2f}"/>'
        for i in range(9)
    ] + [
        f'<path d="M {CX - 144:.1f} {SNOWLINE - 32:.1f} Q {CX - 67:.1f} {SNOWLINE - 13:.1f} {CX + 11:.1f} {SNOWLINE - 27:.1f} Q {CX + 111:.1f} {SNOWLINE - 41:.1f} {CX + 178:.1f} {SNOWLINE - 18:.1f}" fill="none" stroke="#9eb8cf" stroke-width="6" stroke-linecap="round" opacity=".10"/>'
        f'<path d="M {CX + 38:.1f} {SNOWLINE - 48:.1f} Q {CX + 97:.1f} {SNOWLINE - 32:.1f} {CX + 144:.1f} {SNOWLINE - 14:.1f}" fill="none" stroke="#ffffff" stroke-width="3.4" stroke-linecap="round" opacity=".26"/>'
        f'</g>'
        f'<path d="{smooth_path(edge)}" fill="none" stroke="#aac3d8" stroke-width="2.0" stroke-linecap="round" opacity=".28"/>'
        f'<ellipse cx="{CX + 5:.1f}" cy="{PEAK_Y + 7:.1f}" rx="26" ry="5" fill="#b9cddd" opacity=".22"/>'
        f'<ellipse cx="{CX + 2:.1f}" cy="{PEAK_Y + 4:.1f}" rx="15" ry="2.6" fill="#ffffff" opacity=".55"/>'
        f'</g>'
        f'<path d="M {CX - 186:.1f} {SNOWLINE + 6:.1f} Q {CX - 133:.1f} {SNOWLINE - 6:.1f} {CX - 62:.1f} {SNOWLINE - 3:.1f}" fill="none" stroke="#ffe7dc" stroke-width="2.6" stroke-linecap="round" opacity=".30"/>'
    ] + [
        f'<path d="M {fx:.1f} {edge[min(63, max(0, round((fx - (CX - SNOW_HALF)) / (2 * SNOW_HALF) * 63)))][1] + 1:.1f} '
        f'q {-fw * 0.4:.1f} {fl * 0.45:.1f} 0 {fl:.1f} q {fw * 0.4:.1f} {-fl * 0.45:.1f} 0 {-fl:.1f} Z" '
        f'fill="#eaf4fb" opacity="{fo:.2f}"/>'
        for fx, fw, fl, fo in [
            (CX - 153, 4.8, 27, 0.26), (CX - 82, 3.7, 18, 0.20),
            (CX - 20, 5.2, 33, 0.24), (CX + 62, 4.0, 22, 0.20),
            (CX + 131, 4.3, 29, 0.18), (CX + 175, 3.0, 14, 0.14),
        ]
    ])


def draw_far_shore():
    # Everything on the bank hangs off the waterline so the horizon can move.
    water = HORIZON
    out = [
        f'<defs>'
        f'<linearGradient id="shore" gradientUnits="userSpaceOnUse" x1="0" y1="{water - 20}" x2="0" y2="{water + 14}">'
        f'<stop offset="0" stop-color="#5f7d95"/>'
        f'<stop offset=".5" stop-color="#415e76"/>'
        f'<stop offset="1" stop-color="#2f4b64"/>'
        f'</linearGradient>'
        f'<linearGradient id="shore-haze" gradientUnits="userSpaceOnUse" x1="0" y1="{water - 46}" x2="0" y2="{water + 14}">'
        f'<stop offset="0" stop-color="#f7dfdc" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="#f7dfdc" stop-opacity=".35"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<path d="M 0 {water - 4} Q 240 {water - 16} 480 {water - 8} T 960 {water - 11} T 1440 {water - 6} L 1440 {water + 16} L 0 {water + 16} Z" fill="url(#shore)"/>'
    ]
    # A low blue forest rides the bank behind the blossom line.
    for layer in range(2):
        trees = []
        for i in range(26):
            x = -20 + i * 58 + (layer * 11)
            y = water - 10 + hash01(i, layer, 3400) * 8
            h = 10 + hash01(i, layer, 3401) * 18
            trees.append((x, y - h))
        out.append(
            f'<path d="{smooth_path(trees)} L 1440 {water} L 0 {water} Z" fill="{mix_hex("#35526b", "#6d8ca1", 0.25 + layer * 0.2)}" opacity="{0.55 - layer * 0.16:.2f}"/>'
        )
    # Small dark trunks give the distant grove a little structure.
    for i in range(34):
        x = 10 + hash01(i, 51, 3410) * (W - 20)
        h = 8 + hash01(i, 52, 3411) * 20
        out.append(
            f'<path d="M {x:.1f} {water - 2} Q {x + (hash01(i, 53, 3412) - 0.5) * 3:.1f} {water - 2 - h * 0.55:.1f} {x + (hash01(i, 54, 3413) - 0.5) * 5:.1f} {water - 2 - h:.1f}" '
            f'fill="none" stroke="#2f4960" stroke-width="{0.7 + hash01(i, 55, 3414) * 0.9:.1f}" stroke-linecap="round" opacity=".58"/>'
        )
    # A continuous ribbon of spring blossom runs the length of the far bank.
    tones = ["#f8d2df", "#f3b6cb", "#ea9eb9", "#fbe4eb", "#e9a7bf"]
    for i in range(132):
        x = -8 + i * 11 + (hash01(i, 61, 3420) - 0.5) * 8
        back = i % 3 == 0
        y = (water - 19 if back else water - 14) - hash01(i, 62, 3421) * 7
        rx = (7 + hash01(i, 63, 3422) * 11) * (0.8 if back else 1.0)
        ry = (3.2 + hash01(i, 64, 3423) * 4.6) * (0.8 if back else 1.0)
        tone = tones[i % 4]
        out.append(
            f'<path d="{organic_blob(x, y, rx, ry, 3424 + i, 11, 0.18, 4)}" fill="{tone}" opacity="{0.6 + hash01(i, 65, 3425) * 0.28:.2f}"/>'
        )
        if i % 5 == 0:
            out.append(
                f'<path d="{organic_blob(x + 2, y - 4, rx * 0.55, ry * 0.6, 3524 + i, 9, 0.2, 4)}" fill="#fff0f5" opacity=".45"/>'
            )
    # Scattered orchard trees give the bank a broken, living skyline.
    for i in range(24):
        x = 28 + i * 59 + (hash01(i, 71, 3430) - 0.5) * 28
        h = 12 + hash01(i, 72, 3431) * 22
        base = water - 3 - hash01(i, 73, 3432) * 4
        out.append(
            f'<path d="M {x:.1f} {base:.1f} Q {x - 1.5:.1f} {base - h * 0.5:.1f} {x + 1.5:.1f} {base - h:.1f}" '
            f'fill="none" stroke="#3b3037" stroke-width="{1.2 + hash01(i, 74, 3433) * 1.1:.1f}" stroke-linecap="round" opacity=".72"/>'
        )
        for j in range(3):
            ox = (j - 1) * 7 + (hash01(i, j, 3434) - 0.5) * 5
            oy = -h + 2 + (j % 2) * 4
            out.append(
                f'<path d="{organic_blob(x + ox, base + oy, 8 + hash01(i, j, 3435) * 6, 4 + hash01(i, j, 3436) * 3.5, 3440 + i * 5 + j, 10, 0.18, 4)}" '
                f'fill="{tones[(i + j) % 4]}" opacity="{0.62 + hash01(i, j, 3437) * 0.24:.2f}"/>'
            )
    # A faint lakeside town sits at the foot of the mountain.
    for i in range(76):
        x = 246 + i * 9.8 + (hash01(i, 81, 3460) - 0.5) * 5
        bw = 3.4 + hash01(i, 82, 3461) * 5.4
        bh = 2.6 + hash01(i, 83, 3462) * 4.2
        base = water - 5 - hash01(i, 84, 3463) * 2
        tone = ["#e3e9ee", "#d3dde5", "#ece5e0", "#c9d5de"][i % 4]
        out.append(
            f'<rect x="{x:.1f}" y="{base - bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="{tone}" opacity="{0.5 + hash01(i, 85, 3464) * 0.28:.2f}"/>'
        )
        if i % 7 == 0:
            out.append(
                f'<rect x="{x:.1f}" y="{base - bh - 2.4:.1f}" width="{bw * 0.5:.1f}" height="2.4" fill="#b9c6d0" opacity=".55"/>'
            )
    # A handful of taller cherries lift above the ribbon.
    for i, (x, h, s) in enumerate([(1120, 27, 1.2), (1192, 34, 1.45), (1268, 24, 1.1), (1340, 30, 1.3), (1402, 18, 0.9)]):
        out.append(
            f'<path d="M {x:.1f} {water} Q {x - 2:.1f} {water - h * 0.55:.1f} {x + 2:.1f} {water - h:.1f}" fill="none" stroke="#3b3037" stroke-width="2.2" stroke-linecap="round" opacity=".75"/>'
        )
        for j in range(4):
            ox = (j - 1.5) * 9 * s
            oy = -h + (j % 2) * 5 + 3
            out.append(
                f'<path d="{organic_blob(x + ox, water + oy, 10 * s, 5.5 * s, 3450 + i * 7 + j, 10, 0.18, 4)}" fill="{tones[(i + j) % 3]}" opacity=".82"/>'
            )
    out.append(f'<rect x="0" y="{water - 40}" width="{W}" height="60" fill="url(#shore-haze)"/>')
    out.append(f'<path d="M 0 {water} Q 240 {water - 6} 480 {water - 2} T 960 {water - 4} T 1440 {water}" fill="none" stroke="#ffe9e5" stroke-width="1.4" opacity=".35"/>')
    return "".join(out)


def draw_lake():
    out = [
        f'<defs>'
        f'<linearGradient id="water" gradientUnits="userSpaceOnUse" x1="0" y1="{HORIZON}" x2="0" y2="{H}">'
        f'<stop offset="0" stop-color="#b7d1df"/>'
        f'<stop offset=".08" stop-color="#8fb6cd"/>'
        f'<stop offset=".30" stop-color="#5d8fb3"/>'
        f'<stop offset=".62" stop-color="#3b6e98"/>'
        f'<stop offset=".86" stop-color="#29577e"/>'
        f'<stop offset="1" stop-color="#21486b"/>'
        f'</linearGradient>'
        f'<linearGradient id="water-warm" gradientUnits="userSpaceOnUse" x1="0" y1="{HORIZON}" x2="0" y2="{HORIZON + 150}">'
        f'<stop offset="0" stop-color="#f6cdd0" stop-opacity=".42"/>'
        f'<stop offset=".48" stop-color="#e8bfca" stop-opacity=".16"/>'
        f'<stop offset="1" stop-color="#e8bfca" stop-opacity="0"/>'
        f'</linearGradient>'
        f'<linearGradient id="water-foot" gradientUnits="userSpaceOnUse" x1="0" y1="{H - 220}" x2="0" y2="{H}">'
        f'<stop offset="0" stop-color="#173b5c" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="#173b5c" stop-opacity=".34"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<rect x="0" y="{HORIZON}" width="{W}" height="{H - HORIZON}" fill="url(#water)"/>'
        f'<rect x="0" y="{HORIZON}" width="{W}" height="180" fill="url(#water-warm)"/>'
        f'<rect x="0" y="{H - 220}" width="{W}" height="220" fill="url(#water-foot)"/>'
    ]
    # Broken surface bands keep the water from reading as a flat fill.
    band_colors = ["#b9d5e2", "#8db5cc", "#6b9bb9", "#4d80a6"]
    for i in range(30):
        y = HORIZON + 14 + i * 13.2 + hash01(i, 81, 3500) * 9
        x = hash01(i, 85, 3504) * (W + 240) - 120
        length = 110 + hash01(i, 86, 3505) * 320
        amp = 0.8 + hash01(i, 82, 3501) * 2.0
        out.append(
            f'<path d="M {x:.1f} {y:.1f} q {length * 0.25:.1f} {-amp:.1f} {length * 0.5:.1f} 0 t {length * 0.5:.1f} 0" '
            f'fill="none" stroke="{band_colors[i % len(band_colors)]}" stroke-width="{3 + hash01(i, 83, 3502) * 8:.1f}" '
            f'stroke-linecap="round" opacity="{0.025 + hash01(i, 84, 3503) * 0.035:.3f}"/>'
        )
    # Fine surface lines and a pale waterline.
    for i in range(54):
        y = HORIZON + 8 + hash01(i, 91, 3510) * (H - HORIZON - 20)
        x = hash01(i, 92, 3511) * (W + 100) - 50
        length = 28 + hash01(i, 93, 3512) * 150
        out.append(
            f'<path d="M {x:.1f} {y:.1f} q {length * 0.25:.1f} {-1 - hash01(i, 94, 3513) * 1.6:.1f} {length * 0.5:.1f} 0 t {length * 0.5:.1f} 0" '
            f'fill="none" stroke="#d8ebf3" stroke-width="{0.7 + hash01(i, 95, 3514) * 1.2:.1f}" '
            f'stroke-linecap="round" opacity="{0.05 + hash01(i, 96, 3515) * 0.08:.2f}"/>'
        )
    out.append(f'<path d="M 0 {HORIZON} H {W}" stroke="#fbe7e3" stroke-width="2" opacity=".45"/>')
    return "".join(out)


def draw_reflection():
    mountain = mountain_path()
    cap = snow_cap_path()
    out = [
        f'<defs>'
        f'<clipPath id="water-clip"><rect x="0" y="{HORIZON}" width="{W}" height="{H - HORIZON}"/></clipPath>'
        f'<linearGradient id="reflect-fade" gradientUnits="userSpaceOnUse" x1="0" y1="{HORIZON}" x2="0" y2="{H}">'
        f'<stop offset="0" stop-color="#6e9cba" stop-opacity=".05"/>'
        f'<stop offset=".45" stop-color="#4e80a4" stop-opacity=".16"/>'
        f'<stop offset="1" stop-color="#22496c" stop-opacity=".34"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<g clip-path="url(#water-clip)">'
        f'<g transform="translate(0,{HORIZON * 2}) scale(1,-1)" opacity=".54">'
        f'<g clip-path="url(#fuji-clip)">'
        f'<path d="{mountain}" fill="url(#fuji-rock)"/>'
        f'<g opacity=".58"><path d="{cap}" fill="url(#snow)"/></g>'
        f'</g>'
        f'</g>'
        f'<rect x="0" y="{HORIZON}" width="{W}" height="{H - HORIZON}" fill="url(#reflect-fade)"/>'
    ]
    # The pink bank and its trees smear into soft horizontal colour.
    for i in range(22):
        y = HORIZON + 8 + i * 7.2
        out.append(
            f'<path d="M 0 {y:.1f} Q 240 {y - 2.5:.1f} 480 {y + 1.5:.1f} T 960 {y - 1.0:.1f} T 1440 {y + 1.5:.1f}" '
            f'fill="none" stroke="{["#f5cdd7", "#eab3c4", "#f9dde5"][i % 3]}" stroke-width="{3 + hash01(i, 101, 3600) * 7:.1f}" '
            f'stroke-linecap="round" opacity="{0.14 + hash01(i, 102, 3601) * 0.11:.2f}"/>'
        )
    # Ripple cuts break the mirrored cone into moving water.
    for i in range(74):
        y = HORIZON + 4 + hash01(i, 111, 3610) * (H - HORIZON - 12)
        x = hash01(i, 112, 3611) * (W + 120) - 60
        length = 20 + hash01(i, 113, 3612) * 170
        color = "#d9ebf3" if i % 4 else "#2a5478"
        out.append(
            f'<path d="M {x:.1f} {y:.1f} q {length * 0.24:.1f} {-1.2 - hash01(i, 114, 3613) * 1.8:.1f} {length * 0.5:.1f} 0 t {length * 0.5:.1f} 0" '
            f'fill="none" stroke="{color}" stroke-width="{0.8 + hash01(i, 115, 3614) * 1.5:.1f}" '
            f'stroke-linecap="round" opacity="{0.06 + hash01(i, 116, 3615) * 0.10:.2f}"/>'
        )
    # A pale column of summit light settles below the peak.
    out.append(
        f'<ellipse cx="{CX}" cy="{HORIZON + 190}" rx="175" ry="170" fill="#d8ebf3" opacity=".055"/>'
    )
    out.append('</g>')
    return "".join(out)


def draw_tree_reflection():
    """A soft, broken shadow of the foreground tree in the near water."""
    out = [
        f'<g clip-path="url(#water-clip)">'
    ]
    for i, (cx, cy, rx, ry) in enumerate([
        (60, 760, 70, 150), (160, 800, 90, 130), (250, 860, 70, 100),
        (20, 620, 55, 110), (120, 650, 60, 120),
    ]):
        out.append(
            f'<path d="{organic_blob(cx, cy, rx, ry, 5200 + i, 12, 0.18, 4)}" fill="#b96e8c" opacity=".04"/>'
        )
    for i in range(18):
        x = 10 + hash01(i, 191, 5210) * 260
        y = 610 + hash01(i, 192, 5211) * 330
        out.append(
            f'<path d="M {x:.1f} {y:.1f} q {-10 - hash01(i, 193, 5212) * 14:.1f} {18 + hash01(i, 194, 5213) * 34:.1f} {-6 - hash01(i, 195, 5214) * 18:.1f} {58 + hash01(i, 196, 5215) * 56:.1f}" '
            f'fill="none" stroke="#3a2630" stroke-width="{2 + hash01(i, 197, 5216) * 5:.1f}" stroke-linecap="round" opacity="{0.025 + hash01(i, 198, 5217) * 0.03:.2f}"/>'
        )
    out.append('</g>')
    return "".join(out)


def draw_low_blossoms():
    """Small flower clusters hanging from the lowest boughs."""
    out = []
    clumps = [
        (424, 414, 34, 20), (382, 450, 30, 18), (330, 478, 26, 16),
        (272, 496, 24, 14), (212, 506, 20, 12), (446, 348, 30, 18),
        (304, 440, 22, 14), (158, 498, 18, 11),
    ]
    for i, (cx, cy, rx, ry) in enumerate(clumps):
        out.append(
            f'<path d="{organic_blob(cx, cy, rx, ry, 5300 + i, 12, 0.16, 4)}" fill="#f2b3c8" opacity=".86"/>'
        )
        out.append(
            f'<path d="{organic_blob(cx + rx * 0.18, cy + ry * 0.28, rx * 0.72, ry * 0.44, 5400 + i, 10, 0.16, 4)}" fill="#d987a5" opacity=".17"/>'
        )
        for j in range(6):
            x = cx + (hash01(i, j, 5410) - 0.5) * rx * 1.5
            y = cy + (hash01(i, j, 5411) - 0.5) * ry * 1.5
            variant = ["blossom-a", "blossom-b", "blossom-c"][(i + j) % 3]
            out.append(
                f'<use href="#{variant}" transform="translate({x:.1f} {y:.1f}) scale({0.45 + hash01(i, j, 5412) * 0.35:.2f}) rotate({hash01(i, j, 5413) * 360:.0f})" opacity="{0.45 + hash01(i, j, 5414) * 0.3:.2f}"/>'
            )
    return "".join(out)


def draw_left_bank():
    out = [
        f'<defs>'
        f'<linearGradient id="bank" gradientUnits="userSpaceOnUse" x1="0" y1="880" x2="0" y2="{H}">'
        f'<stop offset="0" stop-color="#384d3c"/>'
        f'<stop offset=".55" stop-color="#2a3d30"/>'
        f'<stop offset="1" stop-color="#18251d"/>'
        f'</linearGradient>'
        f'<linearGradient id="trunk" gradientUnits="userSpaceOnUse" x1="0" y1="420" x2="0" y2="{H}">'
        f'<stop offset="0" stop-color="#4b3840"/>'
        f'<stop offset=".45" stop-color="#392a31"/>'
        f'<stop offset="1" stop-color="#241a20"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<path d="M -30 {H} L 300 {H} Q 268 930 230 906 Q 170 878 100 898 Q 42 914 -30 900 Z" fill="url(#bank)"/>'
        f'<path d="M -30 902 Q 70 914 142 894 Q 210 878 272 906 L 300 {H} L -30 {H} Z" fill="#1c2a21" opacity=".55"/>'
    ]
    # Grass and a few spring flowers hold the bank together.
    for i in range(34):
        x = hash01(i, 121, 3700) * 292 - 8
        y = 902 + hash01(i, 122, 3701) * 56
        h = 5 + hash01(i, 123, 3702) * 15
        lean = (hash01(i, 124, 3703) - 0.5) * 8
        out.append(
            f'<path d="M {x:.1f} {y:.1f} Q {x + lean * 0.4:.1f} {y - h * 0.55:.1f} {x + lean:.1f} {y - h:.1f}" '
            f'fill="none" stroke="{mix_hex("#527052", "#8ba26f", hash01(i, 125, 3704))}" stroke-width="{0.8 + hash01(i, 126, 3705) * 1.1:.1f}" '
            f'stroke-linecap="round" opacity=".72"/>'
        )
    for i in range(9):
        x = 30 + hash01(i, 127, 3706) * 220
        y = 912 + hash01(i, 128, 3707) * 36
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{1.5 + hash01(i, 129, 3708) * 1.6:.1f}" fill="#f9d5df" opacity=".82"/>')
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{0.6 + hash01(i, 130, 3709) * 0.5:.1f}" fill="#fff4f7" opacity=".9"/>')
    # Three old trunks carry the blossom boughs.
    trunks = [
        ([(70, 988), (84, 860), (78, 730), (98, 610), (92, 492)], 74, 27, 3810),
        ([(186, 988), (180, 858), (196, 742), (182, 620), (204, 536)], 49, 18, 3820),
        ([(18, 988), (34, 870), (26, 760), (42, 660), (36, 574)], 40, 15, 3830),
    ]
    for points, w0, w1, seed in trunks:
        body, spine = tapered_limb(points, w0, w1, seed)
        out.append(f'<path d="{body}" fill="url(#trunk)"/>')
        out.append(f'<path d="{spine}" fill="none" stroke="#6b4e55" stroke-width="2.2" stroke-linecap="round" opacity=".28"/>')
        # Bark cracks and a cool rim keep the trunks from reading as flat posts.
        for j in range(9):
            t = 0.12 + j * 0.095
            y = points[0][1] + (points[-1][1] - points[0][1]) * t
            x = points[0][0] + (points[-1][0] - points[0][0]) * t + (hash01(j, seed, 3840) - 0.5) * w0 * 0.5
            out.append(
                f'<path d="M {x:.1f} {y:.1f} q {(hash01(j, seed, 3841) - 0.5) * 7:.1f} {-8 - hash01(j, seed, 3842) * 12:.1f} {(hash01(j, seed, 3843) - 0.5) * 4:.1f} {-18 - hash01(j, seed, 3844) * 16:.1f}" '
                f'fill="none" stroke="#1b1318" stroke-width="{1.0 + hash01(j, seed, 3845) * 1.3:.1f}" stroke-linecap="round" opacity=".38"/>'
            )
        out.append(f'<path d="{spine}" fill="none" stroke="#8e6a6f" stroke-width="1" stroke-linecap="round" opacity=".18" transform="translate(2 0)"/>')
    # Roots flare into the moss so the trunks do not look planted like posts.
    for x, tip_x, tip_y, seed in [(70, 18, 936, 3860), (186, 238, 930, 3870), (18, -18, 944, 3880)]:
        out.append(
            f'<path d="M {x - 28} 956 Q {x - 10} 930 {tip_x} {tip_y} Q {x - 2} 948 {x + 26} 958 Z" fill="url(#trunk)" opacity=".92"/>'
        )
        out.append(
            f'<path d="M {x + 6} 958 Q {x + 26} 938 {x + 48} 942 Q {x + 36} 956 {x + 20} 966 Z" fill="url(#trunk)" opacity=".85"/>'
        )
    out.append(f'<ellipse cx="120" cy="938" rx="170" ry="28" fill="#101a13" opacity=".38"/>')
    # Moss and a knot or two.
    for i, (x, y, rx, ry) in enumerate([(76, 700, 11, 6), (188, 760, 8, 5), (30, 808, 9, 5), (96, 610, 7, 4)]):
        out.append(f'<path d="{organic_blob(x, y, rx, ry, 3850 + i, 10, 0.18, 4)}" fill="#5b7052" opacity=".55"/>')
    out.append(f'<ellipse cx="83" cy="650" rx="8" ry="12" fill="#1c1419" opacity=".55"/>')
    out.append(f'<ellipse cx="83" cy="648" rx="5" ry="8" fill="#3a2a31"/>')
    return "".join(out)


BRANCHES = [
    # The main bough sweeps in from the top-left and runs across the frame.
    ([(-70, 26), (90, 64), (270, 78), (470, 92), (690, 112), (900, 108), (1090, 132), (1280, 136), (1450, 168)], 24, 4, 3900),
    # A heavy limb drops down the right edge toward the water.
    ([(1280, 136), (1340, 220), (1322, 316), (1372, 404), (1340, 486), (1282, 548)], 15, 3, 3910),
    # A thin fringe twig hangs inside the left edge.
    ([(90, 64), (56, 148), (76, 236), (44, 318)], 9, 2, 3920),
    # A small offshoot dips toward the summit.
    ([(900, 108), (868, 172), (890, 236), (858, 292)], 7, 2, 3930),
    # A second offshoot breaks up the right-hand fall.
    ([(1090, 132), (1112, 202), (1094, 266)], 6, 2, 3940),
]

UPPER_BRANCHES = [
    ([(-70, 26), (40, 44), (170, 40), (300, 24), (440, 30)], 14, 3, 6000),
    ([(300, 24), (420, 58), (540, 52), (660, 34)], 7, 2, 6010),
    ([(1090, 132), (1180, 110), (1280, 108), (1380, 124), (1480, 150)], 12, 3, 6020),
    ([(1280, 136), (1320, 196), (1352, 250)], 8, 2, 6030),
    ([(1372, 404), (1404, 450), (1420, 512)], 6, 2, 6040),
    ([(900, 108), (960, 152), (1010, 196)], 5, 2, 6050),
]


CANOPY_CLUMPS = [
    # Back rank, riding the top edge of the canvas.
    (-60, 62, 150, 78),
    (110, 46, 150, 72),
    (280, 36, 146, 70),
    (450, 30, 140, 66),
    (620, 26, 142, 66),
    (790, 32, 146, 68),
    (960, 42, 150, 72),
    (1130, 52, 156, 76),
    (1300, 58, 160, 80),
    (1470, 76, 150, 84),
    # Front rank, with a gap that lets the summit breathe.
    (-10, 150, 120, 76),
    (180, 130, 118, 70),
    (390, 128, 110, 64),
    (800, 120, 112, 64),
    (1010, 130, 118, 68),
    (1210, 138, 124, 74),
    (1400, 152, 124, 80),
    # The right-hand column falls toward the far shore.
    (1450, 250, 100, 90),
    (1400, 360, 92, 84),
    (1360, 460, 82, 72),
    (1290, 540, 70, 58),
    # A light spray hangs inside the left edge.
    (-40, 240, 96, 84),
    (60, 320, 78, 68),
    (130, 400, 62, 54),
]


def draw_cherry_branches():
    out = [
        f'<defs>'
        f'<linearGradient id="bark" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="580">'
        f'<stop offset="0" stop-color="#5a4148"/>'
        f'<stop offset=".52" stop-color="#3d2c33"/>'
        f'<stop offset="1" stop-color="#241a20"/>'
        f'</linearGradient>'
        f'</defs>'
    ]
    for points, w0, w1, seed in BRANCHES + UPPER_BRANCHES:
        body, spine = tapered_limb(points, w0, w1, seed)
        out.append(f'<path d="{body}" fill="url(#bark)"/>')
        out.append(f'<path d="{spine}" fill="none" stroke="#7b5960" stroke-width="{1.4 + w0 * 0.04:.1f}" stroke-linecap="round" opacity=".25"/>')
    # Fine twigs keep the boughs from ending in blunt tips.
    for i, (x, y, dx, dy) in enumerate([
        (1450, 168, 26, 10), (1340, 220, 18, 26), (1322, 316, 14, 28),
        (1372, 404, 16, 24), (1340, 486, 12, 26), (44, 318, 10, 18),
        (858, 292, 8, 16), (1094, 266, 8, 14),
    ]):
        out.append(
            f'<path d="M {x} {y} q {dx * 0.45:.1f} {dy * 0.6:.1f} {dx:.1f} {dy:.1f} m {-dx * 0.22:.1f} {-dy * 0.25:.1f} q {dx * 0.45:.1f} {dy * 0.8:.1f} {dx * 0.78:.1f} {dy * 1.2:.1f}" '
            f'fill="none" stroke="#3a2a31" stroke-width="{1.2 + hash01(i, 141, 3980) * 1.4:.1f}" stroke-linecap="round" opacity=".82"/>'
        )
    return "".join(out)


def draw_canopy_base():
    out = [
        f'<defs>'
        f'<linearGradient id="blossom-base" gradientUnits="userSpaceOnUse" x1="0" y1="-20" x2="0" y2="600">'
        f'<stop offset="0" stop-color="#f9d3e0"/>'
        f'<stop offset=".46" stop-color="#f3b3cb"/>'
        f'<stop offset="1" stop-color="#e394af"/>'
        f'</linearGradient>'
        f'</defs>'
    ]
    for i, (cx, cy, rx, ry) in enumerate(CANOPY_CLUMPS):
        out.append(
            f'<path d="{organic_blob(cx, cy, rx, ry, 4000 + i, 18, 0.10, 6)}" fill="url(#blossom-base)" opacity=".97"/>'
        )
    # A soft underside and a few warm crowns give the mass volume.
    for i, (cx, cy, rx, ry) in enumerate(CANOPY_CLUMPS):
        if cy < 220:
            continue
        out.append(
            f'<path d="{organic_blob(cx + rx * 0.12, cy + ry * 0.34, rx * 0.72, ry * 0.40, 4200 + i, 14, 0.14, 5)}" fill="#c97796" opacity=".16"/>'
        )
    for i, (cx, cy, rx, ry) in enumerate(CANOPY_CLUMPS):
        if cy > 260:
            continue
        out.append(
            f'<path d="{organic_blob(cx - rx * 0.10, cy - ry * 0.28, rx * 0.62, ry * 0.42, 4300 + i, 14, 0.14, 5)}" fill="#fbe2ea" opacity=".34"/>'
        )
    # Keep a few dark boughs visible through the blossom.
    for points, w0, w1, seed in BRANCHES[:5]:
        body, _ = tapered_limb(points, w0 * 0.62, w1, seed + 1)
        out.append(f'<path d="{body}" fill="#4a333b" opacity=".78"/>')
    return "".join(out)


def draw_blossom_masses():
    out = []
    clusters = []
    for i, (cx, cy, rx, ry) in enumerate(CANOPY_CLUMPS):
        for j in range(4):
            ox = (hash01(i, j, 4400) - 0.5) * rx * 1.22
            oy = (hash01(i, j, 4401) - 0.48) * ry * 1.06
            rr = 0.26 + hash01(i, j, 4402) * 0.30
            clusters.append((cx + ox, cy + oy, rx * rr, ry * rr, i, j))
    # Edge clumps soften the silhouette and keep it from becoming a dome.
    for i, (cx, cy, rx, ry) in enumerate([
        (-46, 140, 78, 66), (18, 76, 88, 68), (116, 58, 92, 66),
        (232, 62, 82, 60), (350, 116, 62, 52), (430, 190, 48, 42),
        (462, 264, 42, 38), (446, 336, 46, 38), (418, 402, 52, 40),
        (330, 472, 64, 44), (214, 492, 62, 36), (92, 508, 58, 32),
        (-18, 468, 72, 48),
    ]):
        clusters.append((cx, cy, rx, ry, -1, i))
    # Lower masses first so the light crowns sit on top.
    clusters.sort(key=lambda item: item[1])
    for index, (cx, cy, rx, ry, ci, cj) in enumerate(clusters):
        if cy < 230:
            fill = "#f8cddb"
            op = 0.72
        elif cy < 370:
            fill = "#f4b9cd"
            op = 0.68
        else:
            fill = "#efadc4"
            op = 0.60
        blob = organic_blob(cx, cy, rx, ry, 4500 + index, 14, 0.13, 5)
        out.append(f'<path d="{blob}" fill="{fill}" opacity="{op:.2f}"/>')
        if cy < 260:
            out.append(
                f'<path d="{organic_blob(cx - rx * 0.12, cy - ry * 0.20, rx * 0.52, ry * 0.40, 4700 + index, 12, 0.15, 4)}" fill="#fbe6ed" opacity=".42"/>'
            )
        if cy > 340 and index % 2 == 0:
            out.append(
                f'<path d="{organic_blob(cx + rx * 0.18, cy + ry * 0.28, rx * 0.46, ry * 0.32, 4900 + index, 12, 0.15, 4)}" fill="#cb7898" opacity=".16"/>'
            )
    # A few shadow pockets read as space between flowering branches.
    for i, (cx, cy, rx, ry) in enumerate([
        (118, 270, 46, 34), (238, 242, 42, 30), (348, 300, 38, 28),
        (196, 412, 52, 30), (330, 418, 36, 26), (58, 356, 40, 28),
        (150, 340, 42, 30), (272, 350, 38, 26), (402, 330, 30, 22),
        (86, 210, 36, 26), (214, 316, 34, 24), (356, 388, 28, 20),
    ]):
        out.append(f'<path d="{organic_blob(cx, cy, rx, ry, 5000 + i, 12, 0.16, 5)}" fill="#b25f80" opacity=".14"/>')
    # A cooler rim under the crown seats it against the sky and water.
    out.append(
        f'<path d="{organic_blob(210, 520, 250, 26, 5090, 14, 0.12, 5)}" fill="#b96e8c" opacity=".12"/>'
    )
    # A last few boughs fray out beyond the blossom.
    for i, (x, y, dx, dy) in enumerate([(430, 190, 30, -20), (462, 264, 26, -8), (446, 336, 22, 14), (-46, 140, -24, -18)]):
        out.append(
            f'<path d="M {x} {y} q {dx * 0.5:.1f} {dy * 0.4:.1f} {dx:.1f} {dy:.1f}" fill="none" stroke="#4a333b" stroke-width="{2.6 - i * 0.3:.1f}" stroke-linecap="round" opacity=".72"/>'
        )
    return "".join(out)


def _flower_symbols():
    out = ['<defs>']
    for name, petal_fill, center in [
        ("blossom-a", "#fbe7ee", "#f7d68a"),
        ("blossom-b", "#f6bfd3", "#f9e3a0"),
        ("blossom-c", "#ea94b4", "#f7d68a"),
    ]:
        out.append(f'<g id="{name}">')
        for k in range(5):
            out.append(
                f'<ellipse cx="0" cy="-4.1" rx="2.55" ry="4.15" fill="{petal_fill}" transform="rotate({k * 72})"/>'
            )
        out.append(f'<circle r="1.35" fill="{center}"/>')
        out.append(f'<circle r="0.55" fill="#b96f48" opacity=".55"/>')
        out.append('</g>')
    out.append('</defs>')
    return "".join(out)


def draw_blossom_detail():
    out = [
        _flower_symbols(),
        f'<defs>'
        f'<radialGradient id="canopy-light" gradientUnits="userSpaceOnUse" cx="120" cy="150" r="300">'
        f'<stop offset="0" stop-color="#fff3f6" stop-opacity=".26"/>'
        f'<stop offset=".62" stop-color="#fff3f6" stop-opacity=".08"/>'
        f'<stop offset="1" stop-color="#fff3f6" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<radialGradient id="canopy-deep" gradientUnits="userSpaceOnUse" cx="360" cy="430" r="300">'
        f'<stop offset="0" stop-color="#a95274" stop-opacity=".20"/>'
        f'<stop offset=".6" stop-color="#a95274" stop-opacity=".08"/>'
        f'<stop offset="1" stop-color="#a95274" stop-opacity="0"/>'
        f'</radialGradient>'
        f'</defs>'
        f'<rect x="-40" y="0" width="560" height="560" fill="url(#canopy-light)"/>'
        f'<rect x="-40" y="0" width="560" height="560" fill="url(#canopy-deep)"/>',
    ]
    # A dense veil of small five-petal flowers across the crown.
    variants = ["blossom-a", "blossom-b", "blossom-a", "blossom-c"]
    count = 0
    for i, (cx, cy, rx, ry) in enumerate(CANOPY_CLUMPS):
        for j in range(26):
            angle = hash01(i, j, 5100) * math.tau
            radius = math.sqrt(hash01(i, j, 5101)) * 0.88
            x = cx + math.cos(angle) * rx * radius
            y = cy + math.sin(angle) * ry * radius
            scale = 0.34 + hash01(i, j, 5102) * 0.46
            rot = hash01(i, j, 5103) * 360
            variant = variants[(i + j) % 4]
            op = 0.34 + hash01(i, j, 5104) * 0.34
            out.append(
                f'<use href="#{variant}" transform="translate({x:.1f} {y:.1f}) scale({scale:.2f}) rotate({rot:.1f})" opacity="{op:.2f}"/>'
            )
            count += 1
    # A fringe of larger flowers catches the eye along the outer silhouette.
    edge = [
        (12, 94, 1.35), (92, 54, 1.2), (190, 48, 1.3), (296, 84, 1.15),
        (386, 144, 1.05), (446, 220, 1.1), (470, 294, 1.0), (446, 366, 1.05),
        (392, 424, 1.1), (292, 474, 1.15), (180, 500, 1.0), (66, 510, 1.1),
        (-18, 452, 1.2), (-30, 330, 1.2), (-22, 210, 1.15), (44, 132, 1.1),
    ]
    for i, (x, y, s) in enumerate(edge):
        variant = variants[(i + 1) % 4]
        out.append(
            f'<use href="#{variant}" transform="translate({x} {y}) scale({s:.2f}) rotate({(i * 47) % 360})" opacity="{0.46 + hash01(i, 151, 5110) * 0.28:.2f}"/>'
        )
    # Dark buds and a few loose petals sit between the open flowers.
    for i in range(70):
        angle = hash01(i, 161, 5120) * math.tau
        radius = math.sqrt(hash01(i, 162, 5121)) * 1.0
        x = 220 + math.cos(angle) * 240 * radius
        y = 290 + math.sin(angle) * 230 * radius
        out.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{0.9 + hash01(i, 163, 5122) * 1.4:.1f}" fill="#cf7899" opacity="{0.30 + hash01(i, 164, 5123) * 0.34:.2f}"/>'
        )
    # Redraw the upper boughs so the branch skeleton survives the blossom veil.
    for points, w0, w1, seed in UPPER_BRANCHES:
        body, spine = tapered_limb(points, w0 * 0.88, w1, seed + 2)
        out.append(f'<path d="{body}" fill="#4b343c" opacity=".74"/>')
        out.append(f'<path d="{spine}" fill="none" stroke="#8a6268" stroke-width="1.2" stroke-linecap="round" opacity=".22"/>')
    for i, (x, y, dx, dy) in enumerate([
        (142, 430, -8, -34), (198, 398, 10, -30), (246, 428, 6, -28),
        (286, 466, 2, -32), (386, 410, 4, -28), (116, 512, -6, -24),
        (316, 444, 8, -26), (230, 380, 4, -24),
    ]):
        out.append(
            f'<path d="M {x} {y} q {dx * 0.4:.1f} {dy * 0.65:.1f} {dx:.1f} {dy:.1f} m {-dx * 0.15:.1f} {-dy * 0.2:.1f} q {dx * 0.55:.1f} {dy * 0.3:.1f} {dx * 0.85:.1f} {dy * 0.55:.1f}" '
            f'fill="none" stroke="#4b343c" stroke-width="{1.0 + hash01(i, 201, 6110) * 1.1:.1f}" stroke-linecap="round" opacity=".62"/>'
        )
    # A few flower sprays sit directly on those boughs.
    for i, (x, y) in enumerate([(210, 438), (270, 414), (306, 452), (360, 420), (248, 510), (124, 502), (342, 314)]):
        for j in range(3):
            variant = ["blossom-a", "blossom-b", "blossom-c"][(i + j) % 3]
            out.append(
                f'<use href="#{variant}" transform="translate({x + (j - 1) * 7} {y + (j % 2) * 5}) scale({0.5 + j * 0.08:.2f}) rotate({(i * 31 + j * 53) % 360})" opacity=".58"/>'
            )
    # Drifting petals cross the sky and settle over the lake.
    for i in range(26):
        x = 360 + hash01(i, 171, 5130) * 1000
        y = 80 + hash01(i, 172, 5131) * 800
        size = 4 + hash01(i, 173, 5132) * 6
        angle = hash01(i, 174, 5133) * 360
        out.append(petal(x, y, size, size * 0.42, angle, "#f9d7e2", 0.35 + hash01(i, 175, 5134) * 0.35))
    for i in range(8):
        x = 280 + hash01(i, 181, 5140) * 520
        y = 700 + hash01(i, 182, 5141) * 210
        out.append(
            f'<ellipse cx="{x:.1f}" cy="{y + 3:.1f}" rx="{7 + hash01(i, 183, 5142) * 5:.1f}" ry="1.6" fill="none" stroke="#dfeef5" stroke-width="1" opacity=".28"/>'
        )
        out.append(petal(x, y, 5 + hash01(i, 184, 5143) * 4, 2.4, hash01(i, 185, 5144) * 360, "#f7c9d9", 0.72))
    return "".join(out)


def draw_water_detail():
    out = []
    # Cloudlight smears across the eastern water.
    for i in range(7):
        x = 930 + hash01(i, 221, 6300) * 380
        y = HORIZON + 16 + i * 13
        out.append(
            f'<path d="M {x:.1f} {y:.1f} q 40 {-2:.1f} 80 0 t 80 0" fill="none" stroke="#ffeff0" '
            f'stroke-width="{4 + hash01(i, 222, 6301) * 8:.1f}" stroke-linecap="round" '
            f'opacity="{0.05 + hash01(i, 223, 6302) * 0.06:.2f}"/>'
        )
    # Fine ripple arcs breathe across the surface.
    for i in range(34):
        x = hash01(i, 231, 6310) * (W + 80) - 40
        y = HORIZON + 60 + hash01(i, 232, 6311) * (H - HORIZON - 90)
        rx = 9 + hash01(i, 233, 6312) * 34
        out.append(
            f'<path d="M {x - rx:.1f} {y:.1f} q {rx:.1f} {-1.6 - hash01(i, 234, 6313) * 2.4:.1f} {rx * 2:.1f} 0" '
            f'fill="none" stroke="#dceef6" stroke-width="{0.7 + hash01(i, 235, 6314) * 0.9:.1f}" '
            f'stroke-linecap="round" opacity="{0.10 + hash01(i, 236, 6315) * 0.14:.2f}"/>'
        )
    # Petals resting on the lake, each with its own small ring.
    for i in range(14):
        x = 40 + hash01(i, 241, 6320) * (W - 80)
        y = HORIZON + 80 + hash01(i, 242, 6321) * (H - HORIZON - 120)
        size = 4 + hash01(i, 243, 6322) * 4.5
        out.append(
            f'<ellipse cx="{x:.1f}" cy="{y + size * 0.55:.1f}" rx="{size * 2.4:.1f}" ry="{size * 0.7:.1f}" '
            f'fill="none" stroke="#e7f4f9" stroke-width="0.9" opacity=".30"/>'
        )
        tone = ["#f9d3df", "#f6c2d3", "#fce6ed"][i % 3]
        out.append(petal(x, y, size, size * 0.42, hash01(i, 244, 6323) * 360, tone, 0.72))
    # A scatter of sparkle where the summit reflection meets the light.
    for i in range(46):
        x = CX - 240 + hash01(i, 251, 6330) * 480
        y = HORIZON + 110 + hash01(i, 252, 6331) * 310
        r = 0.7 + hash01(i, 253, 6332) * 1.5
        out.append(
            f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r * 1.9:.1f}" ry="{r * 0.55:.1f}" fill="#fff8ee" '
            f'opacity="{0.16 + hash01(i, 254, 6333) * 0.34:.2f}"/>'
        )
    for i in range(12):
        x = CX - 190 + hash01(i, 261, 6340) * 380
        y = HORIZON + 140 + hash01(i, 262, 6341) * 260
        length = 6 + hash01(i, 263, 6342) * 18
        out.append(
            f'<path d="M {x:.1f} {y:.1f} h {length:.1f}" stroke="#fffaf0" stroke-width="1.1" '
            f'stroke-linecap="round" opacity="{0.20 + hash01(i, 264, 6343) * 0.26:.2f}"/>'
        )
    # A little foam where the lake meets the bank.
    for i in range(4):
        x = 6 + i * 54
        y = 918 + hash01(i, 271, 6350) * 12
        out.append(
            f'<path d="M {x} {y:.1f} q 26 {-4:.1f} 52 0" fill="none" stroke="#e9f1e2" '
            f'stroke-width="{1.4 + i * 0.3:.1f}" stroke-linecap="round" opacity=".30"/>'
        )
    return "".join(out)

def draw_atmosphere():
    out = [
        f'<defs>'
        f'<radialGradient id="sun-glow" gradientUnits="userSpaceOnUse" cx="1150" cy="238" r="430">'
        f'<stop offset="0" stop-color="#fff6e8" stop-opacity=".34"/>'
        f'<stop offset=".48" stop-color="#ffe9e2" stop-opacity=".15"/>'
        f'<stop offset="1" stop-color="#ffe9e2" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<linearGradient id="atmo-haze" gradientUnits="userSpaceOnUse" x1="0" y1="{HORIZON - 98}" x2="0" y2="{HORIZON + 86}">'
        f'<stop offset="0" stop-color="#ffe4dd" stop-opacity="0"/>'
        f'<stop offset=".46" stop-color="#ffdfd9" stop-opacity=".20"/>'
        f'<stop offset="1" stop-color="#ffdfd9" stop-opacity="0"/>'
        f'</linearGradient>'
        f'<linearGradient id="grade" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="{H}">'
        f'<stop offset="0" stop-color="#ffd9e4" stop-opacity=".10"/>'
        f'<stop offset=".52" stop-color="#ffeede" stop-opacity=".05"/>'
        f'<stop offset="1" stop-color="#cfe3ee" stop-opacity=".07"/>'
        f'</linearGradient>'
        f'<radialGradient id="vignette" gradientUnits="userSpaceOnUse" cx="{CX}" cy="{HORIZON - 30}" r="840">'
        f'<stop offset=".60" stop-color="#1d2f47" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="#1d2f47" stop-opacity=".15"/>'
        f'</radialGradient>'
        f'</defs>'
        f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#sun-glow)"/>'
        f'<rect x="0" y="{HORIZON - 98}" width="{W}" height="184" fill="url(#atmo-haze)"/>'
    ]
    # Loose sky strokes give the flat gradient a brushed, painted surface.
    tones = ["#fff4f5", "#ffe3e8", "#d9ebf6", "#f9dde7"]
    for i in range(48):
        y = 26 + hash01(i, 211, 6200) * 436
        x = hash01(i, 212, 6201) * (W + 160) - 80
        length = 34 + hash01(i, 213, 6202) * 96
        rise = (hash01(i, 214, 6203) - 0.5) * 16
        out.append(
            f'<path d="M {x:.1f} {y:.1f} q {length * 0.5:.1f} {rise:.1f} {length:.1f} 0" '
            f'fill="none" stroke="{tones[i % 4]}" stroke-width="{1.4 + hash01(i, 215, 6204) * 3.2:.1f}" '
            f'stroke-linecap="round" opacity="{0.025 + hash01(i, 216, 6205) * 0.045:.3f}"/>'
        )
    # A pale wash lifts the centre of the lake where the reflection sits.
    out.append(f'<ellipse cx="{CX}" cy="{HORIZON + 160}" rx="330" ry="210" fill="#e7f2f7" opacity=".045"/>')
    out.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#grade)"/>')
    out.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#vignette)"/>')
    return "".join(out)

def build_scene():
    return (
        draw_sky() + draw_clouds() + draw_fuji_body() + draw_snow() + draw_far_shore()
        + draw_lake() + draw_reflection() + draw_tree_reflection() + draw_left_bank()
        + draw_cherry_branches() + draw_canopy_base() + draw_blossom_masses()
        + draw_blossom_detail() + draw_low_blossoms() + draw_water_detail() + draw_atmosphere()
    )


def build_svg():
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'role="img" aria-label="A painted spring lake below Mount Fuji, with a cherry tree in blossom.">'
        '<title>Fuji over a still spring lake</title>'
        '<desc>A Ghibli-inspired painted landscape: Mount Fuji reflected in a calm blue lake, '
        'a cherry tree in full blossom on the left bank, pink clouds, and drifting petals.</desc>'
        f'{build_scene()}'
        '</svg>'
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    svg = build_svg()
    args.out.write_text(svg)
    print(f"{args.out} {len(svg.encode())} bytes")


if __name__ == "__main__":
    main()
