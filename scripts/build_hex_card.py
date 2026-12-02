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

import hexify

W, H = 960, 800
SEASONS = ["summer", "winter", "monsoon", "autumn", "spring"]
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DEFAULT_SOURCES = HERE / "sources"
DEFAULT_OUT = ROOT / "assets" / "seasonal-tree.svg"
RADIUS = 10.0
COLORS = 32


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
    parts.append("</g></g>")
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
    .sun-glow { animation: sunPulse 6s ease-in-out infinite; }
    @keyframes sunPulse { 0%, 100% { opacity: .45; } 50% { opacity: .8; } }
    @media (prefers-reduced-motion: reduce) {
      .season, .sun-glow { animation: none !important; }
      .season { opacity: 0; }
      .s-summer { opacity: 1; }
      .s-winter, .s-monsoon, .s-autumn, .s-spring { opacity: 0; }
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
  <desc>A rectangular pixel-art landscape made of hexagonal tiles. A large tree stands on a bank beside a pond, with a wooden swing. Summer fades into winter, monsoon, autumn, and spring.</desc>
  <defs>
    <path id="h" d="{hexify.hex_path(RADIUS)}"/>
    <clipPath id="cardClip"><rect width="{W}" height="{H}" rx="26"/></clipPath>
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
  <rect width="{W}" height="{H}" rx="26" fill="#07110c"/>
  <g clip-path="url(#cardClip)">
    {body}
    <rect width="{W}" height="{H}" fill="url(#vignette)"/>
    <circle class="sun-glow" cx="700" cy="190" r="150" fill="url(#sunGlow)"/>
  </g>
  <rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="24.5" fill="none" stroke="url(#frame)" stroke-width="3" opacity=".85"/>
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
