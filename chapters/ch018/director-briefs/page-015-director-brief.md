# Director Brief — ch018, Page 015

## Page purpose
The cable comes up empty.

## Source trace
- `source/chapters/ch026.txt:L82-L85`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - No character reference required.
  - Buzz Aldrin has no card. An astronaut in a white 1969 Apollo suit with a plain red band on the arm. Inside the helmet, a square, dark-browed, worried face, painted in the book's style.
  - Houston has no card. Mission controllers in white short-sleeve shirts, thin dark ties and headsets. The one who speaks is a crew-cut man of about forty.
- Art output, unlettered: `chapters/ch018/clean-art/page-015.png`
- Finished page, after lettering: `chapters/ch018/finished-pages/page-015.png`

## Page layout
Portrait 2:3 comic page, right-hand side. 3 panels, with the exact sizes in `visual-bible/seating/ch018-panels.json`.

## Panel directives
- Panel 1 (top, full width, 30% of the page height): Aldrin, center, large, waist up, on his knees at the edge, hauls the cable up hand over hand with his whole back. It comes much too easily. Loops of it pile up around his knees.
- Panel 2 (middle, full width, 30% of the page height): The end of the cable, very close, center, lies across Aldrin's two open gloves: a neat, closed, undamaged clip with nothing in it. Above it, out of the dark, his face looks down at it through the visor.
- Panel 3 (bottom, full width, 31% of the page height): The crew-cut controller, chest up, takes his headset off one ear, staring at nothing as the room behind him goes dead silent.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel.
- Aldrin has a red arm band and Armstrong a blue one, so that the reader can tell them apart in their helmets. Keep their visors clear enough to see their faces.
- On the sphere, the crack is always on the right and the lunar module on the left.
- All radio speech uses one consistent radio balloon style.
- **The long note:** from page 20 a single thin ribbon of gold light comes up out of the crack and crosses every panel at the same height, about 40% of the way down each page. It runs off the right edge of page 20, comes in at the left edge of page 21, and leaves through the window on page 22. The letters are added along it afterwards.
- Page 10 repeats the composition of the impact page in ch001 (`chapters/ch001/finished-pages/`), but calm.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (right), sfx: `zzzzip zzzzip`
- Panel 2, 1 (top), Buzz Aldrin, radio balloon: `Houston, the end of the cable is no longer attached to Commander Armstrong.`
- Panel 3, 1 (top), Houston, speech balloon: `Fuck.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, hollow shock and cold dread. The same people in every panel. Buzz Aldrin: An astronaut in a white 1969 Apollo suit with a plain red band on the arm. Inside the helmet, a square, dark-browed, worried face, painted in the book's style. Houston: Mission controllers in white short-sleeve shirts, thin dark ties and headsets. The one who speaks is a crew-cut man of about forty. Places, unless a panel says otherwise. Each place is one and the same room or location in every panel and on every page. Panels 1, 2: The outside of the crystal sphere: a flat, flawless, glassy plain under black sky, split by one enormous crack full of warm white-gold light. Panel 3: Mission control, Houston, 1969. Panel 1 (top, full width, 30% of the page height): Aldrin, center, large, waist up, on his knees at the edge, hauls the cable up hand over hand with his whole back. It comes much too easily. Loops of it pile up around his knees. Panel 2 (middle, full width, 30% of the page height): The end of the cable, very close, center, lies across Aldrin's two open gloves: a neat, closed, undamaged clip with nothing in it. Above it, out of the dark, his face looks down at it through the visor. Panel 3 (bottom, full width, 31% of the page height): The crew-cut controller, chest up, takes his headset off one ear, staring at nothing as the room behind him goes dead silent. Suits, vehicles, screens and papers have no writing or logos. Light from the crack is warm white and gold, never silver. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the right 34%, full height, over black sky. Panel 2: the top 34%, full width, over dark crystal background. Panel 3: the top 32%, full width, over dim Mission Control wall. Output: `chapters/ch018/clean-art/page-015.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: The ribbon of light is at the same height on pages 20, 21 and 22.
- Lettering: every listed word is present and correctly spelled, in reading order.
