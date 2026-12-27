# Director Brief — ch018, Page 005

## Page purpose
Apollo 11 leaves for the edge of the world.

## Source trace
- `source/chapters/ch026.txt:L39-L46`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - `visual-bible/characters/char-006/reference-card.png` (Nixon, as on the char-006 card and in ch001)
  - Neil Armstrong has no card. An astronaut in a white 1969 Apollo suit with a plain blue band on the arm. Inside the helmet, a lean, fair-haired, calm face, painted in the book's style and not as a photographic likeness.
  - Buzz Aldrin has no card. An astronaut in a white 1969 Apollo suit with a plain red band on the arm. Inside the helmet, a square, dark-browed, worried face, in the book's style.
- Clothes: Nixon: dark suit, white shirt, dark tie.
- Art output, unlettered: `chapters/ch018/clean-art/page-005.png`
- Finished page, after lettering: `chapters/ch018/finished-pages/page-005.png`

## Page layout
Portrait 2:3 comic page, right-hand side. 5 panels, with the exact sizes in `visual-bible/seating/ch018-panels.json`.

## Panel directives
- Panel 1 (top, full width, 27% of the page height): Armstrong, center, and Aldrin, right, chest up, in white suits with their helmets under their arms, shake hands with Nixon, at the left, in the Florida sun. Nixon holds on slightly too long.
- Panel 2 (middle left, 44% of the page width, 31% of its height): A crowd on a beach, close together, chest up, faces lit orange, all lift their chins at once. A child on someone's shoulders covers her ears.
- Panel 3 (middle right, 44% of the page width, 31% of its height): Armstrong and Aldrin, chest up, helmets on, side by side in a tiny cabin full of dials, look out. On their visors hangs a blue Earth.
- Panel 4 (bottom left, 44% of the page width, 32% of its height): Armstrong, very close, sweat on his lip, hand on the stick. A red light blinks on his face.
- Panel 5 (bottom right, 44% of the page width, 32% of its height): Aldrin, very close, eyes tight shut and then, cautiously, one of them open.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel.
- Aldrin has a red arm band and Armstrong a blue one, so that the reader can tell them apart in their helmets. Keep their visors clear enough to see their faces.
- On the sphere, the crack is always on the right and the lunar module on the left.
- **The long note:** from page 12 a single thin ribbon of gold light comes up out of the crack and crosses every panel at the same height, about 40% of the way down each page. It runs off the right edge of page 12 and comes in at the left edge of page 13. The letters are added along it afterwards.
- Page 6 repeats the composition of the impact page in ch001 (`chapters/ch001/finished-pages/`), but calm.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top), caption: `On July 16, 1969, Nixon wished them godspeed.`
- Panel 2, 1 (top), sfx: `RRRRRRRRRRRR`
- Panel 3, 1 (top), caption: `The sphere was 250,000 miles away in every direction, and made of perfect flawless crystal.`
- Panel 4, 1 (top), sfx: `BEEP BEEP BEEP`
- Panel 5, 1 (top), caption: `With twenty-five seconds of fuel to spare, they touched down.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, heroic, sunlit and then breathless. The same people in every panel. Neil Armstrong: An astronaut in a white 1969 Apollo suit with a plain blue band on the arm. Inside the helmet, a lean, fair-haired, calm face, painted in the book's style and not as a photographic likeness. Buzz Aldrin: An astronaut in a white 1969 Apollo suit with a plain red band on the arm. Inside the helmet, a square, dark-browed, worried face, in the book's style. Clothes and hair, identical in every panel unless a panel says otherwise. Nixon: dark suit, white shirt, dark tie. Places, unless a panel says otherwise. Each place is one and the same room or location in every panel and on every page. Panels 1, 2: White House and Cape Canaveral, 1969. Panels 3, 4, 5: The outside of the crystal sphere: a flat, flawless, glassy plain under black sky, split by one enormous crack full of light. Panel 1 (top, full width, 27% of the page height): Armstrong, center, and Aldrin, right, chest up, in white suits with their helmets under their arms, shake hands with Nixon, at the left, in the Florida sun. Nixon holds on slightly too long. Panel 2 (middle left, 44% of the page width, 31% of its height): A crowd on a beach, close together, chest up, faces lit orange, all lift their chins at once. A child on someone's shoulders covers her ears. Panel 3 (middle right, 44% of the page width, 31% of its height): Armstrong and Aldrin, chest up, helmets on, side by side in a tiny cabin full of dials, look out. On their visors hangs a blue Earth. Panel 4 (bottom left, 44% of the page width, 32% of its height): Armstrong, very close, sweat on his lip, hand on the stick. A red light blinks on his face. Panel 5 (bottom right, 44% of the page width, 32% of its height): Aldrin, very close, eyes tight shut and then, cautiously, one of them open. Suits, vehicles, screens and papers have no writing or logos. Light from the crack is warm white and gold, never silver. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 28%, full width, over blue sky. Panel 2: the top 26%, full width, over orange sky. Panel 3: the top 36%, full width, over dark cabin. Panel 4: the top 26%, full width, over dark cabin. Panel 5: the top 40%, full width, over dark cabin. Output: `chapters/ch018/clean-art/page-005.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: The ribbon of light is at the same height on pages 12, 13 and 14.
- Lettering: every listed word is present and correctly spelled, in reading order.
