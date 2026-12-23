# building the landscape card

The card is drawn by a script, not by hand. Everything in the finished SVG is
vector, with no raster tiles anywhere.

Visual notes came from public references on [Mount Fuji](https://en.wikipedia.org/wiki/Mount_Fuji)
(its volcanic cone, long snow season, and summit light) and the hand-painted
background tradition associated with Studio Ghibli, especially art director
[Kazuo Oga](https://en.wikipedia.org/wiki/Kazuo_Oga). The scene itself is
original vector work; no film frames or characters are used.

1. `art_common.py` holds the shared helpers: a seeded hash, colour mixing,
   Catmull-Rom smoothing, organic blobs, tapered limbs, and petals. Keeping
   them apart means the scene file reads as a list of layers rather than a
   pile of geometry.
2. `fuji_lake.py` composes the whole picture on a 1440x960 canvas. The shared
   head is sky, clouds, the sun halo, distant foothill ridges, and the Fuji
   cone with its concave flanks, curved rock buttresses and flank lighting,
   broken ash seams and scoria lenses, winding erosion gullies that fan into
   scree and pebbly rills, a snow cap modeled with sunlit and shaded sectors,
   snowline outcrops, rock ribs, wind hollows, glacier tongues with flow
   channels and crevasse shading, a crater rim and cornice, layered
   lower-slope forest ranks, hazy forested spurs, thin cloud veils, and the
   valley mist that softens its foot. Below them sit the lake, the three
   drifting boats, the flowering far-bank grove, and the overhanging cherry
   boughs. The shared tail is the lake ripples, wakes, glints, and petals,
   the wet pebbled near shore, and the atmospheric grade. Between them sit
   four seasonal sets of shoreline, reflection, foliage, and weather overlays.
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

To inspect one palette on its own, render a single-season file:

```sh
python3 scripts/fuji_lake.py --season autumn --out /tmp/autumn.svg
python3 scripts/render_svg.py /tmp/autumn.svg /tmp/autumn.png 1440 960
```

`--season` accepts `spring`, `summer`, `autumn`, or `winter`. With no flag the
script writes the full card with all four palettes stacked.

The canvas is 1440x960 with the horizon at y=648. Fuji sits slightly left of
center on x=620, with its summit at y=352, a half-width of 445, and a snowline
at y=476. Its left and right flanks use separate concave profiles, asymmetric
shoulders, and a Hoei flank bulge, layered over distant blue foothills. Curved
rock buttresses, flank lighting, four cliff bands, broken ash seams, scoria
lenses, winding erosion gullies, branching scree fans, rills, and pebbles give
the cone its geology. The snowcap is built from sunlit and shaded sectors,
six exposed rock ribs, fractured snowline outcrops, wind hollows, glacier
tongues with flow channels and crevasse shading, a ragged snowline, and a
crater rim, rim rocks, cornice, and drifts at the summit. At the foot, layered
lower-slope forest ranks and a treeline, hazy alluvial spurs, gullies, tree
clumps, and layered valley mist overlap the slopes to tie the cone to the far
bank, while thin orographic cloud veils wrap the flanks and a soft banner
cloud trails from the summit. The far shore is a row of curved-trunk grove
trees with branch crowns; its eastern stretch is filled with blossom-laden
cherry crowns.
The lake deepens through a multi-stop blue gradient with warm shallows, sky
light, and broad glassy washes. Perspective swell bands, fine ripple lines,
chop marks, boat wake rings and V trails, sun glitter, and resting petals
break the surface. The reflection compresses the cone to 0.44 of its height
and cuts it into twelve wavy, laterally shifted ripple bands clipped from one
mirrored group; water bites into its edges, tinted snow sectors, furrows,
outcrops, and crater echo in the water, and broken wash, dashed glints, and
inverted grove crowns hang beneath the far bank. The summit, snowline, and
horizon are shared constants; moving one carries the reflection and the shore
band with it.

Seasonal colour is a post-pass, not a second set of geometry. `season_foliage`
maps blossom pinks and leaf greens through HSL rules into summer greens, autumn
golds, or winter frost, then the same spring drawing is reused. The cherry
crown is built in layers: a deep shadow canopy, base clumps with lobed canopy
clusters, blossom masses, five-petal flower detail, airy hanging sprays on thin
stems, and fresh serrated cherry leaves with midribs, lateral veins, and
petioles. Each stacked fragment gets its gradient and symbol ids namespaced so
the four copies cannot collide. The overlays also shift the air and water:
summer deepens the cyan sky and drifts dandelion seeds, autumn floods the
horizon with amber and scatters shaded maple, ginkgo, oak, and elm leaves with
veins, both in the air and floating on the water, and winter cools the light,
deepens the snow apron, hangs icicles from the boughs, lifts a thin plume off
the summit, and drops snow through the frame. Small ambient loops keep each
palette alive: spring petals and summer down drift on separate currents,
autumn leaves ride three layers of wind, winter snow wanders, a flock crosses
the summer sky, the reed clumps nod, the clouds drift, and the lake catches
travelling glints.

The card crossfades on a 40-second CSS loop: ten seconds per season with a
two-and-a-half-second dissolve. The four seasonal layers ease on separate
curves, so the shore, reflection, foliage, and weather settle at slightly
different rates. A diagonal light sweep, a tinted breath of air, and a low
lake mist peak at the midpoint of each dissolve, then clear. The hand-offs sit
at 18.75%, 43.75%, 68.75%, and 93.75% of the loop. Spring is the inline
fallback, and `prefers-reduced-motion: reduce` stops the animation on that
spring frame. The loop is pure CSS inside the SVG, so there is no script and
no extra network request. The four palettes make the file run to many
megabytes; browsers hold the hidden groups at zero opacity while the visible
one paints.
`index.html` mirrors the same percentages in a small four-word season key
below the card, and the active word carries an animated underline that fades
across with the card.

`fuji_lake.py` needs nothing beyond Python. `render_svg.py` is only for
previews and wants PyGObject and WebKit2GTK 4.1. Rebuild after touching
`art_common.py` or `fuji_lake.py`, then bump the `?v=` query in `README.md`
and `index.html` so browsers pick up the new file.
