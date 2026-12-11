# building the landscape card

The card is drawn by a script, not by hand. Everything in the finished SVG is
vector, with no raster tiles anywhere.

Visual notes came from public references on [Mount Fuji](https://en.wikipedia.org/wiki/Mount_Fuji)
(its symmetric cone, long snow season, and summit light) and the hand-painted
background tradition associated with Studio Ghibli, especially art director
[Kazuo Oga](https://en.wikipedia.org/wiki/Kazuo_Oga). The scene itself is
original vector work; no film frames or characters are used.

1. `art_common.py` holds the shared helpers: a seeded hash, colour mixing,
   Catmull-Rom smoothing, organic blobs, tapered limbs, and petals. Keeping
   them apart means the scene file reads as a list of layers rather than a
   pile of geometry.
2. `fuji_lake.py` composes the whole picture on a 1440x960 canvas, one layer
   at a time: sky and painted clouds, the Fuji cone with its snow cap, the far
   shore with its blossom line and lakeside town, the lake and the mirror
   folded into it, then the near bank, the old cherry tree, the blossom veil,
   the water detail, and a final atmospheric grade.
3. `render_svg.py` renders any SVG to a PNG so you can look at it.

Rebuild the committed card:

```sh
python3 scripts/fuji_lake.py --out assets/fuji-lake.svg
```

Preview it at full size:

```sh
python3 scripts/render_svg.py assets/fuji-lake.svg /tmp/fuji.png 1440 960
```

Render at 1440x960. A smaller viewport crops the scene and adds scrollbars, so
downscale the PNG afterwards if you want a smaller look.

The canvas is 1440x960 with the horizon at y=516, the summit at y=132, and
Fuji centred on x=720. The lake mirrors the cone across the horizon, so moving
the horizon moves the reflection with it.

`fuji_lake.py` needs nothing beyond Python. `render_svg.py` is only for
previews and wants PyGObject and WebKit2GTK 4.1. Rebuild after touching
`art_common.py` or `fuji_lake.py`, then bump the `?v=` query in `README.md`
and `index.html` so browsers pick up the new file.
