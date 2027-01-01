#!/usr/bin/env python3
"""Build the painted Fuji lake card: still water, cherry blossom, spring sky."""

import argparse
import colorsys
import math
import re
from pathlib import Path

from art_common import hash01, mix_hex, organic_blob, petal, resample, smooth_path, tapered_limb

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

SEASONS = ("spring", "summer", "autumn", "winter")
SEASON_LABELS = {
    "spring": "spring blossom",
    "summer": "summer green",
    "autumn": "autumn colour",
    "winter": "winter snow",
}


def _hex_to_hsl(hex_color):
    r, g, b = (int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return h * 360, s * 100, l * 100


def _hsl_to_hex(h, s, l):
    r, g, b = colorsys.hls_to_rgb((h % 360) / 360, max(0, min(100, l)) / 100,
                                 max(0, min(100, s)) / 100)
    return "#{:02x}{:02x}{:02x}".format(round(r * 255), round(g * 255), round(b * 255))


def _season_foliage_hex(hex_color, season):
    """Shift a spring blossom colour into the target season's foliage."""
    if season == "spring":
        return hex_color
    h, s, l = _hex_to_hsl(hex_color)
    is_pink = h >= 285 and s >= 24 and l >= 40
    is_green = 65 <= h <= 165 and s >= 6
    if is_pink:
        if season == "summer":
            return _hsl_to_hex(102 + (h - 330) * 0.12, min(64, 30 + s * 0.45), 14 + l * 0.62)
        if season == "autumn":
            hue = 36 if l > 86 else 10 + (h - 330) * 0.50
            return _hsl_to_hex(hue, min(92, 60 + s * 0.38), 10 + l * 0.56)
        return _hsl_to_hex(208, 18 + s * 0.12, 78 + (l - 50) * 0.30)
    if is_green:
        if season == "summer":
            return _hsl_to_hex(h, min(55, s + 12), l * 0.88)
        if season == "autumn":
            return _hsl_to_hex(38 + (h - 90) * 0.08, min(70, s + 34), min(72, l * 1.02))
        return _hsl_to_hex(204, 12, min(90, l + 10))
    return hex_color


def season_foliage(fragment, season):
    if season == "spring":
        return fragment
    return re.sub(r"#[0-9a-fA-F]{6}", lambda m: _season_foliage_hex(m.group(0).lower(), season), fragment)


def namespace_fragment(fragment, prefix):
    ids = set(re.findall(r'id="([^"]+)"', fragment))
    if not ids:
        return fragment
    for ident in sorted(ids, key=len, reverse=True):
        fragment = fragment.replace(f'id="{ident}"', f'id="{prefix}-{ident}"')
        fragment = re.sub(rf"#{re.escape(ident)}(?=[)\"'\s])", f"#{prefix}-{ident}", fragment)
    return fragment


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
        f'<radialGradient id="sun-halo" gradientUnits="userSpaceOnUse" cx="1150" cy="250" r="250">'
        f'<stop offset="0" stop-color="#fff2d2" stop-opacity=".36"/>'
        f'<stop offset=".38" stop-color="#ffe9c6" stop-opacity=".16"/>'
        f'<stop offset="1" stop-color="#ffe9c6" stop-opacity="0"/>'
        f'</radialGradient>'
        f'</defs>'
        f'<rect x="0" y="0" width="{W}" height="{HORIZON}" fill="url(#sky)"/>'
        f'<rect x="0" y="0" width="{W}" height="{HORIZON}" fill="url(#zenith-cool)"/>'
        f'<rect x="0" y="0" width="{W}" height="{HORIZON}" fill="url(#horizon-glow)"/>'
        f'<rect x="880" y="0" width="540" height="520" fill="url(#sun-halo)"/>'
        f'<circle cx="1150" cy="250" r="42" fill="#fff2d8" opacity=".16"/>'
        f'<circle cx="1150" cy="250" r="28" fill="#fff6e3" opacity=".48"/>'
        f'<circle cx="1150" cy="250" r="18" fill="#fffbf1" opacity=".72"/>'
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
    # Soft pockets under the crown make the bank feel billowed, not cut out.
    for i in range(4):
        x = cx + (-82 + i * 49) * scale
        y = cy + (16 + (i % 2) * 7) * scale
        out.append(
            f'<path d="{organic_blob(x, y, (34 + hash01(i, seed, 1204) * 18) * scale, (9 + hash01(i, seed, 1205) * 5) * scale, seed * 37 + i, 11, 0.16, 4)}" '
            f'fill="{shade}" opacity=".22"/>'
        )
    # A few loose puffs fray the silhouette where the light hits the rim.
    wisps = [
        (-168, -12, 34, 14, 0.58, mid), (-124, -46, 28, 14, 0.46, light),
        (156, -18, 30, 13, 0.52, light), (190, 2, 26, 10, 0.42, mid),
        (-58, -68, 32, 13, 0.40, light), (72, -64, 28, 12, 0.38, light),
    ]
    for i, (dx, dy, rx, ry, op, fill) in enumerate(wisps):
        out.append(
            f'<path d="{organic_blob(cx + dx * scale, cy + dy * scale, rx * scale, ry * scale, seed * 43 + i, 9, 0.20, 4)}" '
            f'fill="{fill}" opacity="{op:.2f}"/>'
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
        cloud_bank(1086, 306, 1.10, 4100, "#fff8f3", "#f6d8d9", "#d8aebc", 0.95),
        cloud_bank(344, 236, 0.46, 4200, "#fffdfb", "#f8e6e6", "#e5ccd5", 0.68),
        cloud_bank(1240, 392, 0.38, 4300, "#fffaf6", "#f7e3e3", "#e3c5cf", 0.48),
        cloud_ribbon(820, 386, 520, 14, 1.4, "#fbe4e2", 0.17),
        cloud_ribbon(980, 428, 360, 9, 2.2, "#fff0e9", 0.20),
        cloud_ribbon(70, 118, 360, 10, 0.6, "#f7e6ea", 0.12),
        # Thin high streaks keep the upper sky from reading as a flat wash.
        cloud_ribbon(848, 86, 540, 12, 2.4, "#fdeef1", 0.15),
        cloud_ribbon(468, 300, 280, 8, 1.2, "#eef6fb", 0.12),
        cloud_ribbon(150, 292, 280, 9, 3.4, "#f6ecf3", 0.10),
        cloud_bank(1268, 470, 0.26, 4400, "#fffdfb", "#f9e9e9", "#e8d2d8", 0.42),
        cloud_bank(1370, 190, 0.30, 4500, "#fffdfc", "#f7e7ea", "#e4ccd6", 0.36),
        # High cirrus feathers catch the first warm light.
        cloud_ribbon(240, 150, 420, 3.4, 4.2, "#fff4f5", 0.13),
        cloud_ribbon(660, 110, 360, 2.8, 1.8, "#fdeef1", 0.11),
        cloud_ribbon(1020, 166, 300, 3.0, 2.9, "#fff0f0", 0.10),
        cloud_ribbon(112, 208, 252, 5.4, 0.9, "#fff5f6", 0.12),
        cloud_ribbon(1168, 130, 236, 6.2, 3.1, "#fff4ef", 0.11),
        cloud_ribbon(514, 68, 294, 4.8, 2.0, "#fceef2", 0.10),
        cloud_ribbon(736, 146, 196, 4.0, 3.8, "#fff6f4", 0.09),
    ]
    # Two small flocks cross the open sky above the saddle.
    flocks = [
        (228, 318, [(0, 0), (18, -7), (30, 2), (45, -11), (55, 1), (70, -5)]),
        (844, 302, [(0, 0), (16, -5), (27, 3), (41, -6)]),
    ]
    # A low sun behind the eastern bank gilds the crown of its lobes.
    out.extend([
        f'<path d="M 992 276 Q 1056 232 1128 218 Q 1198 212 1258 244" fill="none" stroke="#fff5df" stroke-width="3.0" stroke-linecap="round" opacity=".36"/>',
        f'<path d="M 1072 238 Q 1120 218 1176 222 Q 1218 226 1252 250" fill="none" stroke="#fffbe9" stroke-width="2.2" stroke-linecap="round" opacity=".32"/>',
        f'<path d="M 1138 214 Q 1180 210 1212 226" fill="none" stroke="#ffeccb" stroke-width="4.2" stroke-linecap="round" opacity=".18"/>',
    ])
    for fi, (fx, fy, shape) in enumerate(flocks):
        for i, (dx, dy) in enumerate(shape):
            s_ = 1.0 - i * 0.04
            x = fx + dx
            y = fy + dy
            out.append(
                f'<path d="M {x - 5 * s_:.1f} {y:.1f} Q {x - 2.2 * s_:.1f} {y - 2.6 * s_:.1f} {x:.1f} {y - 0.4:.1f} '
                f'Q {x + 2.2 * s_:.1f} {y - 2.6 * s_:.1f} {x + 5 * s_:.1f} {y:.1f}" '
                f'fill="none" stroke="#38536b" stroke-width="{0.9 + (fi == 0) * 0.3:.1f}" '
                f'stroke-linecap="round" opacity="{0.44 - i * 0.035:.2f}"/>'
            )
    return "".join(out)


# Fuji's flanks measured from the summit (0) to the waterline (1). The x
# value is the fraction of the base half-width; the y value is the fraction of
# the drop from summit to base. Left and right are kept slightly different so
# the cone reads as a mountain rather than a mirrored triangle.
MOUNTAIN_LEFT = [
    (0.014, 0.000),
    (0.038, 0.012),
    (0.074, 0.056),
    (0.114, 0.114),
    (0.160, 0.184),
    (0.218, 0.262),
    (0.280, 0.340),
    (0.348, 0.414),
    (0.406, 0.462),
    (0.448, 0.486),
    (0.502, 0.520),
    (0.586, 0.578),
    (0.674, 0.640),
    (0.766, 0.704),
    (0.856, 0.770),
    (0.940, 0.844),
    (0.986, 0.928),
    (1.000, 1.000),
]

MOUNTAIN_RIGHT = [
    (0.012, 0.000),
    (0.026, 0.007),
    (0.054, 0.040),
    (0.096, 0.100),
    (0.150, 0.170),
    (0.206, 0.244),
    (0.266, 0.316),
    (0.334, 0.386),
    (0.376, 0.428),
    (0.414, 0.454),
    (0.438, 0.478),
    (0.488, 0.518),
    (0.568, 0.578),
    (0.660, 0.644),
    (0.758, 0.714),
    (0.858, 0.788),
    (0.946, 0.866),
    (0.984, 0.930),
    (1.000, 1.000),
]


def mountain_points():
    base_y = BASE_Y + 14
    drop = base_y - PEAK_Y
    left = [(CX - HALF * xf, PEAK_Y + drop * yf) for xf, yf in reversed(MOUNTAIN_LEFT)]
    right = [(CX + HALF * xf, PEAK_Y + drop * yf) for xf, yf in MOUNTAIN_RIGHT[1:]]
    return left + right


def mountain_path():
    # Close the silhouette with a flat base so the Catmull-Rom curve cannot
    # balloon the foot of the cone into a skirt.
    return (
        smooth_path(mountain_points())
        + f" L {CX + HALF:.2f} {BASE_Y + 14:.2f} L {CX - HALF:.2f} {BASE_Y + 14:.2f} Z"
    )


def _profile_x(profile, y_frac):
    for (x0, y0), (x1, y1) in zip(profile, profile[1:]):
        if y_frac <= y1:
            return x0 + (x1 - x0) * (y_frac - y0) / (y1 - y0)
    return profile[-1][0]


def flank_span(y):
    """Return the western and eastern silhouette x at a given canvas y."""
    y_frac = max(0.0, min(1.0, (y - PEAK_Y) / (BASE_Y + 14 - PEAK_Y)))
    return (
        CX - HALF * _profile_x(MOUNTAIN_LEFT, y_frac),
        CX + HALF * _profile_x(MOUNTAIN_RIGHT, y_frac),
    )


def draw_erosion_system():
    """Meandering meltwater gullies cut to the foot and spill pale scree fans."""
    out = []
    channels = [
        # top_dx, top_y, base_x, base_y, base_half_width, bend, tone_op
        (-136, 492, 248, 644, 13, 20, 0.17),
        (-78, 486, 354, 647, 15, 14, 0.20),
        (-26, 484, 476, 643, 12, 6, 0.18),
        (34, 485, 604, 645, 14, -5, 0.19),
        (86, 488, 744, 643, 12, -11, 0.18),
        (144, 492, 878, 647, 15, -19, 0.20),
        (198, 498, 1002, 636, 11, -18, 0.16),
        (238, 510, 1072, 618, 8, -13, 0.12),
    ]
    us = [0.0, 0.14, 0.29, 0.44, 0.59, 0.74, 0.88, 1.0]
    wprof = [0.12, 0.30, 0.50, 0.68, 0.82, 0.93, 1.0, 1.08]

    def bezier_pt(p0, c1, c2, p3, u):
        a, b, c, d = (1 - u) ** 3, 3 * (1 - u) ** 2 * u, 3 * (1 - u) * u ** 2, u ** 3
        return (a * p0[0] + b * c1[0] + c * c2[0] + d * p3[0],
                a * p0[1] + b * c1[1] + c * c2[1] + d * p3[1])

    for i, (dx, ty, bx, by, hw, bend, op) in enumerate(channels):
        tx = CX + dx
        p0, p3 = (tx, ty), (bx, by)
        c1 = (tx + (bx - tx) * 0.22 + bend * 0.35, ty + (by - ty) * 0.34)
        c2 = (tx + (bx - tx) * 0.76 + bend * 0.72, ty + (by - ty) * 0.73)
        center = [bezier_pt(p0, c1, c2, p3, u) for u in us]
        left = []
        right = []
        for k, (u, wf) in enumerate(zip(us, wprof)):
            px, py = center[k]
            hw_k = hw * wf * (0.86 + hash01(i, k, 3780) * 0.28)
            left.append((px - hw_k, py))
            right.append((px + hw_k * 0.92, py))
        # Dark trench widening gently toward the foot.
        out.append(
            f'<path d="{smooth_path(left + list(reversed(right)), closed=True)}" '
            f'fill="#112a44" opacity="{op:.2f}"/>'
        )
        # A dark core traces where meltwater has cut deepest.
        core = [center[k] for k in (1, 2, 3, 4, 5, 6)]
        out.append(
            f'<path d="{smooth_path(core)}" fill="none" stroke="#0c2239" '
            f'stroke-width="{max(1.2, hw * 0.26):.1f}" stroke-linecap="round" opacity="{op * 0.48:.3f}"/>'
        )
        # Sunlit western wall keeps the cut legible without hatching.
        out.append(
            f'<path d="{smooth_path(left)}" fill="none" stroke="#d3e6f1" '
            f'stroke-width="{1.1 + (i % 3) * 0.25:.2f}" stroke-linecap="round" opacity="{0.17 + (i % 3) * 0.025:.2f}"/>'
        )
        # A secondary split joins the main cut from the upper flank.
        if i in (0, 1, 2, 4, 5, 6):
            side = -1 if i % 2 == 0 else 1
            join = bezier_pt(p0, c1, c2, p3, 0.62)
            start = (tx + side * (8 + hash01(i, 11, 3781) * 13),
                     ty + (by - ty) * 0.16 + hash01(i, 12, 3782) * 14)
            ctrl = (start[0] + side * (4 + hw * 0.35), start[1] + (join[1] - start[1]) * 0.54)
            out.append(
                f'<path d="M {start[0]:.1f} {start[1]:.1f} Q {ctrl[0]:.1f} {ctrl[1]:.1f} '
                f'{join[0] + side * 2.4:.1f} {join[1]:.1f}" fill="none" stroke="#112a44" '
                f'stroke-width="{1.4 + hw * 0.06:.1f}" stroke-linecap="round" opacity="{op * 0.78:.2f}"/>'
            )
            out.append(
                f'<path d="M {start[0] - 1.2:.1f} {start[1] + 1:.1f} Q {ctrl[0] - 1.2:.1f} {ctrl[1]:.1f} '
                f'{join[0] - 1.2:.1f} {join[1]:.1f}" fill="none" stroke="#d3e6f1" '
                f'stroke-width="0.9" stroke-linecap="round" opacity="{op * 0.72:.2f}"/>'
            )
        # Fan-shaped scree aprons settle at the mouths of the larger cuts.
        if hw >= 12:
            apex_y = by - 46
            fan_y = by + 19
            fw = 25 + hw * 1.45
            out.append(
                f'<path d="M {bx:.1f} {apex_y:.1f} '
                f'C {bx - fw * 0.16:.1f} {apex_y + 15:.1f} {bx - fw * 0.55:.1f} {apex_y + 34:.1f} {bx - fw:.1f} {fan_y:.1f} '
                f'Q {bx:.1f} {fan_y + 5:.1f} {bx + fw * 1.04:.1f} {fan_y + 1:.1f} '
                f'C {bx + fw * 0.58:.1f} {apex_y + 31:.1f} {bx + fw * 0.15:.1f} {apex_y + 13:.1f} {bx:.1f} {apex_y:.1f} Z" '
                f'fill="#bcd4e5" opacity="{0.075 + hw * 0.0035:.3f}"/>'
            )
            # Shallow distributary rills and pebbles give each fan grain.
            for k in range(4):
                spread = (k - 1.5) * 0.38
                out.append(
                    f'<path d="M {bx + spread * 3:.1f} {apex_y + 8:.1f} '
                    f'Q {bx + spread * fw * 0.55:.1f} {apex_y + 28:.1f} {bx + spread * fw:.1f} {fan_y - 2:.1f}" '
                    f'fill="none" stroke="#e0edf4" stroke-width="0.8" stroke-linecap="round" opacity=".11"/>'
                )
            for k in range(5):
                px = bx + (hash01(i, k, 3784) - 0.5) * fw * 1.55
                py = fan_y - 6 + hash01(i, k, 3785) * 10
                out.append(
                    f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{1.4 + hash01(i, k, 3786) * 2.2:.1f}" '
                    f'ry="{0.7 + hash01(i, k, 3787) * 0.7:.1f}" fill="#e7f1f7" opacity=".16"/>'
                )
    return "".join(out)


def draw_rock_buttresses():
    """Curved erosion ribs split Fuji's rock face into lit and shadowed walls."""
    out = []
    buttresses = [
        # top_x, top_y, base_x, base_y, half_width, bend, light, shadow
        (484, 490, 236, 640, 24, 17, 0.14, 0.20),
        (532, 484, 326, 646, 28, 13, 0.16, 0.22),
        (582, 479, 438, 645, 24, 8, 0.15, 0.20),
        (638, 477, 584, 644, 21, -2, 0.12, 0.18),
        (696, 482, 748, 645, 25, -9, 0.15, 0.21),
        (754, 489, 892, 643, 28, -15, 0.16, 0.22),
        (802, 498, 1024, 632, 21, -16, 0.13, 0.19),
        (514, 508, 282, 633, 13, 10, 0.09, 0.12),
        (612, 501, 506, 638, 12, 4, 0.08, 0.11),
        (724, 504, 822, 636, 13, -7, 0.09, 0.12),
        (782, 516, 958, 618, 12, -9, 0.08, 0.11),
    ]
    us = [0.0, 0.16, 0.33, 0.50, 0.67, 0.84, 1.0]
    widths = [0.14, 0.36, 0.62, 0.84, 0.96, 1.0, 0.82]
    for i, (tx, ty, bx, by, w, bend, lop, sop) in enumerate(buttresses):
        ridge_mid_x = (tx + bx) * 0.5 + bend
        ridge_mid_y = (ty + by) * 0.5 - 5
        ctrl_x = 2 * ridge_mid_x - (tx + bx) * 0.5
        ctrl_y = 2 * ridge_mid_y - (ty + by) * 0.5
        crest_pts, left, right = [], [], []
        for k, (u, wf) in enumerate(zip(us, widths)):
            px = (1 - u) ** 2 * tx + 2 * (1 - u) * u * ctrl_x + u ** 2 * bx
            py = (1 - u) ** 2 * ty + 2 * (1 - u) * u * ctrl_y + u ** 2 * by
            # Uneven shoulders keep each crest from reading as a straight ray.
            shoulder = 1.0 + 0.16 * math.sin(k * 1.7 + i * 0.9)
            lw = w * wf * shoulder * (0.88 + hash01(i, k, 3760) * 0.24)
            rw = w * wf * shoulder * (0.88 + hash01(i, k, 3761) * 0.24)
            jl = (hash01(i, k, 3762) - 0.5) * 2.0
            jr = (hash01(i, k, 3763) - 0.5) * 2.0
            crest_pts.append((px, py))
            left.append((px - lw, py + jl))
            right.append((px + rw, py + jr))
        lit = smooth_path([(tx, ty)] + list(reversed(left)) + [(bx, by)], closed=True)
        shadow = smooth_path([(tx, ty)] + right + [(bx, by)], closed=True)
        out.append(f'<path d="{lit}" fill="#c5ddec" opacity="{lop:.2f}"/>')
        out.append(f'<path d="{shadow}" fill="#112b47" opacity="{sop:.2f}"/>')
        out.append(
            f'<path d="{smooth_path(crest_pts)}" fill="none" stroke="#e2eff7" '
            f'stroke-width="{1.0 + (i % 4) * 0.22:.2f}" stroke-linecap="round" opacity="{0.17 + (i % 3) * 0.03:.2f}"/>'
        )
        # A short sunlit rib branches off the upper shoulder.
        if i < 7:
            sx, sy = crest_pts[2]
            out.append(
                f'<path d="M {sx:.1f} {sy:.1f} q {-w * 0.52:.1f} {(by - ty) * 0.14:.1f} '
                f'{-w * 0.84:.1f} {(by - ty) * 0.34:.1f}" fill="none" stroke="#d3e6f1" '
                f'stroke-width="1.0" stroke-linecap="round" opacity=".13"/>'
            )
    # Broken cliff ledges step across the upper rock face below the snow.
    for i, (x, y, w, h, lean, op) in enumerate([
        (496, 526, 36, 9, 5, 0.17), (584, 518, 40, 9, 1, 0.16),
        (678, 532, 35, 8, -4, 0.15), (786, 523, 30, 8, -6, 0.14),
        (838, 548, 22, 6, -5, 0.11),
    ]):
        top = [
            (x - w, y + h * 0.46), (x - w * 0.74, y + h * 0.10),
            (x - w * 0.36, y - h * 0.18), (x + w * 0.02, y - h * 0.02),
            (x + w * 0.42, y - h * 0.14), (x + w * 0.78, y + h * 0.22),
            (x + w, y + h * 0.62),
        ]
        bottom = [
            (x + w * 0.64, y + h + lean * 0.18), (x + w * 0.12, y + h * 0.86),
            (x - w * 0.44, y + h * 0.80), (x - w * 0.82, y + h * 0.82),
        ]
        out.append(
            f'<path d="{smooth_path(top + bottom, closed=True)}" fill="#193652" opacity="{op:.2f}"/>'
        )
        out.append(
            f'<path d="{smooth_path(top)}" fill="none" stroke="#cce2ef" '
            f'stroke-width="1.0" stroke-linecap="round" opacity="{op * 0.72:.2f}"/>'
        )
    return "".join(out)


def draw_volcanic_strata():
    """Sagging ash and lava seams wrap the cone and break into eroded segments."""
    out = []

    def sub_quad(p0, pc, p1, u0, u1):
        def pt(u):
            a = (1 - u) * (1 - u)
            b = 2 * (1 - u) * u
            c = u * u
            return (a * p0[0] + b * pc[0] + c * p1[0], a * p0[1] + b * pc[1] + c * p1[1])
        q0, q1 = pt(u0), pt(u1)
        qc = (
            (1 - u0) * (1 - u1) * p0[0] + ((1 - u0) * u1 + u0 * (1 - u1)) * pc[0] + u0 * u1 * p1[0],
            (1 - u0) * (1 - u1) * p0[1] + ((1 - u0) * u1 + u0 * (1 - u1)) * pc[1] + u0 * u1 * p1[1],
        )
        return q0, qc, q1

    for i in range(18):
        t = i / 17
        y_left = 492 + t * 142 + (hash01(i, 51, 3700) - 0.5) * 10
        y_right = y_left + (hash01(i, 52, 3701) - 0.5) * 14 - 6
        sag = 14 + hash01(i, 53, 3702) * 18
        x0, x1 = CX - 450, CX + 450
        p0, p1 = (x0, y_left), (x1, y_right)
        pc = (CX + (hash01(i, 54, 3703) - 0.5) * 64, (y_left + y_right) * 0.5 + sag * 2.0)
        kind = i % 5
        is_ash = kind in (1, 2, 4)
        if kind == 1:
            color = "#c9deed"
        elif kind == 2:
            color = "#a9bfd4"
        elif kind == 4:
            color = "#d8e7f1"
        else:
            color = "#17324f"
        opacity = (0.045 + hash01(i, 55, 3704) * 0.050) if is_ash else (0.055 + hash01(i, 55, 3704) * 0.055)
        width = (1.8 + hash01(i, 56, 3705) * 2.5) if is_ash else (1.0 + hash01(i, 56, 3705) * 1.4)
        # Each seam survives in two or three stretches with eroded gaps.
        cut = 0.03 + hash01(i, 57, 3706) * 0.14
        first_len = 0.24 + hash01(i, 58, 3707) * 0.20
        gap = 0.05 + hash01(i, 59, 3708) * 0.08
        second_len = 0.22 + hash01(i, 60, 3709) * 0.18
        spans = [(cut, cut + first_len),
                 (cut + first_len + gap, min(0.97, cut + first_len + gap + second_len))]
        if i % 4 == 0:
            third = spans[1][1] + 0.06 + hash01(i, 61, 3710) * 0.05
            if third < 0.86:
                spans.append((third, min(0.98, third + 0.07 + hash01(i, 62, 3711) * 0.10)))
        for u0, u1 in spans:
            q0, qc, q1 = sub_quad(p0, pc, p1, u0, u1)
            out.append(
                f'<path d="M {q0[0]:.1f} {q0[1]:.1f} Q {qc[0]:.1f} {qc[1]:.1f} {q1[0]:.1f} {q1[1]:.1f}" '
                f'fill="none" stroke="{color}" stroke-width="{width:.2f}" stroke-linecap="round" opacity="{opacity:.3f}"/>'
            )
            # A faint offset rim gives the thicker ash layers shallow relief.
            if is_ash and width > 2.8:
                off = 1.6 if kind != 2 else -1.2
                s0, sc, s1 = sub_quad(p0, pc, p1, u0 + 0.01, u1 - 0.01)
                out.append(
                    f'<path d="M {s0[0]:.1f} {s0[1] + off:.1f} Q {sc[0]:.1f} {sc[1] + off:.1f} {s1[0]:.1f} {s1[1] + off:.1f}" '
                    f'fill="none" stroke="#15314c" stroke-width="{width * 0.55:.2f}" stroke-linecap="round" opacity="{opacity * 0.34:.3f}"/>'
                )
    # Soft scoria lenses and ash pockets hint at the cone's layered surface.
    lenses = [
        (CX - 284, 560, 32, 3.8, -14, "#c5dcec", 0.09),
        (CX - 186, 592, 36, 3.4, -17, "#17324f", 0.08),
        (CX - 106, 536, 23, 3.2, -9, "#17324f", 0.09),
        (CX + 38, 578, 26, 3.0, -3, "#c5dcec", 0.075),
        (CX + 182, 586, 30, 3.6, 13, "#17324f", 0.09),
        (CX + 250, 548, 24, 3.0, 10, "#c5dcec", 0.075),
        (CX + 312, 574, 26, 3.4, 15, "#c5dcec", 0.075),
    ]
    for i, (x, y, rx, ry, tilt, tone, op) in enumerate(lenses):
        out.append(
            f'<g transform="rotate({tilt} {x} {y})">'
            f'<path d="{organic_blob(x + 1.6, y + 1.2, rx * 1.02, ry * 0.92, 3720 + i, 12, 0.2, 4)}" fill="#122d48" opacity="{op * 0.60:.3f}"/>'
            f'<path d="{organic_blob(x, y, rx, ry, 3720 + i, 12, 0.2, 4)}" fill="{tone}" opacity="{op:.3f}"/>'
            f'<path d="{organic_blob(x - rx * 0.18, y - ry * 0.25, rx * 0.46, ry * 0.36, 3740 + i, 10, 0.18, 4)}" fill="#e8f2f9" opacity="{op * 0.40:.3f}"/>'
            f'</g>'
        )
    return "".join(out)


def draw_flank_grain():
    """Ash streaks and pumice flecks keep the rock face from looking too smooth."""
    out = []
    for i in range(26):
        y0 = 506 + hash01(i, 361, 3790) * 96
        lx, rx = flank_span(y0)
        if rx - lx < 48:
            continue
        x0 = lx + 18 + hash01(i, 362, 3791) * (rx - lx - 36)
        drop = 16 + hash01(i, 363, 3792) * 34
        dx = (hash01(i, 364, 3793) - 0.5) * 18 + (x0 - CX) * 0.06
        light = i % 3 != 0
        out.append(
            f'<path d="M {x0:.1f} {y0:.1f} Q {x0 + dx * 0.45:.1f} {y0 + drop * 0.55:.1f} '
            f'{x0 + dx:.1f} {y0 + drop:.1f}" fill="none" '
            f'stroke="{("#cfe2ef" if light else "#173451")}" '
            f'stroke-width="{0.8 + hash01(i, 365, 3794) * 1.3:.2f}" stroke-linecap="round" '
            f'opacity="{0.055 + hash01(i, 366, 3795) * 0.065:.3f}"/>'
        )
    for i in range(72):
        y = 500 + hash01(i, 371, 3800) * 126
        lx, rx = flank_span(y)
        if rx - lx < 52:
            continue
        x = lx + 14 + hash01(i, 372, 3801) * (rx - lx - 28)
        rx_dot = 0.7 + hash01(i, 373, 3802) * 1.7
        ry_dot = rx_dot * (0.42 + hash01(i, 374, 3803) * 0.30)
        tone = mix_hex("#c7ddea", "#1b3955", hash01(i, 375, 3804))
        out.append(
            f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx_dot:.2f}" ry="{ry_dot:.2f}" '
            f'fill="{tone}" opacity="{0.09 + hash01(i, 376, 3805) * 0.13:.3f}"/>'
        )
    return "".join(out)


def draw_far_ridges():
    """Soft blue foothills behind Fuji give the horizon a second layer."""
    back = [
        (-60, 604), (70, 574), (150, 582), (238, 552), (322, 574),
        (408, 548), (492, 584), (580, 598), (690, 602), (790, 580),
        (890, 558), (982, 574), (1072, 546), (1162, 568), (1250, 552),
        (1346, 580), (1430, 566), (1500, 588),
    ]
    near = [
        (-60, 624), (90, 606), (210, 616), (340, 594), (456, 618),
        (560, 628), (690, 622), (810, 610), (930, 594), (1050, 614),
        (1170, 602), (1288, 614), (1390, 600), (1500, 610),
    ]
    back_path = smooth_path(back) + f' L 1500 {HORIZON + 6} L -60 {HORIZON + 6} Z'
    near_path = smooth_path(near) + f' L 1500 {HORIZON + 8} L -60 {HORIZON + 8} Z'
    out = [
        f'<defs>'
        f'<linearGradient id="ridge-back" gradientUnits="userSpaceOnUse" x1="0" y1="540" x2="0" y2="{HORIZON}">'
        f'<stop offset="0" stop-color="#7f9fba" stop-opacity=".62"/>'
        f'<stop offset=".68" stop-color="#a9c3d4" stop-opacity=".42"/>'
        f'<stop offset="1" stop-color="#c6dbe6" stop-opacity=".30"/>'
        f'</linearGradient>'
        f'<linearGradient id="ridge-near" gradientUnits="userSpaceOnUse" x1="0" y1="590" x2="0" y2="{HORIZON}">'
        f'<stop offset="0" stop-color="#577c9b" stop-opacity=".68"/>'
        f'<stop offset=".72" stop-color="#789bb5" stop-opacity=".48"/>'
        f'<stop offset="1" stop-color="#9ab7ca" stop-opacity=".34"/>'
        f'</linearGradient>'
        f'<linearGradient id="ridge-haze" gradientUnits="userSpaceOnUse" x1="0" y1="{HORIZON - 62}" x2="0" y2="{HORIZON + 4}">'
        f'<stop offset="0" stop-color="#fbe6e2" stop-opacity="0"/>'
        f'<stop offset=".62" stop-color="#f8e2df" stop-opacity=".24"/>'
        f'<stop offset="1" stop-color="#f8e2df" stop-opacity=".52"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<path d="{back_path}" fill="url(#ridge-back)"/>'
        f'<path d="{near_path}" fill="url(#ridge-near)"/>'
    ]
    # A handful of pale ridge spines catch the low light.
    for i, (x, y, length) in enumerate([
        (88, 590, 88), (252, 568, 76), (1034, 572, 92), (1236, 572, 70),
        (134, 610, 70), (328, 604, 86), (1106, 614, 74), (1270, 612, 72),
    ]):
        out.append(
            f'<path d="M {x - length * 0.5:.1f} {y + 7:.1f} Q {x:.1f} {y:.1f} {x + length * 0.5:.1f} {y + 9:.1f}" '
            f'fill="none" stroke="#d9e8f0" stroke-width="{1.0 + i % 3 * 0.35:.2f}" '
            f'stroke-linecap="round" opacity="{0.20 + (i % 4) * 0.04:.2f}"/>'
        )
    out.append(f'<rect x="0" y="{HORIZON - 62}" width="{W}" height="66" fill="url(#ridge-haze)"/>')
    return "".join(out)


def draw_snow_fingers():
    """Glacier tongues spill below the snowline with flow lines and crevasses."""
    edge = snow_edge()
    out = [
        f'<defs>'
        f'<linearGradient id="snow-tongue" gradientUnits="userSpaceOnUse" x1="0" y1="{SNOWLINE - 10}" x2="0" y2="{SNOWLINE + 102}">'
        f'<stop offset="0" stop-color="#fbfdff" stop-opacity=".90"/>'
        f'<stop offset=".42" stop-color="#eef7fd" stop-opacity=".66"/>'
        f'<stop offset=".78" stop-color="#dfeef9" stop-opacity=".34"/>'
        f'<stop offset="1" stop-color="#d5e7f4" stop-opacity="0"/>'
        f'</linearGradient>'
        f'</defs>'
    ]
    tongues = [
        # edge_t, length, root_half_width, drift, opacity
        (0.10, 52, 19, -6, 0.68),
        (0.25, 82, 26, 6, 0.80),
        (0.40, 44, 16, -4, 0.56),
        (0.55, 94, 29, 6, 0.84),
        (0.70, 66, 23, 10, 0.72),
        (0.84, 44, 16, 7, 0.54),
        (0.94, 28, 10, 3, 0.40),
    ]
    steps = [0.0, 0.16, 0.34, 0.52, 0.70, 0.86, 1.0]
    wprof = [0.88, 1.0, 0.88, 0.74, 0.60, 0.42, 0.10]
    for i, (t, length, w, drift, op) in enumerate(tongues):
        bx, by = _edge_at(edge, t)
        ry = by - 2
        center, left, right = [], [], []
        for k, (s, wf) in enumerate(zip(steps, wprof)):
            py = ry + length * s
            wig = math.sin(s * math.pi * 1.5 + i * 1.1) * w * 0.10
            px = bx + drift * (s ** 1.25) + wig
            ww = w * wf * (0.90 + hash01(i, k, 3365) * 0.20)
            center.append((px, py))
            left.append((px - ww, py + math.sin(s * math.pi) * 1.2))
            right.append((px + ww, py + math.sin(s * math.pi) * 1.2))
        out.append(
            f'<path d="{smooth_path(left + list(reversed(right)), closed=True)}" '
            f'fill="url(#snow-tongue)" opacity="{op:.2f}"/>'
        )
        # Soft eastern shade and bright western spine define the ice flow.
        out.append(
            f'<path d="{smooth_path(list(reversed(right)))}" fill="none" stroke="#8fb0ca" '
            f'stroke-width="{0.9 + w * 0.055:.2f}" stroke-linecap="round" opacity="{op * 0.36:.2f}"/>'
        )
        spine = [(px - w * 0.26, py) for px, py in center[1:-1]]
        out.append(
            f'<path d="{smooth_path(spine)}" fill="none" stroke="#ffffff" '
            f'stroke-width="{1.0 + (i % 2) * 0.35:.2f}" stroke-linecap="round" opacity="{op * 0.34:.2f}"/>'
        )
        # A central blue flow channel and curved crevasses give the ice grain.
        inner = [(px + w * 0.12 * math.sin(k * 0.8 + i), py) for k, (px, py) in enumerate(center[2:-1], 2)]
        if len(inner) >= 2:
            out.append(
                f'<path d="{smooth_path(inner)}" fill="none" stroke="#7093b0" '
                f'stroke-width="{0.9 + w * 0.03:.2f}" stroke-linecap="round" opacity="{op * 0.20:.2f}"/>'
            )
        for k in range(4 + (i % 2)):
            s = 0.20 + k * 0.14 + hash01(i, k, 3366) * 0.05
            if s > 0.82:
                continue
            cidx = s * (len(center) - 1)
            c0 = center[int(cidx)]
            c1 = center[min(len(center) - 1, int(cidx) + 1)]
            cx = c0[0] + (c1[0] - c0[0]) * (cidx - int(cidx))
            cy = c0[1] + (c1[1] - c0[1]) * (cidx - int(cidx))
            span = w * (0.40 - s * 0.22) * (0.8 + hash01(i, k, 3367) * 0.4)
            tilt = (hash01(i, k, 3368) - 0.5) * 3.2
            out.append(
                f'<path d="M {cx - span:.1f} {cy + tilt:.1f} Q {cx:.1f} {cy - 2.2:.1f} {cx + span:.1f} {cy - tilt:.1f}" '
                f'fill="none" stroke="#7d9fbb" stroke-width="0.9" stroke-linecap="round" opacity="{op * 0.30:.2f}"/>'
            )
            out.append(
                f'<path d="M {cx - span * 0.76:.1f} {cy + tilt + 1.6:.1f} Q {cx:.1f} {cy - 0.2:.1f} {cx + span * 0.76:.1f} {cy - tilt + 1.6:.1f}" '
                f'fill="none" stroke="#ffffff" stroke-width="0.8" stroke-linecap="round" opacity="{op * 0.28:.2f}"/>'
            )
        # A detached snow patch lingers below the longer tongues.
        if length > 60:
            px = bx + drift * 1.05 + (hash01(i, 71, 3369) - 0.5) * 8
            py = ry + length + 5
            out.append(
                f'<path d="{organic_blob(px, py, w * 0.22, 2.6, 3370 + i, 9, 0.20, 4)}" '
                f'fill="#eef7fd" opacity="{op * 0.34:.2f}"/>'
            )
    return "".join(out)


def draw_meltwater_runoff():
    """Thin wet threads carry meltwater from the snow tongues down the cone."""
    edge = snow_edge()
    runoffs = [
        # edge_t, tongue_length, drop, drift, width, opacity
        (0.25, 82, 74, 10, 1.7, 0.18), (0.40, 44, 52, -6, 1.2, 0.13),
        (0.55, 94, 88, 12, 1.9, 0.20), (0.70, 66, 66, 15, 1.5, 0.16),
        (0.84, 44, 48, 9, 1.2, 0.13), (0.94, 28, 34, 4, 0.9, 0.10),
    ]
    out = []
    for i, (t, tongue, drop, drift, width, op) in enumerate(runoffs):
        bx, by = _edge_at(edge, t)
        sx = bx + drift * 0.85
        sy = by + tongue * 0.72
        ex = sx + drift * 1.15 + (hash01(i, 281, 3390) - 0.5) * 12
        ey = sy + drop + hash01(i, 282, 3391) * 24
        cx = sx + (ex - sx) * 0.35 + (hash01(i, 283, 3392) - 0.5) * 9
        cy = sy + (ey - sy) * 0.55
        out.append(
            f'<path d="M {sx:.1f} {sy:.1f} Q {cx:.1f} {cy:.1f} {ex:.1f} {ey:.1f}" '
            f'fill="none" stroke="#1f3e5a" stroke-width="{width:.2f}" stroke-linecap="round" '
            f'opacity="{op * 0.52:.3f}"/>'
        )
        out.append(
            f'<path d="M {sx - width * 0.8:.1f} {sy + 1:.1f} Q {cx - width * 0.8:.1f} {cy:.1f} '
            f'{ex - width * 0.8:.1f} {ey - 1:.1f}" fill="none" stroke="#d8eaf6" '
            f'stroke-width="{width * 0.42:.2f}" stroke-linecap="round" opacity="{op * 0.78:.3f}"/>'
        )
        # Damp patch where the thin stream soaks into the ash.
        out.append(
            f'<path d="{organic_blob(ex, ey + 3, 6 + width * 2.6, 2.4 + width * 0.6, 3394 + i, 9, 0.18, 4)}" '
            f'fill="#274a66" opacity="{op * 0.48:.3f}"/>'
        )
    return "".join(out)


def _conifer(x, y, h, fill, op):
    """A tiny tiered fir silhouette for the far treeline and foothill spurs."""
    w = h * 0.40
    return (
        f'<path d="M {x:.1f} {y - h:.1f} L {x + w:.1f} {y - h * 0.56:.1f} L {x + w * 0.46:.1f} {y - h * 0.56:.1f} '
        f'L {x + w * 1.24:.1f} {y - h * 0.20:.1f} L {x + w * 0.50:.1f} {y - h * 0.20:.1f} '
        f'L {x + w * 1.45:.1f} {y + 1:.1f} L {x - w * 1.45:.1f} {y + 1:.1f} '
        f'L {x - w * 0.50:.1f} {y - h * 0.20:.1f} L {x - w * 1.24:.1f} {y - h * 0.20:.1f} '
        f'L {x - w * 0.46:.1f} {y - h * 0.56:.1f} L {x - w:.1f} {y - h * 0.56:.1f} Z" '
        f'fill="{fill}" opacity="{op:.2f}"/>'
    )


def _treeline_y(x):
    t = (x - (CX - 430)) / 860
    return 580 + 9 * math.sin(t * math.pi * 3.1 + 0.8) + 4.5 * math.sin(t * math.pi * 8.4 + 0.3)


def draw_forested_foot():
    """Lake-facing lower slopes sink into layered, hazy blue-green forest."""
    pts = []
    for i in range(52):
        x = CX - 436 + i * 872 / 51
        pts.append((x, _treeline_y(x) + (hash01(i, 181, 3860) - 0.5) * 6.5))
    canopy = smooth_path(pts) + f' L {CX + 448} {BASE_Y + 24} L {CX - 448} {BASE_Y + 24} Z'
    out = [
        f'<defs>'
        f'<linearGradient id="fuji-forest" gradientUnits="userSpaceOnUse" x1="0" y1="570" x2="0" y2="{BASE_Y + 20}">'
        f'<stop offset="0" stop-color="#679191" stop-opacity="0"/>'
        f'<stop offset=".15" stop-color="#4d7c7e" stop-opacity=".46"/>'
        f'<stop offset=".46" stop-color="#376876" stop-opacity=".72"/>'
        f'<stop offset=".78" stop-color="#2b5468" stop-opacity=".82"/>'
        f'<stop offset="1" stop-color="#24485e" stop-opacity=".86"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<path d="{canopy}" fill="url(#fuji-forest)"/>',
    ]

    def rank(count, y0, y1, dark, mid, light, alpha, rx_lo, rx_hi, ry_lo, ry_hi, seed):
        for i in range(count):
            frac = (i + 0.5 + (hash01(i, 1, seed) - 0.5) * 0.7) / count
            y = y0 + max(0.0, min(1.0, frac)) * (y1 - y0)
            left, right = flank_span(y)
            lo, hi = left + 10, right - 10
            if hi <= lo:
                continue
            x = lo + hash01(i, 2, seed) * (hi - lo)
            rx = rx_lo + hash01(i, 3, seed) * (rx_hi - rx_lo)
            ry = ry_lo + hash01(i, 4, seed) * (ry_hi - ry_lo)
            tone = mix_hex(dark, mid, hash01(i, 5, seed))
            out.append(
                f'<path d="{organic_blob(x + rx * 0.10, y + ry * 0.42, rx * 0.88, ry * 0.62, seed + 10 + i, 8, 0.20, 4)}" '
                f'fill="#1c3b51" opacity="{alpha * 0.34:.2f}"/>'
            )
            out.append(
                f'<path d="{organic_blob(x, y, rx, ry, seed + 100 + i, 10, 0.22, 5)}" '
                f'fill="{tone}" opacity="{alpha * 0.78:.2f}"/>'
            )
            out.append(
                f'<path d="{organic_blob(x - rx * 0.20, y - ry * 0.30, rx * 0.54, ry * 0.44, seed + 200 + i, 9, 0.20, 4)}" '
                f'fill="{light}" opacity="{alpha * (0.26 + hash01(i, 6, seed) * 0.14):.2f}"/>'
            )

    # Back rank of crowns softens the upper treeline.
    rank(46, 582, 606, "#4c747d", "#58868a", "#8fb0a8", 0.58, 5.5, 10.0, 2.4, 4.4, 3860)
    # A ragged rank of firs picks out the treeline against the bare rock.
    for i in range(48):
        x = CX - 408 + i * 816 / 47 + (hash01(i, 196, 3876) - 0.5) * 11
        if hash01(i, 195, 3875) < 0.10:
            continue
        y = _treeline_y(x) + 2 + hash01(i, 197, 3877) * 3.4
        h = 4.6 + hash01(i, 198, 3878) * 5.4 + (2.2 if i % 7 == 0 else 0)
        tone = mix_hex("#294f60", "#4f7c80", hash01(i, 199, 3879))
        out.append(_conifer(x + 0.9, y, h, "#23485b", 0.28 + hash01(i, 200, 3880) * 0.12))
        out.append(_conifer(x, y, h * 0.94, tone, 0.42 + hash01(i, 200, 3881) * 0.18))
    # Mid slope crowns and scattered interior firs deepen the forest.
    rank(58, 598, 626, "#37626d", "#4a7b7d", "#7ba49b", 0.72, 7.0, 12.5, 3.0, 5.2, 3885)
    for i in range(28):
        y = 598 + hash01(i, 211, 3895) * 34
        left, right = flank_span(y)
        if right - left < 40:
            continue
        x = left + 16 + hash01(i, 212, 3896) * (right - left - 32)
        h = 5.0 + hash01(i, 213, 3897) * 4.2
        tone = mix_hex("#264b5f", "#416f77", hash01(i, 214, 3898))
        out.append(_conifer(x, y, h, tone, 0.36 + hash01(i, 215, 3899) * 0.16))
        out.append(_conifer(x - 0.8, y - 0.6, h * 0.72, "#6b9791", 0.16))
    # Front rank sits darker and denser toward the foot of the cone.
    rank(62, 614, 642, "#284f62", "#3b6c73", "#6a988f", 0.84, 8.5, 14.5, 3.2, 5.6, 3905)
    # A thin veil of valley haze settles over the lowest trunks.
    out.append(
        f'<rect x="{CX - 448}" y="{BASE_Y - 28}" width="{448 * 2}" height="42" '
        f'fill="#f4e1dd" opacity=".10"/>'
    )
    return "".join(out)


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
        f'<stop offset="0" stop-color="#102a45" stop-opacity="0"/>'
        f'<stop offset=".42" stop-color="#112c47" stop-opacity=".06"/>'
        f'<stop offset=".78" stop-color="#122e4a" stop-opacity=".18"/>'
        f'<stop offset="1" stop-color="#0f2841" stop-opacity=".27"/>'
        f'</linearGradient>'
        f'<linearGradient id="fuji-sun" gradientUnits="userSpaceOnUse" x1="{CX - HALF}" y1="0" x2="{CX + 20}" y2="0">'
        f'<stop offset="0" stop-color="#ffe8d9" stop-opacity=".23"/>'
        f'<stop offset=".48" stop-color="#f6dfdc" stop-opacity=".12"/>'
        f'<stop offset="1" stop-color="#ffe9dc" stop-opacity="0"/>'
        f'</linearGradient>'
        f'<linearGradient id="fuji-foot" gradientUnits="userSpaceOnUse" x1="0" y1="{BASE_Y - 132}" x2="0" y2="{BASE_Y + 10}">'
        f'<stop offset="0" stop-color="#f8e1dc" stop-opacity="0"/>'
        f'<stop offset=".64" stop-color="#f8e1dc" stop-opacity=".14"/>'
        f'<stop offset="1" stop-color="#fbe7e0" stop-opacity=".40"/>'
        f'</linearGradient>'
        f'<clipPath id="fuji-clip"><path d="{body}"/></clipPath>'
        f'</defs>'
        f'<path d="{body}" fill="url(#fuji-rock)"/>'
        f'<g clip-path="url(#fuji-clip)">'
        f'<rect x="{CX - 80}" y="{PEAK_Y - 20}" width="{HALF + 120}" height="{BASE_Y - PEAK_Y + 50}" fill="url(#fuji-east)"/>'
        f'<rect x="{CX - HALF}" y="{PEAK_Y - 10}" width="{HALF + 60}" height="{BASE_Y - PEAK_Y + 40}" fill="url(#fuji-sun)"/>',
        # Soft directional planes: warm morning light west, cool shadow east.
        f'<path d="M {CX - 18} {PEAK_Y + 46} Q {CX - 104} {PEAK_Y + 142} {CX - 238} {PEAK_Y + 228} '
        f'Q {CX - 330} {PEAK_Y + 270} {CX - 434} {BASE_Y - 2} L {CX - 388} {BASE_Y - 2} '
        f'Q {CX - 288} {PEAK_Y + 236} {CX - 154} {PEAK_Y + 166} Q {CX - 70} {PEAK_Y + 102} {CX - 18} {PEAK_Y + 46} Z" '
        f'fill="#d3e4f0" opacity=".14"/>',
        f'<path d="M {CX + 18} {PEAK_Y + 44} Q {CX + 112} {PEAK_Y + 146} {CX + 246} {PEAK_Y + 228} '
        f'Q {CX + 338} {PEAK_Y + 272} {CX + 442} {BASE_Y - 2} L {CX + 398} {BASE_Y - 2} '
        f'Q {CX + 304} {PEAK_Y + 246} {CX + 168} {PEAK_Y + 168} Q {CX + 78} {PEAK_Y + 102} {CX + 18} {PEAK_Y + 44} Z" '
        f'fill="#102944" opacity=".16"/>',
        f'<path d="M {CX - 2} {PEAK_Y + 58} Q {CX + 16} {PEAK_Y + 166} {CX + 92} {PEAK_Y + 238} '
        f'Q {CX + 148} {PEAK_Y + 286} {CX + 208} {BASE_Y - 4} L {CX + 78} {BASE_Y - 4} '
        f'Q {CX + 32} {PEAK_Y + 284} {CX - 24} {PEAK_Y + 208} Q {CX - 28} {PEAK_Y + 132} {CX - 2} {PEAK_Y + 58} Z" '
        f'fill="#0d2741" opacity=".10"/>',
        draw_rock_buttresses(),
        draw_volcanic_strata(),
        draw_flank_grain(),
    ] + [
        # Deep erosion ravines fan gently from below the snowline toward the foot.
        f'<path d="M {CX + (i / 3 - 0.5) * 92:.1f} {PEAK_Y + 96 + hash01(i, 41, 3110) * 38:.1f} '
        f'Q {CX + (i / 3 - 0.5) * 260 + (hash01(i, 44, 3113) - 0.5) * 30:.1f} {PEAK_Y + 212:.1f} '
        f'{CX + (i / 3 - 0.5) * 560:.1f} {BASE_Y - 10 - hash01(i, 45, 3114) * 14:.1f}" '
        f'fill="none" stroke="#22415f" stroke-width="{4.6 + hash01(i, 42, 3111) * 3.8:.1f}" '
        f'stroke-linecap="round" opacity="{0.04 + hash01(i, 43, 3112) * 0.035:.3f}"/>'
        for i in range(4)
    ] + [
        # Sun catches one wall of each ravine.
        f'<path d="M {CX + (i / 3 - 0.5) * 92 + 8:.1f} {PEAK_Y + 102 + hash01(i, 41, 3110) * 38:.1f} '
        f'Q {CX + (i / 3 - 0.5) * 260 + 8 + (hash01(i, 44, 3113) - 0.5) * 30:.1f} {PEAK_Y + 216:.1f} '
        f'{CX + (i / 3 - 0.5) * 560 + 9:.1f} {BASE_Y - 14 - hash01(i, 45, 3114) * 14:.1f}" '
        f'fill="none" stroke="#b7d1e3" stroke-width="{1.2 + hash01(i, 46, 3115) * 1.2:.1f}" '
        f'stroke-linecap="round" opacity="{0.045 + hash01(i, 47, 3116) * 0.035:.3f}"/>'
        for i in range(4)
    ] + [
        draw_erosion_system(),
    ] + [
        # Snow fingers drain below the snowline and fade into the rock.
        draw_snow_fingers(),
        draw_meltwater_runoff(),
        # Lingering snowfields soften the lower gullies.
    ] + [
        f'<g transform="rotate({ang} {x} {y})">'
        f'<path d="{organic_blob(x + 3, y + 2, rx, ry, 3130 + i, 12, 0.22, 4)}" fill="#9bb8cf" opacity=".16"/>'
        f'<path d="{organic_blob(x, y, rx, ry, 3130 + i, 12, 0.22, 4)}" fill="#eaf4fb" opacity="{op:.2f}"/>'
        f'<path d="{organic_blob(x - rx * 0.12, y - ry * 0.22, rx * 0.54, ry * 0.42, 3150 + i, 10, 0.2, 4)}" fill="#ffffff" opacity="{op * 0.60:.2f}"/>'
        f'</g>'
        for i, (x, y, rx, ry, ang, op) in enumerate([
            (CX - 178, SNOWLINE + 72, 40, 7.5, -24, 0.24),
            (CX - 94, SNOWLINE + 112, 31, 6.2, -28, 0.18),
            (CX + 142, SNOWLINE + 76, 35, 7.0, 24, 0.22),
            (CX + 82, SNOWLINE + 118, 25, 5.4, 28, 0.16),
        ])
    ] + [
        f'<rect x="{CX - HALF}" y="{BASE_Y - 132}" width="{HALF * 2}" height="152" fill="url(#fuji-foot)"/>',
        draw_forested_foot(),
        f'</g>'
        f'<path d="{body}" fill="none" stroke="#7d9bb9" stroke-width="1.2" opacity=".10"/>'
    ])


def snow_edge():
    """A torn alpine snowline with broad lobes and fine wind-broken grain."""
    edge = []
    lobes = [
        (0.09, 0.052, 6), (0.22, 0.078, 13), (0.38, 0.064, 9),
        (0.53, 0.088, 17), (0.68, 0.076, 13), (0.83, 0.062, 10),
        (0.94, 0.042, 5),
    ]
    for i in range(76):
        t = i / 75
        dip = 0.0
        for c, w, depth in lobes:
            dip += depth * math.exp(-((t - c) / w) ** 2) * (0.90 + 0.18 * math.sin(c * 19.0))
        # Slow swell and a whisper of grain keep the hem natural, not scalloped.
        dip += 1.8 * math.sin(t * 9.0 + 0.5) + 0.8 * math.sin(t * 21.0 + 1.4)
        dip += 0.45 * math.sin(t * 43.0 + 0.9)
        dip += (hash01(i, 5, 3201) - 0.5) * 1.2
        x = CX - SNOW_HALF + 2 * SNOW_HALF * t
        y = SNOWLINE + 7 - 13 * t + dip + (hash01(i, 4, 3200) - 0.5) * 1.5
        edge.append((x, y))
    return edge


def snow_cap_path():
    return (
        smooth_path(snow_edge())
        + f" L {CX + SNOW_HALF:.1f} {PEAK_Y - 40:.1f} L {CX - SNOW_HALF:.1f} {PEAK_Y - 40:.1f} Z"
    )


def snow_gullies(edge):
    """Broad wind channels and their bright rims run down from the summit."""
    out = []
    for i, (t, width, depth, op) in enumerate([
        (0.16, 13, 0.18, 0.07), (0.31, 11, 0.16, 0.06), (0.47, 16, 0.24, 0.08),
        (0.61, 13, 0.20, 0.07), (0.75, 17, 0.26, 0.08), (0.88, 12, 0.19, 0.06),
    ]):
        idx = min(len(edge) - 1, round(t * (len(edge) - 1)))
        bx, by = edge[idx]
        top_y = PEAK_Y + 8 + hash01(i, 71, 3312) * 10
        top_x = CX + (t - 0.5) * 88 + (hash01(i, 72, 3313) - 0.5) * 8
        mid_x = top_x + (bx - top_x) * 0.48
        mid_y = top_y + (by - top_y) * (0.52 + depth * 0.30)
        out.append(
            f'<path d="M {top_x - width * 0.30:.1f} {top_y:.1f} '
            f'Q {mid_x - width * 0.70:.1f} {mid_y:.1f} {bx - width:.1f} {by - 1:.1f} '
            f'L {bx + width * 0.30:.1f} {by - 1:.1f} '
            f'Q {mid_x + width * 0.54:.1f} {mid_y + 12:.1f} {top_x + width * 0.34:.1f} {top_y:.1f} Z" '
            f'fill="#a8c2d8" opacity="{op:.2f}"/>'
        )
        out.append(
            f'<path d="M {top_x + width * 0.34:.1f} {top_y:.1f} '
            f'Q {mid_x + width * 0.54:.1f} {mid_y + 12:.1f} {bx + width * 0.30:.1f} {by - 1:.1f}" '
            f'fill="none" stroke="#ffffff" stroke-width="{1.1 + width * 0.05:.1f}" stroke-linecap="round" opacity=".20"/>'
        )
    return "".join(out)


def snow_rock_ribs(edge):
    """Exposed volcanic ribs and wind cracks break the snowcap's white mass."""
    out = []
    ribs = [
        # top_x, top_y, mid_x, mid_y, bot_x, bot_y, half_width, op
        (CX - 42, 391, CX - 68, 428, CX - 96, 465, 2.2, 0.42),
        (CX - 20, 398, CX - 32, 438, CX - 52, 477, 1.5, 0.35),
        (CX + 28, 389, CX + 45, 422, CX + 73, 461, 2.4, 0.44),
        (CX + 49, 413, CX + 84, 442, CX + 122, 473, 2.3, 0.41),
        (CX + 4, 394, CX + 11, 434, CX + 19, 479, 1.5, 0.35),
        (CX - 53, 421, CX - 80, 450, CX - 112, 475, 1.6, 0.35),
        (CX + 18, 405, CX + 24, 434, CX + 39, 468, 1.1, 0.29),
        (CX - 33, 414, CX - 48, 440, CX - 65, 461, 1.0, 0.27),
    ]
    for i, (tx, ty, mx, my, bx, by, w, op) in enumerate(ribs):
        ctrl_x = 2 * mx - (tx + bx) * 0.5
        ctrl_y = 2 * my - (ty + by) * 0.5
        us = [0.0, 0.2, 0.4, 0.58, 0.78, 1.0]
        prof = [0.10, 0.62, 1.0, 0.86, 0.50, 0.08]

        def curve_pt(u):
            a, b, c = (1 - u) * (1 - u), 2 * (1 - u) * u, u * u
            return a * tx + b * ctrl_x + c * bx, a * ty + b * ctrl_y + c * by

        left, right = [], []
        for k, (u, pw) in enumerate(zip(us, prof)):
            px, py = curve_pt(u)
            lw = w * pw * (0.82 + hash01(i, k, 3355) * 0.30)
            rw = w * pw * (0.82 + hash01(i, k, 3356) * 0.30)
            left.append((px - lw + (hash01(i, k, 3357) - 0.5) * w * 0.20, py))
            right.append((px + rw + (hash01(i, k, 3358) - 0.5) * w * 0.20, py))
        base_tone = mix_hex("#567a98", "#3c5f7f", hash01(i, 71, 3350))
        # A soft cast shadow on the snow gives each rib some height.
        out.append(
            f'<path d="{smooth_path(left + list(reversed(right)), closed=True)}" '
            f'fill="#567a9b" opacity="{op * 0.22:.2f}" transform="translate(2.4 1.6)"/>'
        )
        # A short branch spur exposes a second rock tooth beside the main rib.
        if i < 6:
            sx, sy = curve_pt(0.50)
            side = -1 if i % 2 else 1
            ex = sx + side * (w * 2.3 + 3.2)
            ey = sy + (by - ty) * 0.18
            out.append(
                f'<path d="M {sx:.1f} {sy + 1:.1f} Q {(sx + ex) * 0.5:.1f} {sy + 2:.1f} {ex:.1f} {ey:.1f} '
                f'Q {sx + side * w * 0.6:.1f} {ey + 3:.1f} {sx:.1f} {sy + 7:.1f} Z" '
                f'fill="{base_tone}" opacity="{op * 0.78:.2f}"/>'
            )
        out.append(
            f'<path d="{smooth_path(left + list(reversed(right)), closed=True)}" '
            f'fill="{base_tone}" opacity="{op:.2f}"/>'
        )
        # A narrow sunlit edge and shaded wall give each rib rock volume.
        out.append(
            f'<path d="{smooth_path(left)}" fill="none" stroke="#eaf4fb" '
            f'stroke-width="{1.0 + w * 0.12:.2f}" stroke-linecap="round" opacity="{op * 0.66:.2f}"/>'
        )
        out.append(
            f'<path d="{smooth_path(right)}" fill="none" stroke="#1f3d59" '
            f'stroke-width="{0.75 + w * 0.08:.2f}" stroke-linecap="round" opacity="{op * 0.44:.2f}"/>'
        )
        # One dark fracture down the middle of the larger ribs.
        if i < 5:
            p0 = curve_pt(0.30)
            p1 = curve_pt(0.68)
            out.append(
                f'<path d="M {p0[0] + 0.4:.1f} {p0[1]:.1f} Q {(p0[0] + p1[0]) * 0.5 + 1.2:.1f} '
                f'{(p0[1] + p1[1]) * 0.5:.1f} {p1[0] - 0.2:.1f} {p1[1]:.1f}" '
                f'fill="none" stroke="#31536f" stroke-width="0.8" stroke-linecap="round" opacity="{op * 0.50:.2f}"/>'
            )
    # Wind hollows soften the snow without drawing hard cracks.
    for i, (x0, y0, dx, dy, bend, op) in enumerate([
        (CX - 6, 390, 10, 34, -6, 0.15), (CX + 56, 410, 18, 30, 10, 0.14),
        (CX - 24, 430, 13, 30, 6, 0.13), (CX + 84, 438, 20, 24, 8, 0.12),
        (CX - 76, 438, 14, 22, 5, 0.12), (CX + 112, 431, 15, 20, 6, 0.11),
        (CX - 108, 445, 13, 18, -4, 0.10),
    ]):
        out.append(
            f'<path d="M {x0:.1f} {y0:.1f} Q {x0 + dx * 0.42 + bend:.1f} {y0 + dy * 0.48:.1f} {x0 + dx:.1f} {y0 + dy:.1f}" '
            f'fill="none" stroke="#89abc7" stroke-width="{1.6 + (i % 2) * 0.4:.2f}" stroke-linecap="round" opacity="{op:.2f}"/>'
        )
        out.append(
            f'<path d="M {x0 - 1.8:.1f} {y0 + 2:.1f} Q {x0 + dx * 0.42 + bend - 2:.1f} {y0 + dy * 0.48:.1f} {x0 + dx - 2:.1f} {y0 + dy:.1f}" '
            f'fill="none" stroke="#ffffff" stroke-width="1.0" stroke-linecap="round" opacity="{op * 0.55:.2f}"/>'
        )
    return "".join(out)


def snow_outcrops(edge):
    """Fractured rock ledges and their snow lips break the ragged snowline."""
    out = []
    outcrops = [
        # edge_t, half_width, height, opacity, lean
        (0.07, 22, 7.0, 0.36, -2), (0.21, 25, 9.4, 0.44, 2),
        (0.35, 19, 7.8, 0.40, 1), (0.49, 29, 12.2, 0.48, 3),
        (0.64, 25, 10.8, 0.45, -1), (0.78, 21, 8.8, 0.41, 2),
        (0.92, 15, 5.6, 0.32, -1),
    ]
    for i, (t, w, h, op, lean) in enumerate(outcrops):
        bx, by = _edge_at(edge, t)
        bx += lean * 0.6
        top = [
            (bx - w, by + 9.0), (bx - w * 0.96, by + 3.0),
            (bx - w * 0.72, by - h * 0.35), (bx - w * 0.58, by - h * 0.62),
            (bx - w * 0.34, by - h * 0.90), (bx - w * 0.10, by - h),
            (bx + w * 0.18, by - h * 0.76), (bx + w * 0.44, by - h * 0.60),
            (bx + w * 0.68, by - h * 0.30), (bx + w * 0.90, by + 2.0),
            (bx + w, by + 9.5), (bx, by + 12.0),
        ]
        tone = mix_hex("#385a78", "#50718f", hash01(i, 62, 3321))
        out.append(
            f'<ellipse cx="{bx + 3.0:.1f}" cy="{by + 10.4:.1f}" rx="{w * 0.88:.1f}" ry="2.7" '
            f'fill="#6e8eab" opacity="{op * 0.24:.2f}"/>'
        )
        out.append(
            f'<path d="M {top[0][0]:.1f} {top[0][1]:.1f} '
            + " ".join(f"L {px:.1f} {py:.1f}" for px, py in top[1:])
            + f' Z" fill="{tone}" opacity="{op:.2f}"/>'
        )
        # Sunlit western plane and cool eastern wall.
        out.append(
            f'<path d="M {bx - w * 0.58:.1f} {by - h * 0.62:.1f} L {bx - w * 0.34:.1f} {by - h * 0.90:.1f} '
            f'L {bx - w * 0.10:.1f} {by - h:.1f} L {bx + w * 0.02:.1f} {by - h * 0.66:.1f} '
            f'L {bx - w * 0.10:.1f} {by - h * 0.22:.1f} L {bx - w * 0.48:.1f} {by - h * 0.14:.1f} Z" '
            f'fill="#b4cfe1" opacity="{op * 0.58:.2f}"/>'
        )
        out.append(
            f'<path d="M {bx + w * 0.18:.1f} {by - h * 0.76:.1f} L {bx + w * 0.44:.1f} {by - h * 0.60:.1f} '
            f'L {bx + w * 0.68:.1f} {by - h * 0.30:.1f} L {bx + w * 0.90:.1f} {by + 2.0:.1f} '
            f'L {bx + w * 0.34:.1f} {by + 7.0:.1f} L {bx + w * 0.14:.1f} {by - h * 0.34:.1f} Z" '
            f'fill="#234563" opacity="{op * 0.56:.2f}"/>'
        )
        # One strata seam and a bright snow lip along the crest.
        out.append(
            f'<path d="M {bx - w * 0.50:.1f} {by - h * 0.22:.1f} Q {bx - w * 0.06:.1f} {by - h * 0.34:.1f} '
            f'{bx + w * 0.38:.1f} {by - h * 0.12:.1f}" fill="none" stroke="#1b3b57" '
            f'stroke-width="1.1" stroke-linecap="round" opacity="{op * 0.42:.2f}"/>'
        )
        out.append(
            f'<path d="M {bx - w * 0.52:.1f} {by - h * 0.30:.1f} Q {bx - w * 0.08:.1f} {by - h * 0.42:.1f} '
            f'{bx + w * 0.30:.1f} {by - h * 0.22:.1f}" fill="none" stroke="#e4f0f7" '
            f'stroke-width="0.9" stroke-linecap="round" opacity="{op * 0.48:.2f}"/>'
        )
        out.append(
            f'<path d="M {bx - w * 0.96:.1f} {by + 3.0:.1f} L {bx - w * 0.72:.1f} {by - h * 0.35:.1f} '
            f'L {bx - w * 0.58:.1f} {by - h * 0.62:.1f} L {bx - w * 0.34:.1f} {by - h * 0.90:.1f} '
            f'L {bx - w * 0.10:.1f} {by - h:.1f} L {bx + w * 0.18:.1f} {by - h * 0.76:.1f} '
            f'L {bx + w * 0.44:.1f} {by - h * 0.60:.1f}" '
            f'fill="none" stroke="#f6fbff" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" opacity="{op * 0.82:.2f}"/>'
        )
        out.append(
            f'<path d="M {bx - w * 0.76:.1f} {by + 10.2:.1f} Q {bx:.1f} {by + 13.6:.1f} {bx + w * 0.74:.1f} {by + 9.8:.1f}" '
            f'fill="none" stroke="#173450" stroke-width="2.0" stroke-linecap="round" opacity="{op * 0.32:.2f}"/>'
        )
        # A small broken tooth shoulders the larger ledges.
        if i in (1, 3, 5):
            side = 1 if i % 2 else -1
            ox = bx + side * w * 0.95
            ow = w * 0.34
            oh = h * 0.52
            out.append(
                f'<path d="M {ox - ow:.1f} {by + 8:.1f} L {ox - ow * 0.45:.1f} {by - oh * 0.78:.1f} '
                f'L {ox + ow * 0.12:.1f} {by - oh:.1f} L {ox + ow * 0.66:.1f} {by - oh * 0.44:.1f} '
                f'L {ox + ow:.1f} {by + 8:.1f} Z" fill="{tone}" opacity="{op * 0.90:.2f}"/>'
            )
            out.append(
                f'<path d="M {ox - ow * 0.45:.1f} {by - oh * 0.78:.1f} L {ox + ow * 0.12:.1f} {by - oh:.1f} '
                f'L {ox + ow * 0.30:.1f} {by - oh * 0.30:.1f} L {ox - ow * 0.18:.1f} {by - oh * 0.34:.1f} Z" '
                f'fill="#b4cfe1" opacity="{op * 0.42:.2f}"/>'
            )
    return "".join(out)


def _edge_at(edge, t):
    idx = max(0, min(len(edge) - 1, round(t * (len(edge) - 1))))
    return edge[idx]


def draw_snow_facets(edge, cap_h):
    """Sculpt the cap with sunlit western faces and cool eastern arêtes."""
    tops = [
        (CX - 44, PEAK_Y + 32), (CX - 32, PEAK_Y + 23), (CX - 16, PEAK_Y + 16),
        (CX + 2, PEAK_Y + 15), (CX + 20, PEAK_Y + 20), (CX + 36, PEAK_Y + 28),
        (CX + 50, PEAK_Y + 38), (CX + 59, PEAK_Y + 45),
    ]
    ts = [0.015, 0.17, 0.32, 0.48, 0.64, 0.80, 0.92, 1.0]
    rays = []
    for j, (top, t) in enumerate(zip(tops, ts)):
        bx, by = _edge_at(edge, t)
        mid_x = (top[0] + bx) * 0.5 + (bx - CX) * 0.10 + (hash01(j, 81, 3360) - 0.5) * 8
        mid_y = (top[1] + by) * 0.5 + 4 + hash01(j, 82, 3361) * 4
        rays.append((top, (mid_x, mid_y), (bx, by - 2)))
    out = []
    # Seven slope sectors wrap from the summit rim to the snowline.
    sectors = [
        ("#fff9f1", 0.34, "#fffdf8", 0.34, False),
        ("#fffdfa", 0.24, "#fffdf8", 0.28, False),
        ("#f7fbff", 0.16, "#ffffff", 0.20, False),
        ("#e9f3fb", 0.16, "#b9d3e6", 0.16, False),
        ("#d5e5f2", 0.20, "#7f9fbb", 0.18, True),
        ("#b9d2e6", 0.25, "#6f90ad", 0.22, True),
        ("#9cb9d2", 0.22, "#6385a4", 0.24, True),
    ]
    for j in range(7):
        (t0, c0, b0), (t1, c1, b1) = rays[j], rays[j + 1]
        fill, op, crest, crest_op, shaded = sectors[j]
        out.append(
            f'<path d="M {t0[0]:.1f} {t0[1]:.1f} Q {c0[0]:.1f} {c0[1]:.1f} {b0[0]:.1f} {b0[1]:.1f} '
            f'L {b1[0]:.1f} {b1[1]:.1f} Q {c1[0]:.1f} {c1[1]:.1f} {t1[0]:.1f} {t1[1]:.1f} Z" '
            f'fill="{fill}" opacity="{op:.2f}"/>'
        )
        off = -1.8 if shaded else 1.8
        rim = "#ffffff" if shaded else "#6f91af"
        rim_op = crest_op * 0.75
        out.append(
            f'<path d="M {b0[0] + off:.1f} {b0[1]:.1f} Q {c0[0] + off:.1f} {c0[1]:.1f} {t0[0] + off:.1f} {t0[1]:.1f}" '
            f'fill="none" stroke="{rim}" stroke-width="1.2" stroke-linecap="round" opacity="{rim_op:.2f}"/>'
        )
        out.append(
            f'<path d="M {b0[0]:.1f} {b0[1]:.1f} Q {c0[0]:.1f} {c0[1]:.1f} {t0[0]:.1f} {t0[1]:.1f}" '
            f'fill="none" stroke="{crest}" stroke-width="{1.45 + (j % 2) * 0.35:.2f}" '
            f'stroke-linecap="round" opacity="{crest_op:.2f}"/>'
        )
        # A faint secondary furrow slides down each larger face.
        if j in (1, 2, 4, 5):
            fa = 0.26 + hash01(j, 83, 3362) * 0.12
            fb = 0.78 - hash01(j, 84, 3363) * 0.10
            p0 = ((1 - fa) ** 2 * t0[0] + 2 * (1 - fa) * fa * c0[0] + fa ** 2 * b0[0],
                  (1 - fa) ** 2 * t0[1] + 2 * (1 - fa) * fa * c0[1] + fa ** 2 * b0[1])
            p1 = ((1 - fb) ** 2 * t1[0] + 2 * (1 - fb) * fb * c1[0] + fb ** 2 * b1[0],
                  (1 - fb) ** 2 * t1[1] + 2 * (1 - fb) * fb * c1[1] + fb ** 2 * b1[1])
            mx = (p0[0] + p1[0]) * 0.5 + (5 if j < 3 else -5)
            my = (p0[1] + p1[1]) * 0.5 + 3
            out.append(
                f'<path d="M {p0[0]:.1f} {p0[1]:.1f} Q {mx:.1f} {my:.1f} {p1[0]:.1f} {p1[1]:.1f}" '
                f'fill="none" stroke="{("#ffffff" if j < 4 else "#7999b5")}" '
                f'stroke-width="{1.1 + (j % 2) * 0.3:.2f}" stroke-linecap="round" opacity=".16"/>'
            )
    # A cool shadow closes the eastern edge.
    top, ctrl, bot = rays[-1]
    out.append(
        f'<path d="M {bot[0]:.1f} {bot[1]:.1f} Q {ctrl[0]:.1f} {ctrl[1]:.1f} {top[0]:.1f} {top[1]:.1f}" '
        f'fill="none" stroke="#587c9c" stroke-width="1.7" stroke-linecap="round" opacity=".22"/>'
    )
    return "".join(out)


def draw_summit_crater():
    """A wind-scoured crater bowl, broken rock rim, and snow cornice crown Fuji."""
    return "".join([
        # Wide shallow depression around the summit bowl.
        f'<path d="M {CX - 19:.1f} {PEAK_Y + 8.2:.1f} Q {CX - 13:.1f} {PEAK_Y + 2.2:.1f} {CX - 2:.1f} {PEAK_Y + 1.6:.1f} '
        f'Q {CX + 11:.1f} {PEAK_Y + 1.0:.1f} {CX + 19:.1f} {PEAK_Y + 8.4:.1f} '
        f'Q {CX + 10:.1f} {PEAK_Y + 14.8:.1f} {CX - 2:.1f} {PEAK_Y + 14.0:.1f} '
        f'Q {CX - 13:.1f} {PEAK_Y + 13.6:.1f} {CX - 19:.1f} {PEAK_Y + 8.2:.1f} Z" fill="#9fbbd2" opacity=".30"/>',
        # Deeper crater floor, offset into the shaded eastern half.
        f'<ellipse cx="{CX + 3.2:.1f}" cy="{PEAK_Y + 7.2:.1f}" rx="10.8" ry="2.8" fill="#6484a0" opacity=".38"/>',
        f'<path d="M {CX - 2:.1f} {PEAK_Y + 6.8:.1f} Q {CX + 3:.1f} {PEAK_Y + 4.7:.1f} {CX + 9:.1f} {PEAK_Y + 6.4:.1f} '
        f'Q {CX + 5:.1f} {PEAK_Y + 8.6:.1f} {CX - 2:.1f} {PEAK_Y + 6.8:.1f} Z" fill="#496986" opacity=".36"/>',
        # Sunlit inner west wall catches the light.
        f'<path d="M {CX - 12:.1f} {PEAK_Y + 8.4:.1f} Q {CX - 10:.1f} {PEAK_Y + 5.2:.1f} {CX - 4:.1f} {PEAK_Y + 5.0:.1f} '
        f'Q {CX - 6:.1f} {PEAK_Y + 7.6:.1f} {CX - 8:.1f} {PEAK_Y + 9.8:.1f} Z" fill="#ffffff" opacity=".46"/>',
        # Jagged eastern rim rocks: one larger tooth and a broken companion.
        f'<path d="M {CX + 6.2:.1f} {PEAK_Y + 3.6:.1f} L {CX + 9.8:.1f} {PEAK_Y + 1.2:.1f} '
        f'L {CX + 13.4:.1f} {PEAK_Y + 3.8:.1f} L {CX + 15.2:.1f} {PEAK_Y + 6.6:.1f} '
        f'L {CX + 11.6:.1f} {PEAK_Y + 5.8:.1f} L {CX + 8.8:.1f} {PEAK_Y + 6.6:.1f} Z" fill="#456784" opacity=".52"/>',
        f'<path d="M {CX + 13.6:.1f} {PEAK_Y + 5.8:.1f} L {CX + 16.6:.1f} {PEAK_Y + 5.0:.1f} '
        f'L {CX + 18.0:.1f} {PEAK_Y + 7.8:.1f} L {CX + 15.0:.1f} {PEAK_Y + 8.8:.1f} Z" fill="#567691" opacity=".42"/>',
        f'<path d="M {CX - 13.2:.1f} {PEAK_Y + 7.2:.1f} L {CX - 10.6:.1f} {PEAK_Y + 4.6:.1f} '
        f'L {CX - 8.8:.1f} {PEAK_Y + 6.4:.1f} L {CX - 10.4:.1f} {PEAK_Y + 8.8:.1f} Z" fill="#4e6e8b" opacity=".34"/>',
        # Torn back rim catches the western light.
        f'<path d="M {CX - 15.6:.1f} {PEAK_Y + 7.2:.1f} Q {CX - 10.4:.1f} {PEAK_Y + 2.8:.1f} {CX - 3.2:.1f} {PEAK_Y + 2.0:.1f} '
        f'Q {CX + 3.6:.1f} {PEAK_Y + 1.4:.1f} {CX + 9.2:.1f} {PEAK_Y + 2.8:.1f} '
        f'Q {CX + 13.4:.1f} {PEAK_Y + 4.0:.1f} {CX + 16.2:.1f} {PEAK_Y + 7.0:.1f}" '
        f'fill="none" stroke="#fffaf5" stroke-width="1.9" stroke-linecap="round" opacity=".76"/>',
        # Soft shadow under the lip.
        f'<path d="M {CX - 12.8:.1f} {PEAK_Y + 10.4:.1f} Q {CX - 4:.1f} {PEAK_Y + 7.8:.1f} {CX + 4:.1f} {PEAK_Y + 8.4:.1f} '
        f'Q {CX + 10:.1f} {PEAK_Y + 8.0:.1f} {CX + 16.0:.1f} {PEAK_Y + 10.2:.1f}" '
        f'fill="none" stroke="#7d9eba" stroke-width="1.4" stroke-linecap="round" opacity=".34"/>',
        # A gentle snow cornice curls over the western lip.
        f'<path d="M {CX - 17.8:.1f} {PEAK_Y + 10.6:.1f} Q {CX - 18.6:.1f} {PEAK_Y + 6.0:.1f} {CX - 12.8:.1f} {PEAK_Y + 3.0:.1f} '
        f'Q {CX - 9.2:.1f} {PEAK_Y + 1.8:.1f} {CX - 6.0:.1f} {PEAK_Y + 2.2:.1f} '
        f'Q {CX - 11.0:.1f} {PEAK_Y + 4.0:.1f} {CX - 13.2:.1f} {PEAK_Y + 7.4:.1f} Z" fill="#ffffff" opacity=".52"/>',
        # Wind drifts spill from the crater onto the face below.
        f'<path d="M {CX - 5:.1f} {PEAK_Y + 10.4:.1f} Q {CX - 6.6:.1f} {PEAK_Y + 16.0:.1f} {CX - 9.8:.1f} {PEAK_Y + 21.6:.1f}" '
        f'fill="none" stroke="#6a8dab" stroke-width="1.4" stroke-linecap="round" opacity=".30"/>',
        f'<path d="M {CX + 8.8:.1f} {PEAK_Y + 10.8:.1f} Q {CX + 11.4:.1f} {PEAK_Y + 16.0:.1f} {CX + 14.2:.1f} {PEAK_Y + 20.2:.1f}" '
        f'fill="none" stroke="#6083a1" stroke-width="1.3" stroke-linecap="round" opacity=".27"/>',
        f'<path d="M {CX + 1.6:.1f} {PEAK_Y + 11.2:.1f} Q {CX + 3.0:.1f} {PEAK_Y + 15.4:.1f} {CX + 6.2:.1f} {PEAK_Y + 18.4:.1f}" '
        f'fill="none" stroke="#ffffff" stroke-width="1.1" stroke-linecap="round" opacity=".38"/>',
        f'<path d="M {CX - 19.6:.1f} {PEAK_Y + 11.8:.1f} Q {CX - 22.2:.1f} {PEAK_Y + 15.8:.1f} {CX - 25.6:.1f} {PEAK_Y + 19.2:.1f}" '
        f'fill="none" stroke="#ffffff" stroke-width="1.3" stroke-linecap="round" opacity=".40"/>',
    ])


def draw_snow():
    edge = snow_edge()
    cap = snow_cap_path()
    cap_h = SNOWLINE - PEAK_Y
    return "".join([
        f'<defs>'
        f'<linearGradient id="snow" gradientUnits="userSpaceOnUse" x1="0" y1="{PEAK_Y}" x2="0" y2="{SNOWLINE + 40}">'
        f'<stop offset="0" stop-color="#fffdfa"/>'
        f'<stop offset=".36" stop-color="#fbfdff"/>'
        f'<stop offset=".72" stop-color="#e4eff8"/>'
        f'<stop offset="1" stop-color="#c2d6e8"/>'
        f'</linearGradient>'
        f'<linearGradient id="snow-east" gradientUnits="userSpaceOnUse" x1="{CX - 40}" y1="0" x2="{CX + SNOW_HALF}" y2="0">'
        f'<stop offset="0" stop-color="#7f9eb9" stop-opacity="0"/>'
        f'<stop offset=".46" stop-color="#7f9eb9" stop-opacity=".08"/>'
        f'<stop offset="1" stop-color="#63829e" stop-opacity=".40"/>'
        f'</linearGradient>'
        f'<linearGradient id="snow-west" gradientUnits="userSpaceOnUse" x1="{CX - SNOW_HALF}" y1="0" x2="{CX + 10}" y2="0">'
        f'<stop offset="0" stop-color="#ffe9d8" stop-opacity=".23"/>'
        f'<stop offset=".52" stop-color="#fff2e7" stop-opacity=".10"/>'
        f'<stop offset="1" stop-color="#fff2e7" stop-opacity="0"/>'
        f'</linearGradient>'
        f'<clipPath id="snow-clip"><path d="{cap}"/></clipPath>'
        f'</defs>'
        f'<g clip-path="url(#fuji-clip)">'
        f'<path d="{cap}" fill="url(#snow)"/>'
        f'<g clip-path="url(#snow-clip)">'
        f'<rect x="{CX - 40}" y="{PEAK_Y - 30}" width="{HALF + 80}" height="{cap_h + 80}" fill="url(#snow-east)"/>'
        f'<rect x="{CX - SNOW_HALF}" y="{PEAK_Y - 30}" width="{SNOW_HALF + 30}" height="{cap_h + 80}" fill="url(#snow-west)"/>',
        # Two broad sculpted snow planes: warm lit west and cool shaded east.
        f'<path d="M {CX - 16} {PEAK_Y + 22} Q {CX - 88} {PEAK_Y + 74} {CX - 168} {SNOWLINE - 16} L {CX - 120} {SNOWLINE - 4} L {CX - 52} {SNOWLINE - 10} Q {CX - 34} {PEAK_Y + 88} {CX - 16} {PEAK_Y + 22} Z" fill="#fffaf3" opacity=".25"/>',
        f'<path d="M {CX + 14} {PEAK_Y + 20} Q {CX + 78} {PEAK_Y + 74} {CX + 164} {SNOWLINE - 18} L {CX + 112} {SNOWLINE - 2} L {CX + 46} {SNOWLINE - 8} Q {CX + 30} {PEAK_Y + 84} {CX + 14} {PEAK_Y + 20} Z" fill="#7e9db8" opacity=".16"/>',
        f'<path d="M {CX + 26} {PEAK_Y + 22} Q {CX + 36} {PEAK_Y + 60} {CX + 22} {PEAK_Y + 94} Q {CX + 4} {PEAK_Y + 120} {CX + 10} {SNOWLINE - 14} L {CX - 10} {SNOWLINE - 18} Q {CX - 16} {PEAK_Y + 104} {CX - 2} {PEAK_Y + 76} Q {CX - 4} {PEAK_Y + 48} {CX + 8} {PEAK_Y + 20} Z" fill="#86a5bf" opacity=".08"/>',
        draw_snow_facets(edge, cap_h),
    ] + [
        snow_gullies(edge),
        snow_rock_ribs(edge),
        snow_outcrops(edge),
        f'<path d="M {CX - 144:.1f} {SNOWLINE - 32:.1f} Q {CX - 67:.1f} {SNOWLINE - 13:.1f} {CX + 11:.1f} {SNOWLINE - 27:.1f} Q {CX + 111:.1f} {SNOWLINE - 41:.1f} {CX + 178:.1f} {SNOWLINE - 18:.1f}" fill="none" stroke="#9eb8cf" stroke-width="6" stroke-linecap="round" opacity=".10"/>',
        "".join(
            f'<path d="M {CX + (i / 6 - 0.5) * 260:.1f} {SNOWLINE + 4:.1f} '
            f'q {(hash01(i, 36, 3305) - 0.5) * 16:.1f} {16 + hash01(i, 37, 3306) * 22:.1f} '
            f'{(hash01(i, 38, 3307) - 0.5) * 26:.1f} {40 + hash01(i, 39, 3308) * 30:.1f}" '
            f'fill="none" stroke="#eef7fd" stroke-width="{1.2 + hash01(i, 40, 3309) * 1.6:.1f}" '
            f'stroke-linecap="round" opacity="{0.12 + hash01(i, 41, 3310) * 0.10:.2f}"/>'
            for i in range(7)
        ),
        f'<path d="M {CX + 38:.1f} {SNOWLINE - 48:.1f} Q {CX + 97:.1f} {SNOWLINE - 32:.1f} {CX + 144:.1f} {SNOWLINE - 14:.1f}" fill="none" stroke="#ffffff" stroke-width="3.4" stroke-linecap="round" opacity=".26"/>',
        f'</g>',
        f'<path d="{smooth_path(edge)}" fill="none" stroke="#426586" stroke-width="7" stroke-linecap="round" opacity=".10" transform="translate(0 4)"/>',
        f'<path d="{smooth_path(edge)}" fill="none" stroke="#aac3d8" stroke-width="2.0" stroke-linecap="round" opacity=".28"/>',
        # The summit crater: a broken rim, shaded bowl, and wind cornice.
        draw_summit_crater(),
        f'</g>',
        f'<path d="M {CX - 186:.1f} {SNOWLINE + 6:.1f} Q {CX - 133:.1f} {SNOWLINE - 6:.1f} {CX - 62:.1f} {SNOWLINE - 3:.1f}" fill="none" stroke="#ffe7dc" stroke-width="2.6" stroke-linecap="round" opacity=".30"/>',
    ])


def _cloud_lens(cx, cy, width, thick, seed, lobe=1.0):
    top, bottom = [], []
    for j in range(11):
        t = j / 10
        xx = cx - width * 0.5 + width * t
        env = max(0.0, math.sin(t * math.pi)) ** 0.72
        puff = 0.72 + 0.28 * math.sin(t * math.pi * 2.4 + seed * 1.7) * lobe
        yy = cy + math.sin(t * math.pi * 1.7 + seed) * thick * 0.14
        top.append((xx, yy - thick * env * puff * 0.56))
        bottom.append((xx, yy + thick * env * (0.46 + 0.08 * math.cos(t * math.pi * 3 + seed))))
    return smooth_path(top + list(reversed(bottom)), closed=True)


def draw_fuji_atmosphere():
    """Orographic cloud veils wrap the flanks while a soft banner trails off the peak."""
    out = [f'<g class="fuji-air" aria-hidden="true">']
    # Wind draws a gentle banner cloud eastward from just below the crater rim.
    out.extend([
        f'<path d="M {CX + 13:.1f} {PEAK_Y + 8.5:.1f} Q {CX + 44:.1f} {PEAK_Y - 4:.1f} {CX + 84:.1f} {PEAK_Y - 1:.1f} '
        f'Q {CX + 122:.1f} {PEAK_Y + 1:.1f} {CX + 158:.1f} {PEAK_Y - 7:.1f} '
        f'Q {CX + 122:.1f} {PEAK_Y + 13:.1f} {CX + 82:.1f} {PEAK_Y + 12:.1f} '
        f'Q {CX + 42:.1f} {PEAK_Y + 14:.1f} {CX + 13:.1f} {PEAK_Y + 8.5:.1f} Z" fill="#fff7f2" opacity=".40"/>',
        f'<path d="M {CX + 29:.1f} {PEAK_Y + 13.0:.1f} Q {CX + 66:.1f} {PEAK_Y + 7:.1f} {CX + 104:.1f} {PEAK_Y + 11:.1f} '
        f'Q {CX + 130:.1f} {PEAK_Y + 10:.1f} {CX + 150:.1f} {PEAK_Y + 6:.1f} '
        f'Q {CX + 122:.1f} {PEAK_Y + 16:.1f} {CX + 91:.1f} {PEAK_Y + 15:.1f} '
        f'Q {CX + 57:.1f} {PEAK_Y + 17:.1f} {CX + 29:.1f} {PEAK_Y + 13.0:.1f} Z" fill="#c9d7e4" opacity=".14"/>',
        f'<path d="M {CX + 24:.1f} {PEAK_Y + 9.4:.1f} Q {CX + 62:.1f} {PEAK_Y + 2:.1f} {CX + 100:.1f} {PEAK_Y + 3.6:.1f} '
        f'Q {CX + 122:.1f} {PEAK_Y + 3:.1f} {CX + 140:.1f} {PEAK_Y - 2:.1f}" fill="none" stroke="#fffdf9" '
        f'stroke-width="1.8" stroke-linecap="round" opacity=".26"/>',
    ])
    # Two low veils curl across the flank shoulders and leave the centre clear.
    banks = [
        # cx, cy, width, thickness, seed, opacity, shadow_op
        (380, 562, 230, 22, 1.3, 0.30, 0.12),
        (806, 572, 240, 20, 5.4, 0.26, 0.10),
        (938, 600, 150, 12, 9.4, 0.16, 0.00),
    ]
    for i, (cx, cy, width, thick, seed, op, sop) in enumerate(banks):
        lens = _cloud_lens(cx, cy, width, thick, seed)
        shadow = _cloud_lens(cx + 5, cy + 6.5, width * 0.96, thick * 0.86, seed + 0.6)
        out.append(f'<path d="{shadow}" fill="#8fa9c1" opacity="{sop:.2f}"/>')
        out.append(f'<path d="{lens}" fill="#fff6f1" opacity="{op:.2f}"/>')
        if i < 2:
            out.append(
                f'<path d="M {cx - width * 0.26:.1f} {cy - thick * 0.12:.1f} Q {cx:.1f} {cy - thick * 0.34:.1f} '
                f'{cx + width * 0.26:.1f} {cy - thick * 0.16:.1f}" fill="none" stroke="#fffdfa" '
                f'stroke-width="1.5" stroke-linecap="round" opacity="{op * 0.56:.2f}"/>'
            )
    out.append('</g>')
    return "".join(out)


def draw_foot_spurs():
    """Hazy alluvial spurs overlap Fuji's foot and tie it to the far bank."""
    back = [
        (-40, 648), (34, 638), (102, 630), (172, 614), (240, 607),
        (306, 621), (368, 636), (446, 645), (534, 646), (622, 641),
        (704, 646), (772, 639), (842, 620), (902, 607), (962, 596),
        (1016, 591), (1074, 603), (1130, 619), (1202, 627), (1278, 619),
        (1352, 631), (1422, 638), (1482, 646),
    ]
    back_path = smooth_path(back) + f' L 1482 {HORIZON + 10} L -40 {HORIZON + 10} Z'
    out = [
        f'<defs>'
        f'<linearGradient id="spur-back" gradientUnits="userSpaceOnUse" x1="0" y1="592" x2="0" y2="{HORIZON + 8}">'
        f'<stop offset="0" stop-color="#7594ac" stop-opacity=".64"/>'
        f'<stop offset=".44" stop-color="#4f738d" stop-opacity=".80"/>'
        f'<stop offset="1" stop-color="#2f526c" stop-opacity=".88"/>'
        f'</linearGradient>'
        f'<linearGradient id="spur-near" gradientUnits="userSpaceOnUse" x1="0" y1="614" x2="0" y2="{HORIZON + 8}">'
        f'<stop offset="0" stop-color="#456982" stop-opacity=".82"/>'
        f'<stop offset=".55" stop-color="#355a74" stop-opacity=".90"/>'
        f'<stop offset="1" stop-color="#23465f" stop-opacity=".95"/>'
        f'</linearGradient>'
        f'<linearGradient id="spur-haze" gradientUnits="userSpaceOnUse" x1="0" y1="{HORIZON - 70}" x2="0" y2="{HORIZON + 4}">'
        f'<stop offset="0" stop-color="#f8e4df" stop-opacity="0"/>'
        f'<stop offset=".62" stop-color="#f8e4df" stop-opacity=".14"/>'
        f'<stop offset="1" stop-color="#f8e4df" stop-opacity=".30"/>'
        f'</linearGradient>'
        f'<linearGradient id="spur-light" gradientUnits="userSpaceOnUse" x1="0" y1="596" x2="0" y2="{HORIZON}">'
        f'<stop offset="0" stop-color="#ffe9dc" stop-opacity=".30"/>'
        f'<stop offset="1" stop-color="#ffe9dc" stop-opacity="0"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<path d="{back_path}" fill="url(#spur-back)"/>',
    ]

    def ridge_y(points, x):
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            if x0 <= x <= x1:
                return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
        return points[-1][1]

    # Warm light catches the west-facing shoulders of the back spurs.
    for i, (x0, x1, drop) in enumerate([
        (18, 236, 26), (842, 1014, 28), (1070, 1190, 20), (1270, 1420, 18),
    ]):
        top_pts = [(x, ridge_y(back, x) + 1.0) for x in (
            x0 + (x1 - x0) * k / 6 for k in range(7))]
        bottom_pts = [(x + 8 + k * 2.2, y + drop * (1 - k / 8))
                      for k, (x, y) in enumerate(reversed(top_pts))]
        lit_path = smooth_path(top_pts + bottom_pts, closed=True)
        out.append(f'<path d="{lit_path}" fill="url(#spur-light)" opacity="{0.62 - i * 0.06:.2f}"/>')
    # Soft shaded folds fall away from each ridge crest.
    for i, (x0, x1, drop, op) in enumerate([
        (78, 178, 34, 0.16), (104, 168, 26, 0.12),
        (880, 982, 34, 0.16), (1150, 1264, 26, 0.13),
        (1290, 1396, 22, 0.11), (864, 930, 22, 0.10),
    ]):
        top_pts = [(x, ridge_y(back, x) + 3.0) for x in (
            x0 + (x1 - x0) * k / 5 for k in range(6))]
        bottom_pts = [(x + 12, y + drop) for x, y in reversed(top_pts)]
        out.append(
            f'<path d="{smooth_path(top_pts + bottom_pts, closed=True)}" '
            f'fill="#1e405b" opacity="{op:.2f}"/>'
        )
    # Two nearer spurs shoulder in from the lake sides, leaving the middle open.
    near_specs = [
        [(-44, 652), (18, 642), (92, 634), (154, 623), (216, 627), (282, 640), (354, 650), (440, 654)],
        [(770, 654), (840, 641), (908, 631), (972, 621), (1032, 616), (1090, 623), (1154, 634), (1226, 629), (1296, 638), (1374, 644), (1482, 650)],
    ]
    for i, pts in enumerate(near_specs):
        path = smooth_path(pts) + f' L {pts[-1][0]} {HORIZON + 8} L {pts[0][0]} {HORIZON + 8} Z'
        out.append(f'<path d="{path}" fill="url(#spur-near)"/>')
        # A lit western face and a soft shaded hollow give each spur volume.
        crest = smooth_path(pts)
        out.append(
            f'<path d="{crest}" fill="none" stroke="#c9dfeb" stroke-width="{1.5 - i * 0.15:.2f}" '
            f'stroke-linecap="round" opacity=".32"/>'
        )
        peak_idx = max(range(1, len(pts) - 1), key=lambda k: -pts[k][1])
        px, py = pts[peak_idx]
        out.append(
            f'<path d="M {px:.1f} {py + 2:.1f} Q {px + 20:.1f} {py + 8:.1f} {px + 44:.1f} {py + 22:.1f} '
            f'Q {px + 18:.1f} {py + 15:.1f} {px - 2:.1f} {py + 12:.1f} Z" '
            f'fill="#1b3c56" opacity=".22"/>'
        )
        out.append(
            f'<path d="M {px - 2:.1f} {py + 3:.1f} Q {px - 22:.1f} {py + 10:.1f} {px - 48:.1f} {py + 24:.1f}" '
            f'fill="none" stroke="#e1eef5" stroke-width="1.2" stroke-linecap="round" opacity=".22"/>'
        )
        # Clustered tree clumps mix firs and rounded broadleaf crowns.
        for k in range(22):
            x = pts[0][0] + 8 + hash01(k, i, 3920) * (pts[-1][0] - pts[0][0] - 16)
            y = ridge_y(pts, x) + 1.4 + hash01(k, i, 3921) * 5.0
            h = 4.0 + hash01(k, i, 3922) * 4.6
            tone = mix_hex("#294e65", "#4c7784", hash01(k, i, 3923))
            op = 0.40 + hash01(k, i, 3924) * 0.22
            if k % 4 == 2:
                out.append(
                    f'<path d="{organic_blob(x, y - h * 0.35, h * 0.52, h * 0.38, 3935 + i * 40 + k, 9, 0.2, 4)}" '
                    f'fill="#3f6a78" opacity="{op * 0.86:.2f}"/>'
                )
                out.append(
                    f'<path d="{organic_blob(x - h * 0.12, y - h * 0.50, h * 0.32, h * 0.22, 3945 + i * 40 + k, 8, 0.18, 4)}" '
                    f'fill="#6c9397" opacity="{op * 0.46:.2f}"/>'
                )
            else:
                out.append(_conifer(x, y, h, tone, op))
    # A sparse rank of firs rides the longer back spurs.
    for k in range(26):
        if k % 2 == 0:
            x = 136 + hash01(k, 3, 3930) * 188
        else:
            x = 862 + hash01(k, 4, 3931) * 444
        y = ridge_y(back, x) + 1.4 + hash01(k, 5, 3932) * 3.2
        h = 3.6 + hash01(k, 6, 3933) * 4.0
        tone = mix_hex("#3a6279", "#5f8a95", hash01(k, 7, 3934))
        out.append(_conifer(x, y, h, tone, 0.32 + hash01(k, 8, 3935) * 0.17))
    # Meandering gullies score the faces of the back spurs.
    for i, (x0, y0, x1, y1) in enumerate([
        (164, 620, 202, 640), (272, 618, 300, 640), (60, 628, 88, 642),
        (874, 624, 902, 644), (1002, 600, 1014, 632),
        (1144, 622, 1168, 642), (1288, 624, 1322, 641), (1378, 632, 1408, 644),
    ]):
        out.append(
            f'<path d="M {x0} {y0} Q {(x0 + x1) * 0.5 + 6:.1f} {(y0 + y1) * 0.5 - 2:.1f} {x1} {y1}" '
            f'fill="none" stroke="#284962" stroke-width="{1.6 + i % 2 * 0.5:.2f}" '
            f'stroke-linecap="round" opacity=".17"/>'
        )
        out.append(
            f'<path d="M {x0 - 1.5} {y0 + 1:.1f} Q {(x0 + x1) * 0.5 + 4.5:.1f} {(y0 + y1) * 0.5 - 1:.1f} {x1 - 1.2:.1f} {y1:.1f}" '
            f'fill="none" stroke="#cfe2ec" stroke-width="0.9" stroke-linecap="round" opacity=".15"/>'
        )
    # Low alluvial fans ease the spurs into the valley floor.
    for i, (x, y, w) in enumerate([(212, 640, 58), (944, 634, 64), (1196, 640, 46)]):
        out.append(
            f'<path d="M {x:.1f} {y - 10:.1f} Q {x - w * 0.4:.1f} {y:.1f} {x - w:.1f} {y + 10:.1f} '
            f'L {x + w:.1f} {y + 11:.1f} Q {x + w * 0.38:.1f} {y + 1:.1f} {x:.1f} {y - 10:.1f} Z" '
            f'fill="#c6dbe8" opacity=".10"/>'
        )
    out.append(f'<rect x="0" y="{HORIZON - 70}" width="{W}" height="74" fill="url(#spur-haze)"/>')
    return "".join(out)


def draw_mountain_mist():
    """Low bands of lake mist soften the foot of Fuji and join it to the shore."""
    out = [
        f'<defs>'
        f'<linearGradient id="mist-veil" gradientUnits="userSpaceOnUse" x1="0" y1="{HORIZON - 96}" x2="0" y2="{HORIZON + 2}">'
        f'<stop offset="0" stop-color="#fbe9e4" stop-opacity="0"/>'
        f'<stop offset=".44" stop-color="#f9e6e2" stop-opacity=".17"/>'
        f'<stop offset=".74" stop-color="#f6e3e1" stop-opacity=".13"/>'
        f'<stop offset="1" stop-color="#f6e3e1" stop-opacity="0"/>'
        f'</linearGradient>'
        f'<radialGradient id="mist-pool-a" gradientUnits="userSpaceOnUse" cx="340" cy="610" r="280">'
        f'<stop offset="0" stop-color="#fff3ef" stop-opacity=".24"/>'
        f'<stop offset=".58" stop-color="#f8e6e3" stop-opacity=".08"/>'
        f'<stop offset="1" stop-color="#f8e6e3" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<radialGradient id="mist-pool-b" gradientUnits="userSpaceOnUse" cx="900" cy="602" r="300">'
        f'<stop offset="0" stop-color="#fff4f0" stop-opacity=".20"/>'
        f'<stop offset=".58" stop-color="#f8e7e4" stop-opacity=".06"/>'
        f'<stop offset="1" stop-color="#f8e7e4" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<radialGradient id="mist-pool-c" gradientUnits="userSpaceOnUse" cx="620" cy="624" r="240">'
        f'<stop offset="0" stop-color="#fff1ec" stop-opacity=".15"/>'
        f'<stop offset="1" stop-color="#f8e6e3" stop-opacity="0"/>'
        f'</radialGradient>'
        f'</defs>'
        f'<g class="mountain-mist" aria-hidden="true">'
        f'<rect x="0" y="{HORIZON - 96}" width="{W}" height="98" fill="url(#mist-veil)"/>'
        f'<ellipse cx="340" cy="610" rx="300" ry="42" fill="url(#mist-pool-a)"/>'
        f'<ellipse cx="900" cy="602" rx="320" ry="46" fill="url(#mist-pool-b)"/>'
        f'<ellipse cx="620" cy="624" rx="260" ry="26" fill="url(#mist-pool-c)"/>'
    ]
    # Layered ribbons drift across the lower flanks, each with a cool underside.
    ribbons = [
        (92, 618, 430, 18, 0.17, 0), (528, 622, 470, 16, 0.14, 1),
        (986, 612, 350, 15, 0.13, 0), (168, 634, 300, 11, 0.12, 1),
        (760, 636, 290, 10, 0.10, 0),
    ]
    for i, (x, y, width, thick, op, flip) in enumerate(ribbons):
        top, bottom = [], []
        for j in range(9):
            t = j / 8
            # Tapered, undulating veil: thin at both tips, fuller off-centre.
            env = math.sin(t * math.pi) ** 0.85
            xx = x + width * t + math.sin(t * 5.1 + i * 1.1) * 5.0
            yy = y + math.sin(t * math.pi * 2 + i * 1.3) * thick * 0.22 - (t - 0.38) * thick * 0.30
            top.append((xx, yy - thick * env * (0.72 + 0.28 * math.sin(t * 7.0 + i))))
            bottom.append((xx + 3.0, yy + thick * env * (0.42 + 0.16 * math.cos(t * 6.0 + i))))
        path = smooth_path(top + list(reversed(bottom)), closed=True)
        out.append(f'<path d="{path}" fill="#fff4ef" opacity="{op:.2f}"/>')
        # Soft shaded lower lip and a bright top filament.
        out.append(
            f'<path d="{smooth_path(bottom)}" fill="none" stroke="#b9cedd" '
            f'stroke-width="{1.0 + (i % 2) * 0.35:.2f}" stroke-linecap="round" opacity="{op * 0.66:.2f}"/>'
        )
        out.append(
            f'<path d="{smooth_path([(px, py + 2.2) for px, py in top])}" fill="none" stroke="#fffdfa" '
            f'stroke-width="1.1" stroke-linecap="round" opacity="{op * 0.88:.2f}"/>'
        )
    # Thin curling tendrils lift off the main banks.
    for i, (x, y, dx, dy, bend, op) in enumerate([
        (368, 602, 96, -12, 12, 0.17), (714, 604, 84, -9, -10, 0.14),
        (1128, 598, 74, -10, 8, 0.12), (264, 590, 58, -8, -6, 0.11),
    ]):
        out.append(
            f'<path d="M {x} {y} Q {x + dx * 0.46:.1f} {y + dy * 0.30 + bend:.1f} {x + dx:.1f} {y + dy:.1f}" '
            f'fill="none" stroke="#fff7f2" stroke-width="{1.8 + (i % 2) * 0.6:.2f}" '
            f'stroke-linecap="round" opacity="{op:.2f}"/>'
        )
    out.append(
        f'<path d="M 620 612 Q 735 605 850 612 T 1080 609" fill="none" stroke="#fff8f3" '
        f'stroke-width="1.6" stroke-linecap="round" opacity=".14"/>'
    )
    out.append('</g>')
    return "".join(out)


def _grove_tree(x, base, h, spread, seed, palette, opacity=1.0, flowers=0):
    """A small flowering tree: curved trunk, branches, and a layered crown."""
    shadow, mid, light, pale = palette
    lean = (hash01(seed, 1, 3441) - 0.5) * spread * 0.34
    top = base - h
    trunk_top = top + h * 0.30
    out = [
        f'<path d="M {x:.1f} {base:.1f} Q {x + lean * 0.35:.1f} {base - h * 0.50:.1f} {x + lean:.1f} {trunk_top:.1f}" '
        f'fill="none" stroke="#393037" stroke-width="{max(1.1, min(3.0, h * 0.070)):.2f}" stroke-linecap="round" opacity="{0.80 * opacity:.2f}"/>'
    ]
    left_x, left_y = x + lean * 0.35 - spread * 0.48, top + h * 0.45
    right_x, right_y = x + lean * 0.55 + spread * 0.50, top + h * 0.42
    out.append(
        f'<path d="M {x + lean * 0.45:.1f} {base - h * 0.56:.1f} Q {(x + left_x) * 0.5:.1f} {left_y - h * 0.08:.1f} {left_x:.1f} {left_y:.1f} '
        f'M {x + lean * 0.58:.1f} {base - h * 0.64:.1f} Q {(x + right_x) * 0.5:.1f} {right_y - h * 0.10:.1f} {right_x:.1f} {right_y:.1f}" '
        f'fill="none" stroke="#393037" stroke-width="{max(0.7, min(1.5, h * 0.036)):.2f}" stroke-linecap="round" opacity="{0.66 * opacity:.2f}"/>'
    )
    clusters = [
        (left_x, left_y, spread * 0.46, h * 0.21),
        (right_x, right_y, spread * 0.47, h * 0.21),
        (x + lean * 0.80 + (hash01(seed, 2, 3441) - 0.5) * spread * 0.10,
         top + h * 0.29, spread * 0.66, h * 0.26),
    ]
    for j, (cx, cy, rx, ry) in enumerate(clusters):
        out.append(
            f'<path d="{organic_blob(cx + rx * 0.12, cy + ry * 0.32, rx * 0.86, ry * 0.72, 3720 + seed * 11 + j, 10, 0.18, 4)}" '
            f'fill="{shadow}" opacity="{0.44 * opacity:.2f}"/>'
        )
        out.append(
            f'<path d="{organic_blob(cx, cy, rx, ry, 3600 + seed * 11 + j, 12, 0.19, 5)}" '
            f'fill="{mid}" opacity="{0.92 * opacity:.2f}"/>'
        )
        out.append(
            f'<path d="{organic_blob(cx - rx * 0.23, cy - ry * 0.29, rx * 0.57, ry * 0.47, 3650 + seed * 11 + j, 10, 0.16, 4)}" '
            f'fill="{light}" opacity="{0.68 * opacity:.2f}"/>'
        )
        if j == 2:
            out.append(
                f'<path d="{organic_blob(cx - rx * 0.04, cy - ry * 0.48, rx * 0.34, ry * 0.28, 3690 + seed, 9, 0.16, 4)}" '
                f'fill="{pale}" opacity="{0.50 * opacity:.2f}"/>'
            )
    # A few fresh green shoots and open flower dots break up the blossom.
    if seed % 3 == 0:
        lx = x + lean * 0.4 + (hash01(seed, 5, 3442) - 0.5) * spread
        ly = top + h * (0.46 + hash01(seed, 6, 3443) * 0.18)
        out.append(
            f'<path d="{organic_blob(lx, ly, spread * 0.22, h * 0.10, 3740 + seed, 9, 0.2, 4)}" '
            f'fill="{mix_hex("#6f8a63", "#a2b486", hash01(seed, 7, 3444))}" opacity="{0.52 * opacity:.2f}"/>'
        )
    for k in range(flowers):
        fx = x + lean * 0.6 + (hash01(seed, k, 3445) - 0.5) * spread * 1.16
        fy = top + h * (0.24 + hash01(seed, k, 3446) * 0.46)
        out.append(
            f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="{0.7 + hash01(seed, k, 3447) * 0.7:.2f}" '
            f'fill="{mix_hex("#fff2f6", "#f7c5d7", hash01(seed, k, 3448))}" opacity="{0.58 * opacity:.2f}"/>'
        )
    return "".join(out)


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
        f'<linearGradient id="shore-haze" gradientUnits="userSpaceOnUse" x1="0" y1="{water - 52}" x2="0" y2="{water + 14}">'
        f'<stop offset="0" stop-color="#f7dfdc" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="#f7dfdc" stop-opacity=".30"/>'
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
    # Rounded crowns textured into the blue forest soften its silhouette.
    for i in range(48):
        x = -12 + i * 31 + (hash01(i, 61, 3402) - 0.5) * 18
        y = water - 15 - hash01(i, 62, 3403) * 14
        rx = 7 + hash01(i, 63, 3404) * 9
        ry = 3.6 + hash01(i, 64, 3405) * 4.4
        tone = mix_hex("#35556e", "#7393a7", hash01(i, 65, 3406))
        out.append(
            f'<path d="{organic_blob(x, y, rx, ry, 3420 + i, 10, 0.20, 5)}" fill="{tone}" opacity="{0.32 + hash01(i, 66, 3407) * 0.22:.2f}"/>'
        )
    # A distant row of muted cherries builds the back of the grove.
    muted = ("#c4839b", "#e3a5ba", "#f3cfdb", "#f9e1e9")
    fresh = ("#c17f98", "#e5a6bb", "#f5d2dc", "#fbe4eb")
    for i in range(25):
        x = -16 + i * 60 + (hash01(i, 71, 3430) - 0.5) * 26
        h = 17 + hash01(i, 72, 3431) * 13
        spread = h * (0.82 + hash01(i, 73, 3432) * 0.20)
        out.append(
            _grove_tree(x, water - 3, h, spread, 100 + i,
                        muted if i % 2 else fresh, opacity=0.72, flowers=0)
        )
    # The front row carries the blossom with varied height and trunk lean.
    palettes = [
        ("#c47994", "#eaa5bc", "#f6cddb", "#fbe4ec"),
        ("#cb809a", "#efafc4", "#f9d6e2", "#fdeaf0"),
        ("#c87b96", "#e89eb7", "#f5c7d7", "#fae0e9"),
        ("#cf839d", "#f0b1c7", "#f9d4e0", "#fce7ee"),
    ]
    for i in range(30):
        x = -10 + i * 50 + (hash01(i, 81, 3433) - 0.5) * 24
        east = max(0.0, min(1.0, (x - 980) / 110))
        h = 18 + hash01(i, 82, 3434) * 11 + east * (7 + hash01(i, 83, 3435) * 8)
        h += 4 * math.exp(-((x - 1190) / 110) ** 2) * hash01(i, 84, 3436)
        spread = h * (0.86 + hash01(i, 85, 3437) * 0.22)
        base = water - 1 - hash01(i, 86, 3438) * 2
        out.append(
            _grove_tree(x, base, h, spread, 200 + i,
                        palettes[i % len(palettes)], opacity=0.98,
                        flowers=3 + i % 3)
        )
    # Haze softens the grove along the far bank.
    out.append(f'<rect x="0" y="{water - 40}" width="{W}" height="60" fill="url(#shore-haze)"/>')
    # Low shrubs and small trees soften the waterline.
    for i in range(16):
        x = 214 + i * 51 + (hash01(i, 91, 3475) - 0.5) * 16
        y = water - 9 + hash01(i, 92, 3476) * 4
        r = 4 + hash01(i, 93, 3477) * 4
        if i % 3 == 0:
            tone = "#eab3c4"
        else:
            tone = mix_hex("#5f7d59", "#93a77d", hash01(i, 94, 3478))
        out.append(f'<path d="{organic_blob(x, y - r * 0.6, r, r * 0.8, 3480 + i, 9, 0.2, 4)}" fill="{tone}" opacity=".85"/>')
    # Fallen petals collect along the waterline.
    for i in range(34):
        x = 170 + hash01(i, 101, 3492) * 890
        out.append(
            f'<path d="M {x:.1f} {water - 0.5 + hash01(i, 102, 3493) * 2.4:.1f} h {1.2 + hash01(i, 103, 3494) * 2.6:.1f}" '
            f'stroke="{mix_hex("#f7cede", "#fff0f5", hash01(i, 104, 3495))}" stroke-width="{0.8 + hash01(i, 105, 3496) * 0.7:.1f}" '
            f'stroke-linecap="round" opacity="{0.38 + hash01(i, 106, 3497) * 0.30:.2f}"/>'
        )
    for i in range(18):
        x = 220 + hash01(i, 111, 3498) * 800
        out.append(
            f'<path d="M {x:.1f} {water + 2 + hash01(i, 112, 3499) * 7:.1f} h {1.6 + hash01(i, 113, 3500) * 3.4:.1f}" '
            f'stroke="#efb9cb" stroke-width="{0.7 + hash01(i, 114, 3501) * 0.6:.1f}" stroke-linecap="round" '
            f'opacity="{0.12 + hash01(i, 115, 3502) * 0.10:.2f}"/>'
        )
    # Water-rounded stones and low sedge break up the grove's waterline.
    for i in range(24):
        x = 22 + hash01(i, 121, 3504) * (W - 44)
        y = water + 0.4 + hash01(i, 122, 3505) * 3.4
        rx = 1.6 + hash01(i, 123, 3506) * 3.4
        ry = rx * (0.34 + hash01(i, 124, 3507) * 0.24)
        tone = mix_hex("#5b7474", "#a6b4a9", hash01(i, 125, 3508))
        out.append(
            f'<path d="{organic_blob(x, y, rx, ry, 3510 + i, 9, 0.18, 4)}" '
            f'fill="{tone}" opacity="{0.46 + hash01(i, 126, 3509) * 0.30:.2f}"/>'
        )
    for i, (bx, height) in enumerate([
        (128, 7), (286, 9), (418, 6), (522, 8), (688, 7), (814, 10),
        (944, 7), (1066, 9), (1182, 8), (1306, 10), (1394, 7),
    ]):
        for j in range(4):
            lean = (j - 1.5) * 2.3 + (hash01(i, j, 3520) - 0.5) * 2.0
            h = height * (0.62 + hash01(i, j, 3521) * 0.55)
            tone = mix_hex("#4d6948", "#8ca271", hash01(i, j, 3522))
            out.append(
                f'<path d="M {bx + (j - 1.5) * 1.1:.1f} {water - 0.5:.1f} '
                f'Q {bx + lean * 0.35:.1f} {water - h * 0.55:.1f} {bx + lean:.1f} {water - h:.1f}" '
                f'fill="none" stroke="{tone}" stroke-width="{0.65 + hash01(i, j, 3523) * 0.40:.2f}" '
                f'stroke-linecap="round" opacity=".72"/>'
            )
    # A thin bright rim where the grove meets the lake.
    out.append(f'<path d="M 200 {water - 2} Q 430 {water - 5} 620 {water - 3} T 1040 {water - 2}" fill="none" stroke="#dfe9ec" stroke-width="1.1" opacity=".55"/>')
    return "".join(out)


def draw_lake():
    out = [
        f'<defs>'
        f'<linearGradient id="water" gradientUnits="userSpaceOnUse" x1="0" y1="{HORIZON}" x2="0" y2="{H}">'
        f'<stop offset="0" stop-color="#c6dde8"/>'
        f'<stop offset=".06" stop-color="#a6c7db"/>'
        f'<stop offset=".18" stop-color="#7aa8c5"/>'
        f'<stop offset=".38" stop-color="#588cb1"/>'
        f'<stop offset=".62" stop-color="#3e7199"/>'
        f'<stop offset=".82" stop-color="#2d5b82"/>'
        f'<stop offset="1" stop-color="#1e4365"/>'
        f'</linearGradient>'
        f'<linearGradient id="water-warm" gradientUnits="userSpaceOnUse" x1="0" y1="{HORIZON}" x2="0" y2="{HORIZON + 170}">'
        f'<stop offset="0" stop-color="#f8d2d0" stop-opacity=".46"/>'
        f'<stop offset=".40" stop-color="#ecc3cb" stop-opacity=".20"/>'
        f'<stop offset="1" stop-color="#e8bfca" stop-opacity="0"/>'
        f'</linearGradient>'
        f'<linearGradient id="water-sky" gradientUnits="userSpaceOnUse" x1="0" y1="{HORIZON}" x2="0" y2="{HORIZON + 96}">'
        f'<stop offset="0" stop-color="#e7f2f7" stop-opacity=".34"/>'
        f'<stop offset=".55" stop-color="#d5e7f1" stop-opacity=".12"/>'
        f'<stop offset="1" stop-color="#d5e7f1" stop-opacity="0"/>'
        f'</linearGradient>'
        f'<linearGradient id="water-east" gradientUnits="userSpaceOnUse" x1="760" y1="0" x2="1440" y2="0">'
        f'<stop offset="0" stop-color="#ffe9da" stop-opacity="0"/>'
        f'<stop offset=".62" stop-color="#ffe6d8" stop-opacity=".055"/>'
        f'<stop offset="1" stop-color="#ffe0d2" stop-opacity=".10"/>'
        f'</linearGradient>'
        f'<linearGradient id="water-west" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="700" y2="0">'
        f'<stop offset="0" stop-color="#103655" stop-opacity=".17"/>'
        f'<stop offset=".55" stop-color="#123a5b" stop-opacity=".07"/>'
        f'<stop offset="1" stop-color="#123a5b" stop-opacity="0"/>'
        f'</linearGradient>'
        f'<linearGradient id="water-foot" gradientUnits="userSpaceOnUse" x1="0" y1="{H - 230}" x2="0" y2="{H}">'
        f'<stop offset="0" stop-color="#123354" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="#0f2c4a" stop-opacity=".40"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<rect x="0" y="{HORIZON}" width="{W}" height="{H - HORIZON}" fill="url(#water)"/>'
        f'<rect x="0" y="{HORIZON}" width="{W}" height="170" fill="url(#water-warm)"/>'
        f'<rect x="0" y="{HORIZON}" width="{W}" height="98" fill="url(#water-sky)"/>'
        f'<rect x="760" y="{HORIZON}" width="680" height="{H - HORIZON}" fill="url(#water-east)"/>'
        f'<rect x="0" y="{HORIZON}" width="700" height="{H - HORIZON}" fill="url(#water-west)"/>'
        f'<rect x="0" y="{H - 230}" width="{W}" height="230" fill="url(#water-foot)"/>'
    ]
    # Broad glassy washes mirror soft cloudlight across the surface.
    for i, (cx, cy, rx, ry, tone, op) in enumerate([
        (1064, 676, 300, 26, "#fff0e6", 0.10),
        (280, 698, 320, 24, "#d8ecf5", 0.075),
        (760, 742, 380, 32, "#cfe6f2", 0.055),
        (1180, 806, 300, 34, "#bcd9e9", 0.045),
        (220, 858, 300, 36, "#d7ebf4", 0.040),
    ]):
        out.append(
            f'<path d="{organic_blob(cx, cy, rx, ry, 3460 + i, 16, 0.10, 5)}" fill="{tone}" opacity="{op:.3f}"/>'
        )
    # Perspective swell bands: fine and dense at the horizon, broad and deep near us.
    for i in range(44):
        f = i / 43
        depth = f ** 1.56
        y = HORIZON + 5 + depth * (H - HORIZON - 16)
        scale = 0.32 + depth
        length = 120 + scale * 520
        x = hash01(i, 85, 3504) * (W + 240) - 120
        amp = 0.7 + scale * 2.6
        thickness = 1.8 + scale * 8.6
        hshade = hash01(i, 83, 3502)
        if depth < 0.10:
            tone = mix_hex("#d8ebf4", "#aacadf", hshade) if i % 3 else "#9dc1d8"
            op = 0.065 + hshade * 0.045
        elif depth < 0.34:
            tone = mix_hex("#a9cadf", "#6596ba", hshade) if i % 3 else "#5a8cb1"
            op = 0.055 + hshade * 0.045
        elif depth < 0.70:
            tone = mix_hex("#6d9ec1", "#3b6e98", hshade) if i % 3 else "#376a94"
            op = 0.050 + hshade * 0.042
        else:
            tone = mix_hex("#3d7099", "#1d456c", hshade) if i % 3 else "#1b4167"
            op = 0.050 + hshade * 0.042
        out.append(
            f'<path d="M {x:.1f} {y:.1f} q {length * 0.25:.1f} {-amp:.1f} {length * 0.5:.1f} 0 t {length * 0.5:.1f} 0" '
            f'fill="none" stroke="{tone}" stroke-width="{thickness:.1f}" '
            f'stroke-linecap="round" opacity="{op:.3f}"/>'
        )
    # Fine perspective lines follow the same depth gradient.
    for i in range(76):
        depth = hash01(i, 91, 3510) ** 1.60
        y = HORIZON + 7 + depth * (H - HORIZON - 15)
        x = hash01(i, 92, 3511) * (W + 100) - 50
        length = 22 + hash01(i, 93, 3512) * (180 * (0.4 + depth))
        out.append(
            f'<path d="M {x:.1f} {y:.1f} q {length * 0.25:.1f} {-0.7 - (0.6 + depth) * hash01(i, 94, 3513):.1f} {length * 0.5:.1f} 0 t {length * 0.5:.1f} 0" '
            f'fill="none" stroke="{mix_hex("#e1f0f7", "#9fc5dd", hash01(i, 96, 3515))}" '
            f'stroke-width="{0.5 + depth * 1.1:.2f}" stroke-linecap="round" '
            f'opacity="{0.045 + hash01(i, 97, 3516) * 0.07:.3f}"/>'
        )
    # The far waterline carries a warm bright edge with a cool trough below it.
    out.append(f'<path d="M 0 {HORIZON} H {W}" stroke="#fdebe3" stroke-width="2.2" opacity=".52"/>')
    out.append(
        f'<path d="M 0 {HORIZON + 2.4} Q 360 {HORIZON + 1.4} 720 {HORIZON + 2.8} T 1440 {HORIZON + 2.2}" '
        f'fill="none" stroke="#f7d9d4" stroke-width="1.4" opacity=".22"/>'
    )
    out.append(
        f'<path d="M 0 {HORIZON + 5.2} Q 420 {HORIZON + 6.4} 860 {HORIZON + 4.6} T 1440 {HORIZON + 5.6}" '
        f'fill="none" stroke="#447a9f" stroke-width="2.4" opacity=".16"/>'
    )
    return "".join(out)


def reflection_snow_detail():
    """Echo the calmer snowcap: soft hollows, ribs, tongues, ledges, and crater."""
    edge = snow_edge()
    out = []
    # Three broad blue hollows follow the main snow channels into the water.
    for i, (t, width, op) in enumerate([
        (0.24, 15, 0.10), (0.56, 17, 0.11), (0.80, 14, 0.09),
    ]):
        bx, by = _edge_at(edge, t)
        top_x = CX + (t - 0.5) * 86
        top_y = PEAK_Y + 54 + hash01(i, 302, 4201) * 54
        ctrl_x = (top_x + bx) * 0.5
        out.append(
            f'<path d="M {top_x:.1f} {top_y:.1f} Q {ctrl_x:.1f} {(top_y + by) * 0.5:.1f} {bx:.1f} {by - 2:.1f} '
            f'L {bx + width * 0.30:.1f} {by:.1f} Q {ctrl_x + width * 0.44:.1f} {(top_y + by) * 0.5 + 8:.1f} '
            f'{top_x + width * 0.34:.1f} {top_y:.1f} Z" fill="#83a5c0" opacity="{op:.2f}"/>'
        )
    # Four quiet mirrored ribs keep the reflected snow from going flat.
    ribs = [
        (CX - 34, PEAK_Y + 42, CX - 58, PEAK_Y + 82, CX - 92, PEAK_Y + 116, 1.7, 0.26),
        (CX - 12, PEAK_Y + 56, CX - 20, PEAK_Y + 92, CX - 36, PEAK_Y + 124, 1.3, 0.22),
        (CX + 30, PEAK_Y + 44, CX + 56, PEAK_Y + 80, CX + 88, PEAK_Y + 114, 1.8, 0.28),
        (CX + 52, PEAK_Y + 66, CX + 88, PEAK_Y + 94, CX + 132, PEAK_Y + 120, 1.5, 0.22),
    ]
    for i, (tx, ty, mx, my, bx, by, w, op) in enumerate(ribs):
        ctrl_x = 2 * mx - (tx + bx) * 0.5
        ctrl_y = 2 * my - (ty + by) * 0.5
        out.append(
            f'<path d="M {tx:.1f} {ty:.1f} Q {ctrl_x:.1f} {ctrl_y:.1f} {bx:.1f} {by:.1f}" '
            f'fill="none" stroke="{["#466b8c", "#365b7d"][i % 2]}" '
            f'stroke-width="{w:.2f}" stroke-linecap="round" opacity="{op:.2f}"/>'
        )
        out.append(
            f'<path d="M {tx - w * 1.6:.1f} {ty + 2:.1f} Q {ctrl_x - w * 1.6:.1f} {ctrl_y:.1f} {bx - w * 1.4:.1f} {by:.1f}" '
            f'fill="none" stroke="#ffffff" stroke-width="{w * 0.55:.2f}" stroke-linecap="round" opacity="{op * 0.46:.2f}"/>'
        )
    # Broad faded tongues echo the glacier slips above.
    tongues = [
        (0.18, 58, 20, -7, 0.34),
        (0.38, 36, 13, -4, 0.26),
        (0.56, 76, 25, 4, 0.36),
        (0.74, 58, 21, 9, 0.32),
        (0.90, 34, 12, 5, 0.24),
    ]
    for i, (t, length, w, drift, op) in enumerate(tongues):
        bx, by = _edge_at(edge, t)
        ry = by - 2
        tip_x, tip_y = bx + drift, ry + length
        left = [
            (bx - w, ry),
            (bx - w * 0.90 + drift * 0.28, ry + length * 0.44),
            (bx - w * 0.50 + drift * 0.74, ry + length * 0.80),
            (tip_x - 1.0, tip_y),
        ]
        right = [
            (tip_x + 1.2, tip_y - 1.5),
            (bx + w * 0.52 + drift * 0.76, ry + length * 0.78),
            (bx + w * 0.90 + drift * 0.30, ry + length * 0.42),
            (bx + w, ry),
        ]
        out.append(
            f'<path d="{smooth_path(left + right, closed=True)}" fill="#e3f0fa" opacity="{op:.2f}"/>'
        )
    # A few calm ledges interrupt the reflected snowline.
    ledges = [
        (0.09, 20, 7.0, 0.28, -2), (0.28, 22, 8.5, 0.32, 2),
        (0.47, 26, 10.0, 0.34, 3), (0.65, 24, 9.5, 0.32, -1),
        (0.82, 20, 7.5, 0.28, 2), (0.96, 14, 5.0, 0.22, -1),
    ]
    for i, (t, w, h, op, lean) in enumerate(ledges):
        bx, by = _edge_at(edge, t)
        bx += lean * 0.6
        top = [
            (bx - w, by + 8.0), (bx - w * 0.88, by + 1.5),
            (bx - w * 0.56, by - h * 0.58), (bx - w * 0.22, by - h * 0.82),
            (bx + w * 0.08, by - h), (bx + w * 0.42, by - h * 0.68),
            (bx + w * 0.78, by - h * 0.26), (bx + w, by + 2.0),
            (bx + w * 0.92, by + 8.5), (bx, by + 10.0),
        ]
        out.append(
            f'<path d="M {top[0][0]:.1f} {top[0][1]:.1f} '
            + " ".join(f"L {px:.1f} {py:.1f}" for px, py in top[1:])
            + f' Z" fill="{mix_hex("#345673", "#4a6e8c", hash01(i, 304, 4203))}" opacity="{op:.2f}"/>'
        )
    # Broad mirrored faces echo the sunlit and shaded sectors of the cap.
    sectors = [
        (0.03, 0.30, "#557a9d", 0.10), (0.25, 0.51, "#7a9bb9", 0.085),
        (0.47, 0.71, "#ffffff", 0.09), (0.65, 0.89, "#6085a6", 0.10),
        (0.85, 0.99, "#ffffff", 0.07),
    ]
    for i, (t0, t1, tone, op) in enumerate(sectors):
        mid = (t0 + t1) * 0.5
        apex = (CX + (mid - 0.5) * 34, PEAK_Y + 20 + hash01(i, 305, 4204) * 16)
        rim = []
        for k in range(6):
            t = t0 + (t1 - t0) * k / 5
            ex, ey = _edge_at(edge, t)
            rim.append((ex, ey - 1.0))
        left_mid = ((apex[0] + rim[0][0]) * 0.5 - 8, (apex[1] + rim[0][1]) * 0.5 + 2)
        right_mid = ((apex[0] + rim[-1][0]) * 0.5 + 8, (apex[1] + rim[-1][1]) * 0.5 + 2)
        sector = smooth_path([apex, left_mid] + rim + [right_mid], closed=True)
        out.append(f'<path d="{sector}" fill="{tone}" opacity="{op:.3f}"/>')
    # Blue wind furrows run out of the reflected summit like the gullies above.
    for i, (t, w, op) in enumerate([
        (0.12, 2.2, 0.14), (0.26, 2.6, 0.15), (0.42, 2.0, 0.12),
        (0.57, 2.8, 0.16), (0.72, 2.4, 0.15), (0.86, 2.1, 0.13),
    ]):
        bx, by = _edge_at(edge, t)
        tx = CX + (t - 0.5) * 52 + (hash01(i, 306, 4205) - 0.5) * 10
        ty = PEAK_Y + 26 + hash01(i, 307, 4206) * 26
        mx = (tx + bx) * 0.5 + (hash01(i, 308, 4207) - 0.5) * 12
        my = (ty + by) * 0.5 + 4
        out.append(
            f'<path d="M {tx:.1f} {ty:.1f} Q {mx:.1f} {my:.1f} {bx:.1f} {by - 4:.1f}" '
            f'fill="none" stroke="#4d7295" stroke-width="{w:.1f}" stroke-linecap="round" opacity="{op:.2f}"/>'
        )
        out.append(
            f'<path d="M {tx + 1.6:.1f} {ty + 1:.1f} Q {mx + 1.8:.1f} {my + 1:.1f} {bx + 1.8:.1f} {by - 4:.1f}" '
            f'fill="none" stroke="#ffffff" stroke-width="{w * 0.5:.1f}" stroke-linecap="round" opacity="{op * 0.46:.2f}"/>'
        )
    # Small dark outcrops speckle the reflected snowline hem.
    for i, t in enumerate([0.11, 0.23, 0.36, 0.50, 0.64, 0.78, 0.90]):
        bx, by = _edge_at(edge, t)
        w = 3.2 + hash01(i, 309, 4208) * 4.2
        h = 2.0 + hash01(i, 310, 4209) * 3.0
        out.append(
            f'<path d="M {bx - w:.1f} {by - h * 0.4:.1f} L {bx - w * 0.2:.1f} {by - h:.1f} '
            f'L {bx + w * 0.7:.1f} {by - h * 0.3:.1f} L {bx + w:.1f} {by + h * 0.8:.1f} '
            f'L {bx - w * 0.4:.1f} {by + h * 0.7:.1f} Z" fill="#355675" opacity=".26"/>'
        )
        out.append(
            f'<path d="M {bx - w * 0.2:.1f} {by - h:.1f} L {bx + w * 0.4:.1f} {by - h * 0.2:.1f}" '
            f'fill="none" stroke="#ffffff" stroke-width="0.7" stroke-linecap="round" opacity=".20"/>'
        )
    # The reflected snowline reads as a soft seam, not a bright cut.
    out.append(
        f'<path d="{smooth_path(edge)}" fill="none" stroke="#315775" stroke-width="1.8" '
        f'stroke-linecap="round" opacity=".20"/>'
    )
    out.append(
        f'<path d="{smooth_path(edge)}" fill="none" stroke="#ffffff" stroke-width="0.9" '
        f'stroke-linecap="round" opacity=".26" transform="translate(0 -1.2)"/>'
    )
    # The crater echoes as a soft bowl and one quiet rim.
    out.extend([
        f'<ellipse cx="{CX + 2:.1f}" cy="{PEAK_Y + 8.2:.1f}" rx="20" ry="4.2" fill="#7595b1" opacity=".24"/>',
        f'<path d="M {CX - 15:.1f} {PEAK_Y + 8.6:.1f} Q {CX - 7:.1f} {PEAK_Y + 3.8:.1f} {CX + 1:.1f} {PEAK_Y + 6.0:.1f} '
        f'Q {CX + 8:.1f} {PEAK_Y + 3.2:.1f} {CX + 15:.1f} {PEAK_Y + 8.2:.1f}" fill="none" stroke="#fffaf5" '
        f'stroke-width="1.6" stroke-linecap="round" opacity=".42"/>',
    ])
    return "".join(out)


def reflection_slices():
    """Cut the mirrored mountain into ripple-shifted horizontal bands."""
    bounds = [
        HORIZON, HORIZON + 6, HORIZON + 13, HORIZON + 21, HORIZON + 30,
        HORIZON + 40, HORIZON + 51, HORIZON + 63, HORIZON + 76, HORIZON + 90,
        HORIZON + 105, HORIZON + 122, HORIZON + 152,
    ]
    shifts = [-2.4, 3.0, -3.6, 2.6, 4.2, -4.8, 3.2, -5.4, 5.8, -6.2, 5.4, -4.4]
    defs, uses = [], []
    samples = 8
    for i in range(len(bounds) - 1):
        gap = 0.0 if i == 0 else 0.08 + 0.22 * hash01(i, 167, 3690)
        y0 = bounds[i] + gap
        y1 = bounds[i + 1]
        amp_top = 0.0 if i == 0 else 0.48 + 0.16 * i
        amp_bot = 0.62 + 0.18 * i
        phase = 0.9 + i * 0.7
        top_pts, bot_pts = [], []
        for k in range(samples + 1):
            x = -60 + (W + 120) * k / samples
            wt = 0.66 * math.sin(x / 190.0 + phase + i * 0.4) + 0.34 * math.sin(x / 83.0 - phase * 1.3)
            wb = 0.68 * math.sin(x / 170.0 - phase * 0.8 + i * 0.5) + 0.32 * math.sin(x / 71.0 + phase * 1.1)
            top_pts.append((x, y0 + amp_top * wt))
            bot_pts.append((x, y1 + amp_bot * wb))
        path = smooth_path(top_pts + list(reversed(bot_pts)), closed=True)
        defs.append(f'<clipPath id="reflect-slice-{i}"><path d="{path}"/></clipPath>')
        shift = shifts[i % len(shifts)]
        uses.append(
            f'<g clip-path="url(#reflect-slice-{i})">'
            f'<use href="#fuji-reflection-art" transform="translate({shift:.1f} 0)"/>'
            f'</g>'
        )
    return "".join(defs), "".join(uses)


def _reflection_orig_y(y):
    return (HORIZON * 1.44 - y) / 0.44


def reflection_ragged_edges():
    """Water bites into the mirrored cone so its silhouette frays with ripples."""
    out = []
    for i in range(15):
        yr = HORIZON + 6 + i * 9.2 + hash01(i, 161, 3671) * 3.4
        orig_y = _reflection_orig_y(yr)
        if orig_y < PEAK_Y - 4 or orig_y > BASE_Y + 10:
            continue
        lx, rx = flank_span(orig_y)
        depth = min(1.0, (yr - HORIZON) / 128.0)
        water_tone = mix_hex("#7aa8c6", "#3c6e96", depth)
        for side, ex in ((-1, lx), (1, rx)):
            wobble = (hash01(i, 4 if side < 0 else 5, 3673) - 0.5) * 8
            rx_w = 10 + depth * 18 + hash01(i, 6 if side < 0 else 7, 3674) * 10
            ry_w = 1.0 + depth * 1.4
            cx = ex + side * (rx_w * 0.22) + wobble
            out.append(
                f'<ellipse cx="{cx:.1f}" cy="{yr:.1f}" rx="{rx_w:.1f}" ry="{ry_w:.1f}" '
                f'fill="{water_tone}" opacity="{0.30 + depth * 0.12:.2f}"/>'
            )
            # A small bright chip sits just outside the softened edge.
            chip_x = ex + side * (rx_w * 0.72)
            out.append(
                f'<path d="M {chip_x - rx_w * 0.42:.1f} {yr + 0.6:.1f} '
                f'q {rx_w * 0.42:.1f} {-1.0 - depth:.1f} {rx_w * 0.84:.1f} 0" '
                f'fill="none" stroke="#e2f1f8" stroke-width="{0.7 + depth * 0.6:.2f}" '
                f'stroke-linecap="round" opacity="{0.14 + depth * 0.12:.2f}"/>'
            )
    return "".join(out)


def reflection_wash():
    """Broken wash under the far bank and dashed shimmer across the mirror."""
    out = []
    # Restless water picks out the foot of the grove in short bright and dark ticks.
    for i in range(26):
        y = HORIZON + 1.4 + hash01(i, 171, 3681) ** 1.25 * 14
        x = hash01(i, 172, 3682) * (W + 60) - 30
        length = 22 + hash01(i, 173, 3683) * 88
        bright = i % 3 != 0
        tone = "#f8ebe4" if bright else "#2b4f68"
        out.append(
            f'<path d="M {x:.1f} {y:.1f} q {length * 0.28:.1f} {-0.5:.1f} {length * 0.56:.1f} 0 '
            f't {length * 0.44:.1f} 0" fill="none" stroke="{tone}" '
            f'stroke-width="{0.8 + hash01(i, 174, 3684) * 1.1:.2f}" stroke-linecap="round" '
            f'opacity="{(0.085 if bright else 0.055) + hash01(i, 175, 3685) * 0.075:.3f}"/>'
        )
    # Dashed glints skip down the inverted cone, breaking as the water widens.
    for i in range(26):
        depth = hash01(i, 181, 3691) ** 1.18
        y = HORIZON + 5 + depth * 112
        orig_y = _reflection_orig_y(y)
        if orig_y < PEAK_Y - 2 or orig_y > BASE_Y + 10:
            continue
        lx, rx = flank_span(orig_y)
        width = max(8.0, rx - lx)
        x = lx + hash01(i, 182, 3692) * width
        length = (10 + hash01(i, 183, 3693) * 34) * (0.55 + depth * 0.6)
        if i % 4 == 0:
            # Two-part dash: split around a small trough.
            gap = 3 + hash01(i, 184, 3694) * 5
            seg = length * (0.38 + hash01(i, 185, 3695) * 0.18)
            out.append(
                f'<path d="M {x:.1f} {y:.1f} q {seg * 0.3:.1f} {-0.8:.1f} {seg * 0.6:.1f} 0" '
                f'fill="none" stroke="#eef8fc" stroke-width="{0.75 + depth * 0.6:.2f}" '
                f'stroke-linecap="round" opacity="{0.16 + depth * 0.12:.2f}"/>'
            )
            out.append(
                f'<path d="M {x + seg + gap:.1f} {y + 0.6:.1f} q {seg * 0.3:.1f} {-0.7:.1f} {seg * 0.6:.1f} 0" '
                f'fill="none" stroke="#f9f3e6" stroke-width="{0.65 + depth * 0.5:.2f}" '
                f'stroke-linecap="round" opacity="{0.13 + depth * 0.10:.2f}"/>'
            )
        else:
            out.append(
                f'<path d="M {x:.1f} {y:.1f} q {length * 0.3:.1f} {-0.9 - depth * 0.8:.1f} {length * 0.6:.1f} 0" '
                f'fill="none" stroke="#eaf6fc" stroke-width="{0.7 + depth * 0.65:.2f}" '
                f'stroke-linecap="round" opacity="{0.12 + depth * 0.12:.2f}"/>'
            )
        # Soft dark trough just under the glint anchors it to the surface.
        if i % 2 == 0:
            out.append(
                f'<path d="M {x + length * 0.08:.1f} {y + 1.6:.1f} h {length * 0.6:.1f}" '
                f'stroke="#254e73" stroke-width="{0.6 + depth * 0.5:.2f}" stroke-linecap="round" '
                f'opacity="{0.05 + depth * 0.05:.3f}"/>'
            )
    return "".join(out)


def reflection_shore_detail():
    """Soft inverted crowns, trunks, and bloom colour under the far bank."""
    out = []
    # A low dark band of inverted grove hangs from the waterline.
    top, bottom = [], []
    samples = 48
    for k in range(samples + 1):
        x = -20 + (W + 40) * k / samples
        dip = 4.5 + 4.5 * math.sin(x / 74.0 + 0.6) + 2.6 * math.sin(x / 29.0 - 1.1)
        dip += (hash01(k, 71, 3661) - 0.5) * 3.4
        top.append((x, HORIZON + 0.5))
        bottom.append((x, HORIZON + max(2.0, dip)))
    band = smooth_path(top + list(reversed(bottom)), closed=True)
    out.append(f'<path d="{band}" fill="#294b60" opacity=".26"/>')
    # Individual crowns hang a little deeper below the bank.
    for i in range(34):
        x = -10 + i * 44 + (hash01(i, 72, 3662) - 0.5) * 20
        rx = 10 + hash01(i, 73, 3663) * 10
        ry = 4.0 + hash01(i, 74, 3664) * 3.8
        y = HORIZON + 4 + hash01(i, 75, 3665) * 6
        tone = mix_hex("#28495e", "#5d7f93", hash01(i, 76, 3666))
        out.append(
            f'<path d="{organic_blob(x, y, rx, ry, 3670 + i, 10, 0.22, 5)}" fill="{tone}" '
            f'opacity="{0.16 + hash01(i, 77, 3667) * 0.16:.2f}"/>'
        )
    # Dark trunk strokes and a few brighter bloom smears anchor the mirror.
    for i in range(22):
        x = 14 + hash01(i, 82, 3672) * (W - 28)
        length = 5 + hash01(i, 83, 3673) * 11
        lean = (hash01(i, 84, 3674) - 0.5) * 2.0
        drift = (hash01(i, 85, 3675) - 0.5) * 2.4
        out.append(
            f'<path d="M {x:.1f} {HORIZON} q {lean:.1f} {length * 0.5:.1f} {drift:.1f} {length:.1f}" '
            f'fill="none" stroke="#234358" stroke-width="{0.7 + hash01(i, 86, 3676) * 0.5:.2f}" '
            f'stroke-linecap="round" opacity=".20"/>'
        )
    blossoms = ("#d98fa9", "#eeb2c6", "#f7d2df")
    for i in range(18):
        x = 24 + i * 78 + (hash01(i, 92, 3682) - 0.5) * 34
        y = HORIZON + 7 + hash01(i, 93, 3683) * 8
        rx = 12 + hash01(i, 94, 3684) * 16
        ry = 2.6 + hash01(i, 95, 3685) * 2.8
        out.append(
            f'<path d="{organic_blob(x, y, rx, ry, 3690 + i, 10, 0.16, 5)}" '
            f'fill="{blossoms[i % 3]}" opacity="{0.14 + hash01(i, 96, 3686) * 0.13:.2f}"/>'
        )
    return "".join(out)


def draw_reflection():
    mountain = mountain_path()
    cap = snow_cap_path()
    slice_defs, slice_uses = reflection_slices()
    out = [
        f'<defs>'
        f'<clipPath id="water-clip"><rect x="0" y="{HORIZON}" width="{W}" height="{H - HORIZON}"/></clipPath>'
        f'<linearGradient id="fuji-mirror" gradientUnits="userSpaceOnUse" x1="0" y1="{PEAK_Y}" x2="0" y2="{BASE_Y + 14}">'
        f'<stop offset="0" stop-color="#2c4b6d"/>'
        f'<stop offset=".34" stop-color="#376184"/>'
        f'<stop offset=".64" stop-color="#3f6f86"/>'
        f'<stop offset=".82" stop-color="#35657a"/>'
        f'<stop offset="1" stop-color="#2b5368"/>'
        f'</linearGradient>'
        f'<linearGradient id="mirror-snow" gradientUnits="userSpaceOnUse" x1="0" y1="{PEAK_Y}" x2="0" y2="{SNOWLINE + 24}">'
        f'<stop offset="0" stop-color="#d9e9f4" stop-opacity=".82"/>'
        f'<stop offset=".45" stop-color="#c6dced" stop-opacity=".68"/>'
        f'<stop offset=".82" stop-color="#a8c8e0" stop-opacity=".48"/>'
        f'<stop offset="1" stop-color="#89aecb" stop-opacity=".28"/>'
        f'</linearGradient>'
        f'<linearGradient id="mirror-forest" gradientUnits="userSpaceOnUse" x1="0" y1="574" x2="0" y2="{BASE_Y + 16}">'
        f'<stop offset="0" stop-color="#4f7d7f" stop-opacity="0"/>'
        f'<stop offset=".30" stop-color="#3a6875" stop-opacity=".48"/>'
        f'<stop offset="1" stop-color="#294c61" stop-opacity=".76"/>'
        f'</linearGradient>'
        f'<linearGradient id="reflect-fade" gradientUnits="userSpaceOnUse" x1="0" y1="{HORIZON}" x2="0" y2="{H}">'
        f'<stop offset="0" stop-color="#6e9cba" stop-opacity=".02"/>'
        f'<stop offset=".28" stop-color="#4e80a4" stop-opacity=".08"/>'
        f'<stop offset=".62" stop-color="#2c5a80" stop-opacity=".22"/>'
        f'<stop offset="1" stop-color="#22496c" stop-opacity=".36"/>'
        f'</linearGradient>'
        f'<linearGradient id="mirror-veil" gradientUnits="userSpaceOnUse" x1="0" y1="{HORIZON}" x2="0" y2="{HORIZON + 164}">'
        f'<stop offset="0" stop-color="#a6c8dc" stop-opacity=".20"/>'
        f'<stop offset=".38" stop-color="#83aec9" stop-opacity=".10"/>'
        f'<stop offset="1" stop-color="#5f8fb0" stop-opacity="0"/>'
        f'</linearGradient>'
        f'{slice_defs}'
        f'</defs>'
        f'<defs>'
        f'<g id="fuji-reflection-art">'
        f'<g transform="translate(0,{HORIZON * 1.44:.1f}) scale(1,-0.44)" opacity=".86">'
        f'<g clip-path="url(#fuji-clip)">'
        f'<path d="{mountain}" fill="url(#fuji-mirror)"/>',
        # Two broad mirrored light planes give the cone its volume in the water.
        f'<path d="M {CX - 8} {PEAK_Y + 55} L {CX - 84} {PEAK_Y + 152} L {CX - 218} {BASE_Y - 25} L {CX - 392} {BASE_Y - 8} L {CX - 178} {PEAK_Y + 196} Z" fill="#a9c8df" opacity=".14"/>',
        f'<path d="M {CX + 12} {PEAK_Y + 56} L {CX + 92} {PEAK_Y + 158} L {CX + 226} {BASE_Y - 20} L {CX + 398} {BASE_Y - 8} L {CX + 186} {PEAK_Y + 198} Z" fill="#152f4b" opacity=".19"/>',
        f'<path d="M {CX - 134} {PEAK_Y + 182} L {CX - 62} {PEAK_Y + 214} L {CX + 80} {PEAK_Y + 204} L {CX + 148} {PEAK_Y + 174} L {CX + 56} {PEAK_Y + 158} L {CX - 70} {PEAK_Y + 160} Z" fill="#d7e9f5" opacity=".07"/>',
        f'<path d="{cap}" fill="url(#mirror-snow)"/>',
        reflection_snow_detail(),
        f'<rect x="{CX - HALF}" y="574" width="{HALF * 2}" height="92" fill="url(#mirror-forest)"/>',
        # A few quiet rock ribs survive the compression of the water.
        "".join(
            f'<path d="M {CX + tx} {ty} Q {(2 * CX + tx + bx) * 0.5 + (12 if tx < 0 else -12)} {(ty + by) * 0.5 - 5:.1f} {CX + bx} {by} '
            f'L {CX + bx + w} {by + 3} Q {(2 * CX + tx + bx) * 0.5 + w * 1.4 + (12 if tx < 0 else -12)} {(ty + by) * 0.5 + 2:.1f} {CX + tx + 2} {ty + 2} Z" '
            f'fill="{tone}" opacity="{op:.2f}"/>'
            for tx, ty, bx, by, w, tone, op in [
                (-112, 488, -332, 645, 20, "#10293f", 0.14), (-52, 486, -176, 640, 16, "#c2dbec", 0.075),
                (22, 488, 84, 642, 19, "#10293f", 0.16), (78, 490, 250, 640, 20, "#c2dbec", 0.07),
            ]
        ),
        "".join(
            f'<path d="M {CX + tx} {ty + 2} Q {(2 * CX + tx + bx) * 0.5 + bend} {(ty + by) * 0.5 - 6:.1f} {CX + bx} {by}" '
            f'fill="none" stroke="{["#15304c", "#d2e7f4"][i % 2]}" stroke-width="{1.4 + (i % 2) * 0.6:.1f}" '
            f'stroke-linecap="round" opacity="{0.10 + (i % 2) * 0.03:.2f}"/>'
            for i, (tx, ty, bx, by, bend) in enumerate([
                (-136, 489, -368, 644, 14), (-8, 484, -58, 648, 4), (132, 492, 264, 644, -14),
            ])
        ),
        f'</g>'
        f'</g>'
        f'</g>'
        f'</defs>'
        f'<g clip-path="url(#water-clip)">'
        f'{slice_uses}'
        f'<rect x="0" y="{HORIZON}" width="{W}" height="164" fill="url(#mirror-veil)"/>'
        + reflection_ragged_edges()
        + reflection_wash()
        + reflection_shore_detail()
        + f'<rect x="0" y="{HORIZON}" width="{W}" height="{H - HORIZON}" fill="url(#reflect-fade)"/>'
    ]
    # A few horizontal strokes follow the inverted cone so the mirror frays softly.
    for i in range(11):
        depth = 8 + i * 10.8 + hash01(i, 143, 3642) * 5
        half = HALF * max(0.08, 1 - depth / 146)
        length = (half * 2) * (0.28 + hash01(i, 144, 3643) * 0.56)
        x0 = CX - half + hash01(i, 145, 3644) * (half * 2 - length)
        y = HORIZON + depth
        rise = (hash01(i, 146, 3645) - 0.5) * 2.0
        color = ["#2f5b7e", "#d9ecf5", "#477697", "#eaf5fa"][i % 4]
        out.append(
            f'<path d="M {x0:.1f} {y:.1f} q {length * 0.30:.1f} {rise:.1f} {length * 0.5:.1f} 0 '
            f't {length * 0.5:.1f} 0" fill="none" stroke="{color}" '
            f'stroke-width="{1.0 + hash01(i, 141, 3640) * 2.0:.1f}" stroke-linecap="round" '
            f'opacity="{0.06 + hash01(i, 142, 3641) * 0.07:.2f}"/>'
        )
    # The snow keeps a soft pale column beneath the summit.
    for i in range(7):
        out.append(
            f'<ellipse cx="{CX + (hash01(i, 151, 3650) - 0.5) * 76:.1f}" '
            f'cy="{HORIZON + 22 + hash01(i, 152, 3651) * 92:.1f}" '
            f'rx="{46 + hash01(i, 153, 3652) * 56:.1f}" ry="{2.2 + hash01(i, 154, 3653) * 4.2:.1f}" '
            f'fill="{mix_hex("#dcecf7", "#ffffff", hash01(i, 156, 3655))}" opacity="{0.05 + hash01(i, 155, 3654) * 0.07:.2f}"/>'
        )
    # The pink bank and its trees smear into soft horizontal colour.
    for i in range(8):
        y = HORIZON + 6 + i * 9.6
        out.append(
            f'<path d="M 0 {y:.1f} Q 240 {y - 2.2:.1f} 480 {y + 1.4:.1f} T 960 {y - 0.8:.1f} T 1440 {y + 1.2:.1f}" '
            f'fill="none" stroke="{["#f5cdd7", "#eab3c4", "#f9dde5"][i % 3]}" stroke-width="{3 + hash01(i, 101, 3600) * 6:.1f}" '
            f'stroke-linecap="round" opacity="{0.08 + hash01(i, 102, 3601) * 0.06:.2f}"/>'
        )
    # Gentle ripple cuts break the mirrored cone into moving water.
    for i in range(30):
        y = HORIZON + 4 + (hash01(i, 111, 3610) ** 1.3) * 290
        x = hash01(i, 112, 3611) * (W + 120) - 60
        length = 24 + hash01(i, 113, 3612) * 150
        color = "#d9ebf3" if i % 4 else "#2a5478"
        out.append(
            f'<path d="M {x:.1f} {y:.1f} q {length * 0.24:.1f} {-1.1 - hash01(i, 114, 3613) * 1.4:.1f} {length * 0.5:.1f} 0 t {length * 0.5:.1f} 0" '
            f'fill="none" stroke="{color}" stroke-width="{0.8 + hash01(i, 115, 3614) * 1.3:.1f}" '
            f'stroke-linecap="round" opacity="{0.05 + hash01(i, 116, 3615) * 0.07:.2f}"/>'
        )
    # A pale column of summit light settles below the peak.
    out.append(
        f'<ellipse cx="{CX}" cy="{HORIZON + 86}" rx="140" ry="58" fill="#d8ebf3" opacity=".028"/>'
    )
    out.append('</g>')
    return "".join(out)


BRANCHES = [
    # The main bough sweeps in from the top-left and runs across the frame.
    ([(-70, 26), (90, 64), (270, 78), (470, 92), (690, 112), (900, 108), (1090, 132), (1280, 136), (1450, 168)], 24, 4, 3900),
    # A heavy limb drops down the right edge toward the water.
    ([(1280, 136), (1340, 220), (1322, 316), (1372, 404), (1340, 486), (1282, 548)], 15, 3, 3910),
    # A thin fringe twig hangs inside the left edge.
    ([(90, 64), (56, 148), (76, 236), (44, 318)], 9, 2, 3920),
    # A small offshoot dips toward the summit.
    ([(900, 108), (874, 160), (884, 206)], 7, 2, 3930),
    # A second offshoot breaks up the right-hand fall.
    ([(1090, 132), (1108, 186), (1100, 220)], 6, 2, 3940),
    # Secondary limbs reach into the side canopies.
    ([(300, 78), (332, 128), (306, 184), (334, 232)], 8, 2, 3950),
    ([(690, 112), (722, 158), (760, 188), (788, 220)], 7, 2, 3960),
    ([(1340, 220), (1284, 266), (1252, 316), (1230, 360)], 9, 2, 3970),
    ([(1340, 486), (1292, 502), (1250, 524), (1220, 552)], 7, 2, 3980),
    ([(56, 148), (98, 176), (132, 214), (146, 252)], 6, 2, 3990),
    ([(1210, 138), (1192, 186), (1214, 228), (1204, 264)], 7, 2, 4000),
]

UPPER_BRANCHES = [
    ([(-70, 26), (40, 44), (170, 40), (300, 24), (440, 30)], 14, 3, 6000),
    ([(300, 24), (420, 58), (540, 52), (660, 34)], 7, 2, 6010),
    ([(1090, 132), (1180, 110), (1280, 108), (1380, 124), (1480, 150)], 12, 3, 6020),
    ([(1280, 136), (1320, 196), (1352, 250)], 8, 2, 6030),
    ([(1372, 404), (1404, 450), (1420, 512)], 6, 2, 6040),
    ([(900, 108), (960, 152), (1010, 196)], 5, 2, 6050),
    # Upper forks knit the crown together.
    ([(660, 34), (720, 52), (770, 48), (820, 34)], 6, 2, 6060),
    ([(540, 52), (502, 76), (478, 104)], 5, 2, 6070),
    ([(1180, 110), (1150, 150), (1128, 186)], 6, 2, 6080),
    ([(420, 58), (380, 86), (358, 116)], 5, 2, 6090),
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
    (560, 96, 100, 50),
    (720, 90, 100, 48),
    (500, 152, 88, 52),
    (664, 146, 86, 50),
    # The right-hand column falls toward the far shore.
    (1450, 250, 100, 90),
    (1400, 360, 92, 84),
    (1360, 460, 82, 72),
    (1290, 540, 70, 58),
    (1462, 338, 84, 88),
    (1418, 414, 86, 82),
    (1352, 490, 70, 68),
    (1272, 566, 54, 48),
    # A light spray hangs inside the left edge.
    (-16, 176, 88, 72),
    (-40, 240, 96, 84),
    (60, 320, 78, 68),
    (130, 400, 62, 54),
]


def draw_boats():
    """Three small boats drift freely on the open water below the mountain."""
    water = HORIZON
    boats = [
        (884, water + 9, 34, 8.5, -3.0),
        (988, water + 15, 26, 6.5, 2.5),
        (1036, water + 7, 30, 7.0, -1.5),
    ]
    out = [
        f'<defs>'
        f'<linearGradient id="boat-hull" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#6d5040"/>'
        f'<stop offset=".48" stop-color="#4a362c"/>'
        f'<stop offset="1" stop-color="#2d211d"/>'
        f'</linearGradient>'
        f'<linearGradient id="boat-sail" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="#f7eedf"/>'
        f'<stop offset=".58" stop-color="#e4d3b9"/>'
        f'<stop offset="1" stop-color="#c8b193"/>'
        f'</linearGradient>'
        f'</defs>'
    ]
    for i, (x, y, length, depth, tilt) in enumerate(boats):
        out.append(f'<g transform="rotate({tilt:.1f} {x + length / 2:.1f} {y:.1f})">')
        # A broken shadow of the hull hangs just below the waterline.
        out.append(
            f'<path d="M {x + 2:.1f} {y + depth + 1.8:.1f} Q {x + length * 0.24:.1f} {y + depth + 2.8:.1f} '
            f'{x + length * 0.5:.1f} {y + depth + 2.9:.1f} Q {x + length * 0.76:.1f} {y + depth + 2.7:.1f} '
            f'{x + length - 2:.1f} {y + depth + 1.5:.1f} Q {x + length * 0.52:.1f} {y + depth + 5.2:.1f} '
            f'{x + 2:.1f} {y + depth + 1.8:.1f} Z" fill="#173651" opacity=".22"/>'
        )
        # Upturned stem and stern give the skiff a carved profile.
        out.append(
            f'<path d="M {x - 0.6:.1f} {y - 1.4:.1f} Q {x - 0.2:.1f} {y + 2.0:.1f} {x + 2.4:.1f} {y + 3.2:.1f} '
            f'Q {x + length * 0.28:.1f} {y + depth:.1f} {x + length * 0.5:.1f} {y + depth:.1f} '
            f'Q {x + length * 0.76:.1f} {y + depth:.1f} {x + length - 2.6:.1f} {y + 2.8:.1f} '
            f'Q {x + length + 0.2:.1f} {y + 1.6:.1f} {x + length + 0.8:.1f} {y - 1.2:.1f} '
            f'L {x + length - 1.4:.1f} {y - 0.4:.1f} '
            f'Q {x + length * 0.52:.1f} {y + depth * 0.34:.1f} {x + 1.4:.1f} {y - 0.4:.1f} Z" '
            f'fill="url(#boat-hull)" opacity=".96"/>'
        )
        # Warm gunwale and a dark inner lip read as depth along the hull.
        out.append(
            f'<path d="M {x - 0.2:.1f} {y - 0.9:.1f} Q {x + length * 0.5:.1f} {y + depth * 0.29:.1f} '
            f'{x + length + 0.2:.1f} {y - 0.7:.1f}" fill="none" stroke="#b68d67" '
            f'stroke-width="1.15" stroke-linecap="round" opacity=".68"/>'
        )
        out.append(
            f'<path d="M {x + 2.6:.1f} {y + 1.2:.1f} Q {x + length * 0.5:.1f} {y + depth * 0.48:.1f} '
            f'{x + length - 2.8:.1f} {y + 1.4:.1f}" fill="none" stroke="#281d19" '
            f'stroke-width="1.3" stroke-linecap="round" opacity=".38"/>'
        )
        # Two small thwarts and a keel plank catch the light inside.
        for t in (0.30, 0.64):
            bx = x + length * t
            by = y + depth * (0.24 + (t - 0.30) * 0.14)
            out.append(
                f'<path d="M {bx - 2.2:.1f} {by:.1f} l 5.2 0.7" stroke="#241914" '
                f'stroke-width="1.6" stroke-linecap="round" opacity=".55"/>'
            )
            out.append(
                f'<path d="M {bx - 1.8:.1f} {by - 0.5:.1f} l 4.4 0.55" stroke="#c49a70" '
                f'stroke-width="0.7" stroke-linecap="round" opacity=".50"/>'
            )
        out.append(
            f'<path d="M {x + length * 0.18:.1f} {y + depth * 0.60:.1f} Q {x + length * 0.5:.1f} '
            f'{y + depth * 0.78:.1f} {x + length * 0.84:.1f} {y + depth * 0.58:.1f}" fill="none" '
            f'stroke="#8d684b" stroke-width="0.7" stroke-linecap="round" opacity=".34"/>'
        )
        if i == 1:
            mx = x + length * 0.55
            my = y - 0.6
            # A short mast, curved cream sail, and shadowed leech.
            out.append(f'<path d="M {mx:.1f} {my:.1f} v -24" stroke="#453229" stroke-width="1.25" stroke-linecap="round" opacity=".86"/>')
            out.append(
                f'<path d="M {mx + 0.4:.1f} {my - 22.6:.1f} Q {mx + 10.8:.1f} {my - 14.2:.1f} '
                f'{mx + 9.4:.1f} {my - 4.0:.1f} L {mx + 0.4:.1f} {my - 4.8:.1f} Z" '
                f'fill="url(#boat-sail)" opacity=".86"/>'
            )
            out.append(
                f'<path d="M {mx + 5.6:.1f} {my - 19.0:.1f} Q {mx + 8.2:.1f} {my - 13.0:.1f} {mx + 7.6:.1f} {my - 4.4:.1f}" '
                f'fill="none" stroke="#9d876d" stroke-width="0.7" stroke-linecap="round" opacity=".45"/>'
            )
            out.append(f'<path d="M {mx:.1f} {my - 23.6:.1f} L {x + 2:.1f} {y + 0.8:.1f}" stroke="#59463a" stroke-width="0.45" opacity=".38"/>')
        out.append('</g>')
        # A soft seat in the water and a pale ripple along the hull.
        out.append(f'<ellipse cx="{x + length / 2:.1f}" cy="{y + depth + 2.5:.1f}" rx="{length * 0.56:.1f}" ry="1.9" fill="#1d3c58" opacity=".28"/>')
        out.append(
            f'<path d="M {x + 2} {y + depth + 1.5:.1f} Q {x + length * 0.5:.1f} {y + depth + 3.2:.1f} {x + length - 2} {y + depth + 1.2:.1f}" '
            f'fill="none" stroke="#d9eaf1" stroke-width="0.9" stroke-linecap="round" opacity=".34"/>'
        )
    # Oars, a loose net, and a bow lantern ride with the boats.
    out.append(f'<path d="M 890 {water + 10} l -16 8" stroke="#c9a67a" stroke-width="1.3" stroke-linecap="round" opacity=".8"/>')
    out.append(f'<path d="M 1038 {water + 8} l 13 5" stroke="#c9a67a" stroke-width="1.2" stroke-linecap="round" opacity=".75"/>')
    out.append(f'<path d="M 998 {water + 15} q -6 -3 -9 0 q 3 4 9 1 q 5 -2 8 1" fill="none" stroke="#2f3e46" stroke-width="1.1" stroke-linecap="round" opacity=".7"/>')
    out.append(f'<circle cx="878" cy="{water + 6}" r="2" fill="#f5cd86" opacity=".8"/>')
    return "".join(out)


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
    for bi, (points, w0, w1, seed) in enumerate(BRANCHES + UPPER_BRANCHES):
        body, spine = tapered_limb(points, w0, w1, seed)
        out.append(f'<path d="{body}" fill="url(#bark)"/>')
        out.append(f'<path d="{spine}" fill="none" stroke="#7b5960" stroke-width="{1.4 + w0 * 0.04:.1f}" stroke-linecap="round" opacity=".25"/>')
        if w0 < 7:
            continue
        samples = resample(points, steps=8)
        # Short lenticels follow the grain of each heavier limb.
        stride = max(3, len(samples) // 10)
        for k in range(4, len(samples) - 4, stride):
            px, py = samples[k]
            qx, qy = samples[min(len(samples) - 1, k + 1)]
            tang = math.degrees(math.atan2(qy - py, qx - px))
            rad = math.radians(tang)
            off = (hash01(bi, k, 3991) - 0.5) * w0 * 0.55
            ox = px - math.sin(rad) * off
            oy = py + math.cos(rad) * off
            mark_len = 3.5 + hash01(bi, k, 3992) * 8.5
            light = hash01(bi, k, 3993) > 0.48
            out.append(
                f'<path d="M {ox - math.cos(rad) * mark_len * 0.5:.1f} {oy - math.sin(rad) * mark_len * 0.5:.1f} '
                f'q {math.cos(rad) * mark_len * 0.1:.1f} {math.sin(rad) * mark_len * 0.1:.1f} '
                f'{math.cos(rad) * mark_len:.1f} {math.sin(rad) * mark_len:.1f}" fill="none" '
                f'stroke="{("#8a656a" if light else "#24171d")}" '
                f'stroke-width="{0.6 + hash01(bi, k, 3994) * 0.7:.2f}" stroke-linecap="round" '
                f'opacity="{0.16 + hash01(bi, k, 3995) * 0.16:.2f}"/>'
            )
        # A couple of old pruning knots sit on the thickest boughs.
        if bi in (0, 1, 2, 11, 12):
            k = len(samples) * (42 + bi * 7) // 100
            k = max(3, min(len(samples) - 3, k))
            kx, ky = samples[k]
            qx, qy = samples[k + 1]
            ang = math.degrees(math.atan2(qy - ky, qx - kx))
            kr = 2.6 + w0 * 0.10
            out.append(
                f'<ellipse cx="{kx:.1f}" cy="{ky:.1f}" rx="{kr:.1f}" ry="{kr * 0.56:.1f}" '
                f'transform="rotate({ang:.0f} {kx:.1f} {ky:.1f})" fill="#2a1c22" opacity=".46"/>'
            )
            out.append(
                f'<ellipse cx="{kx - 0.6:.1f}" cy="{ky - 0.5:.1f}" rx="{kr * 0.45:.1f}" ry="{kr * 0.25:.1f}" '
                f'transform="rotate({ang:.0f} {kx:.1f} {ky:.1f})" fill="#8d676c" opacity=".20"/>'
            )
    # Fine twigs keep the boughs from ending in blunt tips.
    for i, (x, y, dx, dy) in enumerate([
        (1450, 168, 26, 10), (1340, 220, 18, 26),
        (1372, 404, 16, 24), (1340, 486, 12, 26), (44, 318, 10, 18),
        (334, 232, 18, 22), (788, 220, 14, 24), (1230, 360, -14, 22),
        (1220, 552, -10, 22), (146, 252, -12, 20), (1204, 264, -8, 24),
        (820, 34, 20, 14), (478, 104, -12, 18), (1128, 186, -10, 22),
        (358, 116, -12, 18), (170, 40, 14, 22), (380, 86, -10, 20),
        (1284, 266, -10, 24), (98, 176, -10, 20),
    ]):
        out.append(
            f'<path d="M {x} {y} q {dx * 0.45:.1f} {dy * 0.6:.1f} {dx:.1f} {dy:.1f} m {-dx * 0.22:.1f} {-dy * 0.25:.1f} q {dx * 0.45:.1f} {dy * 0.8:.1f} {dx * 0.78:.1f} {dy * 1.2:.1f}" '
            f'fill="none" stroke="#3a2a31" stroke-width="{1.2 + hash01(i, 141, 3980) * 1.4:.1f}" stroke-linecap="round" opacity=".82"/>'
        )
    return "".join(out)


def _canopy_lobes(cx, cy, rx, ry, seed, count=7):
    """Deterministic sub-lobes spread across a blossom cluster for layering."""
    lobes = []
    for k in range(count):
        ang = hash01(seed, k, 4081) * math.tau
        rad = math.sqrt(hash01(seed, k, 4082)) * 0.74
        x = cx + math.cos(ang) * rx * rad
        y = cy + math.sin(ang) * ry * rad * 0.86
        rr = 0.36 + hash01(seed, k, 4083) * 0.28
        lobes.append((x, y, rx * rr, ry * rr, rad))
    # Larger lobes form the body first; smaller ones catch light on top.
    lobes.sort(key=lambda item: -item[2] * item[3])
    return lobes


def draw_canopy_depth():
    """A deeper layer of blossom sits behind the main canopy for volume."""
    out = [
        f'<defs>'
        f'<linearGradient id="canopy-depth" gradientUnits="userSpaceOnUse" x1="0" y1="-20" x2="0" y2="620">'
        f'<stop offset="0" stop-color="#d889a7"/>'
        f'<stop offset=".48" stop-color="#cc7c9c"/>'
        f'<stop offset="1" stop-color="#be6e90"/>'
        f'</linearGradient>'
        f'<linearGradient id="canopy-deep-lobe" gradientUnits="userSpaceOnUse" x1="0" y1="-20" x2="0" y2="620">'
        f'<stop offset="0" stop-color="#e6a2bb"/>'
        f'<stop offset=".55" stop-color="#d58aa7"/>'
        f'<stop offset="1" stop-color="#c57495"/>'
        f'</linearGradient>'
        f'</defs>'
    ]
    for i, (cx, cy, rx, ry) in enumerate(CANOPY_CLUMPS):
        # Soft shadowed body offset down and right, then smaller depth lobes.
        out.append(
            f'<path d="{organic_blob(cx + rx * 0.10, cy + ry * 0.20, rx * 1.04, ry * 0.96, 3800 + i, 18, 0.13, 6)}" '
            f'fill="url(#canopy-depth)" opacity=".82"/>'
        )
        for k, (lx, ly, lrx, lry, rad) in enumerate(_canopy_lobes(cx + rx * 0.06, cy + ry * 0.12, rx, ry, 3810 + i, 5)):
            lit = max(0.0, 1.0 - (ly - (cy - ry)) / (2 * ry + 1e-6))
            tone = mix_hex("#c57495", "#e2a0b9", lit * 0.78)
            out.append(
                f'<path d="{organic_blob(lx, ly, lrx * 0.94, lry * 0.92, 3830 + i * 7 + k, 11, 0.17, 5)}" '
                f'fill="{tone}" opacity="{0.42 + hash01(i, k, 4090) * 0.20:.2f}"/>'
            )
    # Deep pockets between the clumps give the crown shadowed cavities.
    pockets = [
        (24, 108, 96, 44), (206, 100, 88, 38), (386, 92, 74, 32),
        (596, 94, 76, 32), (806, 96, 80, 34), (1004, 104, 82, 36),
        (1192, 116, 88, 40), (1384, 128, 92, 44),
        (76, 260, 68, 50), (1384, 318, 66, 56), (1328, 466, 60, 46),
        (1186, 592, 46, 32), (42, 404, 46, 36),
    ]
    for i, (cx, cy, rx, ry) in enumerate(pockets):
        out.append(
            f'<path d="{organic_blob(cx, cy, rx, ry, 3860 + i, 14, 0.16, 5)}" fill="#b9678a" opacity=".40"/>'
        )
        out.append(
            f'<path d="{organic_blob(cx + rx * 0.16, cy + ry * 0.20, rx * 0.66, ry * 0.52, 3880 + i, 12, 0.16, 4)}" fill="#ae5d80" opacity=".28"/>'
        )
    return "".join(out)


def draw_canopy_base():
    out = [
        f'<defs>'
        f'<linearGradient id="blossom-base" gradientUnits="userSpaceOnUse" x1="0" y1="-20" x2="0" y2="600">'
        f'<stop offset="0" stop-color="#f9d5e1"/>'
        f'<stop offset=".46" stop-color="#f2b0c9"/>'
        f'<stop offset="1" stop-color="#e091ad"/>'
        f'</linearGradient>'
        f'</defs>'
    ]
    for i, (cx, cy, rx, ry) in enumerate(CANOPY_CLUMPS):
        out.append(
            f'<path d="{organic_blob(cx, cy, rx, ry, 4000 + i, 18, 0.10, 6)}" fill="url(#blossom-base)" opacity=".97"/>'
        )
        # Overlapping blossom lobes model each cluster as a rounded, lit mass.
        shade = min(1.0, max(0.0, (cy + 26) / 640))
        for k, (lx, ly, lrx, lry, rad) in enumerate(_canopy_lobes(cx, cy, rx, ry, 4010 + i, 7)):
            # Light falls from the upper left; lower-right lobes sink into rose.
            diag = (lx - cx) / (rx + 1e-6) * 0.42 + (ly - cy) / (ry + 1e-6) * 0.58
            lit = min(1.0, max(0.0, 0.52 - diag * 0.72))
            base_tone = mix_hex("#e39ab5", "#f8d3e0", 0.30 + lit * 0.62)
            base_tone = mix_hex(base_tone, "#d987a6", shade * 0.16)
            out.append(
                f'<path d="{organic_blob(lx, ly, lrx, lry * 0.94, 4110 + i * 9 + k, 13, 0.13, 5)}" '
                f'fill="{base_tone}" opacity="{0.52 + lit * 0.24:.2f}"/>'
            )
            if lit > 0.56:
                out.append(
                    f'<path d="{organic_blob(lx - lrx * 0.24, ly - lry * 0.30, lrx * 0.54, lry * 0.44, 4150 + i * 9 + k, 10, 0.15, 4)}" '
                    f'fill="{mix_hex("#fce9f0", "#fff3f7", hash01(i, k, 4091))}" opacity="{0.28 + (lit - 0.56) * 0.42:.2f}"/>'
                )
            if diag > 0.18:
                out.append(
                    f'<path d="{organic_blob(lx + lrx * 0.20, ly + lry * 0.28, lrx * 0.62, lry * 0.42, 4190 + i * 9 + k, 12, 0.15, 4)}" '
                    f'fill="#c97a9b" opacity="{0.14 + diag * 0.14:.2f}"/>'
                )
    # Soft under-shadows and warm crowns give the canopy its overall volume.
    for i, (cx, cy, rx, ry) in enumerate(CANOPY_CLUMPS):
        if cy < 220:
            continue
        out.append(
            f'<path d="{organic_blob(cx + rx * 0.12, cy + ry * 0.34, rx * 0.72, ry * 0.40, 4200 + i, 14, 0.14, 5)}" fill="#bf6f90" opacity=".17"/>'
        )
    for i, (cx, cy, rx, ry) in enumerate(CANOPY_CLUMPS):
        if cy > 260:
            continue
        out.append(
            f'<path d="{organic_blob(cx - rx * 0.10, cy - ry * 0.28, rx * 0.62, ry * 0.42, 4300 + i, 14, 0.14, 5)}" fill="#fbe4ec" opacity=".30"/>'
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
        for j in range(6):
            ox = (hash01(i, j, 4400) - 0.5) * rx * 1.36
            oy = (hash01(i, j, 4401) - 0.48) * ry * 1.18
            rr = 0.22 + hash01(i, j, 4402) * 0.30
            clusters.append((cx + ox, cy + oy, rx * rr, ry * rr, i, j))
    # Edge clumps soften the silhouette along the top and side rails.
    for i, (cx, cy, rx, ry) in enumerate([
        # Crown edge.
        (-58, 20, 78, 54), (42, -4, 80, 48), (142, -16, 84, 48),
        (242, -22, 86, 46), (342, -26, 88, 46), (442, -26, 86, 44),
        (542, -22, 86, 44), (642, -18, 84, 44), (742, -16, 86, 44),
        (842, -12, 86, 46), (942, -6, 88, 46), (1042, 2, 88, 48),
        (1142, 10, 90, 50), (1242, 18, 92, 52), (1342, 28, 90, 54),
        (1440, 40, 88, 58), (1512, 62, 76, 62),
        # Left rail.
        (-40, 96, 68, 60), (-58, 176, 66, 66), (-56, 262, 68, 68),
        (-30, 346, 62, 62), (18, 418, 58, 54), (78, 478, 52, 46),
        (128, 540, 44, 38),
        # Right rail.
        (1500, 124, 70, 68), (1490, 220, 68, 70), (1502, 314, 68, 70),
        (1470, 404, 64, 64), (1420, 490, 60, 56), (1352, 556, 54, 48),
        (1282, 602, 46, 38), (1226, 630, 38, 30),
        # Inner bridges and small crowns between the main clumps.
        (58, 56, 58, 40), (188, 42, 56, 38), (318, 34, 56, 38),
        (450, 32, 54, 36), (580, 30, 54, 36), (704, 32, 54, 36),
        (824, 36, 56, 38), (952, 44, 58, 40), (1082, 52, 58, 40),
        (1212, 60, 60, 42), (1352, 72, 62, 44),
        (18, 198, 54, 46), (48, 292, 52, 48), (98, 370, 48, 44),
        (1402, 250, 52, 48), (1372, 350, 50, 46), (1322, 430, 46, 42),
        (1252, 500, 42, 36),
    ]):
        clusters.append((cx, cy, rx, ry, -1, i))
    # Lower masses first so the light crowns sit on top.
    clusters.sort(key=lambda item: item[1])
    for index, (cx, cy, rx, ry, ci, cj) in enumerate(clusters):
        shade = min(1.0, max(0.0, (cy + 26) / 640))
        fill = mix_hex("#f9d3e0", "#eb9bb8", shade)
        if index % 5 == 0:
            fill = mix_hex(fill, "#f8c8d4", 0.34)
        elif index % 7 == 0:
            fill = mix_hex(fill, "#f3c2dc", 0.30)
        op = 0.62 + hash01(index, 4410, 4411) * 0.16
        blob = organic_blob(cx, cy, rx, ry, 4500 + index, 14, 0.13, 5)
        out.append(f'<path d="{blob}" fill="{fill}" opacity="{op:.2f}"/>')
        if cy < 300 or index % 3 == 0:
            out.append(
                f'<path d="{organic_blob(cx - rx * 0.12, cy - ry * 0.22, rx * 0.54, ry * 0.40, 4700 + index, 12, 0.15, 4)}" '
                f'fill="{mix_hex("#fff1f6", "#fbe3ec", hash01(index, 4412, 4413))}" opacity="{0.34 + hash01(index, 4414, 4415) * 0.16:.2f}"/>'
            )
        if cy > 250 or index % 4 == 0:
            out.append(
                f'<path d="{organic_blob(cx + rx * 0.18, cy + ry * 0.28, rx * 0.48, ry * 0.34, 4900 + index, 12, 0.15, 4)}" '
                f'fill="#c97796" opacity="{0.12 + hash01(index, 4416, 4417) * 0.09:.2f}"/>'
            )
    # A few shadow pockets read as space between flowering branches.
    for i, (cx, cy, rx, ry) in enumerate([
        (60, 96, 40, 26), (230, 82, 38, 24), (410, 74, 34, 22),
        (590, 68, 32, 20), (770, 74, 34, 22), (950, 84, 38, 24),
        (1130, 96, 40, 26), (1310, 112, 42, 28),
        (30, 260, 34, 28), (1420, 300, 32, 26), (1380, 432, 28, 22),
        (900, 176, 30, 20), (1200, 210, 34, 24),
    ]):
        out.append(f'<path d="{organic_blob(cx, cy, rx, ry, 5000 + i, 12, 0.16, 5)}" fill="#b25f80" opacity=".14"/>')
    # Cool washes seat the flowering rails against the sky.
    out.append(
        f'<path d="{organic_blob(660, 210, 340, 26, 5090, 14, 0.12, 5)}" fill="#b96e8c" opacity=".06"/>'
    )
    out.append(
        f'<path d="{organic_blob(1380, 340, 105, 180, 5091, 14, 0.12, 5)}" fill="#b96e8c" opacity=".09"/>'
    )
    # A last few boughs fray out beyond the blossom.
    for i, (x, y, dx, dy) in enumerate([(1500, 64, 24, 18), (-52, 130, -22, -14), (1500, 180, 22, 8), (1282, 582, 10, 20), (-40, 250, -16, 14)]):
        out.append(
            f'<path d="M {x} {y} q {dx * 0.5:.1f} {dy * 0.4:.1f} {dx:.1f} {dy:.1f}" fill="none" stroke="#4a333b" stroke-width="{2.6 - i * 0.3:.1f}" stroke-linecap="round" opacity=".72"/>'
        )
    return "".join(out)


def _flower_symbols():
    out = ['<defs>']
    variants = [
        ("blossom-a", "#fbdde8", "#fff0f5", "#eaa0ba", "#f6d27c"),
        ("blossom-b", "#f5bfd3", "#fbdce8", "#e08eaf", "#f7dd97"),
        ("blossom-c", "#e99ab8", "#f4bcd2", "#d27497", "#f3cf88"),
        ("blossom-d", "#fff0f5", "#fffafc", "#f0b4c9", "#f8df9d"),
        ("blossom-e", "#dd86a5", "#eda6c1", "#c6648a", "#edc47e"),
    ]
    for name, mid, pale, deep, center in variants:
        out.append(f'<g id="{name}">')
        for k in range(5):
            rot = f'transform="rotate({k * 72})"'
            # Sakura petal with a soft notch at the tip.
            out.append(
                f'<path d="M 0 -0.8 Q -2.65 -1.9 -2.55 -4.7 Q -1.85 -6.85 -0.45 -6.55 '
                f'L 0 -5.72 L 0.45 -6.55 Q 1.85 -6.85 2.55 -4.7 Q 2.65 -1.9 0 -0.8 Z" '
                f'fill="{mid}" {rot}/>'
            )
            out.append(
                f'<path d="M 0 -1.5 Q -1.8 -2.5 -1.65 -4.55 Q -1.2 -5.85 -0.3 -5.6 '
                f'L 0 -5.0 L 0.3 -5.6 Q 1.2 -5.85 1.65 -4.55 Q 1.8 -2.5 0 -1.5 Z" '
                f'fill="{pale}" opacity=".72" {rot}/>'
            )
            out.append(
                f'<path d="M 0 -2.3 Q -0.85 -3.2 -0.75 -4.55" fill="none" stroke="{deep}" '
                f'stroke-width=".52" stroke-linecap="round" opacity=".36" {rot}/>'
            )
        # Rosy throat, golden eye, and a ring of stamens.
        out.append(f'<circle r="1.85" fill="{deep}" opacity=".70"/>')
        out.append(f'<circle r="1.15" fill="{center}"/>')
        for k in range(7):
            ang = math.radians(k * 51.4 + 12)
            r1 = 2.45 + 0.5 * (k % 2)
            x0, y0 = math.cos(ang) * 0.95, math.sin(ang) * 0.95
            x1, y1 = math.cos(ang) * r1, math.sin(ang) * r1
            out.append(
                f'<path d="M {x0:.2f} {y0:.2f} L {x1:.2f} {y1:.2f}" stroke="#d79b55" '
                f'stroke-width=".38" stroke-linecap="round" opacity=".70"/>'
            )
            out.append(f'<circle cx="{x1:.2f}" cy="{y1:.2f}" r=".44" fill="#c8863e" opacity=".80"/>')
        out.append(f'<circle r=".52" fill="#b06f42" opacity=".55"/>')
        out.append('</g>')
    out.append('</defs>')
    return "".join(out)


def _cherry_leaf(x, y, length, width, angle, dark, light, curl=0.0, opacity=1.0):
    """A fresh serrated cherry leaf with a midrib, lateral veins, and a petiole."""
    teeth = 5 if length >= 9.5 else 4
    n = teeth * 2
    ts = [0.035 + 0.925 * (k / n) for k in range(n + 1)]

    def spine(t):
        return curl * t * t

    def half_w(t):
        return width * 0.5 * (math.sin(math.pi * min(1.0, max(0.0, t))) ** 0.80) * (1.0 - 0.08 * t)

    top, bottom = [], []
    for k, t in enumerate(ts):
        # Alternating tooth tips and notches give the edge a fine serration.
        if k == 0 or k == n:
            tooth = 1.0
        else:
            tooth = 1.15 if k % 2 == 1 else 0.91
        px = length * t
        sy = spine(t)
        w = half_w(t) * tooth
        top.append((px, sy - w))
        bottom.append((px, sy + w))
    outline = smooth_path(top + list(reversed(bottom[1:-1])), closed=True)
    mid = [(length * t, spine(t)) for t in (0.0, 0.18, 0.38, 0.60, 0.82, 1.0)]
    lit_half = smooth_path(top + list(reversed(mid)), closed=True)
    midrib = smooth_path(mid)
    veins = []
    for ti, tv in enumerate((0.13, 0.27, 0.41, 0.55, 0.69)):
        sx = length * tv
        sy = spine(tv)
        t2 = min(0.93, tv + 0.17 + 0.025 * (ti % 2))
        ex = length * t2
        ey = spine(t2)
        for side in (-1, 1):
            edge_y = ey + side * half_w(t2) * 0.86
            cx = sx + (ex - sx) * 0.56
            cy = sy + (edge_y - sy) * 0.24
            veins.append(
                f'<path d="M {sx:.2f} {sy:.2f} Q {cx:.2f} {cy:.2f} {ex:.2f} {edge_y:.2f}" '
                f'fill="none" stroke="{light if side < 0 else dark}" stroke-width="{max(0.42, length * 0.035):.2f}" '
                f'stroke-linecap="round" opacity=".52"/>'
            )
    return (
        f'<g transform="translate({x:.1f} {y:.1f}) rotate({angle:.1f})" opacity="{opacity:.2f}">'
        f'<path d="M {-length * 0.18:.2f} {0.6:.2f} Q {-length * 0.07:.2f} {-0.4:.2f} 0 0" fill="none" '
        f'stroke="#5a6b45" stroke-width="{max(0.5, length * 0.055):.2f}" stroke-linecap="round" opacity=".72"/>'
        f'<path d="{outline}" fill="{dark}"/>'
        f'<path d="{lit_half}" fill="{light}" opacity=".74"/>'
        f'<path d="{outline}" fill="none" stroke="#3f5736" stroke-width="0.42" stroke-linejoin="round" opacity=".38"/>'
        f'{"".join(veins)}'
        f'<path d="{midrib}" fill="none" stroke="#e0ecc4" stroke-width="{max(0.5, length * 0.048):.2f}" '
        f'stroke-linecap="round" opacity=".56"/>'
        f'</g>'
    )


def draw_blossom_detail():
    out = [
        _flower_symbols(),
        f'<defs>'
        f'<radialGradient id="canopy-light" gradientUnits="userSpaceOnUse" cx="300" cy="40" r="640">'
        f'<stop offset="0" stop-color="#fff3f6" stop-opacity=".22"/>'
        f'<stop offset=".58" stop-color="#fff3f6" stop-opacity=".07"/>'
        f'<stop offset="1" stop-color="#fff3f6" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<radialGradient id="canopy-deep" gradientUnits="userSpaceOnUse" cx="1370" cy="430" r="290">'
        f'<stop offset="0" stop-color="#a95274" stop-opacity=".18"/>'
        f'<stop offset=".58" stop-color="#a95274" stop-opacity=".07"/>'
        f'<stop offset="1" stop-color="#a95274" stop-opacity="0"/>'
        f'</radialGradient>'
        f'</defs>'
        f'<rect x="-40" y="-20" width="1520" height="320" fill="url(#canopy-light)"/>'
        f'<rect x="1120" y="120" width="400" height="520" fill="url(#canopy-deep)"/>',
    ]
    # A dense veil of small five-petal flowers across the crown.
    variants = ["blossom-a", "blossom-b", "blossom-a", "blossom-c",
                "blossom-d", "blossom-e", "blossom-b", "blossom-d"]
    for i, (cx, cy, rx, ry) in enumerate(CANOPY_CLUMPS):
        for j in range(42):
            angle = hash01(i, j, 5100) * math.tau
            radius = math.sqrt(hash01(i, j, 5101)) * 0.94
            x = cx + math.cos(angle) * rx * radius
            y = cy + math.sin(angle) * ry * radius
            scale = 0.34 + hash01(i, j, 5102) * 0.54
            rot = hash01(i, j, 5103) * 360
            # Shaded lower faces carry deeper blossoms; crowns stay pale.
            shade_bias = min(1.0, max(0.0, (y - (cy - ry)) / (2 * ry + 1e-6)))
            if shade_bias > 0.62 and i % 2 == 0:
                variant = ["blossom-c", "blossom-e", "blossom-b"][(i + j) % 3]
            else:
                variant = variants[(i * 3 + j) % len(variants)]
            op = 0.48 + hash01(i, j, 5104) * 0.42
            if j % 2 == 0 and scale > 0.48:
                out.append(
                    f'<ellipse cx="{x + 1.0:.1f}" cy="{y + 1.4:.1f}" rx="{scale * 4.6:.1f}" ry="{scale * 3.8:.1f}" '
                    f'fill="#c26f91" opacity=".16"/>'
                )
            out.append(
                f'<use href="#{variant}" transform="translate({x:.1f} {y:.1f}) scale({scale:.2f}) rotate({rot:.1f})" opacity="{op:.2f}"/>'
            )
    # A fringe of larger flowers catches the eye along the outer silhouette.
    edge = [
        (20, 30, 1.2), (110, 18, 1.18), (180, 10, 1.25), (270, 6, 1.18),
        (360, 2, 1.2), (450, 0, 1.16), (540, 0, 1.15), (630, 2, 1.18),
        (720, 6, 1.2), (810, 10, 1.18), (900, 14, 1.2), (990, 18, 1.2),
        (1080, 22, 1.22), (1170, 26, 1.22), (1260, 30, 1.25), (1350, 40, 1.26),
        (1430, 52, 1.3), (28, 150, 1.15), (20, 300, 1.1), (60, 430, 1.0),
        (98, 494, 0.98), (36, 548, 0.94),
        (1420, 200, 1.2), (1440, 330, 1.15), (1390, 460, 1.1), (1310, 560, 1.0),
        (1244, 598, 0.96), (1398, 548, 0.98),
        (858, 282, 0.98), (1024, 244, 0.94), (1128, 286, 0.92),
        (66, 78, 1.06), (206, 54, 1.08), (474, 44, 1.06), (694, 52, 1.04),
        (934, 62, 1.08), (1184, 76, 1.1), (1372, 98, 1.12),
        (48, 228, 1.08), (76, 362, 1.02), (1394, 268, 1.08),
        (1422, 394, 1.06), (1352, 524, 1.02),
    ]
    for i, (x, y, s) in enumerate(edge):
        variant = variants[(i + 1) % len(variants)]
        # A shady twin beside each bright bloom builds a small spray.
        if i % 3 == 0:
            out.append(
                f'<use href="#{variants[(i + 4) % len(variants)]}" '
                f'transform="translate({x + 7} {y + 5}) scale({s * 0.78:.2f}) rotate({(i * 71 + 30) % 360})" opacity=".70"/>'
            )
        out.append(
            f'<use href="#{variant}" transform="translate({x} {y}) scale({s:.2f}) rotate({(i * 47) % 360})" opacity="{0.62 + hash01(i, 151, 5110) * 0.28:.2f}"/>'
        )
    # Dark buds, calyxes, and loose petals sit between the open flowers.
    for i in range(120):
        if i % 3 == 2:
            x = 1240 + hash01(i, 161, 5120) * 250
            y = 140 + hash01(i, 162, 5121) * 430
        else:
            x = hash01(i, 161, 5120) * (W + 40) - 20
            y = 16 + hash01(i, 162, 5121) * 232
        out.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{0.9 + hash01(i, 163, 5122) * 1.4:.1f}" fill="#cf7899" opacity="{0.30 + hash01(i, 164, 5123) * 0.34:.2f}"/>'
        )
        if i % 5 == 0:
            out.append(
                f'<circle cx="{x + 1.6:.1f}" cy="{y + 1.2:.1f}" r="{0.7 + hash01(i, 165, 5124) * 0.6:.1f}" fill="#8f9e6f" opacity=".40"/>'
            )
    # Redraw the upper boughs so the branch skeleton survives the blossom veil.
    for points, w0, w1, seed in UPPER_BRANCHES:
        body, spine = tapered_limb(points, w0 * 0.88, w1, seed + 2)
        out.append(f'<path d="{body}" fill="#4b343c" opacity=".74"/>')
        out.append(f'<path d="{spine}" fill="none" stroke="#8a6268" stroke-width="1.2" stroke-linecap="round" opacity=".22"/>')
    twigs = [
        (120, 60, -6, -28), (320, 34, 8, -26), (540, 28, 4, -24),
        (760, 36, 6, -26), (980, 42, 8, -24), (1200, 50, 4, -22),
        (1340, 220, 10, -26), (1322, 316, 8, -26), (1372, 404, 6, -24),
        (860, 170, 6, -22), (76, 236, -8, -20), (44, 318, -6, -18),
        (200, 70, -10, -24), (420, 54, 8, -24), (650, 48, -4, -22),
        (880, 60, 10, -22), (1080, 70, -8, -24), (1280, 100, 10, -22),
        (1404, 270, -10, -22), (1376, 356, -8, -22), (1392, 438, 8, -22),
        (1300, 508, -10, -20), (1280, 590, 8, -16), (120, 170, 8, -20),
        (108, 350, -8, -18), (1330, 188, 8, -20),
    ]
    for i, (x, y, dx, dy) in enumerate(twigs):
        out.append(
            f'<path d="M {x} {y} q {dx * 0.4:.1f} {dy * 0.65:.1f} {dx:.1f} {dy:.1f} m {-dx * 0.15:.1f} {-dy * 0.2:.1f} q {dx * 0.55:.1f} {dy * 0.3:.1f} {dx * 0.85:.1f} {dy * 0.55:.1f}" '
            f'fill="none" stroke="#4b343c" stroke-width="{1.0 + hash01(i, 201, 6110) * 1.1:.1f}" stroke-linecap="round" opacity=".62"/>'
        )
        if i % 2 == 0:
            variant = variants[(i + 2) % len(variants)]
            out.append(
                f'<use href="#{variant}" transform="translate({x + dx} {y + dy}) scale({0.48 + hash01(i, 202, 6111) * 0.24:.2f}) rotate({(i * 53) % 360})" opacity=".78"/>'
            )
    # Tight buds and new leaves break up the open blossom faces.
    for i in range(38):
        x = hash01(i, 191, 5150) * W
        y = 44 + hash01(i, 192, 5151) * 210
        if x < 60 or x > W - 60:
            continue
        ang = hash01(i, 193, 5152) * 360
        out.append(
            f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{1.5 + hash01(i, 194, 5153) * 1.1:.1f}" ry="{2.6 + hash01(i, 195, 5154) * 1.3:.1f}" '
            f'transform="rotate({ang:.0f} {x:.1f} {y:.1f})" fill="{mix_hex("#e88aa8", "#f5b7cb", hash01(i, 196, 5155))}" opacity=".8"/>'
        )
        out.append(f'<circle cx="{x:.1f}" cy="{y - 2.6:.1f}" r="0.8" fill="#b25f80" opacity=".5"/>')
    # Loose sprays of new leaves break up the open blossom faces.
    for i in range(34):
        x = 18 + hash01(i, 201, 5160) * (W - 36)
        y = 66 + hash01(i, 202, 5161) * 168
        if 520 < x < 920 and y > 120:
            continue
        for j in range(2):
            length = 6.5 + hash01(i, j, 5165) * 4.8
            angle = hash01(i, j, 5166) * 360
            dark = mix_hex("#557348", "#6c8852", hash01(i, j, 5167))
            light = mix_hex("#95ae66", "#b8c583", hash01(i, j, 5168))
            out.append(
                _cherry_leaf(
                    x + (hash01(i, j, 5169) - 0.5) * 12,
                    y + (hash01(i, j, 5170) - 0.5) * 10,
                    length, length * (0.44 + hash01(i, j, 5171) * 0.10),
                    angle, dark, light,
                    curl=(hash01(i, j, 5172) - 0.5) * length * 0.14,
                    opacity=0.62 + hash01(i, j, 5173) * 0.26,
                )
            )
    # Fans of young serrated leaves sprout along the crown and side rails.
    leaf_sites = [
        (36, 60), (96, 118), (170, 74), (244, 102), (320, 60), (398, 88),
        (470, 58), (544, 82), (620, 52), (692, 78), (770, 54), (846, 82),
        (920, 60), (996, 86), (1070, 64), (1146, 94), (1220, 74),
        (1298, 104), (1370, 86), (1430, 128),
        (32, 190), (72, 252), (26, 318), (86, 372), (44, 436), (112, 486),
        (58, 548), (1410, 188), (1378, 250), (1428, 314), (1364, 368),
        (1410, 438), (1348, 498), (1390, 560), (1300, 578),
        (870, 250), (1030, 222), (1124, 268), (770, 210),
        # Extra sprays tuck against the boughs and dangling blossom.
        (188, 168), (352, 142), (514, 164), (1048, 184), (1164, 212),
        (1262, 230), (1342, 268), (1402, 316), (1330, 420), (1312, 522),
        (1264, 564), (1204, 572), (884, 226), (1014, 206), (1104, 238),
        (766, 198), (116, 220), (148, 310), (66, 396), (94, 458),
        (22, 490), (40, 582), (130, 574), (1384, 566), (1226, 606),
        (996, 120), (586, 118), (284, 112),
        # Fresh sprays tucked into the upper forks and outer silhouettes.
        (118, 96), (236, 44), (404, 48), (548, 40), (686, 48),
        (820, 42), (936, 46), (1068, 54), (1206, 68), (1312, 140),
        (1396, 186), (248, 194), (448, 162), (612, 152), (980, 174),
        (1132, 196), (1268, 396), (70, 172), (1408, 280),
    ]
    for i, (bx, by) in enumerate(leaf_sites):
        base_angle = hash01(i, 6101, 6102) * 360
        for j in range(4):
            angle = base_angle + (j - 1.5) * 30 + (hash01(i, j, 6103) - 0.5) * 16
            length = 7.2 + hash01(i, j, 6104) * 7.0
            width = length * (0.42 + hash01(i, j, 6105) * 0.10)
            dark = mix_hex("#4f6d43", "#6b8751", hash01(i, j, 6106))
            light = mix_hex("#8fa75f", "#b7c581", hash01(i, j, 6112))
            ox = (hash01(i, j, 6107) - 0.5) * 13
            oy = (hash01(i, j, 6108) - 0.5) * 10
            out.append(
                _cherry_leaf(
                    bx + ox, by + oy, length, width, angle, dark, light,
                    curl=(hash01(i, j, 6113) - 0.5) * length * 0.16,
                    opacity=0.66 + hash01(i, j, 6109) * 0.26,
                )
            )
        # One soft shadow leaf sits beneath each fan for depth.
        if i % 2 == 0:
            out.append(
                _cherry_leaf(
                    bx + 2, by + 2.5, 8.5, 3.7, base_angle + 132,
                    "#48623e", "#5f7a49",
                    curl=0.6, opacity=0.52,
                )
            )
    # Extra tight buds cluster near the outer silhouette and branch ends.
    bud_sites = [
        (44, 44), (130, 26), (220, 18), (310, 12), (410, 8), (510, 8),
        (610, 10), (710, 14), (810, 18), (910, 24), (1010, 32), (1110, 40),
        (1210, 48), (1310, 60), (1400, 76),
        (18, 136), (58, 196), (16, 272), (58, 338), (26, 406), (92, 454),
        (1432, 158), (1408, 218), (1436, 282), (1400, 346), (1428, 406),
        (1376, 470), (1322, 532), (1264, 574), (1206, 560),
        (882, 240), (1020, 232), (1122, 258), (770, 204), (856, 300),
        (900, 356), (1400, 400), (1446, 462), (1318, 552), (1248, 584),
    ]
    for i, (x, y) in enumerate(bud_sites):
        for j in range(2):
            px = x + (hash01(i, j, 6201) - 0.5) * 12
            py = y + (hash01(i, j, 6202) - 0.5) * 10
            ang = hash01(i, j, 6203) * 360
            out.append(
                f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{1.4 + hash01(i, j, 6204) * 1.0:.1f}" ry="{2.4 + hash01(i, j, 6205) * 1.2:.1f}" '
                f'transform="rotate({ang:.0f} {px:.1f} {py:.1f})" fill="{mix_hex("#e588a7", "#f7bfd2", hash01(i, j, 6206))}" opacity=".82"/>'
            )
            out.append(f'<circle cx="{px:.1f}" cy="{py - 2.2:.1f}" r="0.7" fill="#b25f80" opacity=".48"/>')
    # Short strings of blossom hang from the top bough into the open sky.
    for i, (sx, sy, drop) in enumerate([(432, 128, 34), (738, 118, 28), (1156, 150, 32), (258, 98, 26), (1008, 126, 24)]):
        out.append(f'<path d="M {sx} {sy} q 2 {drop * 0.5:.1f} -1 {drop:.1f}" fill="none" stroke="#8a6268" stroke-width="1.0" opacity=".48"/>')
        for j in range(3):
            y = sy + drop * (0.35 + j * 0.3)
            x = sx + (j % 2) * 4 - 1
            variant = ["blossom-a", "blossom-b", "blossom-c"][(i + j) % 3]
            out.append(
                f'<use href="#{variant}" transform="translate({x:.1f} {y:.1f}) scale({0.5 - j * 0.06:.2f}) rotate({(i * 47 + j * 71) % 360})" opacity=".82"/>'
            )
    # A few flower sprays sit directly on those boughs.
    for i, (x, y) in enumerate([
        (110, 64), (210, 72), (300, 80), (410, 88), (520, 94), (640, 102),
        (750, 110), (860, 106), (980, 112), (1080, 122), (1180, 132),
        (1260, 150), (1340, 190), (1330, 300), (1360, 430), (1310, 530),
        (120, 160), (60, 280), (80, 380), (132, 470), (1410, 250),
        (1380, 350), (1408, 470), (1280, 574),
    ]):
        for j in range(3):
            variant = ["blossom-a", "blossom-b", "blossom-c"][(i + j) % 3]
            out.append(
                f'<use href="#{variant}" transform="translate({x + (j - 1) * 7} {y + (j % 2) * 5}) scale({0.5 + j * 0.08:.2f}) rotate({(i * 31 + j * 53) % 360})" opacity=".58"/>'
            )
    # Drifting petals cross the sky and settle over the lake.
    for i in range(34):
        x = 40 + hash01(i, 171, 5130) * (W - 80)
        y = 100 + hash01(i, 172, 5131) * 790
        size = 4 + hash01(i, 173, 5132) * 6
        angle = hash01(i, 174, 5133) * 360
        out.append(petal(x, y, size, size * 0.42, angle, "#f9d7e2", 0.35 + hash01(i, 175, 5134) * 0.35))
    for i in range(8):
        x = 260 + hash01(i, 181, 5140) * 760
        y = 700 + hash01(i, 182, 5141) * 200
        out.append(
            f'<ellipse cx="{x:.1f}" cy="{y + 3:.1f}" rx="{7 + hash01(i, 183, 5142) * 5:.1f}" ry="1.6" fill="none" stroke="#dfeef5" stroke-width="1" opacity=".28"/>'
        )
        out.append(petal(x, y, 5 + hash01(i, 184, 5143) * 4, 2.4, hash01(i, 185, 5144) * 360, "#f7c9d9", 0.72))
    return "".join(out)


def draw_low_blossoms():
    """Airy flower sprays dangling from the tips of the framing boughs."""
    out = []
    stems = [
        # Left cascade.
        ([(76, 236), (56, 286), (44, 330), (58, 362), (74, 392), (54, 424), (30, 452)]),
        ([(96, 390), (106, 430), (96, 468), (120, 498), (142, 520)]),
        ([(44, 430), (52, 482), (54, 526), (40, 550), (28, 570)]),
        # Sprays hanging from the branch tips over the open sky.
        ([(884, 206), (876, 246), (858, 286), (878, 312), (892, 338), (862, 358), (820, 382)]),
        ([(1010, 196), (1017, 222), (1024, 246), (1028, 264)]),
        ([(1100, 220), (1114, 254), (1130, 288)]),
        ([(760, 188), (764, 208), (762, 230)]),
        # Short stems tuck into the right-hand canopy.
        ([(1340, 486), (1310, 526), (1282, 560), (1268, 584), (1250, 604)]),
        ([(1340, 486), (1352, 540), (1370, 572)]),
        ([(1372, 404), (1416, 420), (1462, 420)]),
        ([(1372, 404), (1418, 456), (1450, 520), (1434, 582)]),
    ]
    for i, points in enumerate(stems):
        path = smooth_path(points)
        out.append(
            f'<path d="{path}" fill="none" stroke="{mix_hex("#4a333b", "#6a4a55", hash01(i, 5301, 5302))}" '
            f'stroke-width="{1.0 + hash01(i, 5303, 5304) * 0.6:.1f}" stroke-linecap="round" opacity=".48"/>'
        )
        for j in range(1, len(points) - 1, 3):
            x, y = points[j]
            out.append(
                f'<path d="M {x} {y} q 6 -4 10 -10" fill="none" stroke="#5a3d47" '
                f'stroke-width="0.9" stroke-linecap="round" opacity=".42"/>'
            )
    clumps = [
        # Left cascade.
        (44, 330, 24, 14), (58, 358, 13, 8), (74, 392, 22, 13),
        (54, 422, 12, 8), (30, 452, 18, 11), (96, 468, 22, 13),
        (112, 494, 12, 8), (142, 520, 18, 11), (54, 526, 18, 11),
        (40, 550, 11, 7), (28, 570, 14, 9),
        # Branch-tip sprays.
        (858, 286, 17, 11), (874, 252, 10, 7), (878, 312, 10, 7),
        (892, 338, 16, 10), (846, 356, 10, 7), (820, 382, 15, 10),
        (1024, 246, 16, 10), (1017, 222, 9, 6), (1028, 264, 9, 6),
        (1130, 288, 15, 10), (1114, 254, 9, 6), (762, 230, 14, 9),
        # Right rail and lower cascade.
        (1282, 560, 26, 16), (1344, 510, 28, 17), (1402, 452, 25, 15),
        (1450, 520, 24, 14), (1370, 572, 20, 13), (1250, 604, 18, 11),
        (1316, 608, 19, 12), (1214, 592, 16, 10), (1434, 582, 20, 12),
        (1400, 386, 20, 13), (1462, 420, 18, 12), (1310, 536, 14, 9),
        (1424, 486, 14, 9), (1358, 542, 13, 8), (1286, 582, 12, 8),
        (1398, 542, 14, 9), (1460, 552, 13, 8), (1326, 586, 11, 7),
        (1362, 602, 12, 8), (1240, 580, 10, 7),
    ]
    for i, (cx, cy, rx, ry) in enumerate(clumps):
        # Airy sprays: a soft rosy base, overlapping lobes, then crisp blooms.
        out.append(
            f'<path d="{organic_blob(cx, cy, rx, ry, 5300 + i, 12, 0.18, 4)}" fill="#f0aec5" opacity=".58"/>'
        )
        for k in range(3):
            ang = hash01(i, k, 5430) * math.tau
            rad = 0.32 + hash01(i, k, 5431) * 0.34
            lx = cx + math.cos(ang) * rx * rad
            ly = cy + math.sin(ang) * ry * rad
            out.append(
                f'<path d="{organic_blob(lx, ly, rx * 0.54, ry * 0.54, 5440 + i * 5 + k, 10, 0.18, 4)}" '
                f'fill="{mix_hex("#f4b9ce", "#fbe0ea", hash01(i, k, 5432))}" opacity=".62"/>'
            )
        out.append(
            f'<path d="{organic_blob(cx + rx * 0.18, cy + ry * 0.28, rx * 0.70, ry * 0.44, 5400 + i, 10, 0.18, 4)}" fill="#cf7fa0" opacity=".24"/>'
        )
        out.append(
            f'<path d="{organic_blob(cx - rx * 0.16, cy - ry * 0.24, rx * 0.52, ry * 0.36, 5350 + i, 10, 0.18, 4)}" fill="#fbe4ed" opacity=".44"/>'
        )
        for j in range(9):
            x = cx + (hash01(i, j, 5410) - 0.5) * rx * 1.72
            y = cy + (hash01(i, j, 5411) - 0.5) * ry * 1.72
            variant = ["blossom-a", "blossom-b", "blossom-a", "blossom-c",
                       "blossom-d", "blossom-e"][(i * 2 + j) % 6]
            scale = 0.36 + hash01(i, j, 5412) * 0.40
            out.append(
                f'<use href="#{variant}" transform="translate({x:.1f} {y:.1f}) scale({scale:.2f}) rotate({hash01(i, j, 5413) * 360:.0f})" opacity="{0.58 + hash01(i, j, 5414) * 0.34:.2f}"/>'
            )
        for j in range(3):
            x = cx + (hash01(i, j, 5420) - 0.5) * rx * 1.25
            y = cy + (hash01(i, j, 5423) - 0.5) * ry * 1.1
            ang = 20 + hash01(i, j, 5424) * 140
            out.append(
                f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{1.2 + hash01(i, j, 5425) * 0.6:.1f}" '
                f'ry="{2.4 + hash01(i, j, 5426) * 0.9:.1f}" transform="rotate({ang:.0f} {x:.1f} {y:.1f})" '
                f'fill="{mix_hex("#e588a7", "#f7bfd2", hash01(i, j, 5422))}" opacity=".82"/>'
            )
            out.append(f'<circle cx="{x:.1f}" cy="{y - 2.0:.1f}" r="0.62" fill="#b25f80" opacity=".52"/>')
        if i % 2 == 0:
            px = cx + (hash01(i, 5510, 5511) - 0.5) * rx * 1.8
            py = cy + ry + 8 + hash01(i, 5512, 5513) * 14
            out.append(petal(px, py, 4.2, 1.8, 40 + hash01(i, 5514, 5515) * 80, "#f7c9d9", 0.62))
    # Fresh leaves nestle among the hanging sprays and along their stems.
    for i, (cx, cy, rx, ry) in enumerate(clumps):
        if i % 2 == 0:
            for j in range(2):
                lx = cx + (hash01(i, j, 5520) - 0.5) * rx * 1.55
                ly = cy + (hash01(i, j, 5521) - 0.5) * ry * 1.2
                length = 7.4 + hash01(i, j, 5523) * 4.6
                dark = mix_hex("#557348", "#708c56", hash01(i, j, 5524))
                light = mix_hex("#98b069", "#bcc986", hash01(i, j, 5525))
                out.append(
                    _cherry_leaf(
                        lx, ly, length, length * (0.42 + hash01(i, j, 5529) * 0.08),
                        hash01(i, j, 5522) * 360, dark, light,
                        curl=(hash01(i, j, 5526) - 0.5) * 1.6,
                        opacity=0.68 + hash01(i, j, 5527) * 0.24,
                    )
                )
    for i, points in enumerate(stems):
        for j, idx in enumerate((1, len(points) - 2)):
            if (i + j) % 2:
                continue
            x, y = points[idx]
            p0 = points[max(0, idx - 1)]
            p1 = points[min(len(points) - 1, idx + 1)]
            tangent = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
            angle = tangent + (62 if (i + j) % 4 == 0 else -62)
            length = 6.8 + hash01(i, j, 5530) * 3.8
            out.append(
                _cherry_leaf(
                    x + 1.5, y - 0.8, length, length * 0.46, angle,
                    mix_hex("#557348", "#6e8a54", hash01(i, j, 5531)),
                    mix_hex("#95ae66", "#b9c682", hash01(i, j, 5532)),
                    curl=0.5 if j == 0 else -0.5, opacity=0.72,
                )
            )
    return "".join(out)


def draw_water_detail():
    out = []
    # Cloudlight smears across the eastern water, wider as they near us.
    for i in range(9):
        x = 900 + hash01(i, 221, 6300) * 400
        y = HORIZON + 15 + i * (11 + i * 1.8)
        out.append(
            f'<path d="M {x:.1f} {y:.1f} q {34 + i * 4:.1f} {-2 - i * 0.2:.1f} {68 + i * 8:.1f} 0 t {68 + i * 8:.1f} 0" '
            f'fill="none" stroke="#ffeff0" stroke-width="{3.2 + i * 0.8 + hash01(i, 222, 6301) * 5:.1f}" '
            f'stroke-linecap="round" opacity="{0.05 + hash01(i, 223, 6302) * 0.045:.3f}"/>'
        )
    # Perspective ripples: fine near the horizon, broad and soft up close.
    for i in range(78):
        depth = hash01(i, 232, 6311) ** 1.52
        y = HORIZON + 30 + depth * (H - HORIZON - 44)
        x = hash01(i, 231, 6310) * (W + 120) - 60
        rx = 7 + depth * 58 + hash01(i, 233, 6312) * 14
        thick = 0.55 + depth * 1.25
        amp = 1.0 + depth * 2.8
        out.append(
            f'<path d="M {x - rx:.1f} {y:.1f} q {rx:.1f} {-amp:.1f} {rx * 2:.1f} 0" '
            f'fill="none" stroke="{mix_hex("#d6ebf5", "#fff6ef", hash01(i, 236, 6315))}" '
            f'stroke-width="{thick:.2f}" stroke-linecap="round" '
            f'opacity="{0.065 + hash01(i, 235, 6314) * 0.075 + depth * 0.035:.3f}"/>'
        )
        if i % 2 == 0:
            out.append(
                f'<path d="M {x - rx * 0.82:.1f} {y + thick * 1.25:.1f} q {rx * 0.82:.1f} {amp * 0.8:.1f} {rx * 1.64:.1f} 0" '
                f'fill="none" stroke="#1f486d" stroke-width="{thick * 0.85:.2f}" stroke-linecap="round" '
                f'opacity="{0.045 + depth * 0.045:.3f}"/>'
            )
    # Directional chop marks and small bright crests near the viewer.
    for i in range(48):
        depth = hash01(i, 238, 6317) ** 1.35
        x = hash01(i, 237, 6316) * (W + 80) - 40
        y = HORIZON + 74 + depth * (H - HORIZON - 118)
        length = 5 + hash01(i, 239, 6318) * (16 + depth * 24)
        out.append(
            f'<path d="M {x:.1f} {y:.1f} h {length:.1f}" stroke="#254f74" '
            f'stroke-width="{0.5 + depth * 0.65:.2f}" stroke-linecap="round" '
            f'opacity="{0.07 + depth * 0.055 + hash01(i, 245, 6324) * 0.05:.3f}"/>'
        )
        if i % 3 == 0:
            out.append(
                f'<path d="M {x + length * 0.16:.1f} {y - 1.3 - depth:.1f} q {length * 0.34:.1f} {-0.5:.1f} {length * 0.62:.1f} 0" '
                f'fill="none" stroke="#d9ecf5" stroke-width="{0.5 + depth * 0.45:.2f}" stroke-linecap="round" '
                f'opacity="{0.10 + depth * 0.07:.3f}"/>'
            )
    # Cat's-paws: loose ruffles where a light breeze crosses the open lake.
    for pi, (pcx, pcy, prx, pry, tilt, op) in enumerate([
        (246, 772, 196, 34, -0.10, 0.20),
        (966, 804, 172, 30, 0.06, 0.18),
        (486, 886, 184, 32, 0.03, 0.15),
    ]):
        for i in range(18):
            u = hash01(i, 271 + pi, 6380) * 2 - 1
            v = hash01(i, 272 + pi, 6381) * 2 - 1
            if u * u + v * v > 1.0:
                continue
            x = pcx + u * prx + v * pry * tilt
            y = pcy + v * pry
            patch_len = 12 + hash01(i, 273 + pi, 6382) * 30
            tone = "#d6eaf5" if i % 3 == 0 else "#245175"
            out.append(
                f'<path d="M {x - patch_len * 0.5:.1f} {y:.1f} q {patch_len * 0.25:.1f} '
                f'{-1.2 - hash01(i, 274 + pi, 6383) * 1.4:.1f} {patch_len * 0.5:.1f} 0 '
                f't {patch_len * 0.5:.1f} 0" fill="none" stroke="{tone}" '
                f'stroke-width="{0.6 + hash01(i, 275 + pi, 6384) * 0.9:.2f}" stroke-linecap="round" '
                f'opacity="{op * (0.55 + hash01(i, 276 + pi, 6385) * 0.65):.3f}"/>'
            )
    # A few tiny dark troughs under the ruffles anchor them to the surface.
    for i, (x, y, span) in enumerate([
        (204, 781, 38), (286, 766, 44), (964, 803, 34), (1018, 811, 30),
        (430, 893, 42), (524, 881, 36),
    ]):
        out.append(
            f'<path d="M {x - span * 0.5:.1f} {y:.1f} q {span * 0.25:.1f} 1.4 {span * 0.5:.1f} 0 '
            f't {span * 0.5:.1f} 0" fill="none" stroke="#1c4569" stroke-width="1.2" '
            f'stroke-linecap="round" opacity=".12"/>'
        )
    # Boat wakes: soft rings around each hull and a faint trailing V.
    boats_water = [
        (884 + 17, 648 + 9 + 11.0, 34, -1),
        (988 + 13, 648 + 15 + 8.5, 26, 1),
        (1036 + 15, 648 + 7 + 8.8, 30, -1),
    ]
    for i, (cx, cy, length, drift) in enumerate(boats_water):
        for k in range(3):
            rx = length * 0.66 + k * 7.5 + i * 2
            ry = 1.5 + k * 0.8
            out.append(
                f'<ellipse cx="{cx + drift * k * 1.5:.1f}" cy="{cy + 1.2 + k * 0.7:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
                f'fill="none" stroke="#dceef6" stroke-width="{0.95 - k * 0.18:.2f}" opacity="{0.25 - k * 0.06:.2f}"/>'
            )
        # Faint V-shaped wake trails behind each hull.
        sx = cx - length * 0.52
        for sign in (-1, 1):
            out.append(
                f'<path d="M {sx:.1f} {cy + 0.4:.1f} Q {sx - length * 0.62:.1f} {cy + sign * 1.6:.1f} '
                f'{sx - length * 1.28:.1f} {cy + sign * (4.5 + i):.1f}" fill="none" stroke="#e3f1f7" '
                f'stroke-width="0.85" stroke-linecap="round" opacity=".20"/>'
            )
        out.append(
            f'<path d="M {cx - length * 0.40:.1f} {cy + 1.2:.1f} Q {cx:.1f} {cy + 3.2:.1f} {cx + length * 0.44:.1f} {cy + 1.0:.1f}" '
            f'fill="none" stroke="#f4fafb" stroke-width="1.0" stroke-linecap="round" opacity=".24"/>'
        )
    # Petals resting on the lake, each with a small ring and soft shadow.
    for i in range(16):
        x = 40 + hash01(i, 241, 6320) * (W - 80)
        y = HORIZON + 76 + hash01(i, 242, 6321) * (H - HORIZON - 112)
        size = 4 + hash01(i, 243, 6322) * 4.5
        out.append(
            f'<ellipse cx="{x + 0.6:.1f}" cy="{y + size * 0.62:.1f}" rx="{size * 0.9:.1f}" ry="{size * 0.28:.1f}" '
            f'fill="#1d466b" opacity=".16"/>'
        )
        out.append(
            f'<ellipse cx="{x:.1f}" cy="{y + size * 0.58:.1f}" rx="{size * 2.5:.1f}" ry="{size * 0.72:.1f}" '
            f'fill="none" stroke="#e7f4f9" stroke-width="0.9" opacity=".30"/>'
        )
        tone = ["#f9d3df", "#f6c2d3", "#fce6ed"][i % 3]
        out.append(petal(x, y, size, size * 0.42, hash01(i, 244, 6323) * 360, tone, 0.74))
    # Sun glitter: a warm column of broken chips below the bright cloud bank.
    for i in range(34):
        depth = hash01(i, 256, 6336) ** 1.45
        x = 1150 + (hash01(i, 251, 6330) - 0.5) * (70 + depth * 190)
        y = HORIZON + 14 + depth * 184
        r = 0.6 + hash01(i, 253, 6332) * (1.1 + depth * 1.4)
        out.append(
            f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r * (1.7 + depth):.1f}" ry="{r * 0.48:.1f}" '
            f'fill="#fff8ec" opacity="{0.16 + hash01(i, 254, 6333) * 0.34 + depth * 0.10:.2f}"/>'
        )
    for i in range(16):
        depth = hash01(i, 262, 6341) ** 1.3
        x = 1150 + (hash01(i, 261, 6340) - 0.5) * (60 + depth * 200)
        y = HORIZON + 22 + depth * 170
        length = (5 + hash01(i, 263, 6342) * 12) * (0.7 + depth)
        out.append(
            f'<path d="M {x:.1f} {y:.1f} h {length:.1f}" stroke="#fffaf0" '
            f'stroke-width="{0.9 + depth * 0.5:.2f}" stroke-linecap="round" '
            f'opacity="{0.20 + hash01(i, 264, 6343) * 0.24:.2f}"/>'
        )
    # A scatter of sparkle where the summit reflection meets the light.
    for i in range(42):
        x = CX - 240 + hash01(i, 251, 6330) * 480
        y = HORIZON + 64 + hash01(i, 252, 6331) * 220
        r = 0.7 + hash01(i, 253, 6332) * 1.5
        out.append(
            f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r * 1.9:.1f}" ry="{r * 0.55:.1f}" fill="#fff8ee" '
            f'opacity="{0.16 + hash01(i, 254, 6333) * 0.34:.2f}"/>'
        )
    for i in range(12):
        x = CX - 190 + hash01(i, 261, 6340) * 380
        y = HORIZON + 84 + hash01(i, 262, 6341) * 190
        length = 6 + hash01(i, 263, 6342) * 18
        out.append(
            f'<path d="M {x:.1f} {y:.1f} h {length:.1f}" stroke="#fffaf0" stroke-width="1.1" '
            f'stroke-linecap="round" opacity="{0.20 + hash01(i, 264, 6343) * 0.26:.2f}"/>'
        )
    # Petals drift in loose lines and collect against the near bank.
    for i in range(28):
        x = 60 + hash01(i, 271, 6350) * (W - 120)
        y = HORIZON + 120 + hash01(i, 272, 6351) * (H - HORIZON - 175)
        size = 3.2 + hash01(i, 273, 6352) * 3.2
        out.append(
            f'<ellipse cx="{x:.1f}" cy="{y + size * 0.62:.1f}" rx="{size * 0.8:.1f}" ry="0.7" fill="#1d466b" opacity=".12"/>'
        )
        out.append(petal(x, y, size, 1.6, hash01(i, 274, 6353) * 360,
                         mix_hex("#f7cede", "#fff0f5", hash01(i, 275, 6354)), 0.44 + hash01(i, 276, 6355) * 0.26))
    for i in range(14):
        x = 90 + hash01(i, 281, 6360) * 420
        y = H - 74 + hash01(i, 282, 6361) * 52
        out.append(petal(x, y, 3.6 + hash01(i, 283, 6362) * 2.6, 1.7, 20 + hash01(i, 284, 6363) * 60,
                         "#f9d7e2", 0.55 + hash01(i, 285, 6364) * 0.2))
    # Tall reeds screen the lower corners and cast thin shadows on the water.
    for ci, (bx, base, side) in enumerate([(16, H - 6, 1), (1424, H - 10, -1)]):
        out.append(
            f'<ellipse cx="{bx + side * 24:.1f}" cy="{base + 1:.1f}" rx="46" ry="4.5" fill="#17364f" opacity=".18"/>'
        )
        for j in range(9):
            lean = side * (6 + j * 2.4) + (hash01(ci, j, 6370) - 0.5) * 6
            h = 56 + hash01(ci, j, 6371) * 82 + (14 if j == 4 else 0)
            tipx = bx + j * 1.4 + lean
            tipy = base - h
            tone = mix_hex("#385442", "#7f966b", hash01(ci, j, 6372))
            out.append(
                f'<path d="M {bx + j * 1.6:.1f} {base} Q {bx + lean * 0.3:.1f} {base - h * 0.6:.1f} {tipx:.1f} {tipy:.1f}" '
                f'fill="none" stroke="{tone}" stroke-width="{1.0 + hash01(ci, j, 6373) * 0.8:.1f}" stroke-linecap="round" opacity=".80"/>'
            )
            out.append(
                f'<path d="M {bx + j * 1.6:.1f} {base} q {-side * (4 + j):.1f} {-h * 0.34:.1f} {-side * (9 + j * 2):.1f} {-h * 0.46:.1f}" '
                f'fill="none" stroke="{tone}" stroke-width="0.9" stroke-linecap="round" opacity=".5"/>'
            )
            # A few reed stems carry a dark seed head.
            if j in (2, 4, 6):
                out.append(
                    f'<ellipse cx="{tipx + side * 0.8:.1f}" cy="{tipy + 3:.1f}" rx="1.7" ry="5.2" '
                    f'transform="rotate({side * 8} {tipx:.1f} {tipy:.1f})" fill="#6b5a3e" opacity=".72"/>'
                )
    # Small whorls where the current turns, drawn as paired light and dark arcs.
    for i, (x, y, rx) in enumerate([
        (392, 812, 24), (704, 888, 28), (1112, 786, 22), (256, 748, 17), (560, 862, 20),
    ]):
        out.append(
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{rx * 0.16:.1f}" fill="none" stroke="#dceef6" '
            f'stroke-width="0.85" opacity=".20"/>'
        )
        out.append(
            f'<path d="M {x - rx * 0.72:.1f} {y + 2.4:.1f} q {rx * 0.72:.1f} {rx * 0.16:.1f} {rx * 1.44:.1f} 0" '
            f'fill="none" stroke="#245075" stroke-width="0.9" stroke-linecap="round" opacity=".12"/>'
        )
    return "".join(out)

def draw_near_shore():
    """A low pebbled shoreline anchors the bottom of the frame."""
    edge = [
        (-40, 936), (130, 922), (300, 940), (470, 930), (640, 946),
        (810, 928), (980, 934), (1150, 914), (1310, 904), (1480, 916),
    ]
    edge_path = smooth_path(edge)
    bank = edge_path + " L 1480 980 L -40 980 Z"

    def edge_y(x):
        for (x0, y0), (x1, y1) in zip(edge, edge[1:]):
            if x0 <= x <= x1:
                return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
        return edge[-1][1]

    out = [
        f'<defs>'
        f'<linearGradient id="near-bank" gradientUnits="userSpaceOnUse" x1="0" y1="900" x2="0" y2="960">'
        f'<stop offset="0" stop-color="#4b5a45"/>'
        f'<stop offset=".48" stop-color="#334437"/>'
        f'<stop offset="1" stop-color="#1a2620"/>'
        f'</linearGradient>'
        f'<clipPath id="near-clip"><path d="{bank}"/></clipPath>'
        f'</defs>'
        f'<path d="{bank}" fill="url(#near-bank)"/>'
        f'<path d="{bank}" fill="#101a13" opacity=".28" transform="translate(0 7)"/>'
        f'<path d="{edge_path}" fill="none" stroke="#b7c6b0" stroke-width="1.8" stroke-linecap="round" opacity=".34"/>'
        f'<path d="{edge_path}" fill="none" stroke="#e8f2e9" stroke-width="1.2" stroke-linecap="round" opacity=".26" transform="translate(0 -2)"/>'
    ]
    # Pebbles and moss, clipped to the bank.
    out.append('<g clip-path="url(#near-clip)">')
    # Soft moss and soil sweeps keep the bank face from reading as flat green.
    for i in range(22):
        x = -20 + hash01(i, 371, 6490) * (W + 40)
        y = 914 + hash01(i, 372, 6491) * 52
        rx = 34 + hash01(i, 373, 6492) * 92
        ry = 4 + hash01(i, 374, 6493) * 10
        tone = mix_hex("#243329", "#60774f", hash01(i, 375, 6494))
        out.append(
            f'<path d="{organic_blob(x, y, rx, ry, 6495 + i, 12, 0.18, 5)}" fill="{tone}" '
            f'opacity="{0.16 + hash01(i, 376, 6495) * 0.16:.2f}"/>'
        )
    # Wet shingle just below the waterline, then a damp shadow seam.
    out.append(
        f'<path d="{edge_path}" fill="none" stroke="#8a8d74" stroke-width="8" '
        f'stroke-linecap="round" opacity=".40" transform="translate(0 3.4)"/>'
    )
    out.append(
        f'<path d="{edge_path}" fill="none" stroke="#74816a" stroke-width="4" '
        f'stroke-linecap="round" opacity=".35" transform="translate(0 10)"/>'
    )
    out.append(
        f'<path d="{edge_path}" fill="none" stroke="#1d2a22" stroke-width="6" '
        f'stroke-linecap="round" opacity=".26" transform="translate(0 17)"/>'
    )
    # A worn footpath follows the crown of the bank.
    out.append(f'<path d="M -20 922 Q 210 908 430 924 T 880 916 Q 1120 906 1460 916" fill="none" stroke="#8d9983" stroke-width="9" stroke-linecap="round" opacity=".16"/>')
    out.append(f'<path d="M -20 922 Q 210 908 430 924 T 880 916 Q 1120 906 1460 916" fill="none" stroke="#b7c6b0" stroke-width="3.4" stroke-linecap="round" opacity=".18"/>')
    for i in range(86):
        x = hash01(i, 301, 6400) * (W + 40) - 20
        y = 906 + hash01(i, 302, 6401) * 58
        rx = 1.8 + hash01(i, 303, 6402) * 6.4
        ry = rx * (0.32 + hash01(i, 304, 6403) * 0.30)
        tone = mix_hex("#5b6a57", "#939e88", hash01(i, 305, 6404))
        out.append(
            f'<path d="{organic_blob(x, y, rx, ry, 6410 + i, 10, 0.18, 4)}" fill="{tone}" opacity="{0.42 + hash01(i, 306, 6405) * 0.34:.2f}"/>'
        )
        if i % 4 == 0:
            out.append(
                f'<path d="{organic_blob(x - rx * 0.2, y - ry * 0.3, rx * 0.42, ry * 0.3, 6510 + i, 8, 0.2, 4)}" fill="#c3cdb8" opacity=".22"/>'
            )
        if i % 5 == 0:
            # A pebble resting in a soft socket shadow.
            out.append(
                f'<ellipse cx="{x + rx * 0.16:.1f}" cy="{y + ry * 0.72:.1f}" rx="{rx * 0.94:.1f}" ry="{ry * 0.55:.1f}" '
                f'fill="#1e2b23" opacity=".18"/>'
            )
    # Fine wet grit speckles gather along the shingle rim.
    for i in range(66):
        x = hash01(i, 391, 6510) * (W + 30) - 15
        y = edge_y(x) + 1.5 + hash01(i, 392, 6511) ** 1.6 * 9
        rx = 1.0 + hash01(i, 393, 6512) * 2.8
        tone = mix_hex("#7d8770", "#b8c0a6", hash01(i, 394, 6513))
        out.append(
            f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{rx * 0.42:.1f}" '
            f'fill="{tone}" opacity="{0.30 + hash01(i, 395, 6514) * 0.30:.2f}"/>'
        )
    # Grass blades gather in tufts and a few tiny flowers.
    for i in range(38):
        x = hash01(i, 311, 6420) * W
        y = 918 + hash01(i, 312, 6421) * 40
        h = 5 + hash01(i, 313, 6422) * 14
        lean = (hash01(i, 314, 6423) - 0.5) * 7
        out.append(
            f'<path d="M {x:.1f} {y:.1f} Q {x + lean * 0.4:.1f} {y - h * 0.55:.1f} {x + lean:.1f} {y - h:.1f}" '
            f'fill="none" stroke="{mix_hex("#52684c", "#8fa273", hash01(i, 315, 6424))}" stroke-width="{0.7 + hash01(i, 316, 6425) * 1.0:.1f}" '
            f'stroke-linecap="round" opacity=".72"/>'
        )
    for i in range(15):
        cx = 30 + hash01(i, 321, 6520) * (W - 60)
        cy = 926 + hash01(i, 322, 6521) * 26
        for j in range(5):
            lean = (j - 2) * 2.6 + (hash01(i, j, 6522) - 0.5) * 3.4
            h = 8 + hash01(i, j, 6523) * 12
            base_x = cx + (j - 2) * 1.5
            out.append(
                f'<path d="M {base_x:.1f} {cy:.1f} Q {base_x + lean * 0.35:.1f} {cy - h * 0.6:.1f} '
                f'{base_x + lean:.1f} {cy - h:.1f}" fill="none" '
                f'stroke="{mix_hex("#455d43", "#8ca270", hash01(i, j, 6524))}" '
                f'stroke-width="{0.8 + hash01(i, j, 6525) * 0.6:.1f}" stroke-linecap="round" opacity=".78"/>'
            )
    for i in range(10):
        x = 80 + hash01(i, 321, 6430) * (W - 160)
        y = 924 + hash01(i, 322, 6431) * 30
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{1.2 + hash01(i, 323, 6432) * 1.2:.1f}" fill="#f7cede" opacity=".72"/>')
    # Small wildflowers in white and gold.
    for i in range(26):
        x = 40 + hash01(i, 361, 6480) * (W - 80)
        y = 918 + hash01(i, 362, 6481) * 36
        if i % 2:
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{0.9 + hash01(i, 363, 6482) * 0.8:.1f}" fill="#fff6e0" opacity=".85"/>')
            out.append(f'<circle cx="{x - 0.8:.1f}" cy="{y + 0.6:.1f}" r="0.7" fill="#f5cd86" opacity=".9"/>')
        else:
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{0.8 + hash01(i, 364, 6483) * 0.7:.1f}" fill="#fdfbf4" opacity=".8"/>')
    # Seed heads nod over the grass.
    for i, (x, y) in enumerate([(160, 930), (560, 938), (1244, 916)]):
        for j in range(3):
            out.append(
                f'<path d="M {x + j * 2:.1f} {y:.1f} q {j - 1:.1f} -10 {2 - j:.1f} -18" fill="none" stroke="#7e8b76" '
                f'stroke-width="0.9" stroke-linecap="round" opacity=".6"/>'
            )
            out.append(f'<ellipse cx="{x + j * 2 + 2 - j:.1f}" cy="{y - 19:.1f}" rx="1.4" ry="2.2" fill="#a9b58f" opacity=".6"/>')
    out.append('</g>')
    # A soft lap shadow and broken foam tickle the waterline before the stones.
    out.append(
        f'<path d="{edge_path}" fill="none" stroke="#1c3d5c" stroke-width="3.0" '
        f'stroke-linecap="round" opacity=".20" transform="translate(0 -1.6)"/>'
    )
    for i in range(18):
        x = 36 + hash01(i, 341, 6450) * (W - 72)
        y = edge_y(x) - 2.2 + hash01(i, 342, 6451) * 2.2
        span = 12 + hash01(i, 343, 6452) * 26
        if i % 5 == 0:
            out.append(
                f'<ellipse cx="{x:.1f}" cy="{y - 0.6:.1f}" rx="{span * 0.72:.1f}" ry="1.4" '
                f'fill="none" stroke="#dceef6" stroke-width="0.8" opacity=".20"/>'
            )
        else:
            out.append(
                f'<path d="M {x - span:.1f} {y:.1f} q {span * 0.5:.1f} {-2.2:.1f} {span:.1f} -0.2 '
                f't {span:.1f} 0.2" fill="none" stroke="#eaf3e9" '
                f'stroke-width="{1.0 + hash01(i, 344, 6453) * 0.8:.1f}" stroke-linecap="round" '
                f'opacity="{0.18 + hash01(i, 345, 6454) * 0.15:.2f}"/>'
            )
    # A few larger wet stones break the top edge, with moss and wet sheen.
    for i, (x, y, rx, ry) in enumerate([
        (86, 944, 21, 10), (300, 938, 17, 8), (420, 928, 11, 6),
        (760, 928, 14, 7), (1040, 930, 19, 9), (1200, 914, 15, 7),
        (1340, 906, 11, 6), (1380, 938, 22, 10),
    ]):
        out.append(
            f'<ellipse cx="{x - 3}" cy="{y + 3}" rx="{rx * 1.08:.1f}" ry="{ry * 0.55:.1f}" fill="#1d3c58" opacity=".22"/>'
        )
        if i % 2 == 0:
            out.append(
                f'<ellipse cx="{x}" cy="{y + ry * 0.8:.1f}" rx="{rx * 1.24:.1f}" ry="{ry * 0.42:.1f}" '
                f'fill="none" stroke="#dceef5" stroke-width="0.85" opacity=".20"/>'
            )
        out.append(
            f'<path d="{organic_blob(x, y, rx, ry, 6440 + i, 10, 0.16, 5)}" fill="{mix_hex("#606d5b", "#8e9983", hash01(i, 331, 6441))}" opacity=".92"/>'
        )
        out.append(
            f'<path d="{organic_blob(x - rx * 0.15, y - ry * 0.35, rx * 0.55, ry * 0.34, 6460 + i, 8, 0.18, 4)}" fill="#b8c2ad" opacity=".38"/>'
        )
        # Thin wet glint along the crown and a moss cushion on some stones.
        out.append(
            f'<path d="M {x - rx * 0.70:.1f} {y - ry * 0.16:.1f} Q {x - rx * 0.30:.1f} {y - ry * 0.94:.1f} '
            f'{x + rx * 0.36:.1f} {y - ry * 0.62:.1f}" fill="none" stroke="#eef5e8" '
            f'stroke-width="1.1" stroke-linecap="round" opacity=".40"/>'
        )
        if i % 3 == 0:
            out.append(
                f'<path d="{organic_blob(x - rx * 0.22, y - ry * 0.56, rx * 0.42, ry * 0.30, 6480 + i, 8, 0.22, 4)}" '
                f'fill="{mix_hex("#5f7a4b", "#8aa266", hash01(i, 332, 6442))}" opacity=".68"/>'
            )
    # Fine grit and bead-like bubbles sit where water meets the shingle.
    for i in range(26):
        x = 28 + hash01(i, 351, 6460) * (W - 56)
        y = edge_y(x) - 1.4 - hash01(i, 352, 6461) * 2.6
        r = 0.6 + hash01(i, 353, 6462) * 1.1
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#f2faf8" opacity="{0.22 + hash01(i, 354, 6463) * 0.20:.2f}"/>')
    # A couple of reed clumps lean over the water.
    for i, (bx, by, s) in enumerate([(208, 934, 1.0), (1116, 918, 0.8)]):
        out.append(f'<g class="reed-clump c{i}">')
        for j in range(7):
            lean = (j - 3) * 3.2 + (hash01(i, j, 6460) - 0.5) * 3
            h = (18 + hash01(i, j, 6461) * 16) * s
            out.append(
                f'<path d="M {bx + (j - 3) * 2.2:.1f} {by:.1f} Q {bx + lean * 0.4:.1f} {by - h * 0.55:.1f} {bx + lean:.1f} {by - h:.1f}" '
                f'fill="none" stroke="{mix_hex("#455c42", "#7e9466", hash01(i, j, 6462))}" stroke-width="{0.9 + hash01(i, j, 6463) * 0.7:.1f}" '
                f'stroke-linecap="round" opacity=".78"/>'
            )
        out.append('</g>')
    # Petals that have blown onto the stones.
    for i in range(9):
        x = 60 + hash01(i, 351, 6470) * (W - 120)
        y = 936 + hash01(i, 352, 6471) * 18
        out.append(petal(x, y, 4 + hash01(i, 353, 6472) * 3, 1.7, hash01(i, 354, 6473) * 360, "#f7cede", 0.62))
    # Dark foreground grass frames the lower corners in front of the bank.
    for side, cx0 in ((1, 26), (-1, 1414)):
        for j in range(9):
            bx = cx0 + side * j * 4.8 + (hash01(side + 2, j, 6530) - 0.5) * 5
            h = 26 + hash01(side + 2, j, 6531) * 36
            lean = side * (2 + j * 1.4) + (hash01(side + 2, j, 6532) - 0.5) * 7
            tipx = bx + lean
            tipy = H + 4 - h
            tone = mix_hex("#2a4435", "#5e7a54", hash01(side + 2, j, 6533))
            out.append(
                f'<path d="M {bx:.1f} {H + 4} Q {bx + lean * 0.28:.1f} {H + 4 - h * 0.55:.1f} '
                f'{tipx:.1f} {tipy:.1f}" fill="none" stroke="{tone}" '
                f'stroke-width="{1.3 + hash01(side + 2, j, 6534) * 1.0:.1f}" stroke-linecap="round" opacity=".82"/>'
            )
            if j in (2, 5):
                out.append(
                    f'<ellipse cx="{tipx:.1f}" cy="{tipy + 5:.1f}" rx="1.7" ry="5.4" '
                    f'transform="rotate({side * 10} {tipx:.1f} {tipy:.1f})" fill="#6b5a3e" opacity=".66"/>'
                )
    # Two small butterflies work the shoreline.
    for i, (bx, by, ang) in enumerate([(346, 902, -18), (1180, 888, 14)]):
        out.append(f'<g transform="translate({bx} {by}) rotate({ang})">')
        for side in (-1, 1):
            out.append(
                f'<path d="M 0 0 q {side * 6:.1f} {-7:.1f} {side * 9:.1f} {-1:.1f} q {-side * 2:.1f} {5:.1f} {-side * 9:.1f} {1:.1f} Z" '
                f'fill="{mix_hex("#f0b45f", "#f7d68a", 0.4 + i * 0.3)}" opacity=".8"/>'
            )
        out.append('<path d="M 0 -2 v 4" stroke="#5a4638" stroke-width="0.8" stroke-linecap="round"/>')
        out.append('</g>')
    return "".join(out)


def draw_atmosphere():
    out = [
        f'<defs>'
        f'<radialGradient id="sun-glow" gradientUnits="userSpaceOnUse" cx="1110" cy="262" r="460">'
        f'<stop offset="0" stop-color="#fff6e8" stop-opacity=".30"/>'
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
        f'<radialGradient id="vignette" gradientUnits="userSpaceOnUse" cx="{CX}" cy="{HORIZON - 40}" r="900">'
        f'<stop offset=".82" stop-color="#1d2f47" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="#1d2f47" stop-opacity=".10"/>'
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
    out.append(f'<ellipse cx="{CX}" cy="{HORIZON + 130}" rx="300" ry="150" fill="#e7f2f7" opacity=".028"/>')
    out.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#grade)"/>')
    out.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#vignette)"/>')
    return "".join(out)

def turn_mist():
    """A low band of mist rolls over the lake while the seasons change."""
    return (
        '<defs>'
        '<radialGradient id="turn-mist" gradientUnits="userSpaceOnUse" cx="720" cy="632" r="760">'
        '<stop offset="0" stop-color="#f2f8fb" stop-opacity=".34"/>'
        '<stop offset=".58" stop-color="#eef6fa" stop-opacity=".16"/>'
        '<stop offset="1" stop-color="#eaf4f9" stop-opacity="0"/>'
        '</radialGradient>'
        '<radialGradient id="turn-mist-low" gradientUnits="userSpaceOnUse" cx="690" cy="676" r="620">'
        '<stop offset="0" stop-color="#e8f2f7" stop-opacity=".26"/>'
        '<stop offset=".62" stop-color="#e8f2f7" stop-opacity=".10"/>'
        '<stop offset="1" stop-color="#e8f2f7" stop-opacity="0"/>'
        '</radialGradient>'
        '</defs>'
        '<g class="turn-mist" aria-hidden="true">'
        '<ellipse cx="720" cy="632" rx="880" ry="48" fill="url(#turn-mist)"/>'
        '<ellipse cx="690" cy="676" rx="740" ry="34" fill="url(#turn-mist-low)"/>'
        '</g>'
    )


def season_breath():
    """A tinted breath of air blooms at each hand-off between seasons."""
    return (
        '<defs>'
        '<radialGradient id="breath-glow" gradientUnits="userSpaceOnUse" cx="720" cy="420" r="760">'
        '<stop offset="0" stop-color="#ffffff" stop-opacity=".30"/>'
        '<stop offset=".55" stop-color="#ffffff" stop-opacity=".12"/>'
        '<stop offset="1" stop-color="#ffffff" stop-opacity="0"/>'
        '</radialGradient>'
        '</defs>'
        '<g class="season-breath" aria-hidden="true">'
        '<rect class="breath-tint" x="0" y="0" width="1440" height="960" opacity=".16"/>'
        '<rect x="0" y="0" width="1440" height="960" fill="url(#breath-glow)" opacity=".32"/>'
        '</g>'
    )


def transition_sweep():
    """A soft diagonal band of light that crosses the card as seasons turn."""
    return (
        '<defs>'
        '<linearGradient id="sweep-light" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#fff8e8" stop-opacity="0"/>'
        '<stop offset=".42" stop-color="#fff4dc" stop-opacity=".42"/>'
        '<stop offset=".52" stop-color="#ffffff" stop-opacity=".28"/>'
        '<stop offset=".62" stop-color="#fff2da" stop-opacity=".38"/>'
        '<stop offset="1" stop-color="#fff8e8" stop-opacity="0"/>'
        '</linearGradient>'
        '</defs>'
        '<g class="season-sweep" aria-hidden="true">'
        '<rect x="370" y="-300" width="700" height="1560" fill="url(#sweep-light)" transform="rotate(-18 720 480)"/>'
        '</g>'
    )


def sun_breath():
    """A wide halo around the pale sun swells gently with the weather."""
    return (
        '<defs>'
        '<radialGradient id="sun-breath" gradientUnits="userSpaceOnUse" cx="1150" cy="250" r="210">'
        '<stop offset="0" stop-color="#fff4d8" stop-opacity=".24"/>'
        '<stop offset=".45" stop-color="#ffeccb" stop-opacity=".10"/>'
        '<stop offset="1" stop-color="#ffe8c6" stop-opacity="0"/>'
        '</radialGradient>'
        '</defs>'
        '<g class="sun-breath" aria-hidden="true">'
        '<circle cx="1150" cy="250" r="210" fill="url(#sun-breath)"/>'
        '</g>'
    )


def build_scene_head():
    return (
        draw_sky() + sun_breath() + f'<g class="cloud-drift">{draw_clouds()}</g>'
        + draw_far_ridges() + draw_fuji_body() + draw_snow() + draw_fuji_atmosphere() + draw_foot_spurs() + draw_mountain_mist()
    )


def build_shore(season="spring"):
    return season_foliage(draw_far_shore(), season)


def build_reflection(season="spring"):
    return season_foliage(draw_reflection(), season)


def build_foliage(season="spring"):
    foliage = (
        draw_canopy_depth() + draw_canopy_base() + draw_blossom_masses()
        + draw_blossom_detail() + draw_low_blossoms()
    )
    return season_foliage(foliage, season)


def water_shimmer():
    """Broken glints of sky travel across the shallow lake."""
    out = ['<g class="water-shimmer" aria-hidden="true">']
    for layer, (count, seed) in enumerate(((13, 8100), (11, 8200), (9, 8300))):
        out.append(f'<g class="shimmer-drift d{layer}">')
        for i in range(count):
            y = HORIZON + 18 + hash01(i, seed, 1) * (H - HORIZON - 64)
            x = 30 + hash01(i, seed, 2) * (W - 110)
            length = 18 + hash01(i, seed, 3) * 108
            width = 0.7 + hash01(i, seed, 4) * 1.5
            tone = ["#ffffff", "#fdf3d8", "#eaf6fd"][i % 3]
            out.append(
                f'<path d="M {x:.1f} {y:.1f} h {length:.1f}" stroke="{tone}" stroke-width="{width:.2f}" '
                f'stroke-linecap="round" opacity="{0.10 + hash01(i, seed, 5) * 0.20:.2f}"/>'
            )
        out.append('</g>')
    out.append('</g>')
    return "".join(out)


def build_scene_tail():
    return draw_water_detail() + draw_near_shore() + draw_atmosphere()


AUTUMN_LEAF_KINDS = ("maple", "ginkgo", "oak", "elm")

_AUTUMN_LEAF_SHAPES = {
    "maple": {
        "main": ("M 0 9 L -3.4 4 L -9 5.4 L -6.6 0 L -11.8 -3.2 L -5.6 -5 "
                 "L -7.6 -10.6 L -2.6 -7.4 L 0 -12.8 L 2.6 -7.4 L 7.6 -10.6 "
                 "L 5.6 -5 L 11.8 -3.2 L 6.6 0 L 9 5.4 L 3.4 4 Z"),
        "light": ("M 0 9 L -3.4 4 L -9 5.4 L -6.6 0 L -11.8 -3.2 L -5.6 -5 "
                  "L -7.6 -10.6 L -2.6 -7.4 L 0 -12.8 Z"),
        "stem": "M 0 8.5 Q 0.4 11 1.4 13.2",
        "veins": [
            "M 0 8.6 L 0 -11.4",
            "M 0 6.6 L -5.6 -4.2", "M 0 6.6 L 5.6 -4.2",
            "M 0 7.6 L -3.8 2.8", "M 0 7.6 L 3.8 2.8",
        ],
    },
    "ginkgo": {
        "main": ("M 0 6 L -10.6 -3.4 Q -11.4 -7.2 -6.4 -8.2 Q -2.8 -8.8 -0.7 -6.2 "
                 "L 0 -5 L 0.7 -6.2 Q 2.8 -8.8 6.4 -8.2 Q 11.4 -7.2 10.6 -3.4 Z"),
        "light": ("M 0 6 L 0.7 -6.2 Q 2.8 -8.8 6.4 -8.2 Q 11.4 -7.2 10.6 -3.4 Z"),
        "stem": "M 0 5.6 Q 0.2 9.2 0.8 12.6",
        "veins": [
            "M 0 5.0 L -8.8 -4.4", "M 0 5.0 L -6.2 -7.0",
            "M 0 5.0 L -3.2 -7.3", "M 0 5.0 L -0.7 -5.2",
            "M 0 5.0 L 0.7 -5.2", "M 0 5.0 L 3.2 -7.3",
            "M 0 5.0 L 6.2 -7.0", "M 0 5.0 L 8.8 -4.4",
        ],
    },
    "oak": {
        "main": ("M 0 9.5 Q -4.4 8.6 -5.2 5.2 Q -8.8 4.8 -8.0 1.2 Q -10.4 -1.6 -7.2 -3.8 "
                 "Q -8.4 -7.2 -4.4 -7.8 Q -3.6 -11.2 -1.0 -11.6 Q 0 -13.2 1.0 -11.6 "
                 "Q 3.6 -11.2 4.4 -7.8 Q 8.4 -7.2 7.2 -3.8 Q 10.4 -1.6 8.0 1.2 "
                 "Q 8.8 4.8 5.2 5.2 Q 4.4 8.6 0 9.5 Z"),
        "light": ("M -0.8 -10.6 Q -3.2 -10 -3.8 -7.2 Q -7 -6.6 -6.2 -3.6 "
                  "Q -8.4 -1.6 -6.2 0.8 Q -7.2 3.6 -4.2 4.4 Q -3.2 7 -0.8 8.4 Z"),
        "stem": "M 0 9.5 Q 0.4 12 1.2 13.4",
        "veins": [
            "M 0 11 L 0 -10.6",
            "M 0 -6.8 L -4.6 -7.2", "M 0 -6.8 L 4.6 -7.2",
            "M 0 -3.0 L -7.0 -3.4", "M 0 -3.0 L 7.0 -3.4",
            "M 0 1.0 L -6.6 1.4", "M 0 1.0 L 6.6 1.4",
            "M 0 5.0 L -4.2 5.0", "M 0 5.0 L 4.2 5.0",
        ],
    },
    "elm": {
        "main": ("M 0 9.2 L -2.0 7.8 L -4.6 6.4 L -4.0 4.8 L -6.4 3.2 L -5.4 1.6 "
                 "L -7.0 -0.4 L -5.8 -1.8 L -6.4 -4.2 L -4.8 -5.0 L -4.4 -7.4 "
                 "L -2.8 -7.4 L -1.8 -9.8 L -0.6 -9.6 L 0 -12.2 L 0.6 -9.6 "
                 "L 1.8 -9.8 L 2.8 -7.4 L 4.4 -7.4 L 4.8 -5.0 L 6.4 -4.2 L 5.8 -1.8 "
                 "L 7.0 -0.4 L 5.4 1.6 L 6.4 3.2 L 4.0 4.8 L 4.6 6.4 L 2.0 7.8 Z"),
        "light": ("M 0 9.2 L -2.0 7.8 L -4.6 6.4 L -4.0 4.8 L -6.4 3.2 L -5.4 1.6 "
                  "L -7.0 -0.4 L -5.8 -1.8 L -6.4 -4.2 L -4.8 -5.0 L -4.4 -7.4 "
                  "L -2.8 -7.4 L -1.8 -9.8 L -0.6 -9.6 L 0 -12.2 Z"),
        "stem": "M 0 9.2 Q 0.4 11.2 1.3 12.8",
        "veins": [
            "M 0 10.4 L 0 -11.4",
            "M 0 5.4 L -5.4 2.8", "M 0 5.4 L 5.4 2.8",
            "M 0 1.8 L -6.2 -1.2", "M 0 1.8 L 6.2 -1.2",
            "M 0 -2.2 L -5.4 -4.6", "M 0 -2.2 L 5.4 -4.6",
            "M 0 -6.2 L -3.6 -8.0", "M 0 -6.2 L 3.6 -8.0",
        ],
    },
}


def _autumn_leaf(kind, x, y, size, angle, tone, opacity=1.0, squash=1.0, shadow=True):
    """A shaded, veined maple, ginkgo, oak, or elm leaf at screen scale."""
    shape = _AUTUMN_LEAF_SHAPES[kind]
    sc = size / 24.0
    light = mix_hex(tone, "#ffe2a4", 0.46)
    vein = mix_hex(tone, "#61291b", 0.58)
    parts = [
        f'<g transform="translate({x:.1f} {y:.1f}) rotate({angle:.1f}) scale({sc:.3f} {sc * squash:.3f})" opacity="{opacity:.2f}">'
    ]
    if shadow:
        parts.append(
            f'<path d="{shape["stem"]}" transform="translate(1.2 1.2)" fill="none" stroke="#4a2118" '
            f'stroke-width="1.5" stroke-linecap="round" opacity=".22"/>'
        )
        parts.append(
            f'<path d="{shape["main"]}" transform="translate(1.4 1.6)" fill="#53261a" opacity=".22"/>'
        )
    parts.append(
        f'<path d="{shape["stem"]}" fill="none" stroke="{vein}" stroke-width="1.3" stroke-linecap="round" opacity=".82"/>'
    )
    parts.append(f'<path d="{shape["main"]}" fill="{tone}"/>')
    parts.append(f'<path d="{shape["light"]}" fill="{light}" opacity=".46"/>')
    parts.append(
        f'<path d="{shape["main"]}" fill="none" stroke="{vein}" stroke-width="0.7" stroke-linejoin="round" opacity=".42"/>'
    )
    for d in shape["veins"]:
        parts.append(
            f'<path d="{d}" fill="none" stroke="{vein}" stroke-width="0.8" stroke-linecap="round" opacity=".58"/>'
        )
    parts.append('</g>')
    return "".join(parts)


AUTUMN_LEAF_TONES = [
    "#e9a03f", "#c65f34", "#f3c466", "#a9472e", "#d97d3b", "#b8542f", "#e8b54d",
]


def autumn_leaves():
    """Loose maple, ginkgo, oak, and elm leaves catch the gold and spiral down."""
    out = ['<g class="autumn-leaves" opacity=".86">']
    kinds = AUTUMN_LEAF_KINDS
    for layer in range(3):
        out.append(f'<g class="leaf-drift d{layer}">')
        for i in range(layer, 88, 3):
            zone = i % 3
            if zone == 0:
                x = 12 + hash01(i, 471, 7300) * (W - 24)
                y = 24 + hash01(i, 472, 7301) * 176
            elif zone == 1:
                x = hash01(i, 471, 7300) * 254
                y = 166 + hash01(i, 472, 7301) * 286
            else:
                x = 1160 + hash01(i, 471, 7300) * 278
                y = 160 + hash01(i, 472, 7301) * 404
            kind = kinds[(i * 3 + layer) % len(kinds)]
            size = 8.4 + hash01(i, 473, 7302) * 7.4
            angle = hash01(i, 474, 7303) * 360
            tone = AUTUMN_LEAF_TONES[(i + layer) % len(AUTUMN_LEAF_TONES)]
            out.append(
                _autumn_leaf(kind, x, y, size, angle, tone,
                             0.42 + hash01(i, 475, 7304) * 0.36,
                             squash=0.72 + hash01(i, 476, 7305) * 0.28)
            )
        for i in range(layer, 34, 3):
            x = 30 + hash01(i, 481, 7310) * (W - 60)
            y = 300 + hash01(i, 482, 7311) * 570
            kind = kinds[(i * 3 + layer + 1) % len(kinds)]
            size = 9.4 + hash01(i, 483, 7312) * 8.2
            angle = hash01(i, 484, 7313) * 360
            tone = AUTUMN_LEAF_TONES[(i * 2 + layer) % len(AUTUMN_LEAF_TONES)]
            out.append(
                _autumn_leaf(kind, x, y, size, angle, tone,
                             0.52 + hash01(i, 485, 7314) * 0.34,
                             squash=0.68 + hash01(i, 486, 7315) * 0.32)
            )
        out.append('</g>')
    out.append('</g>')
    return "".join(out)


def autumn_floaters():
    """Four kinds of fallen leaves drift on the lake in autumn."""
    out = []
    for i in range(34):
        x = hash01(i, 401, 7000) * W
        y = 80 + hash01(i, 402, 7001) * (H - 160)
        size = 7.5 + hash01(i, 403, 7002) * 5.5
        angle = 60 + (hash01(i, 405, 7004) - 0.5) * 110
        kind = AUTUMN_LEAF_KINDS[i % len(AUTUMN_LEAF_KINDS)]
        tone = AUTUMN_LEAF_TONES[i % len(AUTUMN_LEAF_TONES)]
        out.append(
            f'<ellipse cx="{x:.1f}" cy="{y + size * 0.26:.1f}" rx="{size * 0.62:.1f}" '
            f'ry="{size * 0.15:.1f}" fill="#6b3d2a" opacity=".16"/>'
        )
        out.append(
            _autumn_leaf(kind, x, y, size, angle, tone,
                         0.58 + hash01(i, 406, 7005) * 0.28,
                         squash=0.58, shadow=False)
        )
    return "".join(out)


def autumn_leaf_rafts():
    """Fallen leaves collect in the quiet corners of the autumn lake."""
    out = []
    rafts = [
        (352, 764, 18), (604, 846, 22), (884, 780, 16),
        (1108, 872, 20), (472, 908, 16), (1250, 806, 15),
    ]
    kinds = AUTUMN_LEAF_KINDS
    for i, (cx, cy, spread) in enumerate(rafts):
        out.append(
            f'<ellipse cx="{cx + 2:.1f}" cy="{cy + 4.0:.1f}" rx="{spread * 1.18:.1f}" ry="{spread * 0.32:.1f}" '
            f'fill="#4a2b20" opacity=".12"/>'
        )
        out.append(
            f'<ellipse cx="{cx:.1f}" cy="{cy + 2.6:.1f}" rx="{spread * 1.36:.1f}" ry="{spread * 0.40:.1f}" '
            f'fill="none" stroke="#f0dfc7" stroke-width="0.85" opacity=".22"/>'
        )
        for j in range(7):
            ang = hash01(i, j, 7020) * math.tau
            rad = math.sqrt(hash01(i, j, 7021)) * spread * 0.72
            x = cx + math.cos(ang) * rad
            y = cy + math.sin(ang) * rad * 0.32
            size = 7.2 + hash01(i, j, 7022) * 4.2
            tilt = 50 + (hash01(i, j, 7023) - 0.5) * 120
            kind = kinds[(i * 2 + j) % len(kinds)]
            tone = AUTUMN_LEAF_TONES[(i + j * 2) % len(AUTUMN_LEAF_TONES)]
            out.append(
                _autumn_leaf(kind, x, y, size, tilt, tone,
                             0.62 + hash01(i, j, 7024) * 0.24,
                             squash=0.56, shadow=False)
            )
    return "".join(out)


def winter_icicles():
    """Small glassy icicles hang from the snow-laden boughs."""
    out = []
    anchors = [
        (118, 69, 16), (246, 78, 10), (356, 86, 20), (512, 95, 12),
        (646, 108, 15), (786, 111, 22), (934, 112, 12), (1042, 126, 18),
        (1196, 138, 11), (74, 198, 17), (58, 286, 12), (876, 168, 18),
        (880, 208, 11), (1104, 196, 15), (1338, 232, 20), (1322, 312, 13),
        (1370, 398, 18), (1344, 478, 12), (1288, 544, 16),
    ]
    for i, (x, y, length) in enumerate(anchors):
        w = 1.5 + hash01(i, 491, 7400) * 1.6
        lean = (hash01(i, 492, 7401) - 0.5) * 3.0
        out.append(
            f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{w * 2.1:.1f}" ry="2.2" fill="#f8fcff" opacity=".88"/>'
        )
        out.append(
            f'<path d="M {x - w:.1f} {y + 1:.1f} Q {x + lean * 0.3:.1f} {y + length * 0.56:.1f} {x + lean:.1f} {y + length:.1f} '
            f'Q {x + lean * 0.1 + w * 0.2:.1f} {y + length * 0.48:.1f} {x + w:.1f} {y + 1:.1f} Z" '
            f'fill="#d4eaf7" opacity="{0.72 + hash01(i, 493, 7402) * 0.18:.2f}"/>'
        )
        out.append(
            f'<path d="M {x - w * 0.25:.1f} {y + 3:.1f} Q {x + lean * 0.25:.1f} {y + length * 0.5:.1f} '
            f'{x + lean:.1f} {y + length - 3:.1f}" fill="none" stroke="#ffffff" stroke-width="0.8" '
            f'stroke-linecap="round" opacity=".78"/>'
        )
    return "".join(out)


def summer_seeds():
    """Dandelion down drifts across the warm green air."""
    out = ['<g class="summer-seeds" opacity=".58">']
    for layer in range(3):
        out.append(f'<g class="seed-drift d{layer}">')
        for i in range(layer, 28, 3):
            x = 40 + hash01(i, 461, 7200) * (W - 80)
            y = 230 + hash01(i, 462, 7201) * 650
            scale = 0.6 + hash01(i, 463, 7202) * 1.0
            angle = hash01(i, 464, 7203) * 360
            out.append(f'<g transform="translate({x:.1f} {y:.1f}) rotate({angle:.0f}) scale({scale:.2f})">')
            out.append(f'<circle r="1.15" fill="#fffbec"/>')
            for k in range(6):
                a = k * 60
                out.append(
                    f'<path d="M 1.2 0 L 5.4 0" transform="rotate({a})" stroke="#fff9e5" '
                    f'stroke-width="0.55" stroke-linecap="round" opacity=".75"/>'
                )
                out.append(f'<circle cx="5.6" cy="0" r="0.45" fill="#fffdf4" transform="rotate({a})" opacity=".8"/>')
            out.append('</g>')
        out.append('</g>')
    out.append('</g>')
    return "".join(out)


def spring_petals():
    """Loose blossoms drift on two soft currents through the spring air."""
    out = ['<g class="spring-petals" aria-hidden="true">']
    for layer, (count, seed) in enumerate(((34, 7600), (26, 7700))):
        out.append(f'<g class="petal-drift d{layer}">')
        for i in range(count):
            x = 20 + hash01(i, seed, 1) * (W - 40)
            y = 40 + hash01(i, seed, 2) * (H - 90)
            rx = 2.6 + hash01(i, seed, 3) * 4.2
            ry = 1.3 + hash01(i, seed, 4) * 1.8
            angle = hash01(i, seed, 5) * 360
            tone = ["#f7c6d8", "#ffe1ea", "#f2b3c9", "#fff0f5"][i % 4]
            out.append(petal(x, y, rx, ry, angle, tone, 0.34 + hash01(i, seed, 6) * 0.30))
        out.append('</g>')
    out.append('</g>')
    return "".join(out)


def spring_petal_rafts():
    """Loose rafts of fallen petals gather in the calm pockets of the lake."""
    out = []
    rafts = [
        (318, 754, 22), (592, 824, 27), (842, 736, 19),
        (1036, 862, 25), (452, 906, 20), (1218, 788, 18),
    ]
    tones = ("#f8d1df", "#f5bfd3", "#fde8ef", "#f1acc5")
    for i, (cx, cy, spread) in enumerate(rafts):
        out.append(
            f'<ellipse cx="{cx + 2:.1f}" cy="{cy + 4.2:.1f}" rx="{spread * 1.15:.1f}" ry="{spread * 0.34:.1f}" '
            f'fill="#1d466b" opacity=".12"/>'
        )
        out.append(
            f'<ellipse cx="{cx:.1f}" cy="{cy + 3:.1f}" rx="{spread * 1.34:.1f}" ry="{spread * 0.42:.1f}" '
            f'fill="none" stroke="#e8f4f9" stroke-width="0.9" opacity=".24"/>'
        )
        out.append(
            f'<ellipse cx="{cx - 2:.1f}" cy="{cy + 1.4:.1f}" rx="{spread * 0.72:.1f}" ry="{spread * 0.20:.1f}" '
            f'fill="none" stroke="#d4e8f2" stroke-width="0.75" opacity=".20"/>'
        )
        for j in range(9):
            ang = hash01(i, j, 7810) * math.tau
            rad = math.sqrt(hash01(i, j, 7811)) * spread * 0.74
            x = cx + math.cos(ang) * rad
            y = cy + math.sin(ang) * rad * 0.34
            size = 3.4 + hash01(i, j, 7812) * 2.8
            tilt = hash01(i, j, 7813) * 360
            out.append(
                petal(x, y, size, size * 0.42, tilt, tones[(i + j) % len(tones)],
                      0.56 + hash01(i, j, 7814) * 0.26)
            )
            if j == 0:
                out.append(
                    f'<path d="M {x - 4:.1f} {y - 1:.1f} q 4 -.9 8 0" fill="none" '
                    f'stroke="#fff5f8" stroke-width="0.65" stroke-linecap="round" opacity=".32"/>'
                )
    return "".join(out)


def summer_dragonflies():
    """Dragonflies patrol the warm shallows while summer is on screen."""
    out = ['<g class="summer-dragonflies" aria-hidden="true">']
    specs = [
        (268, 790, 1.00, -16, 0),
        (1112, 748, 0.85, 12, 1),
        (610, 856, 0.80, -5, 2),
        (930, 874, 0.72, 7, 3),
    ]
    for i, (x, y, sc, ang, cls) in enumerate(specs):
        out.append(f'<g class="dragonfly d{cls}"><g transform="translate({x} {y}) rotate({ang}) scale({sc})">')
        # Two pairs of glassy wings with faint leading veins.
        for side in (-1, 1):
            out.append(
                f'<path d="M 2 {side * 1.2:.1f} Q -5 {side * 14:.1f} -14 {side * 15:.1f} '
                f'Q -17 {side * 7:.1f} -5 {side * 0.8:.1f} Z" fill="#eefaff" opacity=".58" '
                f'stroke="#8bb9c8" stroke-width=".55" stroke-linejoin="round"/>'
            )
            out.append(
                f'<path d="M -2 {side * 2.2:.1f} Q -8 {side * 10.5:.1f} -13 {side * 12:.1f}" '
                f'fill="none" stroke="#7ba9b8" stroke-width=".42" stroke-linecap="round" opacity=".55"/>'
            )
            out.append(
                f'<path d="M 2.5 {side * 1:.1f} Q -2 {side * 7:.1f} -6 {side * 8:.1f} '
                f'Q -8 {side * 3.6:.1f} -2 {side * 0.6:.1f} Z" fill="#f6fdff" opacity=".42" '
                f'stroke="#9cc4d0" stroke-width=".45" stroke-linejoin="round"/>'
            )
        # Slender segmented abdomen, thorax, and bright eyes.
        out.append(
            f'<path d="M -19 0 Q -12 -1.4 -2 -1.5 L 4 -1.3 Q 5.6 0 4 1.3 L -2 1.5 '
            f'Q -12 1.4 -19 0 Z" fill="{["#3b7b88", "#356f7e", "#4a8893", "#2f6876"][i]}" opacity=".92"/>'
        )
        for k in range(5):
            sx = -15 + k * 3.4
            out.append(f'<path d="M {sx:.1f} -1.1 v 2.2" stroke="#1f4652" stroke-width=".65" opacity=".55"/>')
        out.append(f'<ellipse cx="2.2" cy="0" rx="3.2" ry="2.0" fill="#4f8f99" opacity=".96"/>')
        out.append(f'<circle cx="5.7" cy="0" r="2.1" fill="#2d5e6b"/>')
        out.append(f'<circle cx="6.4" cy="-0.7" r="0.75" fill="#c8eef2" opacity=".8"/>')
        out.append(f'<circle cx="6.4" cy="0.7" r="0.65" fill="#c8eef2" opacity=".6"/>')
        out.append('</g></g>')
    out.append('</g>')
    return "".join(out)


def summer_flock():
    """A small flock crosses the open sky while summer is on screen."""
    out = ['<g class="summer-flock" aria-hidden="true">']
    shape = [(0, 0), (24, -9), (41, 3), (62, -13), (80, 1), (101, -7), (118, 2)]
    for i, (dx, dy) in enumerate(shape):
        x = 120 + dx
        y = 214 + dy - i * 0.6
        s_ = 1.0 - i * 0.05
        out.append(
            f'<path d="M {x - 6 * s_:.1f} {y:.1f} Q {x - 2.6 * s_:.1f} {y - 3.2 * s_:.1f} {x:.1f} {y - 0.5:.1f} '
            f'Q {x + 2.6 * s_:.1f} {y - 3.2 * s_:.1f} {x + 6 * s_:.1f} {y:.1f}" '
            f'fill="none" stroke="#3b566e" stroke-width="{1.0 + (i % 2) * 0.2:.1f}" '
            f'stroke-linecap="round" opacity="{0.52 - i * 0.03:.2f}"/>'
        )
    out.append('</g>')
    return "".join(out)


def summit_plume():
    """Wind lifts a thin plume of snow from the winter summit."""
    out = ['<g class="summit-plume" aria-hidden="true">']
    for i in range(10):
        x = CX + 8 + hash01(i, 861, 8500) * 52
        y = PEAK_Y + 2 + hash01(i, 862, 8501) * 46
        length = 58 + hash01(i, 863, 8502) * 126
        droop = 8 + hash01(i, 864, 8503) * 26
        out.append(
            f'<path d="M {x:.1f} {y:.1f} q {length * 0.56:.1f} {-3 - hash01(i, 865, 8504) * 5:.1f} {length:.1f} {droop:.1f}" '
            f'fill="none" stroke="#f4fbff" stroke-width="{0.9 + hash01(i, 866, 8505) * 1.3:.1f}" '
            f'stroke-linecap="round" opacity="{0.12 + hash01(i, 867, 8506) * 0.16:.2f}"/>'
        )
    for i in range(3):
        y = PEAK_Y - 2 + i * 9
        out.append(
            f'<path d="M {CX + 4:.1f} {y:.1f} q 40 {-10 - i * 2:.1f} 86 {-3 + i * 4:.1f}" fill="none" '
            f'stroke="#ffffff" stroke-width="{1.4 - i * 0.2:.1f}" stroke-linecap="round" opacity="{0.20 - i * 0.04:.2f}"/>'
        )
    out.append('</g>')
    return "".join(out)


def season_overlay(season):
    """Season-specific light and weather laid over the finished scene."""
    if season == "spring":
        return spring_petals() + spring_petal_rafts()
    if season == "autumn":
        return "".join([
            f'<defs>'
            f'<linearGradient id="autumn-air" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="{HORIZON}">'
            f'<stop offset="0" stop-color="#d4884c" stop-opacity=".14"/>'
            f'<stop offset=".44" stop-color="#e8a75f" stop-opacity=".10"/>'
            f'<stop offset=".80" stop-color="#ffd99c" stop-opacity=".12"/>'
            f'<stop offset="1" stop-color="#ffcf8a" stop-opacity=".19"/>'
            f'</linearGradient>'
            f'<radialGradient id="autumn-glow" gradientUnits="userSpaceOnUse" cx="1080" cy="320" r="520">'
            f'<stop offset="0" stop-color="#fff0c4" stop-opacity=".20"/>'
            f'<stop offset=".52" stop-color="#ffdf9f" stop-opacity=".07"/>'
            f'<stop offset="1" stop-color="#ffdf9f" stop-opacity="0"/>'
            f'</radialGradient>'
            f'<linearGradient id="autumn-water" gradientUnits="userSpaceOnUse" x1="0" y1="{HORIZON}" x2="0" y2="{H}">'
            f'<stop offset="0" stop-color="#d68a48" stop-opacity=".11"/>'
            f'<stop offset=".52" stop-color="#b86a3b" stop-opacity=".05"/>'
            f'<stop offset="1" stop-color="#8d4f34" stop-opacity="0"/>'
            f'</linearGradient>'
            f'</defs>'
            f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffb266" opacity=".045"/>'
            f'<rect x="0" y="0" width="{W}" height="{HORIZON}" fill="url(#autumn-air)"/>'
            f'<rect x="0" y="0" width="{W}" height="{HORIZON}" fill="url(#autumn-glow)"/>'
            f'<rect x="0" y="{HORIZON}" width="{W}" height="{H - HORIZON}" fill="url(#autumn-water)"/>',
        ] + [autumn_floaters(), autumn_leaf_rafts(), autumn_leaves()])
    if season == "winter":
        water = HORIZON
        edge = [
            (-40, 936), (130, 922), (300, 940), (470, 930), (640, 946),
            (810, 928), (980, 934), (1150, 914), (1310, 904), (1480, 916),
        ]
        bank_edge = smooth_path(edge)
        out = [
            f'<defs>'
            f'<linearGradient id="winter-air" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="{HORIZON}">'
            f'<stop offset="0" stop-color="#7fa8c7" stop-opacity=".17"/>'
            f'<stop offset=".46" stop-color="#aec9dc" stop-opacity=".11"/>'
            f'<stop offset=".82" stop-color="#dceaf3" stop-opacity=".15"/>'
            f'<stop offset="1" stop-color="#e9f3f8" stop-opacity=".24"/>'
            f'</linearGradient>'
            f'<radialGradient id="winter-light" gradientUnits="userSpaceOnUse" cx="1080" cy="330" r="470">'
            f'<stop offset="0" stop-color="#fff3e2" stop-opacity=".14"/>'
            f'<stop offset=".55" stop-color="#ffe8d8" stop-opacity=".05"/>'
            f'<stop offset="1" stop-color="#ffe8d8" stop-opacity="0"/>'
            f'</radialGradient>'
            f'<linearGradient id="winter-water" gradientUnits="userSpaceOnUse" x1="0" y1="{HORIZON}" x2="0" y2="{H}">'
            f'<stop offset="0" stop-color="#bfd8e8" stop-opacity=".12"/>'
            f'<stop offset=".55" stop-color="#8fb4cb" stop-opacity=".05"/>'
            f'<stop offset="1" stop-color="#6e97b2" stop-opacity="0"/>'
            f'</linearGradient>'
            f'</defs>'
            f'<rect x="0" y="0" width="{W}" height="{H}" fill="#cfe6f7" opacity=".05"/>'
            f'<rect x="0" y="0" width="{W}" height="{HORIZON}" fill="url(#winter-air)"/>'
            f'<rect x="0" y="0" width="{W}" height="{HORIZON}" fill="url(#winter-light)"/>'
            f'<rect x="0" y="{HORIZON}" width="{W}" height="{H - HORIZON}" fill="url(#winter-water)"/>',
            f'<linearGradient id="winter-mist" gradientUnits="userSpaceOnUse" x1="0" y1="{water - 90}" x2="0" y2="{water + 30}">'
            f'<stop offset="0" stop-color="#eaf4fb" stop-opacity="0"/>'
            f'<stop offset=".55" stop-color="#eaf4fb" stop-opacity=".16"/>'
            f'<stop offset="1" stop-color="#eaf4fb" stop-opacity="0"/>'
            f'</linearGradient>'
            f'<linearGradient id="winter-shadow" gradientUnits="userSpaceOnUse" x1="{CX - 30}" y1="0" x2="{CX + HALF}" y2="0">'
            f'<stop offset="0" stop-color="#3f6b8e" stop-opacity="0"/>'
            f'<stop offset=".62" stop-color="#3f6b8e" stop-opacity=".045"/>'
            f'<stop offset="1" stop-color="#2f5578" stop-opacity=".20"/>'
            f'</linearGradient>'
            f'<linearGradient id="winter-blend" gradientUnits="userSpaceOnUse" x1="0" y1="{SNOWLINE - 14}" x2="0" y2="{SNOWLINE + 118}">'
            f'<stop offset="0" stop-color="#f7fbff" stop-opacity="0"/>'
            f'<stop offset=".42" stop-color="#f7fbff" stop-opacity=".26"/>'
            f'<stop offset="1" stop-color="#f7fbff" stop-opacity="0"/>'
            f'</linearGradient>',
            f'<rect x="0" y="{water - 90}" width="{W}" height="120" fill="url(#winter-mist)"/>',
            f'<g clip-path="url(#fuji-clip)">',
            f'<rect x="{CX - HALF}" y="{SNOWLINE - 14}" width="{HALF * 2}" height="132" fill="url(#winter-blend)"/>',
        ]
        # Deeper snow wraps the flanks and fades out before the foot.
        extra = snow_edge()
        top = [(CX + (x - CX) * 1.62, y + 3) for x, y in extra]
        belt = (smooth_path(top)
                + f" L {CX + SNOW_HALF * 1.7:.1f} {SNOWLINE + 196} "
                + f"L {CX - SNOW_HALF * 1.7:.1f} {SNOWLINE + 196} Z")
        out.insert(-1, f'<linearGradient id="winter-belt" gradientUnits="userSpaceOnUse" x1="0" y1="{SNOWLINE}" x2="0" y2="{SNOWLINE + 190}">'
                       f'<stop offset="0" stop-color="#f7fbff" stop-opacity=".88"/>'
                       f'<stop offset=".45" stop-color="#f2f8fd" stop-opacity=".52"/>'
                       f'<stop offset="1" stop-color="#eef6fc" stop-opacity="0"/>'
                       f'</linearGradient>')
        out.append(f'<path d="{belt}" fill="url(#winter-belt)"/>')
        out.append(f'<rect x="{CX - 30}" y="{SNOWLINE - 20}" width="{HALF + 40}" height="270" fill="url(#winter-shadow)"/>')
        out.append(f'<path d="{smooth_path(top)}" fill="none" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round" opacity=".55"/>')
        # Wind-cut shadows give the snow apron a little slope and grain.
        for i in range(10):
            fx = CX + 30 + hash01(i, 417, 7106) * 360
            fy = SNOWLINE + 18 + hash01(i, 418, 7107) * 100
            fl = 38 + hash01(i, 419, 7108) * 78
            out.append(
                f'<path d="M {fx:.1f} {fy:.1f} q {8 + hash01(i, 420, 7109) * 18:.1f} {fl * 0.42:.1f} '
                f'{18 + hash01(i, 421, 7110) * 26:.1f} {fl:.1f}" fill="none" stroke="#7c9cb8" '
                f'stroke-width="{1.4 + hash01(i, 422, 7111) * 2.4:.1f}" stroke-linecap="round" '
                f'opacity="{0.045 + hash01(i, 423, 7112) * 0.055:.3f}"/>'
            )
        for i in range(9):
            x = CX + (hash01(i, 411, 7100) - 0.5) * 420
            y = SNOWLINE + 18 + hash01(i, 412, 7101) * 26
            drop = 52 + hash01(i, 413, 7102) * 52
            out.append(
                f'<path d="M {x:.1f} {y:.1f} q {(hash01(i, 414, 7103) - 0.5) * 22:.1f} {drop * 0.6:.1f} '
                f'{(hash01(i, 415, 7104) - 0.5) * 46:.1f} {drop:.1f}" fill="none" stroke="#ffffff" '
                f'stroke-width="{3.4 + hash01(i, 416, 7105) * 3.2:.1f}" stroke-linecap="round" opacity=".14"/>'
            )
        out.append('</g>')
        # Snow settles across the whole length of the far-bank grove.
        for i in range(54):
            x = 142 + i * 24.8 + (hash01(i, 421, 7110) - 0.5) * 12
            y = water - 14 - hash01(i, 422, 7111) * 13
            rx = 7 + hash01(i, 423, 7112) * 9
            ry = 2.2 + hash01(i, 424, 7113) * 2.2
            out.append(
                f'<path d="{organic_blob(x, y, rx, ry, 7125 + i, 10, 0.16, 4)}" fill="#f8fcff" opacity="{0.34 + hash01(i, 425, 7114) * 0.24:.2f}"/>'
            )
            out.append(
                f'<path d="{organic_blob(x - rx * 0.12, y - ry * 0.35, rx * 0.56, ry * 0.42, 7185 + i, 8, 0.16, 4)}" fill="#ffffff" opacity="{0.30 + hash01(i, 426, 7115) * 0.22:.2f}"/>'
            )
        # Taller eastern crowns catch an extra tuck of snow.
        for i, (x, y, rx, ry) in enumerate([
            (1038, water - 26, 12, 3.4), (1074, water - 34, 14, 3.8),
            (1106, water - 39, 15, 3.6), (1138, water - 28, 12, 3.4),
            (1170, water - 36, 14, 3.6), (1206, water - 42, 16, 4.0),
            (1276, water - 35, 13, 3.4), (1342, water - 37, 15, 3.8),
        ]):
            out.append(
                f'<path d="{organic_blob(x, y, rx, ry, 7250 + i, 9, 0.16, 4)}" fill="#f8fcff" opacity=".62"/>'
            )
            out.append(
                f'<path d="{organic_blob(x - 2.4, y - 1.4, rx * 0.52, ry * 0.42, 7270 + i, 8, 0.16, 4)}" fill="#ffffff" opacity=".46"/>'
            )
        # Frost rims the near bank and dusts the moss.
        out.append(f'<path d="{bank_edge}" fill="none" stroke="#f2f8fc" stroke-width="5" stroke-linecap="round" opacity=".55"/>')
        out.append(f'<path d="{bank_edge}" fill="none" stroke="#ffffff" stroke-width="2" stroke-linecap="round" opacity=".7" transform="translate(0 -2)"/>')
        for i in range(30):
            x = hash01(i, 431, 7120) * W
            y = 920 + hash01(i, 432, 7121) * 34
            out.append(
                f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{4 + hash01(i, 433, 7122) * 12:.1f}" ry="{1.4 + hash01(i, 434, 7123) * 2.6:.1f}" '
                f'fill="#eef7fd" opacity="{0.20 + hash01(i, 435, 7124) * 0.22:.2f}"/>'
            )
        # A thin shelf of ice reaches out from the shingle and snow rests on the stones.
        out.append(f'<path d="{bank_edge}" fill="none" stroke="#d9eaf5" stroke-width="7" stroke-linecap="round" opacity=".20" transform="translate(0 -3.4)"/>')
        out.append(f'<path d="{bank_edge}" fill="none" stroke="#f8fcff" stroke-width="2.2" stroke-linecap="round" opacity=".46" transform="translate(0 -4.4)"/>')
        def edge_y(x):
            for (x0, y0), (x1, y1) in zip(edge, edge[1:]):
                if x0 <= x <= x1:
                    return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
            return edge[-1][1]
        for i in range(18):
            x = 18 + hash01(i, 436, 7126) * (W - 36)
            y = edge_y(x) - 1.8 - hash01(i, 437, 7127) * 4.2
            rx = 8 + hash01(i, 438, 7128) * 17
            ry = 1.3 + hash01(i, 439, 7129) * 1.8
            out.append(
                f'<path d="{organic_blob(x, y, rx, ry, 7330 + i, 10, 0.16, 4)}" '
                f'fill="#e8f4fb" opacity="{0.24 + hash01(i, 440, 7130) * 0.18:.2f}"/>'
            )
        for i, (x, y, rx, ry) in enumerate([
            (86, 944, 21, 10), (300, 938, 17, 8), (420, 928, 11, 6),
            (760, 928, 14, 7), (1040, 930, 19, 9), (1200, 914, 15, 7),
            (1340, 906, 11, 6), (1380, 938, 22, 10),
        ]):
            out.append(
                f'<path d="{organic_blob(x, y - ry * 0.42, rx * 0.86, ry * 0.55, 7350 + i, 9, 0.16, 4)}" '
                f'fill="#f3f9fe" opacity=".88"/>'
            )
            out.append(
                f'<path d="{organic_blob(x - rx * 0.12, y - ry * 0.58, rx * 0.44, ry * 0.26, 7370 + i, 8, 0.18, 4)}" '
                f'fill="#ffffff" opacity=".62"/>'
            )
        out.append(winter_icicles())
        out.append(summit_plume())
        # Soft snowflakes drift through the whole frame.
        out.append('<g class="winter-snow">')
        out.append('<g class="snow-drift d0">')
        for i in range(74):
            x = hash01(i, 441, 7130) * W
            y = hash01(i, 442, 7131) * (H - 30)
            r = 0.6 + hash01(i, 443, 7132) * 1.5
            out.append(
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#ffffff" opacity="{0.22 + hash01(i, 444, 7133) * 0.42:.2f}"/>'
            )
        out.append('</g>')
        out.append('<g class="snow-drift d1">')
        for i in range(12):
            x = hash01(i, 451, 7140) * W
            y = hash01(i, 452, 7141) * (H - 40)
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{2.2 + hash01(i, 453, 7142) * 1.4:.1f}" fill="#ffffff" opacity=".16"/>')
        out.append('</g>')
        out.append('</g>')
        return "".join(out)
    if season == "summer":
        return "".join([
            f'<defs>'
            f'<linearGradient id="summer-air" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="{HORIZON}">'
            f'<stop offset="0" stop-color="#1b78ad" stop-opacity=".18"/>'
            f'<stop offset=".44" stop-color="#4ea6c9" stop-opacity=".10"/>'
            f'<stop offset=".82" stop-color="#f7d9b0" stop-opacity=".09"/>'
            f'<stop offset="1" stop-color="#ffe7c5" stop-opacity=".14"/>'
            f'</linearGradient>'
            f'<radialGradient id="summer-sun" gradientUnits="userSpaceOnUse" cx="1070" cy="264" r="500">'
            f'<stop offset="0" stop-color="#fff6d8" stop-opacity=".22"/>'
            f'<stop offset=".52" stop-color="#ffedc2" stop-opacity=".08"/>'
            f'<stop offset="1" stop-color="#ffedc2" stop-opacity="0"/>'
            f'</radialGradient>'
            f'<linearGradient id="summer-water" gradientUnits="userSpaceOnUse" x1="0" y1="{HORIZON}" x2="0" y2="{H}">'
            f'<stop offset="0" stop-color="#2b8ba8" stop-opacity=".09"/>'
            f'<stop offset=".55" stop-color="#1e7295" stop-opacity=".035"/>'
            f'<stop offset="1" stop-color="#1e7295" stop-opacity="0"/>'
            f'</linearGradient>'
            f'</defs>'
            f'<rect x="0" y="0" width="{W}" height="{HORIZON}" fill="url(#summer-air)"/>'
            f'<rect x="0" y="0" width="{W}" height="{HORIZON}" fill="url(#summer-sun)"/>'
            f'<rect x="0" y="{HORIZON}" width="{W}" height="{H - HORIZON}" fill="url(#summer-water)"/>',
            summer_seeds(),
            summer_dragonflies(),
            summer_flock(),
        ])
    return ""


def build_scene(season="spring"):
    return (
        build_scene_head() + build_shore(season) + draw_lake()
        + build_reflection(season) + water_shimmer() + draw_boats() + draw_cherry_branches()
        + build_foliage(season) + build_scene_tail() + season_overlay(season)
    )


SEASON_CSS = """<style>
.season-part { animation-duration: 40s; animation-timing-function: cubic-bezier(.45, 0, .25, 1); animation-iteration-count: infinite; }
.s-spring { animation-name: season-spring; }
.s-summer { animation-name: season-summer; }
.s-autumn { animation-name: season-autumn; }
.s-winter { animation-name: season-winter; }
.season-shore { animation-timing-function: cubic-bezier(.50, 0, .38, 1); }
.season-reflect { animation-timing-function: cubic-bezier(.55, 0, .32, 1); }
.season-foliage { animation-timing-function: cubic-bezier(.62, 0, .28, 1); }
.season-overlay { animation-timing-function: cubic-bezier(.32, 0, .20, 1); }
@keyframes season-spring {
  0%, 18.75% { opacity: 1; }
  25%, 93.75% { opacity: 0; }
  100% { opacity: 1; }
}
@keyframes season-summer {
  0%, 18.75% { opacity: 0; }
  25%, 43.75% { opacity: 1; }
  50%, 100% { opacity: 0; }
}
@keyframes season-autumn {
  0%, 43.75% { opacity: 0; }
  50%, 68.75% { opacity: 1; }
  75%, 100% { opacity: 0; }
}
@keyframes season-winter {
  0%, 68.75% { opacity: 0; }
  75%, 93.75% { opacity: 1; }
  100% { opacity: 0; }
}
.summit-plume { animation: summit-plume 7s ease-in-out infinite alternate; }
@keyframes summit-plume {
  from { transform: translate(-4px, 0); opacity: .58; }
  to { transform: translate(12px, 3px); opacity: 1; }
}
.reed-clump { transform-box: fill-box; transform-origin: 50% 100%; animation: reed-sway 8s ease-in-out infinite alternate; }
.reed-clump.c1 { animation-duration: 11s; animation-direction: alternate-reverse; }
@keyframes reed-sway {
  from { transform: rotate(-1.6deg); }
  to { transform: rotate(2deg); }
}
.summer-dragonflies { pointer-events: none; }
.dragonfly { animation: dragonfly-hover 7s ease-in-out infinite alternate; }
.dragonfly.d1 { animation-duration: 9s; animation-direction: alternate-reverse; animation-delay: -2s; }
.dragonfly.d2 { animation-duration: 8s; animation-delay: -4s; }
.dragonfly.d3 { animation-duration: 11s; animation-direction: alternate-reverse; animation-delay: -1s; }
@keyframes dragonfly-hover {
  0% { transform: translate(0, 0) rotate(-3deg); }
  50% { transform: translate(10px, -7px) rotate(3deg); }
  100% { transform: translate(-4px, -2px) rotate(-2deg); }
}
.summer-flock { animation: summer-flock 40s linear infinite; }
@keyframes summer-flock {
  0%, 26% { transform: translateX(-180px); opacity: 0; }
  28% { opacity: .72; }
  41.5% { transform: translateX(1320px); opacity: .72; }
  43.75%, 100% { transform: translateX(1520px); opacity: 0; }
}
.water-shimmer { pointer-events: none; }
.shimmer-drift { animation: shimmer-breathe 7.5s ease-in-out infinite, shimmer-drift 19s ease-in-out infinite alternate; }
.shimmer-drift.d1 { animation-duration: 9.5s, 23s; animation-delay: -2.5s, -7s; }
.shimmer-drift.d2 { animation-duration: 11.5s, 27s; animation-delay: -5s, -11s; }
@keyframes shimmer-breathe {
  0%, 100% { opacity: .55; }
  45% { opacity: 1; }
}
@keyframes shimmer-drift {
  from { transform: translateX(-8px); }
  to { transform: translateX(10px); }
}
.sun-breath { animation: sun-breath 40s ease-in-out infinite; }
@keyframes sun-breath {
  0%, 18.75% { opacity: .62; }
  21.875% { opacity: .96; }
  25%, 43.75% { opacity: .58; }
  46.875% { opacity: .90; }
  50%, 68.75% { opacity: .52; }
  71.875% { opacity: .86; }
  75%, 93.75% { opacity: .66; }
  96.875% { opacity: 1; }
  100% { opacity: .62; }
}
.cloud-drift { animation: cloud-drift 53s ease-in-out infinite alternate; }
@keyframes cloud-drift {
  from { transform: translate(-9px, 2px); }
  to { transform: translate(13px, -3px); }
}
.turn-mist { opacity: 0; animation: turn-mist 40s linear infinite, mist-roll 26s ease-in-out infinite alternate; }
@keyframes turn-mist {
  0%, 18.75% { opacity: 0; }
  21.875% { opacity: .38; }
  25%, 43.75% { opacity: 0; }
  46.875% { opacity: .32; }
  50%, 68.75% { opacity: 0; }
  71.875% { opacity: .36; }
  75%, 93.75% { opacity: 0; }
  96.875% { opacity: .30; }
  100% { opacity: 0; }
}
@keyframes mist-roll {
  from { transform: translateX(-30px); }
  to { transform: translateX(44px); }
}
.season-breath { opacity: 0; animation: season-breath 40s linear infinite; }
.breath-tint { animation: breath-tint 40s linear infinite; }
@keyframes season-breath {
  0%, 18.75% { opacity: 0; }
  21.875% { opacity: .42; }
  25%, 43.75% { opacity: 0; }
  46.875% { opacity: .38; }
  50%, 68.75% { opacity: 0; }
  71.875% { opacity: .40; }
  75%, 93.75% { opacity: 0; }
  96.875% { opacity: .36; }
  100% { opacity: 0; }
}
@keyframes breath-tint {
  0%, 18.75% { fill: #ffe0ec; }
  21.875% { fill: #f4e9ee; }
  25%, 43.75% { fill: #d8f0f8; }
  46.875% { fill: #f6efdc; }
  50%, 68.75% { fill: #ffd7a4; }
  71.875% { fill: #e9eef5; }
  75%, 93.75% { fill: #dceeff; }
  96.875% { fill: #ffe6ee; }
  100% { fill: #ffe0ec; }
}
.summer-seeds, .spring-petals, .autumn-leaves, .winter-snow { pointer-events: none; }
.snow-drift { animation: snow-drift 17s ease-in-out infinite alternate; }
.snow-drift.d1 { animation-duration: 11s; animation-direction: alternate-reverse; }
@keyframes snow-drift {
  from { transform: translate(-10px, -8px); }
  to { transform: translate(12px, 16px); }
}
.leaf-drift { animation: leaf-drift 19s ease-in-out infinite alternate; }
.leaf-drift.d1 { animation-duration: 25s; animation-direction: alternate-reverse; }
.leaf-drift.d2 { animation-duration: 31s; }
@keyframes leaf-drift {
  from { transform: translate(-12px, -4px); }
  to { transform: translate(14px, 10px); }
}
.seed-drift { animation: seed-drift 23s ease-in-out infinite alternate; }
.seed-drift.d1 { animation-duration: 29s; animation-direction: alternate-reverse; }
.seed-drift.d2 { animation-duration: 35s; }
@keyframes seed-drift {
  from { transform: translate(-10px, 6px); }
  to { transform: translate(18px, -12px); }
}
.petal-drift { animation: petal-drift 27s ease-in-out infinite alternate; }
.petal-drift.d1 { animation-duration: 33s; animation-direction: alternate-reverse; }
@keyframes petal-drift {
  from { transform: translate(-16px, -8px); }
  to { transform: translate(22px, 14px); }
}
.season-sweep { opacity: 0; animation: season-sweep 40s linear infinite; }
@keyframes season-sweep {
  0%, 18.75% { transform: translateX(-1100px); opacity: 0; }
  21.875% { transform: translateX(0px); opacity: .50; }
  25% { transform: translateX(1100px); opacity: 0; }
  43.75% { transform: translateX(1100px); opacity: 0; }
  46.875% { transform: translateX(0px); opacity: .50; }
  50% { transform: translateX(-1100px); opacity: 0; }
  68.75% { transform: translateX(-1100px); opacity: 0; }
  71.875% { transform: translateX(0px); opacity: .50; }
  75% { transform: translateX(1100px); opacity: 0; }
  93.75% { transform: translateX(1100px); opacity: 0; }
  96.875% { transform: translateX(0px); opacity: .50; }
  100% { transform: translateX(-1100px); opacity: 0; }
}
@media (prefers-reduced-motion: reduce) {
  .season-part { animation: none !important; }
  .season-sweep { display: none !important; }
  .season-breath, .turn-mist { display: none !important; }
  .cloud-drift, .sun-breath, .shimmer-drift, .summer-flock, .reed-clump, .summit-plume, .dragonfly { animation: none !important; }
  .petal-drift, .seed-drift, .leaf-drift, .snow-drift { animation: none !important; }
}
</style>"""


SEASON_FALLBACK_OPACITY = {"spring": 1, "summer": 0, "autumn": 0, "winter": 0}

SEASON_META = {
    "spring": ("spring", "cherry branches in bloom and petals drifting on the water"),
    "summer": ("summer", "leafy green branches and dragonflies skimming the shallows"),
    "autumn": ("autumn", "gold and red foliage and fallen leaves drifting on the water"),
    "winter": ("winter", "snowy branches, a frosty shore, and falling snow"),
}


def season_group(body, season, kind):
    prefix = f"{season}-{kind}"
    fragment = namespace_fragment(body, prefix)
    return (
        f'<g class="season-part season-{kind} s-{season}" opacity="{SEASON_FALLBACK_OPACITY[season]}">'
        f'{fragment}</g>'
    )


def build_card():
    """Stack all four seasons; only spring is visible until the CSS fade runs."""
    shores = "".join(season_group(build_shore(season), season, "shore") for season in SEASONS)
    reflections = "".join(season_group(build_reflection(season), season, "reflect") for season in SEASONS)
    foliage = "".join(season_group(build_foliage(season), season, "foliage") for season in SEASONS)
    overlays = "".join(season_group(season_overlay(season), season, "overlay") for season in SEASONS)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'role="img" aria-label="A painted view of Mount Fuji above a lake, changing through spring, summer, autumn, and winter.">'
        '<title>Mount Fuji through the four seasons</title>'
        '<desc>A painted landscape of Mount Fuji above a lake and a cherry-lined far shore, '
        'framed by overhanging branches. The scene moves through spring blossom, summer green, '
        'autumn leaves, and winter snow.</desc>'
        f'{SEASON_CSS}'
        f'{build_scene_head()}'
        f'{shores}'
        f'{draw_lake()}'
        f'{reflections}'
        f'{water_shimmer()}'
        f'{draw_boats()}{draw_cherry_branches()}'
        f'{foliage}'
        f'{build_scene_tail()}'
        f'{overlays}'
        f'{turn_mist()}'
        f'{season_breath()}'
        f'{transition_sweep()}'
        '</svg>'
    )


def build_svg(season="spring"):
    label, detail = SEASON_META[season]
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'role="img" aria-label="A painted view of Mount Fuji above a lake in {label}, framed by overhanging branches.">'
        f'<title>Mount Fuji over a lake in {label}</title>'
        f'<desc>A painted landscape of Mount Fuji slightly left of center above a lake and a '
        f'cherry-lined far shore, with {detail}.</desc>'
        f'{build_scene(season)}'
        '</svg>'
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--season", choices=SEASONS, help="render one palette instead of the full card")
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    svg = build_card() if args.season is None else build_svg(args.season)
    args.out.write_text(svg)
    print(f"{args.out} {len(svg.encode())} bytes")


if __name__ == "__main__":
    main()
