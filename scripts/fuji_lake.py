#!/usr/bin/env python3
"""Build the painted Fuji lake card: still water, cherry blossom, spring sky."""

import argparse
import math
from pathlib import Path

from art_common import hash01, mix_hex, organic_blob, smooth_path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT = ROOT / "assets" / "fuji-lake.svg"

W, H = 1440, 960
HORIZON = 516
CX = 720
PEAK_Y = 132
BASE_Y = HORIZON
HALF = 360
SNOWLINE = 288

SKY_TOP = "#3f86bf"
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
        cloud_ribbon(880, 392, 500, 15, 1.4, "#fbe4e2", 0.18),
        cloud_ribbon(1040, 438, 340, 9, 2.2, "#fff0e9", 0.22),
        cloud_ribbon(70, 118, 360, 10, 0.6, "#f7e6ea", 0.12),
    ]
    return "".join(out)


MOUNTAIN = [
    (CX - HALF, BASE_Y + 14),
    (CX - HALF * 0.94, 474),
    (CX - HALF * 0.82, 428),
    (CX - HALF * 0.64, 368),
    (CX - HALF * 0.44, 298),
    (CX - HALF * 0.24, 230),
    (CX - HALF * 0.10, 166),
    (CX, PEAK_Y),
    (CX + HALF * 0.10, 166),
    (CX + HALF * 0.24, 230),
    (CX + HALF * 0.44, 298),
    (CX + HALF * 0.64, 368),
    (CX + HALF * 0.82, 428),
    (CX + HALF * 0.94, 474),
    (CX + HALF, BASE_Y + 14),
]


def mountain_path():
    # Close the silhouette with a flat base so the Catmull-Rom curve cannot
    # balloon the foot of the cone into a skirt.
    return (
        smooth_path(MOUNTAIN)
        + f" L {CX + HALF:.2f} {BASE_Y + 14:.2f} L {CX - HALF:.2f} {BASE_Y + 14:.2f} Z"
    )


def draw_fuji_body():
    body = mountain_path()
    return "".join([
        f'<defs>'
        f'<linearGradient id="fuji-rock" gradientUnits="userSpaceOnUse" x1="0" y1="{PEAK_Y}" x2="0" y2="{BASE_Y + 14}">'
        f'<stop offset="0" stop-color="#4d7098"/>'
        f'<stop offset=".42" stop-color="#3a5c80"/>'
        f'<stop offset=".76" stop-color="#2d4b69"/>'
        f'<stop offset="1" stop-color="#33516f"/>'
        f'</linearGradient>'
        f'<linearGradient id="fuji-east" gradientUnits="userSpaceOnUse" x1="{CX - 40}" y1="0" x2="{CX + HALF}" y2="0">'
        f'<stop offset="0" stop-color="#13283d" stop-opacity="0"/>'
        f'<stop offset=".55" stop-color="#13283d" stop-opacity=".05"/>'
        f'<stop offset="1" stop-color="#13283d" stop-opacity=".28"/>'
        f'</linearGradient>'
        f'<linearGradient id="fuji-foot" gradientUnits="userSpaceOnUse" x1="0" y1="{BASE_Y - 120}" x2="0" y2="{BASE_Y + 10}">'
        f'<stop offset="0" stop-color="#f8e1dc" stop-opacity="0"/>'
        f'<stop offset=".68" stop-color="#f8e1dc" stop-opacity=".22"/>'
        f'<stop offset="1" stop-color="#f8e1dc" stop-opacity=".62"/>'
        f'</linearGradient>'
        f'<clipPath id="fuji-clip"><path d="{body}"/></clipPath>'
        f'</defs>'
        f'<path d="{body}" fill="url(#fuji-rock)"/>'
        f'<g clip-path="url(#fuji-clip)">'
        f'<rect x="{CX - 80}" y="{PEAK_Y - 20}" width="{HALF + 120}" height="{BASE_Y - PEAK_Y + 50}" fill="url(#fuji-east)"/>'
    ] + [
        f'<path d="M {CX + (hash01(i, 21, 3100) - 0.5) * HALF * 1.25:.1f} {PEAK_Y + 96 + hash01(i, 22, 3101) * 120:.1f} '
        f'q {(hash01(i, 23, 3102) - 0.5) * 30:.1f} 120 {(hash01(i, 24, 3103) - 0.5) * 44:.1f} 240" '
        f'fill="none" stroke="#1b344d" stroke-width="{1.2 + hash01(i, 25, 3104) * 2.2:.1f}" '
        f'stroke-linecap="round" opacity="{0.08 + hash01(i, 26, 3105) * 0.08:.2f}"/>'
        for i in range(12)
    ] + [
        f'<rect x="{CX - HALF}" y="{BASE_Y - 120}" width="{HALF * 2}" height="140" fill="url(#fuji-foot)"/>'
        f'</g>'
        f'<path d="{body}" fill="none" stroke="#7d9bb9" stroke-width="1.4" opacity=".18"/>'
    ])


def build_scene():
    return draw_sky() + draw_clouds() + draw_fuji_body()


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
