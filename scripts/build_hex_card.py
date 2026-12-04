#!/usr/bin/env python3
"""Build the rectangular, five-season hex-tile card.

The seasonal geometry comes from scene_source.py, the cached scene renders live
in scripts/sources, and hexify.py turns each render into flat-color tiles.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from PIL import Image

import hexify

W, H = 1200, 800
SEASONS = ["summer", "winter", "monsoon", "autumn", "spring"]
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DEFAULT_SOURCES = HERE / "sources"
DEFAULT_OUT = ROOT / "assets" / "seasonal-tree.svg"
RADIUS = 10.0
COLORS = 32
SOURCE_W, SOURCE_H = 1200, 800
SOURCE_X, SOURCE_Y = 0, 0
SCALE_X = W / SOURCE_W
SCALE_Y = H / SOURCE_H
SWING_RECTS = [
    # Branch wraps and two ropes.
    (660, 336, 30, 12, "#3b2a1b"),
    (788, 324, 30, 12, "#3b2a1b"),
    (662, 338, 24, 5, "#6b4a2f"),
    (790, 326, 24, 5, "#6b4a2f"),
    (672, 346, 9, 242, "#2f2114"),
    (800, 334, 9, 254, "#2f2114"),
    (674, 346, 3, 242, "#7a5430"),
    (802, 334, 3, 254, "#7a5430"),
    (672, 536, 9, 10, "#6b4a2f"),
    (800, 536, 9, 10, "#6b4a2f"),
    (672, 548, 9, 8, "#2f2114"),
    (800, 548, 9, 8, "#2f2114"),
    # Seat frame.
    (646, 580, 172, 30, "#4a3020"),
    (650, 584, 164, 22, "#8a5a2b"),
    (650, 584, 164, 6, "#b07a3e"),
    (650, 600, 164, 6, "#5f3a1b"),
    (650, 592, 164, 3, "#6b4a2f"),
    (668, 586, 28, 3, "#6b4a2f"),
    (714, 596, 34, 3, "#6b4a2f"),
    (768, 588, 30, 3, "#6b4a2f"),
    # Rope cleats and knots.
    (666, 582, 14, 14, "#2f2114"),
    (794, 582, 14, 14, "#2f2114"),
    (668, 584, 10, 10, "#7a5430"),
    (796, 584, 10, 10, "#7a5430"),
    (670, 586, 4, 4, "#c9a06a"),
    (798, 586, 4, 4, "#c9a06a"),
]

# Alternating wraps give the two long ropes a braided rhythm.
SWING_RECTS += [
    (672, y, 9, 4, "#3b2a1b") for y in range(362, 580, 28)
] + [
    (800, y, 9, 4, "#3b2a1b") for y in range(350, 580, 32)
] + [
    (646, 580, 7, 30, "#5f3a1b"),
    (811, 580, 7, 30, "#5f3a1b"),
    (650, 606, 164, 4, "#3b2a1b"),
]

SWING_SNOW_RECTS = [
    (650, 580, 164, 5, "#ffffff"),
    (674, 342, 8, 10, "#ffffff"),
    (802, 330, 8, 10, "#ffffff"),
    (662, 336, 24, 4, "#ffffff"),
    (790, 324, 24, 4, "#ffffff"),
]


def source_to_card(x: float, y: float) -> tuple[float, float]:
    return (x - SOURCE_X) * SCALE_X, (y - SOURCE_Y) * SCALE_Y


def ensure_sources(source_dir: Path) -> None:
    """Regenerate the cached source renders with the offscreen renderer."""
    source_dir.mkdir(parents=True, exist_ok=True)
    for season in SEASONS:
        svg = source_dir / f"{season}.svg"
        png = source_dir / f"{season}.png"
        subprocess.run(
            [sys.executable, str(HERE / "scene_source.py"), season, str(svg)],
            check=True,
        )
        subprocess.run(
            [
                sys.executable,
                str(HERE / "render_svg.py"),
                str(svg),
                str(png),
                str(W),
                str(H),
            ],
            check=True,
        )
        svg.unlink()
        image = Image.open(png).convert("RGB")
        image.quantize(
            colors=128,
            method=Image.Quantize.MEDIANCUT,
            dither=Image.Dither.NONE,
        ).save(png, optimize=True)


def season_group(season: str, source_dir: Path) -> str:
    path = source_dir / f"{season}.png"
    if not path.exists():
        raise FileNotFoundError(
            f"missing {path}; run build_hex_card.py with --render first"
        )
    image = hexify.load_source(path, (W, H))
    cells = hexify.hex_cells(W, H, RADIUS)
    groups = hexify.sample_groups(image, cells, RADIUS, COLORS)
    parts = [f'<g class="season s-{season}">']
    parts.append('<g stroke="#07110c" stroke-opacity=".14" stroke-width=".85">')
    for color in sorted(groups):
        parts.append(f'<g fill="#{color[0]:02x}{color[1]:02x}{color[2]:02x}">')
        for cx, cy in groups[color]:
            parts.append(f'<use href="#h" x="{cx:.1f}" y="{cy:.1f}"/>')
        parts.append("</g>")
    parts.append("</g>")
    parts.append(cloud_bank(season))
    parts.append(weather(season))
    parts.append("</g>")
    return "".join(parts)


CLOUD_COLORS = {
    "summer": ("#ffffff", "#eaf8fd", "#cfe8f2"),
    "winter": ("#ffffff", "#e3eef8", "#c4d7e5"),
    "monsoon": ("#d4dfe0", "#aebfc2", "#8aa0a4"),
    "autumn": ("#fff5dd", "#f8d8a8", "#e8b57b"),
    "spring": ("#ffffff", "#fff0f5", "#fad2e1"),
}


def _tile_hash(i: int, j: int, seed: int) -> float:
    value = (i * 73856093) ^ (j * 19349663) ^ (seed * 83492791)
    value = (value ^ (value >> 13)) * 1274126177
    return ((value ^ (value >> 16)) & 0xFFFF) / 65535


def cloud_bank(season: str) -> str:
    """Soft banks of hex clouds that drift slowly behind the weather."""
    light, mid, shade = CLOUD_COLORS[season]
    puffs = [
        (546, 62, 48, 18),
        (590, 52, 42, 18),
        (636, 64, 46, 19),
        (680, 54, 38, 16),
        (718, 68, 28, 12),
        (854, 92, 44, 16),
        (894, 82, 32, 13),
        (928, 112, 24, 10),
        (792, 110, 24, 9),
        (1018, 62, 42, 15),
        (1060, 52, 30, 12),
        (1112, 78, 34, 12),
        (1160, 58, 24, 9),
    ]
    cells = hexify.hex_cells(W, H, 6)
    groups = {light: [], mid: [], shade: []}
    for cx, cy in cells:
        for index, (px, py, rx, ry) in enumerate(puffs):
            v = ((cx - px) / rx) ** 2 + ((cy - py) / ry) ** 2
            if v > 1:
                continue
            if v > 0.7 and _tile_hash(int(cx), int(cy), index + 7) > 0.52:
                continue
            band = (cy - (py - ry)) / max(1.0, 2 * ry)
            if band < 0.5:
                color = light
            elif band < 0.8:
                color = mid
            else:
                color = shade
            groups[color].append((cx, cy))
            break
    parts = ['<g class="cloud-bank">']
    for color in (light, mid, shade):
        if not groups[color]:
            continue
        opacity = ".56" if color == light else ".44" if color == mid else ".3"
        parts.append(f'<g fill="{color}" opacity="{opacity}">')
        for cx, cy in groups[color]:
            parts.append(f'<use href="#h6" x="{cx:.1f}" y="{cy:.1f}"/>')
        parts.append("</g>")
    parts.append("</g>")
    # A low wisp gives the horizon some parallax.
    wisps = [(520, 236, 46, 8), (476, 250, 30, 6), (900, 262, 38, 7), (1110, 236, 42, 7), (1164, 218, 26, 5)]
    wisp_cells = []
    for cx, cy in cells:
        for index, (px, py, rx, ry) in enumerate(wisps):
            if ((cx - px) / rx) ** 2 + ((cy - py) / ry) ** 2 <= 1:
                wisp_cells.append((cx, cy))
                break
    parts.append('<g class="cloud-bank cloud-wisp" fill="%s" opacity=".18">' % mid)
    for cx, cy in wisp_cells:
        parts.append(f'<use href="#h6" x="{cx:.1f}" y="{cy:.1f}"/>')
    parts.append("</g>")
    return "".join(parts)


BIRD_COLORS = {"summer": "#2b4654", "spring": "#5a4650"}


def birds(season: str) -> str:
    if season not in BIRD_COLORS:
        return ""
    color = BIRD_COLORS[season]
    parts = []
    for i in range(5):
        x = 620 + i * 88
        y = 210 + (i % 3) * 24
        duration = 31 + i * 5
        delay = -i * 9
        parts.append(
            f'<g transform="translate({x},{y})"><g class="bird" style="animation-duration:{duration}s;animation-delay:{delay}s">'
            f'<g fill="{color}" opacity=".8"><use href="#hs" x="-6" y="-5"/><use href="#hs" x="5" y="-5"/><use href="#hs" x="0" y="1"/></g>'
            f'</g></g>'
        )
    return "".join(parts)


def weather(season: str) -> str:
    """Hex-shaped weather that lives inside the season group."""
    if season == "summer":
        parts = []
        for i in range(18):
            x = 100 + (i * 73 + 29) % (W - 220)
            y = 340 + (i * 97 + 63) % 290
            parts.append(
                f'<g transform="translate({x},{y})"><g class="firefly" style="animation-duration:{3.2 + (i % 4) * 0.5:.1f}s;animation-delay:-{i * 0.45:.1f}s">'
                f'<use href="#hh" fill="#fff1a8" opacity=".9"/></g></g>'
            )
        return "".join(parts) + birds(season)
    if season == "winter":
        parts = []
        for i in range(46):
            x = 30 + (i * 79 + 13) % (W - 60)
            y = 20 + (i * 53 + 31) % 100
            parts.append(
                f'<g transform="translate({x},{y})"><g class="snow" style="animation-duration:{7 + (i % 5):.1f}s;animation-delay:-{i * 0.37:.2f}s">'
                f'<use href="#hs" fill="#ffffff" opacity=".85"/></g></g>'
            )
        return "".join(parts)
    if season == "monsoon":
        parts = []
        for i in range(58):
            x = 20 + (i * 71 + 41) % (W - 40)
            y = (i * 37 + 11) % 120
            parts.append(
                f'<g transform="translate({x},{y})"><g class="rain" style="animation-duration:{1.1 + (i % 5) * 0.1:.1f}s;animation-delay:-{i * 0.11:.2f}s">'
                f'<use href="#drop" fill="#c8e8f2" opacity=".55"/></g></g>'
            )
        return "".join(parts)
    if season == "autumn":
        colors = ["#d97b2b", "#f2b23e", "#b3541e", "#ffd166"]
        parts = []
        for i in range(28):
            x = 30 + (i * 89 + 23) % (W - 60)
            y = 20 + (i * 41 + 51) % 100
            parts.append(
                f'<g transform="translate({x},{y})"><g class="leaf" style="animation-duration:{5.4 + (i % 5) * 0.5:.1f}s;animation-delay:-{i * 0.55:.1f}s">'
                f'<use href="#hl" fill="{colors[i % len(colors)]}" opacity=".9"/></g></g>'
            )
        return "".join(parts)
    if season == "spring":
        colors = ["#ffd1e3", "#f49ac1", "#ffffff", "#ff9ec4"]
        parts = []
        for i in range(34):
            x = 30 + (i * 83 + 17) % (W - 60)
            y = 20 + (i * 43 + 37) % 100
            parts.append(
                f'<g transform="translate({x},{y})"><g class="petal" style="animation-duration:{6.4 + (i % 5) * 0.5:.1f}s;animation-delay:-{i * 0.5:.1f}s">'
                f'<use href="#hl" fill="{colors[i % len(colors)]}" opacity=".9"/></g></g>'
            )
        return "".join(parts) + birds(season)
    return ""


def swing_group() -> str:
    """Build the swing from small hex tiles so it can still sway."""
    radius = 4.2
    rh, col_step, row_step = hexify.hex_metrics(radius)
    x0, y0 = source_to_card(620, 310)
    x1, y1 = source_to_card(840, 650)
    cols = int((x1 - x0) / col_step) + 2
    rows = int((y1 - y0) / row_step) + 2
    colors = {}
    for row in range(rows):
        for col in range(cols):
            cx = x0 + radius + col * col_step
            cy = y0 + rh + row * row_step + (col % 2) * row_step / 2
            sx = cx / SCALE_X + SOURCE_X
            sy = cy / SCALE_Y + SOURCE_Y
            color = None
            for rx, ry, rw, rect_h, fill in SWING_RECTS:
                if rx <= sx <= rx + rw and ry <= sy <= ry + rect_h:
                    color = fill
            if color is not None:
                colors.setdefault(color, []).append((cx, cy))
    parts = []
    # A feathered seat shadow stays on the water while the swing moves.
    shadow = []
    for row in range(4):
        half = (68, 78, 70, 52)[row]
        cy = 620 + row * 7
        for col in range(-half, half + 1, 6):
            if abs(col) > half - 8 and _tile_hash(col, row, 71) > 0.42:
                continue
            cx = 740 + col
            shadow.append(f'<use href="#h4" x="{cx:.1f}" y="{cy:.1f}"/>')
    parts.append(f'<g class="swing-shadow" fill="#07110c" opacity=".34">{"".join(shadow)}</g>')
    parts.append('<g class="swing">')
    for color in sorted(colors):
        parts.append(f'<g fill="{color}">')
        for cx, cy in colors[color]:
            parts.append(f'<use href="#h4" x="{cx:.1f}" y="{cy:.1f}"/>')
        parts.append("</g>")
    snow = {}
    for row in range(rows):
        for col in range(cols):
            cx = x0 + radius + col * col_step
            cy = y0 + rh + row * row_step + (col % 2) * row_step / 2
            sx = cx / SCALE_X + SOURCE_X
            sy = cy / SCALE_Y + SOURCE_Y
            for rx, ry, rw, rect_h, fill in SWING_SNOW_RECTS:
                if rx <= sx <= rx + rw and ry <= sy <= ry + rect_h:
                    snow.setdefault(fill, []).append((cx, cy))
    snow_parts = []
    for color in sorted(snow):
        snow_parts.append(f'<g fill="{color}">')
        for cx, cy in snow[color]:
            snow_parts.append(f'<use href="#h4" x="{cx:.1f}" y="{cy:.1f}"/>')
        snow_parts.append("</g>")
    parts.append(f'<g class="swing-snow s-winter">{"".join(snow_parts)}</g>')
    parts.append("</g>")
    return "".join(parts)

STYLE = """
    .season { opacity: 0; animation: seasonFade 25s linear infinite; }
    .s-summer { opacity: 1; animation-delay: 0s; }
    .s-winter { animation-delay: -20s; }
    .s-monsoon { animation-delay: -15s; }
    .s-autumn { animation-delay: -10s; }
    .s-spring { animation-delay: -5s; }
    @keyframes seasonFade {
      0% { opacity: 1; }
      16% { opacity: 1; }
      20% { opacity: 0; }
      96% { opacity: 0; }
      100% { opacity: 1; }
    }
    .cloud-bank { animation: cloudDrift 92s ease-in-out infinite alternate; }
    .cloud-wisp { animation-duration: 128s; animation-delay: -44s; }
    @keyframes cloudDrift {
      from { transform: translateX(-16px); }
      to { transform: translateX(16px); }
    }
    .sun-glow { animation: sunPulse 6s ease-in-out infinite; }
    @keyframes sunPulse { 0%, 100% { opacity: .45; } 50% { opacity: .8; } }
    .swing { animation: swingSway 7.4s cubic-bezier(.45,.05,.55,.95) infinite; transform-box: fill-box; transform-origin: 50% 0; }
    .swing-shadow { animation: swingShadow 7.4s cubic-bezier(.45,.05,.55,.95) infinite; }
    @keyframes swingShadow {
      0%, 100% { transform: translateX(-7px); opacity: .28; }
      27% { transform: translateX(4px); opacity: .36; }
      54% { transform: translateX(7px); opacity: .32; }
      79% { transform: translateX(-1px); opacity: .3; }
    }
    @keyframes swingSway {
      0%, 100% { transform: rotate(-2.6deg); }
      27% { transform: rotate(1.5deg); }
      54% { transform: rotate(2.2deg); }
      79% { transform: rotate(-.8deg); }
    }
    .swing-snow { opacity: 0; animation: seasonFade 25s linear infinite; animation-delay: -20s; }
    .firefly { animation: fireflyFloat 4s ease-in-out infinite; }
    @keyframes fireflyFloat {
      0%, 100% { opacity: .08; transform: translate(0, 0) scale(.85); }
      32% { opacity: .9; transform: translate(-4px, -8px) scale(1.05); }
      64% { opacity: .45; transform: translate(7px, -14px) scale(.95); }
    }
    .snow { animation: snowFall 8s linear infinite; }
    @keyframes snowFall {
      0% { transform: translate(0, -90px); opacity: 0; }
      8% { opacity: .9; }
      35% { transform: translate(16px, 280px); }
      68% { transform: translate(-9px, 560px); opacity: .85; }
      100% { transform: translate(20px, 820px); opacity: 0; }
    }
    .rain { animation: rainfall 1.2s linear infinite; }
    @keyframes rainfall {
      0% { transform: translate(0, -100px); opacity: 0; }
      12% { opacity: .6; }
      100% { transform: translate(-74px, 820px); opacity: .25; }
    }
    .leaf { animation: leafFall 6s linear infinite; transform-box: fill-box; transform-origin: center; }
    @keyframes leafFall {
      0% { transform: translate(0, -90px) rotate(0deg); opacity: 0; }
      8% { opacity: .95; }
      28% { transform: translate(38px, 220px) rotate(100deg); }
      52% { transform: translate(14px, 410px) rotate(190deg); opacity: .95; }
      76% { transform: translate(-18px, 620px) rotate(280deg); }
      100% { transform: translate(12px, 820px) rotate(380deg); opacity: 0; }
    }
    .petal { animation: petalFall 7s linear infinite; transform-box: fill-box; transform-origin: center; }
    @keyframes petalFall {
      0% { transform: translate(0, -90px) rotate(0deg); opacity: 0; }
      10% { opacity: .95; }
      30% { transform: translate(-34px, 220px) rotate(90deg); }
      54% { transform: translate(-8px, 420px) rotate(175deg); opacity: .95; }
      78% { transform: translate(28px, 630px) rotate(270deg); }
      100% { transform: translate(-10px, 820px) rotate(350deg); opacity: 0; }
    }
    .bird { animation: birdGlide 36s linear infinite; }
    @keyframes birdGlide {
      0% { transform: translate(-40px, 24px); opacity: 0; }
      12% { opacity: .8; }
      50% { transform: translate(36px, 2px); opacity: .8; }
      88% { opacity: .55; }
      100% { transform: translate(128px, -12px); opacity: 0; }
    }
    .hello {
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace;
      font-size: 30px;
      font-weight: 600;
      letter-spacing: 1.5px;
    }
    @media (prefers-reduced-motion: reduce) {
      .season, .sun-glow, .cloud-bank, .swing, .swing-shadow, .swing-snow, .firefly, .snow, .rain, .leaf, .petal, .bird { animation: none !important; }
      .season { opacity: 0; }
      .s-summer { opacity: 1; }
      .s-winter, .s-monsoon, .s-autumn, .s-spring { opacity: 0; }
      .firefly, .snow, .rain, .leaf, .petal, .bird, .swing-snow { display: none; }
      .swing { transform: rotate(-2deg); }
      .swing-shadow { transform: translateX(-4px); opacity: .3; }
    }
"""


def build_card(source_dir: Path, preview: str | None = None) -> str:
    if preview is not None and preview not in SEASONS:
        raise ValueError(f"unknown season: {preview}")
    body = "".join(season_group(season, source_dir) for season in SEASONS)
    preview_css = ""
    if preview is not None:
        rules = [f".season {{ animation: none !important; }}"]
        for season in SEASONS:
            opacity = 1 if season == preview else 0
            rules.append(f".s-{season} {{ opacity: {opacity} !important; }}")
        preview_css = "\n".join(rules)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="A rectangular pixel-art landscape made of hexagonal tiles, cycling through five seasons.">
  <title>hi omer</title>
  <desc>A wide pixel-art landscape made of hexagonal tiles. An old tree stands on a bank beside a broad pond, with a wooden swing, a small island, and a rowboat. Summer fades into winter, monsoon, autumn, and spring.</desc>
  <defs>
    <path id="h" d="{hexify.hex_path(RADIUS)}"/>
    <path id="h6" d="{hexify.hex_path(6)}"/>
    <path id="h4" d="{hexify.hex_path(4.2)}"/>
    <path id="hh" d="{hexify.hex_path(3)}"/>
    <path id="hs" d="{hexify.hex_path(2.5)}"/>
    <path id="hl" d="{hexify.hex_path(4)}"/>
    <path id="drop" d="M -1.6 -10 L 1.6 -10 L 1.6 10 L 0 13 L -1.6 10 Z"/>
    <clipPath id="cardClip"><rect width="{W}" height="{H}" rx="28"/></clipPath>
    <radialGradient id="sunGlow" cx=".5" cy=".5" r=".5">
      <stop offset="0" stop-color="#ffd166" stop-opacity=".55"/>
      <stop offset=".55" stop-color="#ffd166" stop-opacity=".16"/>
      <stop offset="1" stop-color="#ffd166" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="vignette" cx=".5" cy=".44" r=".72">
      <stop offset=".5" stop-color="#07110c" stop-opacity="0"/>
      <stop offset="1" stop-color="#07110c" stop-opacity=".42"/>
    </radialGradient>
    <linearGradient id="frame" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#8ef0a0"/>
      <stop offset=".5" stop-color="#5fd4e0"/>
      <stop offset="1" stop-color="#8fb8ff"/>
    </linearGradient>
  </defs>
  <style>{STYLE}{preview_css}</style>
  <rect width="{W}" height="{H}" rx="28" fill="#07110c"/>
  <g clip-path="url(#cardClip)">
    {body}
    <rect width="{W}" height="{H}" fill="url(#vignette)"/>
    <circle class="sun-glow" cx="946" cy="176" r="170" fill="url(#sunGlow)"/>
    {swing_group()}
  </g>
  <rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="26" fill="none" stroke="url(#frame)" stroke-width="3" opacity=".88"/>
  <rect x="10" y="10" width="{W - 20}" height="{H - 20}" rx="19" fill="none" stroke="#f2fbf4" stroke-width="1" opacity=".08"/>
  <rect x="28" y="3" width="{W - 56}" height="1.5" rx=".75" fill="#ffffff" opacity=".16"/>
  <text class="hello" x="38" y="58" fill="#f2fbf4" stroke="#07110c" stroke-width="4" paint-order="stroke" opacity=".97">hi omer</text>
</svg>'''


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the rectangular hex-tile card.")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--sources", type=Path, default=DEFAULT_SOURCES)
    parser.add_argument("--render", action="store_true", help="regenerate the cached scene renders")
    parser.add_argument("--preview", choices=SEASONS, help="freeze one season")
    args = parser.parse_args()
    if args.render:
        ensure_sources(args.sources)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    svg = build_card(args.sources, preview=args.preview)
    args.out.write_text(svg)
    print(args.out, args.out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
