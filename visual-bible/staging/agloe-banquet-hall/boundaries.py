"""Rebuild chalk.json with uv run --with shapely --with pyproj --with pyshp boundaries.py state.zip"""

import sys
import json
import shapefile
from shapely.geometry import shape, box
from shapely.ops import transform, unary_union, linemerge
from pyproj import Transformer

project = Transformer.from_crs(4269, 5070, always_xy=True).transform
states = {
    r.record.STUSPS: transform(project, shape(r.shape.__geo_interface__))
    for r in shapefile.Reader(sys.argv[1]).iterShapeRecords()
    if r.record.STUSPS not in "AK HI PR VI GU AS MP".split()
}
assert len(states) == 49
lines = linemerge(unary_union([s.boundary for s in states.values()]))
x0, y0, x1, y1 = lines.bounds
scale = 12.8 / (x1 - x0)


def local(x, y):
    return [
        round((x - (x1 + x0) / 2) * scale, 5),
        round((y - (y1 + y0) / 2) * scale, 5),
    ]


paths = [
    [local(*p) for p in line.simplify(0.012 / scale).coords]
    for line in lines.geoms
    if line.length * scale > 0.035
]
wy = transform(local, states["WY"])
x, y = wy.centroid.coords[0]
x, y = round(x, 3), round(y, 3)
hatch = box(x - 0.55, y - 0.45, x + 0.55, y + 0.45)
margin = wy.boundary.distance(hatch)
assert wy.contains(hatch) and margin > 0.05
print(
    wy.bounds,
    x,
    y,
    margin,
    max((a * a + b * b) ** 0.5 for path in paths for a, b in path),
)
with open("chalk.json", "w") as f:
    json.dump(
        dict(
            source="U.S. Census Bureau cb_2023_us_state_20m, EPSG:5070",
            hatch=[x, y],
            margin=round(margin, 5),
            wyoming=list(wy.exterior.coords),
            lines=paths,
        ),
        f,
    )
