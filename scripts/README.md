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
   shore with its blossom line, seawall, and lakeside town, the shallow lake
   with its broken mirror, the jetty and moored boats, the overhanging cherry
   boughs and their blossom veil, the water detail, the pebbled near shore,
   and a final atmospheric grade.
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

The canvas is 1440x960 with the horizon at y=648. Fuji sits slightly left of
center on x=620, with its summit at y=352, a half-width of 445, and a snowline
at y=476. The lake compresses the cone to 0.56 of its height, so the mirror is
a shallow band below the horizon rather than a second mountain. The summit,
snowline, and horizon are shared constants; moving one carries the reflection
and the shore band with it.

`fuji_lake.py` needs nothing beyond Python. `render_svg.py` is only for
previews and wants PyGObject and WebKit2GTK 4.1. Rebuild after touching
`art_common.py` or `fuji_lake.py`, then bump the `?v=` query in `README.md`
and `index.html` so browsers pick up the new file.
