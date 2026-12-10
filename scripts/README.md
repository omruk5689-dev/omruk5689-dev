# building the landscape card

The card is drawn by a script, not by hand. Everything in the finished SVG is
vector, with no raster tiles anywhere.

Visual notes came from public references on [Mount Fuji](https://en.wikipedia.org/wiki/Mount_Fuji)
(its symmetric cone, long snow season, and summit light) and the hand-painted
background tradition associated with Studio Ghibli, especially art director
[Kazuo Oga](https://en.wikipedia.org/wiki/Kazuo_Oga). The scene itself is
original vector work; no film frames or characters are used.

1. `seasonal-tree.py` draws one season on a 1440x800 canvas: sky, Mount Fuji,
   layered ridges, pond, tree, bank, rice terraces, a hillside railway, a
   farmhouse hamlet, a torii and pagoda, and foreground detail.
2. `scene_source.py` pulls out the textless scene for a single season and can
   wrap it in a standalone SVG when you want a quick look.
3. `build_card.py` stacks the five season groups, then adds the drifting
   clouds, weather, birds, swing, and the passing train. The crossfade and
   looping motion live in the SVG's own CSS.

Rebuild the committed card:

```sh
python3 scripts/build_card.py --out assets/seasonal-tree.svg
```

Freeze one season for a quick look:

```sh
python3 scripts/build_card.py --preview spring --out /tmp/spring.svg
```

To see a scene without the card around it, write and render the source:

```sh
python3 scripts/scene_source.py spring /tmp/spring.svg
python3 scripts/render_svg.py /tmp/spring.svg /tmp/spring.png 1440 800
```

Everything shares the same 1440x800 canvas, so the tree, ridges, pond, and
foreground line up with the card. The order is summer -> winter -> monsoon ->
autumn -> spring: five seconds per season with a one-second crossfade. If
reduced motion is on, the card settles on summer instead.

The normal build needs nothing beyond Python. `render_svg.py` is only for
previews and wants PyGObject and WebKit2GTK 4.1. Rebuild after touching
`seasonal-tree.py`, `scene_source.py`, or `build_card.py`, then bump the `?v=`
query in `README.md` and `index.html` so browsers pick up the new file.
