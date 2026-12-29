# Director Brief — ch018, Page 008

## Page purpose
The treacherous descent and touchdown at Tranquility Base.

## Source trace
- `source/chapters/ch026.txt:L43-L47`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - No character reference required.
  - Neil Armstrong has no card. An astronaut in a white 1969 Apollo suit with a plain blue band on the arm. Inside the helmet, a lean, fair-haired, calm face, painted in the book's style and not as a photographic likeness.
  - Buzz Aldrin has no card. An astronaut in a white 1969 Apollo suit with a plain red band on the arm. Inside the helmet, a square, dark-browed, worried face, painted in the book's style.
- Art output, unlettered: `chapters/ch018/clean-art/page-008.png`
- Finished page, after lettering: `chapters/ch018/finished-pages/page-008.png`

## Page layout
Portrait 2:3 comic page, left-hand side. 3 panels, with the exact sizes in `visual-bible/seating/ch018-panels.json`.

## Panel directives
- Panel 1 (top, full width, 30% of the page height): Armstrong and Aldrin, chest up, helmets on, side by side in the tiny Eagle cabin full of dials, look out through the triangular window. On their visors hangs a small blue Earth and the shimmering glass horizon below.
- Panel 2 (middle, full width, 30% of the page height): Armstrong, very close inside his visor, sweat beading on his upper lip, gloved hand steady on the thruster stick. A red warning light blinks across his face.
- Panel 3 (bottom, full width, 31% of the page height): Aldrin, right, eyes tight shut and then cautiously opening one eye; Armstrong, left, exhales calmly and keys his radio as warm golden light from the nearby crack washes across the cabin window.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel.
- Aldrin has a red arm band and Armstrong a blue one, so that the reader can tell them apart in their helmets. Keep their visors clear enough to see their faces.
- On the sphere, the crack is always on the right and the lunar module on the left.
- All radio speech uses one consistent radio balloon style.
- **The long note:** from page 20 a single thin ribbon of gold light comes up out of the crack and crosses every panel at the same height, about 40% of the way down each page. It runs off the right edge of page 20, comes in at the left edge of page 21, and leaves through the window on page 22. The letters are added along it afterwards.
- Page 10 repeats the composition of the impact page in ch001 (`chapters/ch001/finished-pages/`), but calm.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top), caption: `Four days and 250,000 miles later, the lunar module Eagle detached from its mother ship. Inside were Neil Armstrong and Buzz Aldrin, who had accepted the task of landing on the crystal sphere and taking mankind’s first steps upon another heavenly body. Such as it was.`
- Panel 2, 1 (top), caption: `The descent proved more treacherous than expected, and the two came perilously close to running out of fuel for the thrusters and crashing into the crystal at enormous velocity…`
- Panel 2, 2 (bottom-right), sfx: `BEEP BEEP BEEP`
- Panel 3, 1 (top), caption: `…but with twenty-five seconds to spare they touched down at the chosen landing site right on the edge of one of the humongous cracks.`
- Panel 3, 2 (bottom-left), Neil Armstrong, radio balloon: `Tranquility base here. The Eagle has landed.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, tense, claustrophobic, and breathless. The same people in every panel. Neil Armstrong: An astronaut in a white 1969 Apollo suit with a plain blue band on the arm. Inside the helmet, a lean, fair-haired, calm face, painted in the book's style and not as a photographic likeness. Buzz Aldrin: An astronaut in a white 1969 Apollo suit with a plain red band on the arm. Inside the helmet, a square, dark-browed, worried face, painted in the book's style. Places, unless a panel says otherwise. Each place is one and the same room or location in every panel and on every page. Panels 1, 2, 3: The outside of the crystal sphere: a flat, flawless, glassy plain under black sky, split by one enormous crack full of warm white-gold light. Panel 1 (top, full width, 30% of the page height): Armstrong and Aldrin, chest up, helmets on, side by side in the tiny Eagle cabin full of dials, look out through the triangular window. On their visors hangs a small blue Earth and the shimmering glass horizon below. Panel 2 (middle, full width, 30% of the page height): Armstrong, very close inside his visor, sweat beading on his upper lip, gloved hand steady on the thruster stick. A red warning light blinks across his face. Panel 3 (bottom, full width, 31% of the page height): Aldrin, right, eyes tight shut and then cautiously opening one eye; Armstrong, left, exhales calmly and keys his radio as warm golden light from the nearby crack washes across the cabin window. Suits, vehicles, screens and papers have no writing or logos. Light from the crack is warm white and gold, never silver. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 38%, full width, over dark cabin roof. Panel 2: the top 38%, full width, over dark cabin wall. Panel 3: the top 42%, full width, over dark cabin wall. Output: `chapters/ch018/clean-art/page-008.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: The ribbon of light is at the same height on pages 20, 21 and 22.
- Lettering: every listed word is present and correctly spelled, in reading order.
