# Director Brief — ch018, Page 014

## Page purpose
Silence. Ground control calls three times.

## Source trace
- `source/chapters/ch026.txt:L73-L81`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - No character reference required.
  - Houston has no card. Mission controllers in white short-sleeve shirts, thin dark ties and headsets. The one who speaks is a crew-cut man of about forty.
  - Buzz Aldrin has no card. An astronaut in a white 1969 Apollo suit with a plain red band on the arm. Inside the helmet, a square, dark-browed, worried face, painted in the book's style.
- Art output, unlettered: `chapters/ch018/clean-art/page-014.png`
- Finished page, after lettering: `chapters/ch018/finished-pages/page-014.png`

## Page layout
Portrait 2:3 comic page, left-hand side. 5 panels, with the exact sizes in `visual-bible/seating/ch018-panels.json`.

## Panel directives
- Panel 1 (top, full width, 27% of the page height): Exactly the same high view down the crack. There is only the cable now, going straight down into smooth, unbroken warm gold.
- Panel 2 (middle left, 44% of the page width, 31% of its height): The crew-cut controller leans into his desk microphone, eyes fixed on the dead green telemetry trace.
- Panel 3 (middle right, 44% of the page width, 31% of its height): Aldrin leans further over the crystal edge, one hand on the cable, staring down into the blindingly smooth gold.
- Panel 4 (bottom left, 44% of the page width, 32% of its height): The crew-cut controller, very close, knuckles white on the microphone, jaw tight.
- Panel 5 (bottom right, 44% of the page width, 32% of its height): Aldrin, very close, gold light on his visor and real fear in his eyes, tightening both gloves on the cable.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel.
- Aldrin has a red arm band and Armstrong a blue one, so that the reader can tell them apart in their helmets. Keep their visors clear enough to see their faces.
- On the sphere, the crack is always on the right and the lunar module on the left.
- All radio speech uses one consistent radio balloon style.
- **The long note:** from page 20 a single thin ribbon of gold light comes up out of the crack and crosses every panel at the same height, about 40% of the way down each page. It runs off the right edge of page 20, comes in at the left edge of page 21, and leaves through the window on page 22. The letters are added along it afterwards.
- Page 10 repeats the composition of the impact page in ch001 (`chapters/ch001/finished-pages/`), but calm.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (center), sfx: `…`
- Panel 2, 1 (top), Houston, speech balloon: `Ground control to Commander Armstrong. Come in, Commander Armstrong.`
- Panel 2, 2 (bottom), sfx: `…`
- Panel 3, 1 (top), Houston, radio balloon: `Ground control to Colonel Aldrin. Come in, Colonel Aldrin.`
- Panel 3, 2 (bottom), Buzz Aldrin, radio balloon: `Colonel Aldrin here, Houston. Commander Armstrong has disappeared below the light barrier.`
- Panel 4, 1 (top), Houston, speech balloon: `Ground control to Commander Armstrong. COME IN, COMMANDER ARMSTRONG.`
- Panel 4, 2 (bottom), sfx: `…`
- Panel 5, 1 (top), Buzz Aldrin, radio balloon: `He’s not answering. Houston, I’m going to pull up the cable, bring him back.`
- Panel 5, 2 (bottom), Houston, radio balloon: `Do that immediately, Colonel.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, chilling stillness breaking into panic. The same people in every panel. Houston: Mission controllers in white short-sleeve shirts, thin dark ties and headsets. The one who speaks is a crew-cut man of about forty. Buzz Aldrin: An astronaut in a white 1969 Apollo suit with a plain red band on the arm. Inside the helmet, a square, dark-browed, worried face, painted in the book's style. Places, unless a panel says otherwise. Each place is one and the same room or location in every panel and on every page. Panels 1, 3, 5: The outside of the crystal sphere: a flat, flawless, glassy plain under black sky, split by one enormous crack full of warm white-gold light. Panels 2, 4: Mission control, Houston, 1969. Panel 1 (top, full width, 27% of the page height): Exactly the same high view down the crack. There is only the cable now, going straight down into smooth, unbroken warm gold. Panel 2 (middle left, 44% of the page width, 31% of its height): The crew-cut controller leans into his desk microphone, eyes fixed on the dead green telemetry trace. Panel 3 (middle right, 44% of the page width, 31% of its height): Aldrin leans further over the crystal edge, one hand on the cable, staring down into the blindingly smooth gold. Panel 4 (bottom left, 44% of the page width, 32% of its height): The crew-cut controller, very close, knuckles white on the microphone, jaw tight. Panel 5 (bottom right, 44% of the page width, 32% of its height): Aldrin, very close, gold light on his visor and real fear in his eyes, tightening both gloves on the cable. Suits, vehicles, screens and papers have no writing or logos. Light from the crack is warm white and gold, never silver. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the center, over smooth gold light. Panel 2: the top 36%, full width, over dim Mission Control wall. Panel 3: the top 42%, full width, over black sky. Panel 4: the top 36%, full width, over dark room. Panel 5: the top 40%, full width, over black sky. Output: `chapters/ch018/clean-art/page-014.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: The ribbon of light is at the same height on pages 20, 21 and 22.
- Lettering: every listed word is present and correctly spelled, in reading order.
