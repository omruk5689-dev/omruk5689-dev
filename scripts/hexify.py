#!/usr/bin/env python3
"""Sample a rendered scene into flat-color hexagonal tiles.

The tile grid is flat-topped: columns step by 1.5r and every other column is
offset by half a row.  Each tile samples a small starburst of pixels so thin
branches and shoreline details survive the quantization.
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

from PIL import Image, ImageEnhance

DEFAULT_RADIUS = 10.0
DEFAULT_COLORS = 32
SAMPLE_SCALE = 0.35


def hex_metrics(radius: float):
    height = radius * math.sqrt(3) / 2
    return height, radius * 1.5, radius * math.sqrt(3)


def hex_path(radius: float) -> str:
    h = radius * math.sqrt(3) / 2
    return (
        f"M {-radius:g} 0 L {-radius / 2:g} {-h:g} "
        f"L {radius / 2:g} {-h:g} L {radius:g} 0 "
        f"L {radius / 2:g} {h:g} L {-radius / 2:g} {h:g} Z"
    )


def hex_cells(width: int, height: int, radius: float, margin: int = 2):
    rh, col_step, row_step = hex_metrics(radius)
    cols = int(width / col_step) + margin
    rows = int(height / row_step) + margin
    cells = []
    for j in range(-1, rows):
        for i in range(-1, cols):
            cx = radius + i * col_step
            cy = rh + j * row_step + (i % 2) * row_step / 2
            if -radius <= cx <= width + radius and -rh <= cy <= height + rh:
                cells.append((cx, cy))
    return cells


def sample_groups(
    image: Image.Image,
    cells,
    radius: float,
    colors: int,
):
    """Average a small starburst under every tile and quantize the result."""
    width, height = image.size
    pixels = image.load()
    h = radius * math.sqrt(3) / 2
    offsets = [
        (0.0, 0.0),
        (-radius * SAMPLE_SCALE, 0.0),
        (radius * SAMPLE_SCALE, 0.0),
        (0.0, -h * SAMPLE_SCALE * 1.3),
        (0.0, h * SAMPLE_SCALE * 1.3),
        (-radius * SAMPLE_SCALE * 0.6, -h * SAMPLE_SCALE),
        (radius * SAMPLE_SCALE * 0.6, h * SAMPLE_SCALE),
    ]
    pad = max(2, int(round(radius * 0.3)))
    samples = []
    for cx, cy in cells:
        acc = [0, 0, 0]
        for dx, dy in offsets:
            x = min(width - 1 - pad, max(pad, int(cx + dx)))
            y = min(height - 1 - pad, max(pad, int(cy + dy)))
            pixel = pixels[x, y]
            acc[0] += pixel[0]
            acc[1] += pixel[1]
            acc[2] += pixel[2]
        samples.append(tuple(value // len(offsets) for value in acc))

    thumb = Image.new("RGB", (len(samples), 1))
    thumb.putdata(samples)
    quantized = thumb.quantize(
        colors=colors,
        method=Image.Quantize.MEDIANCUT,
        dither=Image.Dither.NONE,
    )
    palette = quantized.getpalette()
    if hasattr(quantized, "get_flattened_data"):
        indices = list(quantized.get_flattened_data())
    else:  # Pillow before 12
        indices = list(quantized.getdata())

    groups = {}
    for (cx, cy), index in zip(cells, indices):
        color = tuple(palette[index * 3: index * 3 + 3])
        groups.setdefault(color, []).append((cx, cy))
    return groups


def load_source(path: Path, size: tuple[int, int] | None = None) -> Image.Image:
    image = Image.open(path).convert("RGB")
    if size is not None and image.size != size:
        image = image.resize(size, Image.Resampling.LANCZOS)
    image = ImageEnhance.Color(image).enhance(1.06)
    image = ImageEnhance.Contrast(image).enhance(1.03)
    return image


def mosaic_svg(
    path: Path,
    radius: float = DEFAULT_RADIUS,
    colors: int = DEFAULT_COLORS,
    stroke: bool = True,
) -> str:
    image = load_source(path)
    width, height = image.size
    cells = hex_cells(width, height, radius)
    groups = sample_groups(image, cells, radius, colors)
    stroke_attr = (
        ' stroke="#07110c" stroke-opacity=".14" stroke-width=".85"'
        if stroke
        else ""
    )
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        f'<defs><path id="h" d="{hex_path(radius)}"/></defs>',
        f'<rect width="{width}" height="{height}" fill="#07110c"/>',
        f"<g{stroke_attr}>",
    ]
    for color in sorted(groups):
        parts.append(f'<g fill="#{color[0]:02x}{color[1]:02x}{color[2]:02x}">')
        for cx, cy in groups[color]:
            parts.append(f'<use href="#h" x="{cx:.1f}" y="{cy:.1f}"/>')
        parts.append("</g>")
    parts.append("</g></svg>")
    return "\n".join(parts)


def main() -> None:
    parser = argparse.ArgumentParser(description="Turn a scene PNG into a hex-tile SVG.")
    parser.add_argument("src", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--radius", type=float, default=DEFAULT_RADIUS)
    parser.add_argument("--colors", type=int, default=DEFAULT_COLORS)
    parser.add_argument("--no-stroke", action="store_true")
    args = parser.parse_args()
    args.out.write_text(
        mosaic_svg(
            args.src,
            radius=args.radius,
            colors=args.colors,
            stroke=not args.no_stroke,
        )
    )
    print(args.out, args.out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
