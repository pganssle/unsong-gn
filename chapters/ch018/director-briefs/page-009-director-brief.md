# Director Brief — ch018, Page 009

## Page purpose
The White House debate over planting the flag on Heaven.

## Source trace
- `source/chapters/ch026.txt:L48-L51`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - `visual-bible/characters/char-006/reference-card.png` (Nixon, as on the char-006 card and in ch001)
  - Kissinger has no card. A stout man with thick black glasses and wavy hair, in a dark suit and tie.
  - Neil Armstrong has no card. An astronaut in a white 1969 Apollo suit with a plain blue band on the arm. Inside the helmet, a lean, fair-haired, calm face, painted in the book's style and not as a photographic likeness.
- Clothes: Nixon: dark suit, white shirt, dark tie.
- Art output, unlettered: `chapters/ch018/clean-art/page-009.png`
- Finished page, after lettering: `chapters/ch018/finished-pages/page-009.png`

## Page layout
Portrait 2:3 comic page, right-hand side. 3 panels, with the exact sizes in `visual-bible/seating/ch018-panels.json`.

## Panel directives
- Panel 1 (top, full width, 30% of the page height): Around a long White House conference table, seated on both sides, Nixon and Kissinger listen while two anxious advisors gesture toward a small tabletop American flag on a wire stand.
- Panel 2 (middle, full width, 30% of the page height): Close on Nixon's face, chin propped on his knuckles, utterly unmoved as an aide's hands wave earnestly in the foreground.
- Panel 3 (bottom, full width, 31% of the page height): Outside the Eagle lunar module, Armstrong descends the last rungs of the ladder toward the dark, flawless glass plain, a folded stiff-wired flag gripped in one gloved hand. Far to the right, golden light rises from the crack.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel.
- Aldrin has a red arm band and Armstrong a blue one, so that the reader can tell them apart in their helmets. Keep their visors clear enough to see their faces.
- On the sphere, the crack is always on the right and the lunar module on the left.
- All radio speech uses one consistent radio balloon style.
- **The long note:** from page 20 a single thin ribbon of gold light comes up out of the crack and crosses every panel at the same height, about 40% of the way down each page. It runs off the right edge of page 20, comes in at the left edge of page 21, and leaves through the window on page 22. The letters are added along it afterwards.
- Page 10 repeats the composition of the impact page in ch001 (`chapters/ch001/finished-pages/`), but calm.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top), caption: `There had been a brief debate in the Nixon White House over whether or not it was tasteful to plant the American flag on the giant crystal sphere surrounding the world.`
- Panel 2, 1 (top), caption: `The argument against was that the sphere appeared to be some sort of celestial mechanism created directly by God that either separated Earth from Heaven or in some complicated sense was itself Heaven, and that for a human nation to claim Heaven might be literally the most hubris it was even conceptually possible to display.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, deadpan bureaucratic hubris building to a page-turn reveal. The same people in every panel. Kissinger: A stout man with thick black glasses and wavy hair, in a dark suit and tie. Neil Armstrong: An astronaut in a white 1969 Apollo suit with a plain blue band on the arm. Inside the helmet, a lean, fair-haired, calm face, painted in the book's style and not as a photographic likeness. Clothes and hair, identical in every panel unless a panel says otherwise. Nixon: dark suit, white shirt, dark tie. Places, unless a panel says otherwise. Each place is one and the same room or location in every panel and on every page. Panels 1, 2: White House, American living rooms, and Cape Canaveral, 1969. Panel 3: The outside of the crystal sphere: a flat, flawless, glassy plain under black sky, split by one enormous crack full of warm white-gold light. Panel 1 (top, full width, 30% of the page height): Around a long White House conference table, seated on both sides, Nixon and Kissinger listen while two anxious advisors gesture toward a small tabletop American flag on a wire stand. Panel 2 (middle, full width, 30% of the page height): Close on Nixon's face, chin propped on his knuckles, utterly unmoved as an aide's hands wave earnestly in the foreground. Panel 3 (bottom, full width, 31% of the page height): Outside the Eagle lunar module, Armstrong descends the last rungs of the ladder toward the dark, flawless glass plain, a folded stiff-wired flag gripped in one gloved hand. Far to the right, golden light rises from the crack. Suits, vehicles, screens and papers have no writing or logos. Light from the crack is warm white and gold, never silver. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 34%, full width, over paneled White House wall. Panel 2: the top 48%, full width, over dark wood paneling. Panel 3: the top 30%, full width, over black space. Output: `chapters/ch018/clean-art/page-009.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: The ribbon of light is at the same height on pages 20, 21 and 22.
- Lettering: every listed word is present and correctly spelled, in reading order.
