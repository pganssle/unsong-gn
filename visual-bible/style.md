# Visual Bible: *Unsong* style guide

Status: approved (`visual-bible/STYLE_APPROVED`).

## Style family and benchmarks

The book uses a `Monstress`-first European graphic-novel look mixed with muted, earthy `Blacksad`-style watercolor.

Always anchor illustration passes directly to the original benchmark pages below, because chaining newly generated pages as style references causes progressive flattening into a generic cartoon look. When referencing finished pages for painting style, ignore their baked-in text and speech balloons.

- `chapters/ch002/finished-pages/page-008.png`: primary interior, character acting, and surface texture benchmark (weathered aged plaster with hairline cracks and watercolor granulation, rich wood grain, directional chiaroscuro lighting, fine ink linework, mature semi-realistic adult faces).
- `chapters/ch005/finished-pages/page-006.png`: secondary interior, daylight, and suburban home benchmark (clean-shaven adult Aaron, Erica, Ana, soft directional interior light, lived-in clutter).
- `chapters/ch006/finished-pages/page-001.png`: warm library and academic interior benchmark.
- `visual-bible/style-bakeoff/hybrid-blacksad-monstress-v2/scene-3-apollo8-omens.png`: cosmic, epic, and outdoor benchmark.
- `visual-bible/typography/assets/telepathy-frame-blue.png` (Ana) and `visual-bible/typography/assets/telepathy-frame-cream.png` (Aaron): ornate telepathy frame references.

## Art direction

### People first, 3D as a guardrail

3D scenes exist to prevent impossible architecture (no teleporting stoves, scrambled dinner seats, or stairs dead-ending into exterior walls), and they should never become the subject of the panel. Use full-room 3D views for roughly one establishing panel per scene and for major spatial or movement beats. On dialogue, comedy, and emotional beats, frame tight on faces, expressions, hands, and key props, keeping one or two cropped consistent landmarks or letting the background dissolve into a warm or moody watercolor wash with quiet space left for lettering.

Do not let foreground clutter like stair spindles block a character's entrance or main acting beat. Take only positions, camera direction, and fixture placement from 3D renders; never copy their smooth untextured surfaces, even lighting, or proxy faces.

### Proportions and faces

Draw mature, finely inked semi-realistic European graphic-novel faces with realistic cheek, nose, and jaw structure rather than round, childlike, or generic cartoon faces. Adults should be roughly `6.7` heads tall excluding hair, matching the locked character cards and `visual-bible/staging/adult-blocking/study-04/seated.png`, with full adult torso length when seated so they do not read as squat or childlike.

Ordinary characters should look like distinct, relatable real people rather than generic movie leads. Reserve striking beauty or handsomeness for characters the novel explicitly describes that way, such as Dylan Alvarez or luminous angels like Pirindiel.

### Palette, surfaces, and lighting

Aim for hand-painted European watercolor on cold-press paper with organic granulation, subtle plaster wear, visible wood grain, and directional lighting, with a clear light source, deeper shadows in corners and ceilings on night scenes, and dark-blue night windows. Home interiors like Ithaca lean warm and muted earthy amber, while the rest of the book uses a bright, fresh, colorful palette: cool gray and slate-blue Countenance offices, vivid cerulean skies, deep indigo space, crimson omens, and radiant gold-cyan divine light. Use full-bleed panels for anchor establishing shots and cosmic or climactic moments, natural over-the-shoulder and environmental camera angles, and reserve ornate Art Deco filigree strictly for magic, celestial geometry, and telepathy frames.

Keep plain cream paper margins (`#F8F1E2`) unless a full-bleed panel intentionally runs edge-to-edge. Sky cracks should be fine, delicate glowing golden spiderweb cracks across the firmament, never jagged lightning bolts.

### Wardrobe and continuity locks

- Clothing is period-accurate contemporary dress (2017 Silicon Valley hoodies, jeans, knit cardigans, punk jackets, modern black UNSONG uniforms, and 1968 lab coats and living-room clothes), with no fantasy brocade.
- Lock a fixed floor plan and seating chart before any scene that runs across several pages, and place any caption explaining a visual inset directly beneath that inset.
- Erica wears a studded black leather punk jacket over a plain dark charcoal shirt with zero print or letters, which avoids garbled generated shirt text.
- Zoe Farr wears a tight pink t-shirt with a single upright dark Hebrew yud (`י`).
- Aaron wears his glasses through `ch007` Page 7 Panel 1, and they are permanently off from `ch007` Page 7 Panel 2 onward after he speaks the Vision Name.
- **Sohu's cottage in the hurricane**: Canonically reshaped by Uriel from cloud-stuff into a solid **wooden cottage** perched on her cloud from `ch014` onward (proper cottage scale — doorway roughly 2× taller than 8-year-old Sohu). Keep it wooden in all subsequent appearances.
- Real-world public figures (such as Peter Singer in `ch007`, or historical figures like Richard Nixon and Edward Teller) should be drawn as recognizable period-accurate likenesses rather than generic stand-ins. Avoid gratuitous gore while keeping plot-relevant stakes honest.

## Writing and storyboarding

- **Fidelity first (no arbitrary word caps):** Preserve Scott Alexander's arguments, jokes, comedic back-and-forths, extended metaphors (e.g., *Stevensite Standard* / First Crusade, *fish in water*), background setups, and recurring refrains (*"This is not a coincidence because nothing is ever a coincidence"*) verbatim. Do **not** compress or paraphrase vivid prose to hit a word-count target — add pages freely whenever a text-heavy interlude or rapid dialogue exchange needs breathing room.
- **Show-don't-tell scope:** Apply show-don't-tell strictly to literal physical beats that the art already depicts (outfits, scenery, literal actions like vaulting a fence or sidestepping a cop), never to metaphors, irony, or narrator voice where the humor or meaning lives in the wording.
- **Cold-reader check:** Before painting, read the storyboard as someone who has never read *Unsong* — verify every joke has its setup, every named reference (e.g., BOOJUM, holy water) has enough context to land, and every reaction shot has a clear visible cause.
- **Internal thoughts, acting, and screens:** Do not put a character's internal question (*"Where did he sit?"*, *"Was she disappointing him?"*) in a third-person narration box; use a first-person thought bubble (`"thought": true`) or leave emotional beats unspoken to facial acting. Render text messages in period-accurate SMS bubbles (`"sms": true`) rather than generic voiceover boxes, and show key websites diegetically via lettering.
- **Ensemble staging:** Seat people naturally on both sides of a table with over-the-shoulder shots and foreground silhouettes instead of lining everyone up on one side facing the reader.

## Production and 6-voice lettering pipeline

The target edition is a `2048 × 3072 px` (2:3 vertical portrait) screen and tablet format. Generate completely wordless `clean-art/page-NNN.png` files with no balloons, captions, frames, or SFX, keeping only diegetic in-scene lettering like Hebrew sand or notebooks when briefed. Plan lettering space first with `visual-bible/typography/lettering/plan_page.py`, then render lettering and programmatic SFX with `letter_page.py`, which also adds subtle ink softening and cold-press paper grain.

The locked 6-voice lettering system passed final independent typography review; full specs live in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`:

1. Human dialogue: custom `UnsongComic` v6 (`Regular` and `Bold Italic` for shouts or emphasis, automatic OpenType `calt` crossbar-`I`, `[ ]` kept for Nixon). Only Uriel speaks in all-caps/small-caps, so mark human stress for Bold Italic. Use `"thought": true` for scalloped comic thought bubbles with trailing dots.
2. Voiceover dialogue (off-scene or flashback speaker): rectangular box with no tail, `UnsongComic`, pale cool-white tint (`#E8F0F7`). For period-accurate text messages, use `"voice": "caption", "sms": true` (rounded blue 2017 iMessage bubble with white sans-serif text).
3. First-person narration: `Futura Std Book` (`Oblique` for publication titles), left-aligned ragged-right on warm parchment (`#F6ECD8`). Keep caption font sizes uniform across a page rather than shrinking individual boxes to cram text.
4. Telepathy: upright `Adobe Caslon Pro Regular`, no `[ ]` brackets, inside ornate scalloped Art Deco gold-filigree frames (`telepathy-frame-blue.png` for Ana, `telepathy-frame-cream.png` for Aaron) with floating circular thought-bubble dots rather than pointed speech tails.
5. Archangel Uriel (`U6`): `Adobe Caslon Pro Bold` / `Semibold` Title-Case Small-Caps in square double-gilt pale ivory plaques with a unified gold tail. Keep Uriel's font size generous (typically `32–42 pt` with tight plaque padding) because serif small-caps are harder to read when shrunk.
6. Scripture (`B1`): `Adobe Garamond Pro` Classic Renaissance Bible with a rubricated crimson drop-cap.
