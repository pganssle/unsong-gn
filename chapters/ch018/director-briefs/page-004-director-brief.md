# Director Brief — ch018, Page 004

## Page purpose
Nixon needs a goal.

## Source trace
- `source/chapters/ch026.txt:L30-L38`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - `visual-bible/characters/char-006/reference-card.png` (Nixon, as on the char-006 card and in ch001)
  - Kissinger has no card. A stout man with thick black glasses and wavy hair.
- Clothes: Nixon: dark suit, white shirt, dark tie.
- Art output, unlettered: `chapters/ch018/clean-art/page-004.png`
- Finished page, after lettering: `chapters/ch018/finished-pages/page-004.png`

## Page layout
Portrait 2:3 comic page, left-hand side. 4 panels, with the exact sizes in `visual-bible/seating/ch018-panels.json`.

## Panel directives
- Panel 1 (top, full width, 29% of the page height): Nixon, at the left, chest up, slumped at his desk with his tie undone, chin on the blotter, complains to Kissinger, at the right, chest up, who has heard this many times and is looking at the ceiling.
- Panel 2 (middle left, 44% of the page width, 31% of its height): Nixon, chest up, under television lights, sweating nobly, points at the heavens.
- Panel 3 (middle right, 44% of the page width, 31% of its height): A family on a sofa, chest up, lit blue by the television. For the first time in months, they're sitting forward.
- Panel 4 (bottom, full width, 31% of the page height): Nixon, right of center, chest up, alone at the White House window at night, looks up at the golden web with his hands clasped behind him. In this light he looks almost like a man at prayer.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel.
- Aldrin has a red arm band and Armstrong a blue one, so that the reader can tell them apart in their helmets. Keep their visors clear enough to see their faces.
- On the sphere, the crack is always on the right and the lunar module on the left.
- **The long note:** from page 12 a single thin ribbon of gold light comes up out of the crack and crosses every panel at the same height, about 40% of the way down each page. It runs off the right edge of page 12 and comes in at the left edge of page 13. The letters are added along it afterwards.
- Page 6 repeats the composition of the impact page in ch001 (`chapters/ch001/finished-pages/`), but calm.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top-left), Nixon, speech balloon: `This is not what I signed up for.`
- Panel 1, 2 (top-right), caption: `He had told Kissinger about thirty times.`
- Panel 2, 1 (top), Nixon, speech balloon: `…before this year is out, of landing a man on the giant crystal sphere surrounding the world, and returning him safely to Earth.`
- Panel 3, 1 (top), caption: `People needed a goal. And NASA had a lunar module sitting in a warehouse.`
- Panel 4, 1 (left), caption: `If there was something beyond the sphere, then maybe it would help, if asked nicely. His advisors had warned him against using the G word.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, sweaty political comedy. The same people in every panel. Kissinger: A stout man with thick black glasses and wavy hair. Clothes and hair, identical in every panel unless a panel says otherwise. Nixon: dark suit, white shirt, dark tie. Places, unless a panel says otherwise. Each place is one and the same room or location in every panel and on every page. Panels 1, 2, 3, 4: White House and Cape Canaveral, 1969. Panel 1 (top, full width, 29% of the page height): Nixon, at the left, chest up, slumped at his desk with his tie undone, chin on the blotter, complains to Kissinger, at the right, chest up, who has heard this many times and is looking at the ceiling. Panel 2 (middle left, 44% of the page width, 31% of its height): Nixon, chest up, under television lights, sweating nobly, points at the heavens. Panel 3 (middle right, 44% of the page width, 31% of its height): A family on a sofa, chest up, lit blue by the television. For the first time in months, they're sitting forward. Panel 4 (bottom, full width, 31% of the page height): Nixon, right of center, chest up, alone at the White House window at night, looks up at the golden web with his hands clasped behind him. In this light he looks almost like a man at prayer. Suits, vehicles, screens and papers have no writing or logos. Light from the crack is warm white and gold, never silver. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 32%, full width, over plain office wall. Panel 2: the top 48%, full width, over dark curtain. Panel 3: the top 40%, full width, over dark wall. Panel 4: the left 44%, full height, over dark room. Output: `chapters/ch018/clean-art/page-004.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: The ribbon of light is at the same height on pages 12, 13 and 14.
- Lettering: every listed word is present and correctly spelled, in reading order.
