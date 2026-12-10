#!/usr/bin/env python3
"""Build the natural, five-season landscape card.

The seasonal geometry lives in seasonal-tree.py. scene_source.py exposes each
season as a textless vector body, and this script layers the card, swing,
clouds, and weather over it.
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

import scene_source

W, H = 1440, 800
SEASONS = ["summer", "winter", "monsoon", "autumn", "spring"]
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DEFAULT_OUT = ROOT / "assets" / "seasonal-tree.svg"
def season_group(season: str) -> str:
    parts = [f'<g class="season s-{season}">']
    parts.append(scene_source.build_body(season))
    parts.append(cloud_bank(season))
    parts.append(weather(season))
    parts.append("</g>")
    return "".join(parts)


CLOUD_COLORS = {
    "summer": ("#ffffff", "#eef8fb", "#a6c8da"),
    "winter": ("#ffffff", "#eaf2fa", "#9fbad2"),
    "monsoon": ("#eef4f4", "#c4d2d3", "#6f878e"),
    "autumn": ("#fffaf0", "#ffe5bb", "#c89465"),
    "spring": ("#ffffff", "#fff2f7", "#e5b3cb"),
}


def cloud_bank(season: str) -> str:
    """Big painterly cumulus with shaded feet and sunlit crowns."""
    light, mid, shade = CLOUD_COLORS[season]
    crown = "#ffffff" if season != "monsoon" else "#f2f7f6"
    warm = {
        "summer": "#fff0b8",
        "autumn": "#ffd9a0",
        "spring": "#ffe6ee",
    }.get(season)
    scene = scene_source.load_scene_module()

    def blob(cx, cy, rx, ry, seed):
        return scene.organic_blob(cx, cy, rx, ry, seed, 15, 0.14, 5)

    clusters = [
        (770, 58, 1.35, 0.9, 0),
        (1218, 120, 1.18, 0.72, -31),
        (866, 252, 0.56, 0.3, -57),
    ]
    body_lobes = [
        (-104, 12, 44, 22), (-76, -1, 46, 28), (-40, -12, 48, 33),
        (-2, -18, 54, 37), (38, -12, 48, 31), (74, 0, 38, 24),
        (101, 13, 30, 17),
    ]
    light_lobes = [
        (-88, -10, 30, 19), (-57, -23, 34, 24), (-22, -33, 38, 28),
        (14, -35, 36, 26), (48, -25, 30, 21), (76, -10, 24, 15),
    ]
    crown_lobes = [
        (-60, -40, 20, 14), (-30, -50, 24, 17), (0, -56, 26, 18),
        (29, -51, 24, 17), (55, -41, 20, 14), (13, -47, 18, 12),
    ]
    base_lobes = [
        (-92, 31, 32, 8), (-56, 38, 40, 9), (-8, 40, 46, 10),
        (40, 38, 38, 9), (82, 31, 28, 8),
    ]
    parts = []
    for ci, (x, y, scale, opacity, delay) in enumerate(clusters):
        parts.append(
            f'<g class="cloud-bank" opacity="{opacity}" style="animation-delay:{delay}s">'
            '<g filter="url(#cloud-soft)">'
        )
        # A soft blue shadow grounds the flat base.
        parts.append(
            f'<ellipse cx="{x:.0f}" cy="{y + 46 * scale:.0f}" '
            f'rx="{114 * scale:.0f}" ry="{12 * scale:.0f}" fill="{shade}" opacity=".16"/>'
        )
        # The shaded body is one broad, billowing mass.
        for k, (dx, dy, rx, ry) in enumerate(body_lobes):
            parts.append(
                f'<path d="{blob(x + dx * scale, y + dy * scale, rx * scale, ry * scale, 5100 + ci * 20 + k)}" '
                f'fill="{mid}" opacity=".93"/>'
            )
        # Sunlit upper-left lobes overlap into a soft, creamy crown.
        for k, (dx, dy, rx, ry) in enumerate(light_lobes):
            parts.append(
                f'<path d="{blob(x + dx * scale, y + dy * scale, rx * scale, ry * scale, 5200 + ci * 20 + k)}" '
                f'fill="{light}" opacity=".95"/>'
            )
        for k, (dx, dy, rx, ry) in enumerate(crown_lobes):
            parts.append(
                f'<path d="{blob(x + dx * scale, y + dy * scale, rx * scale, ry * scale, 5300 + ci * 20 + k)}" '
                f'fill="{crown}" opacity=".96"/>'
            )
        # Blue-violet base bands keep the cloud from floating.
        for k, (dx, dy, rx, ry) in enumerate(base_lobes):
            parts.append(
                f'<path d="{blob(x + dx * scale, y + dy * scale, rx * scale, ry * scale, 5400 + ci * 20 + k)}" '
                f'fill="{shade}" opacity=".48"/>'
            )
        # A lit rim runs down the sunward crown.
        parts.append(
            f'<path d="M {x - 74 * scale:.0f} {y - 12 * scale:.0f} '
            f'Q {x - 46 * scale:.0f} {y - 54 * scale:.0f} {x - 4 * scale:.0f} {y - 56 * scale:.0f} '
            f'Q {x + 34 * scale:.0f} {y - 53 * scale:.0f} {x + 66 * scale:.0f} {y - 26 * scale:.0f}" '
            f'fill="none" stroke="{crown}" stroke-width="{5 * scale:.1f}" stroke-linecap="round" opacity=".72"/>'
        )
        parts.append(
            f'<path d="M {x - 45 * scale:.0f} {y - 34 * scale:.0f} '
            f'Q {x - 8 * scale:.0f} {y - 58 * scale:.0f} {x + 28 * scale:.0f} {y - 42 * scale:.0f}" '
            f'fill="none" stroke="#fff8e8" stroke-width="{2.4 * scale:.1f}" stroke-linecap="round" opacity=".5"/>'
        )
        if warm:
            parts.append(
                f'<path d="M {x - 58 * scale:.0f} {y + 6 * scale:.0f} '
                f'Q {x - 4 * scale:.0f} {y + 28 * scale:.0f} {x + 58 * scale:.0f} {y + 8 * scale:.0f}" '
                f'fill="none" stroke="{warm}" stroke-width="{4.6 * scale:.1f}" stroke-linecap="round" opacity=".18"/>'
            )
        # A ragged tail peels off the windward side.
        for k, (dx, dy, rx, ry, alpha) in enumerate([
            (-116, 22, 24, 7, 0.24), (-139, 29, 16, 5, 0.16), (-101, 31, 18, 5, 0.18),
        ]):
            parts.append(
                f'<path d="{blob(x + dx * scale, y + dy * scale, rx * scale, ry * scale, 5500 + ci * 8 + k)}" '
                f'fill="{mid}" opacity="{alpha}"/>'
            )
        parts.append('</g></g>')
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
            f'<path d="M -8 0 Q -4 -5 0 0 Q 4 -5 8 0" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" opacity=".8"/>'
            f'</g></g>'
        )
    return "".join(parts)


def weather(season: str) -> str:
    """Weather strokes that live inside each season group."""
    if season == "summer":
        parts = []
        for i in range(18):
            x = 100 + (i * 73 + 29) % (W - 220)
            y = 340 + (i * 97 + 63) % 290
            parts.append(
                f'<g transform="translate({x},{y})"><g class="firefly" style="animation-duration:{3.2 + (i % 4) * 0.5:.1f}s;animation-delay:-{i * 0.45:.1f}s">'
                f'<circle r="2.3" fill="#fff1a8" opacity=".9"/></g></g>'
            )
        return "".join(parts) + birds(season)
    if season == "winter":
        parts = []
        for i in range(46):
            x = 30 + (i * 79 + 13) % (W - 60)
            y = 20 + (i * 53 + 31) % 100
            parts.append(
                f'<g transform="translate({x},{y})"><g class="snow" style="animation-duration:{7 + (i % 5):.1f}s;animation-delay:-{i * 0.37:.2f}s">'
                f'<circle r="2" fill="#ffffff" opacity=".85"/></g></g>'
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
                f'<path d="M 0 -5 C 5 -7 8 -1 5 4 C 2 8 -4 5 -3 0 Z" fill="{colors[i % len(colors)]}" opacity=".9"/></g></g>'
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
                f'<path d="M 0 -5 C 5 -7 8 -1 5 4 C 2 8 -4 5 -3 0 Z" fill="{colors[i % len(colors)]}" opacity=".9"/></g></g>'
            )
        return "".join(parts) + birds(season)
    return ""


def swing_group() -> str:
    """The swing is one continuous piece of wood, hung on two soft ropes."""
    parts = [
        '<g class="swing-shadow"><ellipse cx="740" cy="628" rx="76" ry="11" fill="#07110c" opacity=".26"/></g>',
        '<g class="swing">',
    ]

    def rope(x0, y0, cx, cy, x1, y1, width=7.0):
        d = f"M {x0:.1f} {y0:.1f} Q {cx:.1f} {cy:.1f} {x1:.1f} {y1:.1f}"
        out = [
            f'<path d="{d}" fill="none" stroke="#2f2114" stroke-width="{width:.1f}" stroke-linecap="round"/>',
            f'<path d="{d}" fill="none" stroke="#7a5430" stroke-width="{width * 0.42:.1f}" stroke-linecap="round" opacity=".9" transform="translate(-1.2,0)"/>',
            f'<path d="{d}" fill="none" stroke="#c9a06a" stroke-width="1" stroke-linecap="round" opacity=".45" transform="translate(-2.2,0)"/>',
        ]
        # Short twists cross the rope all the way down.
        for i in range(10):
            t = 0.08 + i * 0.09
            mt = 1 - t
            px = mt * mt * x0 + 2 * mt * t * cx + t * t * x1
            py = mt * mt * y0 + 2 * mt * t * cy + t * t * y1
            tx = 2 * mt * (cx - x0) + 2 * t * (x1 - cx)
            ty = 2 * mt * (cy - y0) + 2 * t * (y1 - cy)
            length = math.hypot(tx, ty) or 1
            nx, ny = -ty / length, tx / length
            out.append(f'<path d="M {px - nx * 3.4:.1f} {py - ny * 3.4:.1f} L {px + nx * 3.4 + 1.4:.1f} {py + ny * 3.4 + 1.4:.1f}" fill="none" stroke="#b98c52" stroke-width="0.9" stroke-linecap="round" opacity=".32"/>')
        return "".join(out)

    # Rope wraps around the limb, with a small knot underneath.
    for x, y in [(670, 342), (798, 330)]:
        parts.append(f'<path d="M {x - 12} {y - 6} Q {x} {y - 14} {x + 14} {y - 4} Q {x + 18} {y + 3} {x + 8} {y + 8} Q {x - 6} {y + 12} {x - 12} {y - 6} Z" fill="#3b2a1b"/>')
        parts.append(f'<path d="M {x - 10} {y - 5} Q {x} {y - 11} {x + 12} {y - 3} Q {x + 14} {y + 2} {x + 6} {y + 5} Q {x - 5} {y + 8} {x - 10} {y - 5} Z" fill="none" stroke="#8a5a2b" stroke-width="2.4" stroke-linecap="round" opacity=".9"/>')
        parts.append(f'<path d="M {x - 8} {y - 3} Q {x} {y - 8} {x + 9} {y - 1}" fill="none" stroke="#c9a06a" stroke-width="1" stroke-linecap="round" opacity=".55"/>')
        parts.append(f'<ellipse cx="{x - 1}" cy="{y + 8}" rx="6.4" ry="4.6" fill="#2f2114"/>')
        parts.append(f'<ellipse cx="{x - 2}" cy="{y + 7}" rx="3.4" ry="2.4" fill="#7a5430"/>')

    parts.append(rope(676, 350, 671, 466, 676, 584))
    parts.append(rope(804, 338, 809, 460, 806, 584))

    # Seat: a single plank with a rounded end, a lit top, and a dark lip.
    parts += [
        '<path d="M 646 580 Q 635 583 636 597 L 637 604 Q 638 615 651 615 L 812 612 Q 825 611 825 598 L 824 587 Q 823 578 809 578 Z" fill="#4a3020"/>',
        '<path d="M 650 584 Q 642 587 643 598 L 644 603 Q 645 609 655 609 L 809 606 Q 818 605 818 597 L 818 589 Q 817 583 806 583 Z" fill="#8a5a2b"/>',
        '<path d="M 649 583 Q 730 577 816 582 Q 815 586 810 587 Q 730 592 651 589 Q 645 587 649 583 Z" fill="#b07a3e"/>',
        '<path d="M 647 606 Q 730 614 818 606 L 817 610 Q 730 618 648 610 Z" fill="#5f3a1b"/>',
        # Grain follows the length of the plank.
        '<path d="M 663 590 Q 730 585 806 589" fill="none" stroke="#6b4a2f" stroke-width="1.4" stroke-linecap="round" opacity=".7"/>',
        '<path d="M 660 597 Q 732 593 812 596" fill="none" stroke="#6b4a2f" stroke-width="1.2" stroke-linecap="round" opacity=".55"/>',
        '<path d="M 664 603 Q 730 600 808 602" fill="none" stroke="#5f3a1b" stroke-width="1.2" stroke-linecap="round" opacity=".5"/>',
        '<path d="M 690 586 Q 706 590 700 594" fill="none" stroke="#6b4a2f" stroke-width="1.1" stroke-linecap="round" opacity=".5"/>',
        '<path d="M 752 585 Q 766 589 758 593" fill="none" stroke="#6b4a2f" stroke-width="1.1" stroke-linecap="round" opacity=".5"/>',
        # Cleats and wrapped tails at the rope ends.
        '<ellipse cx="676" cy="589" rx="8.2" ry="6.4" fill="#2f2114"/>',
        '<ellipse cx="676" cy="588" rx="5.4" ry="4.2" fill="#7a5430"/>',
        '<ellipse cx="675" cy="587" rx="2.2" ry="1.8" fill="#c9a06a" opacity=".8"/>',
        '<ellipse cx="806" cy="588" rx="8.2" ry="6.4" fill="#2f2114"/>',
        '<ellipse cx="806" cy="587" rx="5.4" ry="4.2" fill="#7a5430"/>',
        '<ellipse cx="805" cy="586" rx="2.2" ry="1.8" fill="#c9a06a" opacity=".8"/>',
        '<path d="M 669 590 Q 665 595 670 598 M 683 590 Q 687 595 682 597" fill="none" stroke="#b98c52" stroke-width="1.2" stroke-linecap="round" opacity=".55"/>',
        '<path d="M 799 589 Q 795 594 800 597 M 813 589 Q 817 594 812 596" fill="none" stroke="#b98c52" stroke-width="1.2" stroke-linecap="round" opacity=".55"/>',
    ]

    parts.append('<g class="swing-snow s-winter">')
    parts += [
        '<path d="M 650 582 Q 730 576 816 581 Q 814 586 808 586 Q 730 591 654 587 Q 648 586 650 582 Z" fill="#ffffff" opacity=".96"/>',
        '<path d="M 659 335 Q 671 327 685 334 Q 690 338 684 341 Q 672 336 661 340 Z" fill="#ffffff" opacity=".9"/>',
        '<path d="M 788 323 Q 800 315 814 322 Q 819 326 813 329 Q 801 324 790 328 Z" fill="#ffffff" opacity=".9"/>',
        '<ellipse cx="676" cy="350" rx="5.4" ry="2.6" fill="#ffffff" opacity=".9"/>',
        '<ellipse cx="804" cy="338" rx="5.4" ry="2.6" fill="#ffffff" opacity=".9"/>',
    ]
    parts.append('</g></g>')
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
    @media (prefers-reduced-motion: reduce) {
      .season, .cloud-bank, .swing, .swing-shadow, .swing-snow, .firefly, .snow, .rain, .leaf, .petal, .bird { animation: none !important; }
      .season { opacity: 0; }
      .s-summer { opacity: 1; }
      .s-winter, .s-monsoon, .s-autumn, .s-spring { opacity: 0; }
      .firefly, .snow, .rain, .leaf, .petal, .bird, .swing-snow { display: none; }
      .swing { transform: rotate(-2deg); }
      .swing-shadow { transform: translateX(-4px); opacity: .3; }
    }
"""


def build_card(preview: str | None = None) -> str:
    if preview is not None and preview not in SEASONS:
        raise ValueError(f"unknown season: {preview}")
    body = "".join(season_group(season) for season in SEASONS)
    preview_css = ""
    if preview is not None:
        rules = [f".season {{ animation: none !important; }}"]
        for season in SEASONS:
            opacity = 1 if season == preview else 0
            rules.append(f".s-{season} {{ opacity: {opacity} !important; }}")
        preview_css = "\n".join(rules)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="A painted landscape that moves through five seasons.">
  <title>Five seasons below Mount Fuji</title>
  <desc>A painted rural Japanese landscape below Mount Fuji. The snow-capped cone rises above a sea of valley cloud and layered ridges. An old tree leans over a broad pond where a rowboat rests near a small island, while a timber farmhouse and storehouse sit behind a low dry-stone wall. A vermilion torii and stone fox guard the pond path, a five-story pagoda stands on the eastern ridge, and tea hedges contour the terraces. The scene moves from summer to winter, monsoon, autumn, and spring.</desc>
  <defs>
    <path id="drop" d="M -1.6 -10 L 1.6 -10 L 1.6 10 L 0 13 L -1.6 10 Z"/>
    <clipPath id="cardClip"><rect width="{W}" height="{H}" rx="20"/></clipPath>
    <filter id="cloud-soft" x="-18%" y="-18%" width="136%" height="136%" color-interpolation-filters="sRGB">
      <feGaussianBlur stdDeviation="1.25"/>
    </filter>
    <radialGradient id="vignette" cx=".5" cy=".44" r=".72">
      <stop offset=".55" stop-color="#07110c" stop-opacity="0"/>
      <stop offset="1" stop-color="#07110c" stop-opacity=".28"/>
    </radialGradient>
  </defs>
  <style>{STYLE}{preview_css}</style>
  <rect width="{W}" height="{H}" rx="20" fill="#0e1711"/>
  <g clip-path="url(#cardClip)">
    {body}
    <rect width="{W}" height="{H}" fill="url(#vignette)"/>
    {swing_group()}
  </g>
</svg>'''


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the natural landscape card.")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--preview", choices=SEASONS, help="freeze one season")
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    svg = build_card(preview=args.preview)
    args.out.write_text(svg)
    print(args.out, args.out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
