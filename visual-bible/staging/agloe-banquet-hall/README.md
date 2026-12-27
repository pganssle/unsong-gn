# Agloe mansion · Chapter 9

Open [the south view](views/south.png) for the establishing shot and [the floor plan](views/plan.png) for blocking. North is up on the plan. From the south, the fireplace is ahead, Wyoming is left of center beyond the brass bob, and the bright doorway is on the right. Preserve those relationships as the camera moves. Use the paintings and character cards for color and faces.

| Story moment | Blender scene | Matching views |
| --- | --- | --- |
| Pages 5–9 | [Intact](hall.blend) | [Hatch](views/hatch.png) · [Pendulum over Wyoming](views/tracking.png) · [East exit](views/exit.png) |
| Page 10 at the burst and thereafter | [Open](hall-broken.blend) | [South](views/south-broken.png) · [Plan](views/plan-broken.png) · [Splinters and cellar](views/hatch-broken.png) |
| Dylan at the opening, police entering | [Open](hall-broken.blend) | [From the southwest](views/breach.png) · [From the doorway](views/entrance.png) |

Both files use the same geometry. Collections 03 and 04 switch the hatch in the viewport and render. The broken version shows the aftermath. Add airborne fragments at the instant of impact. Keep the south edge free for Dylan to sit. The standing candles and ceiling lights give an even reference exposure. Follow each brief for candlelight, moonlight or electric light.

## Placement

- Dimensions are staging choices in metres. Clear floor 18 × 22, east +X, north +Y, floor Z = 0. The doorway spans Y = 0.7 to 3.3 on the east wall.
- The 7.25 m radius chalk circle encloses a 12.8 m wide map of the contiguous states. The 1.10 × 0.90 m opening is centered on Wyoming at (−2.456, 1.558). Its nearest corner or edge clears the source state boundary by 0.100 m. After line simplification and stroke width, the minimum clear gap is 85.7 mm. Keep the state outline continuous around the opening.
- Rotate **Swing pivot** about the ridge anchor at (0, 0, 8.58). The center of the 0.77 m diameter brass sphere stays 7.21 m from the pivot. The knots, socket and bob rotate together. In the saved files the bob is just off vertical. The tracking view aims it over the hatch. The plans hide collection 08 to show the whole map. Set the survey camera to square output. Other cameras use 5:3.
- The hall is empty of actors and dropped props. Use the map and fixed architecture to locate each action, then frame the people closely.

## Rebuild

From this folder run `blender -b --python-exit-code 1 -P hall.py` in Blender 5.3. The geometry and shaders are procedural. The included chalk.json is sufficient. To rerender individual images only, append `-- views-only south tracking` or substitute other file stems.

The linework comes from the [U.S. Census Bureau 2023 cartographic boundary files](https://www.census.gov/geographies/mapping-files/2023/geo/carto-boundary-file.html), national state layer at 1:20 million, projected to CONUS Albers (EPSG 5070). Shared state edges are merged, simplified at 12 mm in scene coordinates, and tiny offshore fragments shorter than 35 mm omitted. To regenerate and recheck containment, download [the state ZIP](https://www2.census.gov/geo/tiger/GENZ2023/shp/cb_2023_us_state_20m.zip) and run `uv run --with shapely --with pyproj --with pyshp boundaries.py cb_2023_us_state_20m.zip`.
