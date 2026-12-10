#!/usr/bin/env python3
"""Build the painted Fuji lake card: still water, cherry blossom, spring sky."""

import argparse
from pathlib import Path

from art_common import mix_hex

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


def build_scene():
    return draw_sky()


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
