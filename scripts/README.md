# building the hex card

The profile card is generated, not hand-drawn. The pipeline is:

1. `scene_source.py` composes a rectangular, textless scene for each palette
   from the geometry in `seasonal-tree.py`.
2. `render_svg.py` renders those scenes with an offscreen WebKit view.
3. `hexify.py` samples the renders into flat-color hexagonal tiles.
4. `build_hex_card.py` assembles the card, crossfade, swing, and weather.

`scripts/sources/` contains the compact 960×800 renders used by the default
build. Rebuild everything with:

```sh
python3 scripts/build_hex_card.py --render --out assets/seasonal-tree.svg
```

For a single frozen palette:

```sh
python3 scripts/build_hex_card.py --preview spring --out /tmp/spring.svg
```

The default build only needs Pillow. `--render` also needs PyGObject and
WebKit2GTK 4.1.
