# building the landscape card

The profile card is generated, not hand-drawn. There are no raster tiles in the
final file.

1. `seasonal-tree.py` paints each season as a native 1440x800 vector scene:
   sky, ridges, pond, tree, bank, and foreground detail.
2. `scene_source.py` exposes a textless scene body for one season and can wrap
   it in a standalone SVG for previews.
3. `build_card.py` assembles the five season groups, then layers the drifting
   clouds, weather, birds, and swing over them. The crossfade and looping
   motion live in the SVG's own CSS.

Rebuild the committed card:

```sh
python3 scripts/build_card.py --out assets/seasonal-tree.svg
```

Freeze one palette for a quick look:

```sh
python3 scripts/build_card.py --preview spring --out /tmp/spring.svg
```

To inspect a scene without the card chrome, write and render the source:

```sh
python3 scripts/scene_source.py spring /tmp/spring.svg
python3 scripts/render_svg.py /tmp/spring.svg /tmp/spring.png 1440 800
```

The scene is drawn at 0-1440 by 0-800, so the tree, ridge, pond, and foreground
share the same canvas as the card. The sequence is summer -> winter -> monsoon
-> autumn -> spring, five seconds per palette with a one-second crossfade;
reduced-motion readers get a static summer frame.

The normal build has no third-party dependencies. `render_svg.py` is only for
previews and needs PyGObject and WebKit2GTK 4.1. Rebuild the card after changing
`seasonal-tree.py`, `scene_source.py`, or `build_card.py`, and bump the `?v=`
query in `README.md` and `index.html` when the committed SVG changes.
