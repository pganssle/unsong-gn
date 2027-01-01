# Seating chart & camera guide: the Chapter 5 Ithaca breakfast (pages 8, 11–15)

**Status: canonical floor plan, seating chart, and 3D camera staging for all `ch005` Ithaca dining-room pages (`p008`, `p011`, `p012`, `p013`, `p014` P1, `p015`).** Room geometry, table dimensions, seat coordinates, wall fixtures, front door, and staircase are 100% locked to `visual-bible/seating/ch006-dinner.md` and `visual-bible/staging/ch006-interiors/entry-05/dinner.blend` so `ch005` and `ch006` take place in the exact same room. Use the 3D renders in `visual-bible/staging/ch006-interiors/ch005-breakfast/` for architecture, table scale, seating, sightlines, and chair-standing physics; use the character cards and original painted benchmarks for style, faces, and lighting.

## The room and table (100% locked to `ch006` / `entry-05/dinner.blend`)

- **Room footprint:** `6.80 m` east–west (`x ∈ [-3.40, +3.40]`) × `5.80 m` north–south (`y ∈ [-2.90, +2.90]`), ceiling at `z = 3.02 m`. Origin `(0, 0)` is the center of the dining table; `+x` is east and `+y` is north.
- **Surfaces:** Weathered warm cream plaster walls with white chair-rail wainscoting (`z ≈ 0.92 m`), dark wood baseboards and trim, and warm hardwood plank flooring. **Never** rustic log-cabin walls, exposed ceiling beams, or kitchen counters/cabinets inside the dining room.
- **One long 8-seat wooden table:** Exact `entry-05/dinner.blend` table (`2.80 m × 1.16 m`, tabletop surface at `z = 0.77 m`, centered at `(0, 0)`) with **eight wooden dining chairs** — three on the North side, three on the South side, one at the West end, and one at the East end. **Never shrink the table into a small 4-seat café table.**

```text
                      NORTH WALL (windowless cream plaster + wainscoting)
        [Framed picture]         [NAVY BLUE BANNER + GOLD י]         [Tall bookshelf]
        (-1.94, +2.82)                 (0.0, +2.78)                   (+2.28, +2.67)

                           Ana              Brian            (empty / Erica p15)
                       (-0.86, +0.83)    (0.00, +0.83)         (+0.86, +0.83)
  [ENTRY]           +-------------------------------------------------------------+
  (-3.30, +1.55)    |                                                             |
        Aaron       |               LONG 8-SEAT WOODEN TABLE                      |   Erica      -> [KITCHEN]
     (-1.68, 0.00)  |                  (2.80 m x 1.16 m)                          | (+1.68, 0.00)   (+3.34, 0.00)
  [STAIRS]          +-------------------------------------------------------------+                  EAST
  (SW double-back)        (empty)          (empty)               (empty)
                       (-0.86, -0.83)    (0.00, -0.83)         (+0.86, -0.83)

                      SOUTH WALL (morning sunlight streaming through TWO windows)
                 [South-West window (-1.16, -2.82)]    [South-East window (+0.68, -2.82)]
```

| Seat | Person | x, y in metres | Faces | Why here |
|---|---|---|---|---|
| West end | Aaron | -1.68, 0 | east | Head of the long table, right around the corner from Ana (`North 1`) and diagonal from Brian (`North 2`). Slumps onto the West end in `p008` P1, steps beside Brian in `p008` P3, and sits here throughout `p011`–`p015`. |
| North 1 | Ana | -0.86, 0.83 | south | Directly west of Brian (viewer's left when facing North) and across the corner from Aaron (`West end`) for the closing two-shot (`p015` P4). Stands beside Aaron in `p008` P1; sits here `p011`–`p015`. |
| North 2 | Brian | 0, 0.83 | south | Seated **directly in front of the navy blue gold-Yud banner** on the windowless North wall, quietly reading his single folded newspaper across `p008` and `p011`–`p015`. **Zero windows behind Brian.** |
| East end | Erica | 1.68, 0 | west | Nearest the East kitchen doorway and North-East bookshelf. Enters from the kitchen (`p008` P1), leans by Aaron with *The Stevensite Standard* (`p011` P1), stands with both boots on her wooden chair **seat** to juggle during The Spiel (`p011` P2, `p012` P1/P3/P4, `p013` P1/P2), crashes to the floor beside the tipped chair (`p014` P1), then takes `North 3` (`0.86, 0.83`, facing south) for the `p015` conversation. |

`visual-bible/staging/ch006-interiors/ch005-breakfast/breakfast.py` reads the 5-column table above directly, so keep its column order and number format. Four remaining chairs (`North 3` at `0.86, 0.83` until `p015`; `South 1` at `-0.86, -0.83`; `South 2` at `0, -0.83`; `South 3` at `0.86, -0.83`) stay visibly in place around the 8-seat table.

## Wall-by-wall architecture locks (exact match to `ch006`)

- **North wall (`y = +2.90`, ZERO windows):**
  - West end (`x = -1.94, z = 1.68`): one framed watercolor picture.
  - Center (`x = 0.00, z = 2.00`): **NAVY BLUE cloth banner (`1.43 m × 1.42 m`) hanging from a wooden rod (`z = 2.72`), edged with GOLD vertical trim and bearing a centered GOLD upright Hebrew letter yud (`י`)** — exact geometry from `banner.py` / `banner-yud.json`.
  - East end (`x = +2.28, y = +2.67`): **canonical tall wooden bookshelf (`1.16 m` wide × `2.16 m` tall)** packed with five shelves of colorful books, directly beside the open East kitchen doorway.
- **South wall (`y = -2.90`):** **Two bright morning daylight windows** centered at `x = -1.16` and `x = +0.68` (`1.48 m × 1.58 m`, `z = 1.65`). Warm morning sunlight streams northward across the table and floorboards.
- **East wall (`x = +3.40`):** Open kitchen doorway (`1.20 m` wide × `2.20 m` tall, centered at `y = 0`).
- **West wall (`x = -3.40`):** Closed front door (`ENTRY`, `y = +1.55`, opening inward with hinges on the north/right and doorknob on the south/left at `y = +1.19`) and the `entry-05` enclosed double-back wooden staircase (`STAIRS`, south-west, `62.1 cm` clearance behind the West-end chair).

## Props, wardrobe, and chair-standing physics locks

- **Daylight & table dressing:** Bright morning sunlight from the South windows. No lit dinner candles and no Sunday white runner. Bare warm wooden table with ceramic coffee mugs, simple breakfast plates/toast (from `p011` onward), **one** folded newspaper for Brian Young, and *The Stevensite Standard* magazine in `p011` P1.
- **Erica's chair-standing physics (strict lock):** During The Spiel (`p011` P2, `p012` P1/P3/P4, `p013` P1/P2), the East-end wooden chair is slid ~18 cm back from the table (`x = +1.86, y = 0.0`) and Erica stands with **both boots squarely on the wooden chair SEAT (`z = 0.465 m`)**, with the **chair backrest clearly behind her calves/knees**. **Never** draw a platform on top of the backrest, **never** put a boot on top of the dining table, and keep the dining table clearly separate in front of her.
- **3-ball juggling lock:** Exactly **three** colored balls (**red, yellow, blue**) throughout: arcing overhead in `p011` P2, `p012` P1, `p012` P4, `p013` P1; red ball caught in fist in `p012` P2; all 3 bouncing in `p012` P3; all 3 cradled in her lowered left arm while her right arm flings skyward in `p013` P2; all 3 scattering when she crashes off the tipped chair in `p014` P1.
- **Wardrobe locks:** Aaron (glasses ON, open slate-grey hoodie, jeans), Ana (short ~5'4", pale blonde low bun, cream cable-knit cardigan over mauve top), Erica (tall, spiked dark punk crest, studded black leather jacket over a **plain dark charcoal T-shirt with zero print or skull**), Brian Young (tall, broad-shouldered, short brown hair, **tan/brown plaid flannel shirt**).

## Camera rules and 180-degree line consistency

1. **South-side cameras (looking North toward the windowless North wall & Blue gold-Yud banner):**
   - Left-to-right reading order along the table is **Aaron (`West end`, left) → Ana (`North 1`, mid-left) → Brian (`North 2`, center, directly in front of the Blue gold-Yud banner) → Erica (`North 3` / `East end`, right)**.
   - Background features the **windowless cream North wall**, framed picture (NW), **Navy Blue gold-Yud banner** (N center), **tall wooden bookshelf** (NE), and **East kitchen doorway**.
   - Applies to: **`p008-1`, `p008-3`, `p011-2`, `p012-1`, `p012-4`, `p013-1`, `p014-1`, `p015-2`, `p015-4`** (plus `p008-2` facing NE bookcase, `p012-2` tight on Erica, `p013-3` front-on Aaron looking West/NW, `p015-3` Erica & Ana).
2. **North-side cameras (looking South toward the Two South Windows):**
   - Crossing to the North side naturally reverses left-to-right order: **Erica (`East end`) is on the LEFT**, **Brian (`North 2`) & Ana (`North 1`) are center**, and **Aaron (`West end`) is on the RIGHT**, with the **TWO SUNLIT SOUTH WINDOWS** naturally framing the background behind the table and Erica!
   - Applies to: **`p012-3`** (from North-East looking South-West as Erica loses balance) and **`p013-2`** (from North-West looking South-East as Aaron, Ana, and Brian watch Erica's sunlit Blake crescendo).
3. **West-looking corner camera (`p011-1`):**
   - Looking West-North-West from South-East across the West end of the table puts **Aaron** seated on the left and **Erica** leaning beside him on the right sliding *The Stevensite Standard* across the wood, with the **stairs, closed front door, and NW framed picture** cleanly behind them.

## Rendered 3D camera views (`visual-bible/staging/ch006-interiors/ch005-breakfast/`)

All views are rendered from `breakfast.blend` (reproducible via `breakfast.py`) with `~6.7`-head adult blocking (`adults.py`), exact panel aspect ratios from `visual-bible/typography/lettering/layouts/ch005-p*.json`, and stripped PNG metadata:

| View file | Page / panel | Aspect (`W × H` px) | Camera side & key visual locks |
|---|---|---|---|
| `00-plan.png` | Floor plan | `1800 × 1548` (60%) | Overhead orthographic plan showing the 8-seat table, all 4 named seats (`Aaron`, `Ana`, `Brian`, `Erica`), Blue Yud banner (N), bookshelf (NE), framed picture (NW), kitchen doorway (E), entry/stairs (W), and two windows (S). |
| `p008-1.png` | p008 P1 | `2048 × 1516` (60%) | SW looking NE across the long 8-seat table: Aaron slumped on West end, Ana standing behind him, Brian at North 2 directly in front of the Blue gold-Yud banner, tall bookshelf at NE, Erica entering from East kitchen doorway. |
| `p008-3.png` | p008 P3 | `893 × 1405` (60%) | South looking North: Aaron standing/leaning beside Brian seated at North 2 directly in front of the Blue gold-Yud banner (**no window behind Brian**). |
| `p011-1.png` | p011 P1 | `824 × 1912` (60%) | SE looking WNW: Aaron at West end (with toast) & Erica leaning beside him sliding *The Stevensite Standard* onto the table; stairs, closed Entry door, and NW picture behind. |
| `p011-2.png` | p011 P2 | `966 × 1912` (60%) | SW looking NE (tall): Ana (North 1) & Brian (North 2, in front of Blue gold-Yud banner) along the long table; Erica standing with **both boots on the East-end wooden chair seat** juggling 3 balls. |
| `p012-1.png` | p012 P1 | `895 × 1403` (60%) | SW looking NE: Aaron (West end), Ana (North 1), Brian (North 2 under Blue gold-Yud banner), and Erica on East-end chair seat juggling 3 balls along the long 8-seat table. |
| `p012-3.png` | p012 P3 | `816 × 1405` (60%) | NE looking SW: Erica losing balance on her East-end chair as 3 balls scatter, Aaron recoiling at West end, Ana & Brian seated along North side, **two South windows** naturally behind. |
| `p012-4.png` | p012 P4 | `972 × 1405` (60%) | SW looking NE: Ana & Brian in front of the Blue gold-Yud banner + Erica back standing cleanly on her East-end chair seat juggling 3 balls, with open upper wall for the jet/villa halo. |
| `p013-1.png` | p013 P1 | `1824 × 963` (60%) | SW looking NE (wide): Aaron, Ana, Brian, and Erica on East-end chair along the long 8-seat table, leaving wide open North wall above them for the smoky Marx/pitchforks vision. |
| `p013-2.png` | p013 P2 | `1824 × 1038` (60%) | NW looking SE (wide): Erica gesturing skyward from her East-end chair (cradling 3 balls) with the **two South windows** naturally behind her, while **Aaron (West end), Ana (North 1), and Brian (North 2)** are all clearly visible seated watching her. |
| `p014-1.png` | p014 P1 | `1823 × 688` (60%) | South looking NE (wide): Erica tumbled onto the floorboards near East end beside her tipped chair (3 balls bouncing) while Aaron, Ana, and Brian react from their seats along the long table under the Blue gold-Yud banner & NE bookshelf. |
| `p015-2.png` | p015 P2 | `895 × 1095` (60%) | SW looking NE: Aaron (West end, leaning in), Ana (North 1), Brian (North 2, raising newspaper in front of Blue gold-Yud banner), and Erica (North 3) seated around the long 8-seat table. |
| `p015-4.png` | p015 P4 | `2048 × 984` (60%) | SE looking NW (full-bleed wide): intimate closing two-shot of Aaron (West end, left) and Ana (North 1, right) across the sunlit breakfast table corner against canonical cream walls, wainscoting, and NW framed picture. |

Other dining-room panels use the same fixed room and seats without requiring separate wide cameras: `p008` P2 looks NE over Aaron's shoulder straight at the tall East-end wooden bookshelf (`x = +2.28, y = +2.67`) with the East kitchen doorway edge at right; `p012` P2 is a chest-up close-up on Erica against warm cream plaster; `p013` P3 is a front-on medium close-up of Aaron seated at `West end` looking East against the closed Entry door / NW cream wainscoting; `p015` P1 has Erica leaning beside Aaron at `West end` (South windows behind); `p015` P3 frames Erica (`North 3`) gesturing toward Ana (`North 1`) across the breakfast table against cream plaster and wainscoting.
