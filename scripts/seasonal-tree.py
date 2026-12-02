#!/usr/bin/env python3
"""Generate the seasonal hexagon pixel-art card as an SVG."""
from __future__ import annotations

import math
from pathlib import Path

W, H = 960, 900
HEX = "M 60 430 L 270 66 L 690 66 L 900 430 L 690 794 L 270 794 Z"
SCENE_CLIP = "M 66 430 L 273 72 L 687 72 L 894 430 L 687 788 L 273 788 Z"

PALETTES = {
    "summer": {
        "sky": ["#2f7fc9", "#4fa8e0", "#7fd0f0", "#b8ecff", "#e8fbff"],
        "sun": ["#fff6d6", "#ffe08a", "#ffb347"],
        "sun_glow": "#ffd166",
        "cloud": ["#ffffff", "#e8f8ff", "#c9edff"],
        "hill_far": "#6f9f7f",
        "hill_far_rim": "#b8d9a8",
        "hill_mid": "#4f8f63",
        "hill_mid_rim": "#8fcf8f",
        "hill_near": "#356f4a",
        "hill_near_rim": "#6fae6a",
        "pine": "#245a3a",
        "grass": "#5fbf5f",
        "grass_dark": "#2f7f3f",
        "grass_light": "#a8e68f",
        "soil": "#6a4a2e",
        "soil_dark": "#46301c",
        "water": "#4fb8d8",
        "water_deep": "#2f8fb8",
        "water_light": "#c8f8ff",
        "shore": "#e0c98a",
        "canopy": ["#1f4f2a", "#2f6f36", "#4f9f4a", "#7fc95f", "#b8e88f"],
        "trunk": "#6b4a2f",
        "trunk_light": "#8a6440",
        "trunk_dark": "#4a3020",
        "label": "#8ee08f",
        "dot": "#7ee787",
        "flower": ["#ff6b8a", "#ffd166", "#ffffff"],
        "bird": "#2f4f5f",
        "reed": "#2f7d3b",
        "lily": "#3f9b4a",
        "lily_flower": "#ff9ec4",
        "rock": "#8b949e",
        "rock_dark": "#5f6a72",
        "mushroom": "#e05a4e",
        "mushroom_dot": "#ffe9d6",
    },
    "winter": {
        "sky": ["#141f38", "#243554", "#40597a", "#7288a8", "#c9d9e8"],
        "sun": ["#fff6d6", "#ffe8b0", "#ffd166"],
        "sun_glow": "#ffd98a",
        "cloud": ["#dbe8f5", "#a9bdd4", "#6f8aa6"],
        "hill_far": "#4a5f7a",
        "hill_far_rim": "#8fa6c2",
        "hill_mid": "#334a63",
        "hill_mid_rim": "#5f7f99",
        "hill_near": "#22384d",
        "hill_near_rim": "#46637a",
        "pine": "#1b2f3f",
        "grass": "#e8f2fb",
        "grass_dark": "#b7c9d9",
        "grass_light": "#ffffff",
        "soil": "#7f95a6",
        "soil_dark": "#5a7080",
        "water": "#8fb8d6",
        "water_deep": "#5f8aa8",
        "water_light": "#e8f8ff",
        "shore": "#d8e8f2",
        "canopy": ["#ffffff", "#ffffff", "#ffffff", "#ffffff", "#ffffff"],
        "trunk": "#5a3f2a",
        "trunk_light": "#7a5a3e",
        "trunk_dark": "#3b291b",
        "label": "#d7e6f0",
        "dot": "#cfe8ff",
        "flower": ["#ffffff", "#ffffff", "#ffffff"],
        "bird": "#5f6a72",
        "reed": "#8a6a4a",
        "lily": "#bcd9e8",
        "lily_flower": "#e8f8ff",
        "rock": "#b7c6ce",
        "rock_dark": "#8aa0ad",
        "mushroom": "#c96a5e",
        "mushroom_dot": "#ffffff",
    },
    "monsoon": {
        "sky": ["#1f3f4f", "#2f5f6f", "#4f7f8f", "#8fbfc0", "#f4e6b0"],
        "sun": ["#f4e6c8", "#f4d9a0", "#d9b878"],
        "sun_glow": "#f4d9a0",
        "cloud": ["#8fa6ad", "#5f7a82", "#3a525a"],
        "hill_far": "#4f7a6a",
        "hill_far_rim": "#7fa89a",
        "hill_mid": "#356054",
        "hill_mid_rim": "#5f8f7a",
        "hill_near": "#244a40",
        "hill_near_rim": "#3f6f5a",
        "pine": "#183a30",
        "grass": "#3f8f5f",
        "grass_dark": "#2f6f4a",
        "grass_light": "#7fcf8f",
        "soil": "#4a3a2a",
        "soil_dark": "#2e2419",
        "water": "#4f9faf",
        "water_deep": "#2f6f7f",
        "water_light": "#d8ffff",
        "shore": "#8f9f7a",
        "canopy": ["#1f5a3a", "#2f7f4a", "#4fa35a", "#7fcf7f", "#b8f0a0"],
        "trunk": "#5a3f2a",
        "trunk_light": "#7a5a3e",
        "trunk_dark": "#3b291b",
        "label": "#7fb8c9",
        "dot": "#56d4dd",
        "flower": ["#d7e6ea", "#a7bdc7", "#ffffff"],
        "bird": "#35434f",
        "reed": "#4f9a63",
        "lily": "#2f7d4a",
        "lily_flower": "#d7e6ea",
        "rock": "#6f7a82",
        "rock_dark": "#4a555e",
        "mushroom": "#b55a4e",
        "mushroom_dot": "#e8d6c6",
    },
    "autumn": {
        "sky": ["#c96a3a", "#e89a52", "#f6c77a", "#ffe6b0", "#fff3d6"],
        "sun": ["#fff6c9", "#ffcf6e", "#ff9e4a"],
        "sun_glow": "#ff9e4a",
        "cloud": ["#ffe3c2", "#f4b978", "#d98a4b"],
        "hill_far": "#a87042",
        "hill_far_rim": "#d9a86a",
        "hill_mid": "#8a5a35",
        "hill_mid_rim": "#b07a4a",
        "hill_near": "#6b4228",
        "hill_near_rim": "#8a5a35",
        "pine": "#6b4a2a",
        "grass": "#b8863b",
        "grass_dark": "#7a5426",
        "grass_light": "#d9a84e",
        "soil": "#5a3f2a",
        "soil_dark": "#3d291b",
        "water": "#5f8fa0",
        "water_deep": "#3f6f80",
        "water_light": "#a9d3dd",
        "shore": "#c9a86a",
        "canopy": ["#7a3514", "#b3541e", "#d97b2b", "#f2b23e", "#ffd166"],
        "trunk": "#5f3f28",
        "trunk_light": "#7f5a36",
        "trunk_dark": "#3f2918",
        "label": "#f2b23e",
        "dot": "#ffb347",
        "flower": ["#f2b23e", "#d97b2b", "#fff3d6"],
        "bird": "#5a3f2a",
        "reed": "#8a6a3a",
        "lily": "#7a8a3a",
        "lily_flower": "#f2b23e",
        "rock": "#8a7a6a",
        "rock_dark": "#5f5244",
        "mushroom": "#c96a3e",
        "mushroom_dot": "#fff3d6",
    },
    "spring": {
        "sky": ["#7ec8e3", "#a9e2f3", "#d8f6ff", "#eefcff", "#fff6fb"],
        "sun": ["#fffbe0", "#fff1a8", "#ffd166"],
        "sun_glow": "#ffd1e3",
        "cloud": ["#ffffff", "#ffe3f1", "#ffc9e3"],
        "hill_far": "#7fbf95",
        "hill_far_rim": "#b8dfc4",
        "hill_mid": "#5f9f7a",
        "hill_mid_rim": "#8fbf9f",
        "hill_near": "#467f5f",
        "hill_near_rim": "#6faf87",
        "pine": "#3f7f5f",
        "grass": "#6fbf73",
        "grass_dark": "#3f8f4f",
        "grass_light": "#a8e6a3",
        "soil": "#5a4630",
        "soil_dark": "#3d2f20",
        "water": "#6fc3d9",
        "water_deep": "#3f9fbf",
        "water_light": "#c8f4ff",
        "shore": "#d9c9a0",
        "canopy": ["#a84474", "#d96a9e", "#f49ac1", "#ffd1e3", "#fff0f6"],
        "trunk": "#6b4a2f",
        "trunk_light": "#8a6440",
        "trunk_dark": "#4a3020",
        "label": "#f49ac1",
        "dot": "#ff9ec4",
        "flower": ["#ff9ec4", "#ffffff", "#ffd1e3"],
        "bird": "#4f6f7f",
        "reed": "#3f8f4f",
        "lily": "#5f9f7a",
        "lily_flower": "#ff9ec4",
        "rock": "#8b949e",
        "rock_dark": "#5f6a72",
        "mushroom": "#e05a4e",
        "mushroom_dot": "#ffe9d6",
    },
}

SEASONS = ["summer", "winter", "monsoon", "autumn", "spring"]

POND_ROWS = [
    (600, 460, 660),
    (620, 420, 720),
    (640, 400, 760),
    (660, 390, 780),
    (680, 390, 780),
    (700, 400, 770),
    (720, 420, 750),
    (740, 460, 720),
    (760, 520, 660),
]

FAR_POINTS = [
    (40, 500), (100, 460), (160, 480), (220, 430), (280, 460),
    (340, 420), (400, 455), (460, 425), (520, 465), (580, 435),
    (640, 470), (700, 440), (760, 475), (820, 450), (880, 485), (920, 465),
]
MID_POINTS = [
    (40, 535), (100, 510), (160, 525), (220, 490), (280, 515),
    (340, 480), (400, 510), (460, 485), (520, 515), (580, 490),
    (640, 520), (700, 495), (760, 525), (820, 500), (880, 530), (920, 515),
]
NEAR_POINTS = [
    (40, 565), (100, 550), (160, 560), (220, 540), (280, 555),
    (340, 535), (400, 555), (460, 540), (520, 560), (580, 545),
    (640, 565), (700, 550), (760, 565), (820, 550), (880, 570), (920, 560),
]

TRUNK_ROWS = [
    (680, 270, 390),
    (660, 280, 380),
    (640, 285, 375),
    (620, 290, 370),
    (600, 295, 365),
    (580, 298, 362),
    (560, 300, 360),
    (540, 302, 358),
    (520, 304, 356),
    (500, 306, 354),
    (480, 308, 352),
    (460, 310, 350),
    (440, 312, 348),
    (420, 314, 346),
    (400, 316, 344),
    (380, 318, 342),
]

BRANCHES = [
    # left main
    ([(330, 500), (300, 490), (270, 480), (240, 460), (210, 440), (190, 420), (180, 400)], 26),
    # right main / swing branch
    ([(330, 490), (360, 480), (390, 470), (420, 460), (450, 450), (480, 440), (510, 430), (540, 420), (570, 410), (590, 400)], 26),
    # upper left
    ([(330, 460), (310, 440), (290, 420), (270, 400), (250, 380), (230, 360), (220, 340)], 22),
    # upper right
    ([(330, 450), (350, 430), (370, 410), (390, 390), (410, 370), (430, 350), (440, 330)], 22),
    # top left
    ([(330, 420), (315, 400), (300, 380), (290, 360), (280, 340), (280, 320)], 18),
    # top right
    ([(330, 410), (345, 390), (360, 370), (375, 350), (390, 330), (400, 310)], 18),
    # center
    ([(330, 400), (330, 370), (330, 340), (330, 310), (330, 290)], 18),
    # lower left
    ([(300, 520), (280, 510), (260, 500), (240, 490), (220, 480)], 18),
    # lower right
    ([(360, 520), (380, 510), (400, 500), (420, 490), (440, 480)], 18),
    # twigs
    ([(250, 460), (240, 490), (230, 510)], 10),
    ([(210, 440), (190, 460), (180, 480)], 10),
    ([(450, 450), (460, 480), (470, 500)], 10),
    ([(540, 420), (550, 450), (560, 470)], 10),
    ([(270, 400), (250, 390), (230, 380)], 10),
    ([(250, 380), (240, 350), (230, 330)], 10),
    ([(390, 390), (410, 390), (430, 380)], 10),
    ([(410, 370), (430, 370), (450, 360)], 10),
    ([(300, 380), (280, 370), (260, 360)], 10),
    ([(360, 370), (380, 360), (400, 350)], 10),
    ([(330, 340), (310, 330), (290, 320)], 10),
    ([(330, 320), (350, 310), (370, 300)], 10),
    ([(360, 480), (370, 500), (380, 520)], 10),
    ([(300, 490), (290, 510), (280, 530)], 10),
    ([(430, 350), (450, 340), (470, 330)], 10),
    ([(230, 360), (210, 350), (190, 340)], 10),
    ([(400, 310), (420, 300), (440, 290)], 10),
    ([(280, 320), (260, 310), (240, 300)], 10),
]


def R(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"{(" " + extra) if extra else ""}/>'


def hash01(x, y, seed=0):
    n = (x * 374761393 + y * 668265263 + seed * 1442695040888963407) & 0xFFFFFFFF
    n = (n ^ (n >> 13)) * 1274126177 & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFFFF) / 0xFFFFFF


def merge_runs(cells):
    runs = []
    for y in sorted({c[1] for c in cells}):
        xs = sorted(x for x, yy in cells if yy == y)
        if not xs:
            continue
        start = prev = xs[0]
        for x in xs[1:]:
            if x == prev + 20:
                prev = x
            else:
                runs.append((start, y, prev + 20 - start, 20))
                start = prev = x
        runs.append((start, y, prev + 20 - start, 20))
    return runs


def step_path(points):
    d = f"M {points[0][0]} {points[0][1]} "
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if x1 != x0:
            d += f"H {x1} "
        if y1 != y0:
            d += f"V {y1} "
    return d


def step_line(pts):
    d = f"M {pts[0][0]} {pts[0][1]} "
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if y1 != y0:
            d += f"V {y1} H {x1} "
        else:
            d += f"H {x1} "
    return d


def step_polygon(pts, bottom):
    d = f"M {pts[0][0]} {pts[0][1]} "
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if y1 != y0:
            d += f"V {y1} H {x1} "
        else:
            d += f"H {x1} "
    d += f"V {bottom} H {pts[0][0]} Z"
    return d


def in_pond(x, y):
    for py, x1, x2 in POND_ROWS:
        if py <= y < py + 20 and x1 <= x <= x2:
            return True
    return False


def pixel_circle(cx, cy, r, colors, cell=10):
    out = []
    for y in range(cy - r, cy + r, cell):
        for x in range(cx - r, cx + r, cell):
            d = math.hypot(x + cell / 2 - cx, y + cell / 2 - cy)
            if d <= r:
                if d < r * 0.55:
                    c = colors[0]
                elif d < r * 0.86:
                    c = colors[1]
                else:
                    c = colors[2]
                out.append(R(x, y, cell, cell, c))
    return "".join(out)


def cloud(cx, cy, scale, colors, duration, delay):
    light, mid, shadow = colors
    cells = [
        (0, 40, 40, 20, shadow),
        (20, 20, 40, 20, mid),
        (40, 0, 40, 20, light),
        (70, 10, 30, 20, light),
        (90, 20, 40, 20, mid),
        (120, 30, 40, 20, shadow),
        (40, 40, 100, 20, shadow),
        (50, 35, 70, 10, mid),
    ]
    body = "".join(R(x, y, w, h, c) for x, y, w, h, c in cells)
    return (
        f'<g transform="translate({cx},{cy}) scale({scale})">'
        f'<g class="cloud" style="animation-duration:{duration}s;animation-delay:{delay}s">'
        f"{body}</g></g>"
    )


def canopy_cells(season):
    ellipses = [
        (330, 310, 230, 160),
        (200, 320, 110, 100),
        (470, 320, 110, 100),
        (260, 220, 90, 80),
        (400, 220, 90, 80),
        (330, 190, 80, 70),
        (250, 400, 100, 70),
        (420, 400, 100, 70),
    ]
    cells = set()
    for gy in range(140, 480, 20):
        for gx in range(80, 600, 20):
            cx, cy = gx + 10, gy + 10
            best = 0.0
            inside = False
            for ex, ey, rx, ry in ellipses:
                v = ((cx - ex) / rx) ** 2 + ((cy - ey) / ry) ** 2
                if v <= 1:
                    inside = True
                best = max(best, v)
            if not inside:
                continue
            edge = best
            if season in ("summer", "monsoon"):
                keep = 1.0 if edge < 0.84 else 0.9
                hole = 0.004
            elif season == "winter":
                continue
            else:
                keep = 1.0 if edge < 0.8 else 0.78
                hole = 0.018
            h = hash01(gx, gy, 7)
            if h > keep:
                continue
            if edge < 0.85 and hash01(gx, gy, 19) < hole:
                continue
            cells.add((gx, gy))
    return cells


def canopy(season, pal):
    if season == "winter":
        return ""
    cells = canopy_cells(season)
    colored = {}
    for x, y in cells:
        u = (x - 80) / 500
        v = (y - 140) / 320
        n = hash01(x, y, 31) - 0.5
        patch = hash01(x // 60, y // 60, 41) - 0.5
        light = 0.56 * (1 - v) + 0.34 * u + 0.14 * n + 0.12 * patch
        light = max(0.0, min(1.0, light))
        if light < 0.26:
            idx = 0
        elif light < 0.46:
            idx = 1
        elif light < 0.68:
            idx = 2
        elif light < 0.86:
            idx = 3
        else:
            idx = 4
        colored[(x, y)] = pal["canopy"][idx]
    out = []
    for color in pal["canopy"]:
        cs = {c for c, cc in colored.items() if cc == color}
        for x, y, w, h in merge_runs(cs):
            out.append(R(x, y, w, h, color))
    sparkle = []
    for x, y in sorted(cells):
        if hash01(x, y, 77) < 0.03:
            sparkle.append(R(x + 5, y + 5, 10, 10, pal["canopy"][4], 'opacity=".5"'))
    return f'<g class="canopy-sway">{"".join(out)}{"".join(sparkle)}</g>'


def trunk_polygon(rows):
    d = f"M {rows[0][1]} {rows[0][0]} "
    for (y0, l0, r0), (y1, l1, r1) in zip(rows, rows[1:]):
        d += f"V {y1} H {l1} "
    d += f"H {rows[-1][2]} "
    for (y0, l0, r0), (y1, l1, r1) in zip(reversed(rows), reversed(rows[:-1])):
        d += f"V {y1} H {r1} "
    d += "Z"
    return d


def draw_trunk(pal, season):
    out = [f'<path d="{trunk_polygon(TRUNK_ROWS)}" fill="{pal["trunk"]}"/>']
    # vertical highlights and shadows, following the taper
    for i, (y, left, right) in enumerate(TRUNK_ROWS):
        out.append(R(left, y, 10, 20, pal["trunk_light"], 'opacity=".9"'))
        out.append(R(right - 10, y, 10, 20, pal["trunk_dark"], 'opacity=".9"'))
        if i % 2 == 0:
            x = left + 20 + int(hash01(i, 1, 601) * 3) * 10
            if x < right - 20:
                out.append(R(x, y, 4, 20, pal["trunk_dark"], 'opacity=".55"'))
        if i % 3 == 0:
            x = left + 30 + int(hash01(i, 2, 602) * 2) * 10
            if x < right - 20:
                out.append(R(x, y, 4, 20, pal["trunk_light"], 'opacity=".45"'))
    # knots
    for kx, ky in [(310, 600), (335, 550), (325, 480), (340, 640)]:
        out.append(R(kx, ky, 10, 10, pal["trunk_dark"], 'opacity=".8"'))
        out.append(R(kx + 2, ky + 2, 6, 6, pal["trunk"], 'opacity=".8"'))
    # roots
    root_paths = [
        ([(330, 680), (300, 690), (270, 700), (240, 700), (210, 690)], 24),
        ([(330, 680), (360, 690), (390, 700), (420, 700), (450, 690)], 24),
        ([(300, 680), (290, 700), (280, 710)], 18),
        ([(360, 680), (370, 700), (380, 710)], 18),
    ]
    for pts, w in root_paths:
        out.append(f'<path d="{step_path(pts)}" fill="none" stroke="{pal["trunk"]}" stroke-width="{w}" stroke-linecap="square" stroke-linejoin="miter"/>')
        out.append(f'<path d="{step_path(pts)}" fill="none" stroke="{pal["trunk_light"]}" stroke-width="6" stroke-linecap="square" opacity=".55" transform="translate(-2,-3)"/>')
    if season == "winter":
        for pts, w in root_paths:
            out.append(f'<path d="{step_path(pts)}" fill="none" stroke="#ffffff" stroke-width="8" stroke-linecap="square" opacity=".95" transform="translate(0,-8)"/>')
    return "".join(out)


def draw_branches(pal, season, only_swing=False):
    out = []
    for pts, width in BRANCHES:
        is_swing = pts[1] == (360, 480)
        if only_swing != is_swing:
            continue
        out.append(f'<path d="{step_path(pts)}" fill="none" stroke="{pal["trunk"]}" stroke-width="{width}" stroke-linecap="square" stroke-linejoin="miter"/>')
        if width >= 18:
            out.append(f'<path d="{step_path(pts)}" fill="none" stroke="{pal["trunk_light"]}" stroke-width="6" stroke-linecap="square" opacity=".45" transform="translate(-2,-2)"/>')
        if season == "winter":
            out.append(f'<path d="{step_path(pts)}" fill="none" stroke="#ffffff" stroke-width="{max(5, width // 3)}" stroke-linecap="square" opacity=".95" transform="translate(0,-7)"/>')
        if season == "spring" and width <= 18:
            for (x, y) in pts:
                if hash01(x, y, 91) < 0.28:
                    out.append(R(x - 3, y - 3, 6, 6, "#3f8f4f", 'opacity=".7"'))
    return "".join(out)


def draw_tree(season, pal):
    back = draw_branches(pal, season, only_swing=False) + draw_trunk(pal, season)
    over = draw_branches(pal, season, only_swing=True)
    return back, over


def draw_pond(season, pal):
    out = []
    # shore
    for y, x1, x2 in POND_ROWS:
        out.append(R(x1 - 12, y - 12, (x2 - x1) + 24, 44, pal["shore"]))
    # water rows
    for i, (y, x1, x2) in enumerate(POND_ROWS):
        color = pal["water"] if i % 2 == 0 else pal["water_deep"]
        if i == 0:
            color = pal["water_light"]
        out.append(R(x1, y, x2 - x1, 20, color))
    out.append(R(390, 770, 380, 10, pal["water_deep"], 'opacity=".55"'))
    # water shimmer dashes
    shimmer = []
    for i, (y, x1, x2) in enumerate(POND_ROWS[1:8]):
        for j in range(3):
            h = hash01(i, j, 101)
            if h < 0.68:
                continue
            w = 20 + int(hash01(i, j, 102) * 4) * 10
            x = x1 + 20 + int(hash01(i, j, 103) * max(1, (x2 - x1 - w - 40)) / 10) * 10
            shimmer.append(
                R(x, y + 6, w, 6, pal["water_light"], 'opacity=".55" class="water-shimmer"')
            )
    out.append(f'<g class="water-shimmer-group">{"".join(shimmer)}</g>')
    # sun reflection
    sun_ref = []
    for i, (y, x1, x2) in enumerate(POND_ROWS[1:8]):
        w = [40, 30, 50, 20, 40, 30, 20][i % 7]
        x = 700 - w // 2
        sun_ref.append(R(x, y + 4, w, 8, pal["water_light"], f'opacity="{0.65 - i * 0.06:.2f}" class="sun-reflect"'))
    out.append("".join(sun_ref))
    # tree reflection
    tree_ref = []
    for i, (y, x1, x2) in enumerate(POND_ROWS[3:8]):
        w = [70, 90, 80, 60, 40][i]
        tree_ref.append(R(410, y + 4, w, 8, pal["canopy"][1], f'opacity="{0.3 - i * 0.03:.2f}"'))
    out.append("".join(tree_ref))
    # lily pads
    if season != "winter":
        pads = [(540, 690, 40, 10), (600, 720, 50, 10), (660, 680, 30, 10)]
        for x, y, w, h in pads:
            out.append(R(x, y, w, h, pal["lily"]))
            out.append(R(x + 10, y - 10, 10, 10, pal["lily"]))
            out.append(R(x + 20, y - 10, 10, 10, pal["lily"]))
            out.append(R(x + 20, y - 20, 10, 10, pal["lily_flower"]))
    else:
        out.append(R(470, 650, 80, 4, pal["water_light"], 'opacity=".8"'))
        out.append(R(540, 654, 4, 40, pal["water_light"], 'opacity=".8"'))
        out.append(R(620, 700, 90, 4, pal["water_light"], 'opacity=".7"'))
        out.append(R(700, 704, 4, 30, pal["water_light"], 'opacity=".7"'))
        out.append(R(500, 730, 50, 4, pal["water_light"], 'opacity=".6"'))
    return "".join(out)


def flower(x, y, pal, color):
    return (
        R(x + 4, y + 10, 2, 12, pal["grass_dark"])
        + R(x, y, 10, 10, color)
        + R(x + 3, y + 3, 4, 4, "#fff6d8")
    )


def mushroom(x, y, pal):
    return (
        R(x + 4, y + 8, 4, 10, "#f0e6d2")
        + R(x, y, 12, 8, pal["mushroom"])
        + R(x + 2, y + 2, 2, 2, pal["mushroom_dot"])
        + R(x + 8, y + 2, 2, 2, pal["mushroom_dot"])
    )


def rock(x, y, pal):
    return (
        R(x, y + 6, 30, 14, pal["rock_dark"])
        + R(x + 4, y, 22, 10, pal["rock"])
        + R(x + 8, y + 2, 8, 4, "#ffffff", 'opacity=".25"')
    )


def draw_bush(cx, cy, pal, season, snow=False):
    cells = []
    for gy in range(cy - 40, cy + 20, 20):
        for gx in range(cx - 60, cx + 60, 20):
            v = ((gx + 10 - cx) / 70) ** 2 + ((gy + 10 - cy) / 45) ** 2
            if v <= 1 and hash01(gx, gy, 701) > 0.18:
                cells.append((gx, gy))
    out = []
    colors = pal["canopy"] if season != "winter" else ["#dfeef7", "#eef6fb", "#ffffff", "#ffffff", "#ffffff"]
    for x, y in cells:
        idx = min(4, max(0, int((y - (cy - 40)) / 60 * 4)))
        out.append(R(x, y, 20, 20, colors[idx]))
    if snow or season == "winter":
        for x, y in cells:
            if hash01(x, y, 702) < 0.5:
                out.append(R(x, y, 20, 6, "#ffffff", 'opacity=".9"'))
    if season in ("spring", "summer"):
        for i, (x, y) in enumerate([(cx - 40, cy - 20), (cx, cy - 30), (cx + 30, cy - 10)]):
            out.append(R(x, y, 8, 8, pal["flower"][i % len(pal["flower"])]))
    return "".join(out)


def draw_pine(x, y, pal, snow=False):
    c = pal["pine"]
    out = [
        R(x + 8, y + 30, 4, 10, pal["trunk_dark"]),
        R(x + 8, y, 8, 10, c),
        R(x + 4, y + 10, 16, 10, c),
        R(x, y + 20, 24, 10, c),
        R(x + 4, y + 30, 16, 6, c),
    ]
    if snow:
        out += [
            R(x + 8, y, 8, 4, "#ffffff", 'opacity=".95"'),
            R(x + 4, y + 10, 16, 4, "#ffffff", 'opacity=".95"'),
            R(x, y + 20, 24, 4, "#ffffff", 'opacity=".95"'),
        ]
    return "".join(out)


def draw_dock(season, pal):
    out = [
        R(392, 714, 126, 8, "#8a5a2b"),
        R(392, 722, 126, 8, "#6b4a2f"),
        R(392, 730, 126, 4, "#4a3020"),
        R(400, 722, 8, 30, "#4a3020"),
        R(500, 722, 8, 30, "#4a3020"),
        R(400, 714, 8, 8, "#b07a3e"),
        R(500, 714, 8, 8, "#b07a3e"),
    ]
    if season == "winter":
        out.append(R(392, 710, 126, 5, "#ffffff", 'opacity=".95"'))
        out.append(R(400, 718, 8, 5, "#ffffff", 'opacity=".9"'))
        out.append(R(500, 718, 8, 5, "#ffffff", 'opacity=".9"'))
    return "".join(out)


def draw_land(season, pal, with_details=True):
    top = []
    for x in range(40, 921, 20):
        y = 575 + 12 * math.sin(x / 90) + 6 * math.sin(x / 37 + 1)
        top.append((x, int(round(y / 10) * 10)))
    d = step_polygon(top, 800)
    out = [f'<path d="{d}" fill="{pal["grass"]}"/>']
    out.append(f'<path d="{step_line(top)}" fill="none" stroke="{pal["grass_light"]}" stroke-width="12" stroke-linecap="butt" stroke-linejoin="miter" opacity=".9"/>')
    out.append(R(40, 742, 880, 58, pal["soil"]))
    out.append(R(40, 742, 880, 8, pal["soil_dark"], 'opacity=".5"'))
    if with_details:
        # mound under the tree
        out.append(R(230, 662, 200, 18, pal["grass_light"], 'opacity=".35"'))
        out.append(R(260, 680, 140, 10, pal["grass_light"], 'opacity=".25"'))
    # grass texture
    tex = []
    for i in range(110):
        x = 60 + int(hash01(i, 1, 201) * 84) * 10
        y = 580 + int(hash01(i, 2, 202) * 16) * 10
        if y > 735 or in_pond(x, y):
            continue
        c = pal["grass_light"] if hash01(i, 3, 203) > 0.5 else pal["grass_dark"]
        w = 10 if hash01(i, 4, 204) > 0.5 else 20
        tex.append(R(x, y, w, 10, c, 'opacity=".45"'))
    out.append("".join(tex))
    if with_details:
        # bushes behind the tree and on the right bank
        out.append(draw_bush(170, 650, pal, season))
        out.append(draw_bush(790, 655, pal, season))
        # pines on the hills
        for x, y in [(120, 505), (200, 515), (700, 505), (800, 520)]:
            out.append(draw_pine(x, y, pal, snow=(season == "winter")))
        # ground details
        out.append(draw_ground_details(season, pal))
    return "".join(out)


def draw_ground_details(season, pal):
    out = []
    spots = [
        (110, 700), (180, 730), (240, 690), (90, 640), (160, 620),
        (780, 640), (830, 700), (720, 740), (860, 600), (680, 760),
        (460, 740), (420, 700), (520, 760), (560, 620), (620, 640),
    ]
    for i, (x, y) in enumerate(spots):
        if in_pond(x, y):
            continue
        if season == "winter":
            out.append(R(x, y, 20, 8, "#ffffff", 'opacity=".85"'))
            if i % 3 == 0:
                out.append(rock(x, y - 10, pal))
            continue
        if i % 4 == 0:
            out.append(rock(x, y, pal))
        elif i % 4 == 1:
            out.append(mushroom(x, y - 10, pal))
        else:
            color = pal["flower"][i % len(pal["flower"])]
            out.append(flower(x, y, pal, color))
    # reeds at the pond edge
    reeds = [(380, 600), (390, 650), (760, 600), (770, 650), (430, 760), (650, 600)]
    for i, (x, y) in enumerate(reeds):
        h = 30 + (i % 3) * 10
        out.append(R(x, y - h, 4, h, pal["reed"], 'opacity=".85"'))
        out.append(R(x + 2, y - h, 2, 8, pal["grass_light"], 'opacity=".7"'))
        if season == "winter":
            out.append(R(x - 1, y - h - 4, 8, 4, "#ffffff", 'opacity=".9"'))
    return "".join(out)


def draw_birds(season, pal):
    if season not in ("summer", "spring", "autumn"):
        return ""
    birds = [(610, 255), (650, 235), (690, 260)]
    out = []
    for i, (x, y) in enumerate(birds):
        out.append(
            f'<g class="bird" style="animation-duration:{4 + i}s;animation-delay:-{i * 0.7}s">'
            + R(x, y, 10, 4, pal["bird"])
            + R(x + 10, y - 6, 10, 4, pal["bird"])
            + R(x + 20, y, 10, 4, pal["bird"])
            + "</g>"
        )
    return "".join(out)


def draw_stars(season):
    if season != "winter":
        return ""
    out = []
    for i in range(12):
        x = 100 + int(hash01(i, 5, 301) * 70) * 10
        y = 90 + int(hash01(i, 6, 302) * 22) * 10
        r = 2 if i % 3 else 3
        out.append(
            f'<circle class="star" cx="{x}" cy="{y}" r="{r}" fill="#ffffff" opacity=".7" style="animation-duration:{3 + i % 4}s;animation-delay:-{i * 0.4}s"/>'
        )
    return "".join(out)


def draw_sky(season, pal):
    bands = pal["sky"]
    out = [f'<rect x="40" y="60" width="880" height="740" fill="{bands[0]}"/>']
    heights = [110, 120, 120, 110, 120]
    y = 60
    for i, h in enumerate(heights):
        color = bands[min(i, len(bands) - 1)]
        out.append(R(40, y, 880, h, color))
        if i < len(heights) - 1:
            next_color = bands[min(i + 1, len(bands) - 1)]
            for j in range(0, 880, 20):
                if hash01(j, i, 401) > 0.55:
                    out.append(R(40 + j, y + h - 10, 20, 10, next_color))
                if hash01(j, i, 402) > 0.72:
                    out.append(R(40 + j, y + h, 20, 10, color))
        y += h
    return "".join(out)


def draw_sun(season, pal):
    out = [
        f'<circle cx="700" cy="190" r="120" fill="{pal["sun_glow"]}" opacity=".2" filter="url(#softGlow)" class="sun-glow"/>',
        f'<circle cx="700" cy="190" r="70" fill="{pal["sun_glow"]}" opacity=".2" filter="url(#softGlow)"/>',
    ]
    out.append(pixel_circle(700, 190, 55, pal["sun"], cell=10))
    if season == "winter":
        for x, y in [(686, 170), (714, 184), (696, 206), (722, 208)]:
            out.append(R(x, y, 8, 8, "#bcd3e2", 'opacity=".55"'))
    return "".join(out)


def draw_hills(season, pal):
    far = FAR_POINTS
    mid = MID_POINTS
    near = NEAR_POINTS
    out = [
        f'<path d="{step_polygon(far, 640)}" fill="{pal["hill_far"]}"/>',
        f'<path d="{step_line(far)}" fill="none" stroke="{pal["hill_far_rim"]}" stroke-width="10" stroke-linejoin="miter" opacity=".75"/>',
        f'<path d="{step_polygon(mid, 660)}" fill="{pal["hill_mid"]}"/>',
        f'<path d="{step_line(mid)}" fill="none" stroke="{pal["hill_mid_rim"]}" stroke-width="10" stroke-linejoin="miter" opacity=".75"/>',
        f'<path d="{step_polygon(near, 680)}" fill="{pal["hill_near"]}"/>',
        f'<path d="{step_line(near)}" fill="none" stroke="{pal["hill_near_rim"]}" stroke-width="10" stroke-linejoin="miter" opacity=".75"/>',
    ]
    return "".join(out)


def draw_swing(season, pal):
    out = [
        R(516, 424, 4, 192, "#3b2a1b"),
        R(556, 414, 4, 202, "#3b2a1b"),
        R(516, 424, 2, 192, "#6b4a2f", 'opacity=".8"'),
        R(556, 414, 2, 202, "#6b4a2f", 'opacity=".8"'),
        R(500, 616, 80, 12, "#8a5a2b"),
        R(500, 616, 80, 4, "#b07a3e"),
        R(500, 624, 80, 4, "#5f3a1b"),
        R(512, 418, 12, 10, "#4a3020"),
        R(552, 408, 12, 10, "#4a3020"),
    ]
    return f'<g class="swing">{"".join(out)}</g>'


def draw_swing_snow():
    return (
        '<g class="s-winter swing-snow">'
        + R(500, 612, 80, 5, "#ffffff", 'opacity=".95"')
        + R(516, 418, 4, 8, "#ffffff", 'opacity=".9"')
        + R(556, 408, 4, 8, "#ffffff", 'opacity=".9"')
        + "</g>"
    )


def draw_weather(season, pal):
    if season == "summer":
        out = []
        for i in range(14):
            x = 120 + int(hash01(i, 7, 501) * 70) * 10
            y = 400 + int(hash01(i, 8, 502) * 22) * 10
            out.append(
                f'<circle class="firefly" cx="{x}" cy="{y}" r="{2 + i % 3}" fill="#fff1a8" style="animation-duration:{3 + i % 4}s;animation-delay:-{i * 0.6}s"/>'
            )
        return "".join(out)
    if season == "monsoon":
        out = []
        for i in range(42):
            x = 80 + int(hash01(i, 9, 511) * 80) * 10
            y = 90 + int(hash01(i, 10, 512) * 60) * 10
            length = 20 + (i % 4) * 10
            out.append(
                f'<rect class="rain" x="{x}" y="{y}" width="3" height="{length}" fill="#c8e8f2" opacity=".55" style="animation-duration:{1.1 + (i % 5) * 0.12:.2f}s;animation-delay:-{i * 0.13:.2f}s"/>'
            )
        for i, (x, y) in enumerate([(500, 660), (600, 700), (700, 680), (550, 730), (640, 640)]):
            out.append(
                f'<circle cx="{x}" cy="{y}" r="4" fill="none" stroke="#c8e8f2" stroke-width="2" opacity="0">'
                f'<animate attributeName="r" values="4;28" dur="2.4s" begin="{i * 0.6}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values=".55;0" dur="2.4s" begin="{i * 0.6}s" repeatCount="indefinite"/>'
                f"</circle>"
            )
        return "".join(out)
    if season == "autumn":
        out = []
        colors = ["#d97b2b", "#f2b23e", "#b3541e", "#ffd166"]
        for i in range(22):
            x = 120 + int(hash01(i, 11, 521) * 72) * 10
            y = 120 + int(hash01(i, 12, 522) * 30) * 10
            c = colors[i % len(colors)]
            out.append(
                f'<rect class="leaf" x="{x}" y="{y}" width="10" height="10" fill="{c}" style="animation-duration:{5 + (i % 5):.1f}s;animation-delay:-{i * 0.7:.1f}s"/>'
            )
        return "".join(out)
    if season == "winter":
        out = []
        for i in range(44):
            x = 80 + int(hash01(i, 13, 531) * 80) * 10
            y = 80 + int(hash01(i, 14, 532) * 50) * 10
            r = 2 + (i % 3)
            out.append(
                f'<circle class="snow" cx="{x}" cy="{y}" r="{r}" fill="#ffffff" opacity=".85" style="animation-duration:{6 + (i % 5):.1f}s;animation-delay:-{i * 0.45:.2f}s"/>'
            )
        return "".join(out)
    if season == "spring":
        out = []
        colors = ["#ffd1e3", "#f49ac1", "#ffffff", "#ff9ec4"]
        for i in range(28):
            x = 100 + int(hash01(i, 15, 541) * 74) * 10
            y = 110 + int(hash01(i, 16, 542) * 34) * 10
            c = colors[i % len(colors)]
            out.append(
                f'<rect class="petal" x="{x}" y="{y}" width="8" height="8" fill="{c}" style="animation-duration:{6 + (i % 5):.1f}s;animation-delay:-{i * 0.55:.2f}s"/>'
            )
        return "".join(out)
    return ""


def build_season_layer(season, pal, with_tree=True, with_details=True):
    parts = [
        draw_sky(season, pal),
        draw_sun(season, pal),
        draw_stars(season),
        cloud(170, 110, 1.1, pal["cloud"], 48, -8),
        cloud(520, 95, 0.95, pal["cloud"], 56, -26),
        cloud(370, 195, 0.7, pal["cloud"], 42, -14),
        draw_birds(season, pal),
        draw_hills(season, pal),
        draw_land(season, pal, with_details=with_details),
        draw_pond(season, pal),
    ]
    if with_tree:
        back, over = draw_tree(season, pal)
        parts.append(back)
        parts.append(canopy(season, pal))
        parts.append(over)
        parts.append(draw_dock(season, pal))
    if with_tree and season == "spring":
        details = []
        for i in range(22):
            x = 120 + int(hash01(i, 17, 551) * 44) * 10
            y = 170 + int(hash01(i, 18, 552) * 25) * 10
            details.append(R(x, y, 6, 6, "#fff0f6", 'opacity=".9"'))
        parts.append("".join(details))
    if with_details and season == "autumn":
        details = []
        for i in range(12):
            x = 180 + int(hash01(i, 19, 561) * 34) * 10
            y = 660 + int(hash01(i, 20, 562) * 8) * 10
            if in_pond(x, y):
                continue
            details.append(R(x, y, 10, 6, pal["canopy"][2], 'opacity=".9"'))
        parts.append("".join(details))
    return f'<g class="season s-{season}">{"".join(parts)}</g>'


AMBIENT_CSS = """
    .cloud { animation: cloudDrift 44s ease-in-out infinite alternate; }
    @keyframes cloudDrift { from { transform: translateX(-14px); } to { transform: translateX(22px); } }
    .sun-glow { animation: sunPulse 6s ease-in-out infinite; }
    @keyframes sunPulse { 0%, 100% { opacity: .12; } 50% { opacity: .28; } }
    .water-shimmer { animation: shimmer 7s ease-in-out infinite alternate; }
    @keyframes shimmer { from { transform: translateX(-8px); opacity: .35; } to { transform: translateX(10px); opacity: .7; } }
    .sun-reflect { animation: reflect 5s ease-in-out infinite; }
    @keyframes reflect { 0%, 100% { opacity: .25; } 50% { opacity: .7; } }
    .canopy-sway { animation: canopySway 9s ease-in-out infinite alternate; transform-origin: 330px 430px; }
    @keyframes canopySway { from { transform: translateX(-3px) rotate(-0.35deg); } to { transform: translateX(4px) rotate(0.35deg); } }
    .swing { animation: swingSway 5.2s ease-in-out infinite; transform-origin: 536px 420px; }
    @keyframes swingSway { 0%, 100% { transform: rotate(-3.2deg); } 50% { transform: rotate(3.2deg); } }
    .bird { animation: birdFloat 4.5s ease-in-out infinite alternate; }
    @keyframes birdFloat { from { transform: translateY(0); } to { transform: translateY(-8px); } }
    .star { animation: twinkle 4s ease-in-out infinite; }
    @keyframes twinkle { 0%, 100% { opacity: .25; } 50% { opacity: .9; } }
    .firefly { animation: fireflyFloat 4s ease-in-out infinite; }
    @keyframes fireflyFloat { 0%, 100% { transform: translate(0, 0); opacity: .15; } 50% { transform: translate(8px, -12px); opacity: 1; } }
    .rain { animation: rainfall 1.2s linear infinite; }
    @keyframes rainfall { from { transform: translateY(-90px); } to { transform: translateY(780px); } }
    .snow { animation: snowFall 8s linear infinite; }
    @keyframes snowFall { 0% { transform: translate(0, -80px); } 100% { transform: translate(24px, 800px); } }
    .leaf { animation: leafFall 6s linear infinite; transform-box: fill-box; transform-origin: center; }
    @keyframes leafFall {
      0% { transform: translate(0, -80px) rotate(0deg); opacity: 0; }
      8% { opacity: .95; }
      50% { transform: translate(34px, 380px) rotate(180deg); opacity: .95; }
      100% { transform: translate(-8px, 800px) rotate(360deg); opacity: 0; }
    }
    .petal { animation: petalFall 7s linear infinite; transform-box: fill-box; transform-origin: center; }
    @keyframes petalFall {
      0% { transform: translate(0, -70px) rotate(0deg); opacity: 0; }
      10% { opacity: .95; }
      50% { transform: translate(-26px, 360px) rotate(160deg); opacity: .95; }
      100% { transform: translate(20px, 800px) rotate(320deg); opacity: 0; }
    }
"""


def fmt_pct(value):
    text = f"{value:.3f}".rstrip("0").rstrip(".")
    return text + "%"


def build_season_css(seasons):
    if len(seasons) == 1:
        return f"    .s-{seasons[0]} {{ opacity: 1; }}"
    slot = 100 / len(seasons)
    fade = 100 / (5 * len(seasons))
    out = []
    for i, season in enumerate(seasons):
        if i == 0:
            stops = [(0, 1), (slot - fade, 1), (slot, 0), (100 - fade, 0), (100, 1)]
        else:
            stops = [
                (0, 0),
                (i * slot - fade, 0),
                (i * slot, 1),
                ((i + 1) * slot - fade, 1),
                ((i + 1) * slot, 0),
            ]
            if (i + 1) * slot < 100 - 1e-9:
                stops.append((100, 0))
        keyframe = " ".join(
            f"{fmt_pct(pct)} {{ opacity: {opacity}; }}" for pct, opacity in stops
        )
        name = "season" + season.capitalize()
        out.append(
            f"    .s-{season} {{ animation: {name} {5 * len(seasons)}s linear infinite; }}"
        )
        out.append(f"    @keyframes {name} {{ {keyframe} }}")
    return "\n".join(out)


def build_style(seasons, ambient=True, reduced=True):
    parts = []
    if ambient:
        parts.append(AMBIENT_CSS)
    parts.append(build_season_css(seasons))
    if reduced:
        first = seasons[0]
        others = [s for s in seasons if s != first]
        lines = [
            "    @media (prefers-reduced-motion: reduce) {",
            "      .cloud, .sun-glow, .water-shimmer, .sun-reflect, .canopy-sway, .swing, .bird, .star, .firefly, .rain, .snow, .leaf, .petal { animation: none !important; }",
            "      .season, .season-label, .season-dot, .weather, .swing-snow { animation: none !important; }",
            f"      .s-{first} {{ opacity: 1; }}",
        ]
        if others:
            hidden = ", ".join(f".s-{s}" for s in others)
            lines.append(f"      {hidden} {{ opacity: 0; }}")
        lines += [
            "      .weather { display: none; }",
            "      .swing { transform: rotate(-2deg); }",
            "      .canopy-sway { transform: none; }",
            "    }",
        ]
        parts.append("\n".join(lines))
    return "\n".join(parts)


def human_list(items):
    items = list(items)
    if len(items) == 1:
        return items[0]
    if len(items) == 2:
        return f"{items[0]} and {items[1]}"
    return ", ".join(items[:-1]) + f", and {items[-1]}"


def season_caption(seasons):
    if len(seasons) == 5:
        return "ONE TREE · FIVE SEASONS"
    if len(seasons) == 1:
        return f"ONE TREE · {seasons[0].upper()}"
    return f"ONE TREE · {len(seasons)} SEASONS"


def build_document(body, style, seasons, labels_html, dots_html, polish, caption):
    n = len(seasons)
    if n == 5:
        title = "One tree, five seasons"
        aria = "A large hexagonal pixel-art nature scene with a tree, a pond, a wooden swing, and five seasons that crossfade every five seconds."
        desc = (
            "A hexagonal pixel-art landscape: a big tree on a grassy bank beside a pond, "
            "with a wooden swing hanging over the water. Summer fades into winter, then "
            "monsoon, autumn, and spring, each with its own sky, water, leaves, weather, "
            "and glowing season label."
        )
    elif n == 1:
        title = f"One tree, {seasons[0]}"
        aria = f"A large hexagonal pixel-art nature scene with a tree, a pond, a wooden swing, and a {seasons[0]} palette."
        desc = (
            "A hexagonal pixel-art landscape: a big tree on a grassy bank beside a pond, "
            f"with a wooden swing hanging over the water. This version shows {seasons[0]}."
        )
    else:
        title = f"One tree, {n} seasons"
        aria = f"A large hexagonal pixel-art nature scene with a tree, a pond, a wooden swing, and {n} seasons."
        desc = (
            "A hexagonal pixel-art landscape: a big tree on a grassy bank beside a pond, "
            f"with a wooden swing hanging over the water. This version shows {human_list(seasons)}."
        )

    if polish:
        defs = f"""<defs>
    <clipPath id="hexClip"><path d="{SCENE_CLIP}"/></clipPath>
    <linearGradient id="hexStroke" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#7ee787"/>
      <stop offset=".5" stop-color="#56d4dd"/>
      <stop offset="1" stop-color="#79c0ff"/>
    </linearGradient>
    <radialGradient id="cardGlow" cx=".5" cy=".44" r=".62">
      <stop offset="0" stop-color="#1f5c3a" stop-opacity=".55"/>
      <stop offset=".55" stop-color="#123a24" stop-opacity=".2"/>
      <stop offset="1" stop-color="#07110c" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="vignette" cx=".5" cy=".45" r=".7">
      <stop offset=".45" stop-color="#07110c" stop-opacity="0"/>
      <stop offset="1" stop-color="#07110c" stop-opacity=".55"/>
    </radialGradient>
    <filter id="softGlow" x="-80%" y="-80%" width="260%" height="260%">
      <feGaussianBlur stdDeviation="18"/>
    </filter>
    <filter id="hexGlow" x="-15%" y="-15%" width="130%" height="130%">
      <feGaussianBlur stdDeviation="10"/>
    </filter>
  </defs>"""
        card_glow = '<rect width="960" height="900" rx="26" fill="url(#cardGlow)"/>'
        vignette = '<rect x="40" y="60" width="880" height="740" fill="url(#vignette)" pointer-events="none"/>'
        frame = f"""<path d="{HEX}" fill="none" stroke="#39d353" stroke-width="18" opacity=".22" filter="url(#hexGlow)"/>
  <path d="{HEX}" fill="none" stroke="url(#hexStroke)" stroke-width="7" stroke-linejoin="round"/>
  <path d="{HEX}" fill="none" stroke="#d8ffe0" stroke-width="1.2" opacity=".55"/>"""
        caption_html = (
            f'<text x="480" y="834" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, \'Liberation Mono\', monospace" font-size="12" letter-spacing="5" fill="#5f7f6b">{caption}</text>'
            if caption
            else ""
        )
    else:
        defs = f'<defs><clipPath id="hexClip"><path d="{SCENE_CLIP}"/></clipPath></defs>'
        card_glow = ""
        vignette = ""
        frame = f'<path d="{HEX}" fill="none" stroke="#39d353" stroke-width="7" stroke-linejoin="round"/>'
        caption_html = ""

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="960" height="900" viewBox="0 0 960 900" role="img" aria-label="{aria}">
  <title>{title}</title>
  <desc>{desc}</desc>
  {defs}
  <style>{style}</style>
  <rect width="960" height="900" rx="26" fill="#07110c"/>
  {card_glow}
  <path d="{HEX}" fill="#0a1810"/>
  <g clip-path="url(#hexClip)">
    {body}
    {vignette}
  </g>
  {frame}
  {caption_html}
  {labels_html}
  {dots_html}
</svg>'''


def build_svg(
    preview=None,
    seasons=None,
    with_tree=True,
    with_details=True,
    labels=True,
    ambient=True,
    reduced=True,
    polish=True,
):
    if preview:
        if preview not in PALETTES:
            raise ValueError(f"unknown season: {preview}")
        seasons = [preview]
        labels = True
        reduced = False
        static_dot_seasons = SEASONS
    else:
        seasons = list(seasons or SEASONS)
        if not seasons:
            raise ValueError("at least one season is required")
        for season in seasons:
            if season not in PALETTES:
                raise ValueError(f"unknown season: {season}")
        static_dot_seasons = seasons

    season_layers = [
        build_season_layer(s, PALETTES[s], with_tree=with_tree, with_details=with_details)
        for s in seasons
    ]
    weather_layers = [
        f'<g class="weather s-{s}">{draw_weather(s, PALETTES[s])}</g>' for s in seasons
    ]
    body = "".join(season_layers)
    if with_tree:
        body += draw_swing("summer", PALETTES["summer"])
        if "winter" in seasons:
            body += draw_swing_snow()
    body += "".join(weather_layers)

    if len(seasons) == 1:
        dot_x = {seasons[0]: 480}
    else:
        dot_x = {
            s: 480 + (i - (len(seasons) - 1) / 2) * 24
            for i, s in enumerate(seasons)
        }
    if preview:
        dot_x = {"summer": 432, "winter": 456, "monsoon": 480, "autumn": 504, "spring": 528}

    label_parts = []
    for s in seasons:
        label_parts.append(
            f'<g class="season-label s-{s}"><text x="480" y="866" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, \'Liberation Mono\', monospace" font-size="24" font-weight="700" letter-spacing="7" fill="{PALETTES[s]["label"]}">{s.upper()}</text></g>'
        )
    labels_html = "".join(label_parts) if labels else ""

    dots_html = ""
    if labels:
        static_dots = "".join(
            f'<circle cx="{dot_x[s]:g}" cy="890" r="3" fill="#24402d"/>'
            for s in static_dot_seasons
        )
        active_dots = "".join(
            f'<circle class="season-dot s-{s}" cx="{dot_x[s]:g}" cy="890" r="4" fill="{PALETTES[s]["dot"]}"/>'
            for s in seasons
        )
        dots_html = static_dots + active_dots

    style = build_style(seasons, ambient=ambient, reduced=reduced)
    caption = season_caption(seasons) if polish else ""
    return build_document(body, style, seasons, labels_html, dots_html, polish, caption)


def main():
    import argparse

    root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description="Build the seasonal pixel-art card as an SVG."
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=root / "assets" / "seasonal-tree.svg",
        help="output SVG path (default: assets/seasonal-tree.svg)",
    )
    parser.add_argument(
        "--preview",
        choices=SEASONS,
        help="render a static single-season preview instead of the animated card",
    )
    parser.add_argument(
        "--seasons",
        nargs="+",
        choices=SEASONS,
        help="seasons to include, in order (default: all five)",
    )
    parser.add_argument("--no-tree", action="store_true", help="omit the tree, swing, and dock")
    parser.add_argument("--no-details", action="store_true", help="omit ground details")
    parser.add_argument("--no-labels", action="store_true", help="omit season labels and dots")
    parser.add_argument("--no-ambient", action="store_true", help="omit ambient animations")
    parser.add_argument(
        "--no-reduced-motion",
        action="store_true",
        help="omit the reduced-motion fallback",
    )
    parser.add_argument("--no-polish", action="store_true", help="omit the glow, vignette, and caption")
    args = parser.parse_args()

    svg = build_svg(
        preview=args.preview,
        seasons=args.seasons,
        with_tree=not args.no_tree,
        with_details=not args.no_details,
        labels=not args.no_labels,
        ambient=not args.no_ambient,
        reduced=not args.no_reduced_motion,
        polish=not args.no_polish,
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(svg)
    print(args.out)


if __name__ == "__main__":
    main()
