# building the hex card

The profile card is generated, not hand-drawn. The pipeline is:

1. `scene_source.py` composes a textless 1200×800 scene for each palette from
   the geometry in `seasonal-tree.py`.
2. `render_svg.py` renders those scenes with an offscreen WebKit view.
3. `hexify.py` samples the renders into flat-color hexagonal tiles.
4. `build_hex_card.py` assembles the card, crossfade, drifting clouds, weather,
   and the tiled swing.

`scripts/sources/` contains the compact 1200×800 renders used by the default
build. The images are quantized to 128 colors so the source renders stay small.
The final card samples them at radius 10 with 32 colors.

Rebuild everything:

```sh
python3 scripts/build_hex_card.py --render --out assets/seasonal-tree.svg
```

For a single frozen palette:

```sh
python3 scripts/build_hex_card.py --preview spring --out /tmp/spring.svg
```

To check one scene before hexifying it, render the source directly:

```sh
python3 scripts/scene_source.py spring /tmp/spring.svg
python3 scripts/render_svg.py /tmp/spring.svg /tmp/spring.png 1200 800
```

The scene is drawn in native card coordinates (0–1200 by 0–800), so the tree,
ridge, pond, and foreground share the same canvas as the final tile grid. The
wider frame adds landscape, water, and sky on both sides of the original tree,
which keeps its original scale. The card sequence is summer → winter → monsoon
→ autumn → spring, five seconds per palette with a one-second crossfade.
Reduced-motion readers get a static summer frame.

The default build only needs Pillow. `--render` also needs PyGObject and
WebKit2GTK 4.1. Rebuild the card after changing either `seasonal-tree.py` or
`build_hex_card.py`; bump the `?v=` query in `README.md` and `index.html` when
the committed SVG changes.
