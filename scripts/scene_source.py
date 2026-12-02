#!/usr/bin/env python3
"""Compose a rectangular, textless scene source for one season.

The scene geometry and palettes live in seasonal-tree.py.  This script only
crops that scene to the rectangular card, leaving out the labels, dots, swing,
and weather so the hex-tile stage can draw them as its own layers.
"""
from __future__ import annotations

import argparse
import importlib.util
from pathlib import Path

W, H = 960, 800
VIEW_BOX = "40 60 880 740"
SEASONS = ["summer", "winter", "monsoon", "autumn", "spring"]
SCENE_PATH = Path(__file__).resolve().parent / "seasonal-tree.py"


def load_scene_module():
    spec = importlib.util.spec_from_file_location("seasonal_tree_scene", SCENE_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {SCENE_PATH}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def build_source(season: str) -> str:
    if season not in SEASONS:
        raise ValueError(f"unknown season: {season}")
    scene = load_scene_module()
    if season not in scene.PALETTES:
        raise ValueError(f"no palette for {season}")
    body = scene.build_season_layer(
        season,
        scene.PALETTES[season],
        with_tree=True,
        with_details=True,
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="{VIEW_BOX}">
  <defs>
    <filter id="softGlow" x="-80%" y="-80%" width="260%" height="260%">
      <feGaussianBlur stdDeviation="18"/>
    </filter>
  </defs>
  {body}
</svg>
'''


def main():
    parser = argparse.ArgumentParser(
        description="Write rectangular scene sources that the hex-tile builder samples."
    )
    parser.add_argument("season", nargs="?", choices=SEASONS)
    parser.add_argument("out", nargs="?", type=Path)
    parser.add_argument(
        "--all",
        action="store_true",
        help="write every season into the directory given by out",
    )
    args = parser.parse_args()

    if args.all:
        if args.out is None:
            parser.error("--all needs an output directory")
        if args.season:
            parser.error("give either a season or --all, not both")
        args.out.mkdir(parents=True, exist_ok=True)
        for season in SEASONS:
            path = args.out / f"{season}.svg"
            path.write_text(build_source(season))
            print(path)
        return

    if args.season is None or args.out is None:
        parser.error("give a season and an output path, or use --all")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(build_source(args.season))
    print(args.out)


if __name__ == "__main__":
    main()
