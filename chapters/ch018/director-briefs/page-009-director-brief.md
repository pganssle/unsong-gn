# Director Brief — ch018, Page 009

## Page purpose
He climbs into the light, and doesn't answer.

## Source trace
- `source/chapters/ch026.txt:L71-L81`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - No character reference required.
  - Neil Armstrong has no card. An astronaut in a white 1969 Apollo suit with a plain blue band on the arm. Inside the helmet, a lean, fair-haired, calm face, painted in the book's style and not as a photographic likeness.
  - Houston has no card. Mission controllers in white shirts, thin ties and headsets. The one who speaks is a crew-cut man of about forty.
  - Buzz Aldrin has no card. An astronaut in a white 1969 Apollo suit with a plain red band on the arm. Inside the helmet, a square, dark-browed, worried face, in the book's style.

- Art output, unlettered: `chapters/ch018/clean-art/page-009.png`
- Finished page, after lettering: `chapters/ch018/finished-pages/page-009.png`

## Page layout
Portrait 2:3 comic page, right-hand side. 5 panels, with the exact sizes in `visual-bible/seating/ch018-panels.json`.

## Panel directives
- Panel 1 (top left, 44% of the page width, 31% of its height): Armstrong, seen from above, is in the light up to his chest. He looks up at us one last time and gives a small, brisk nod.
- Panel 2 (top right, 44% of the page width, 31% of its height): Exactly the same view. There's only the cable now, going down into smooth unbroken gold.
- Panel 3 (middle left, 44% of the page width, 25% of its height): The crew-cut controller, very close, knuckles white on the microphone.
- Panel 4 (middle right, 44% of the page width, 25% of its height): Aldrin, very close, gold light on his visor and real fear in his eyes.
- Panel 5 (bottom, full width, 34% of the page height): Aldrin, center, large, waist up, on his knees at the edge, hauls the cable up hand over hand with his whole back. It comes much too easily. Loops of it are piling up round his knees.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel.
- Aldrin has a red arm band and Armstrong a blue one, so that the reader can tell them apart in their helmets. Keep their visors clear enough to see their faces.
- On the sphere, the crack is always on the right and the lunar module on the left.
- **The long note:** from page 12 a single thin ribbon of gold light comes up out of the crack and crosses every panel at the same height, about 40% of the way down each page. It runs off the right edge of page 12 and comes in at the left edge of page 13. The letters are added along it afterwards.
- Page 6 repeats the composition of the impact page in ch001 (`chapters/ch001/finished-pages/`), but calm.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top), Neil Armstrong, speech balloon: `Houston, I’m going to climb into the light source.`
- Panel 2, 1 (center), sfx: `…`
- Panel 3, 1 (top), Houston, speech balloon: `COME IN, COMMANDER ARMSTRONG.`
- Panel 4, 1 (top), Buzz Aldrin, speech balloon: `He’s not answering. I’m going to pull up the cable, bring him back.`
- Panel 5, 1 (right), sfx: `zzzzip zzzzip`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, silence stretching like wire. The same people in every panel. Neil Armstrong: An astronaut in a white 1969 Apollo suit with a plain blue band on the arm. Inside the helmet, a lean, fair-haired, calm face, painted in the book's style and not as a photographic likeness. Houston: Mission controllers in white shirts, thin ties and headsets. The one who speaks is a crew-cut man of about forty. Buzz Aldrin: An astronaut in a white 1969 Apollo suit with a plain red band on the arm. Inside the helmet, a square, dark-browed, worried face, in the book's style. Places, unless a panel says otherwise. Each place is one and the same room or location in every panel and on every page. Panels 1, 2, 4, 5: The outside of the crystal sphere: a flat, flawless, glassy plain under black sky, split by one enormous crack full of light. Panel 3: Mission control, Houston. Panel 1 (top left, 44% of the page width, 31% of its height): Armstrong, seen from above, is in the light up to his chest. He looks up at us one last time and gives a small, brisk nod. Panel 2 (top right, 44% of the page width, 31% of its height): Exactly the same view. There's only the cable now, going down into smooth unbroken gold. Panel 3 (middle left, 44% of the page width, 25% of its height): The crew-cut controller, very close, knuckles white on the microphone. Panel 4 (middle right, 44% of the page width, 25% of its height): Aldrin, very close, gold light on his visor and real fear in his eyes. Panel 5 (bottom, full width, 34% of the page height): Aldrin, center, large, waist up, on his knees at the edge, hauls the cable up hand over hand with his whole back. It comes much too easily. Loops of it are piling up round his knees. Suits, vehicles, screens and papers have no writing or logos. Light from the crack is warm white and gold, never silver. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 34%, full width, over dark glass. Panel 2: the top 24%, full width, over dark glass. Panel 3: the top 40%, full width, over dim room. Panel 4: the top 40%, full width, over black sky. Panel 5: the top 22%, full width, over black sky. Output: `chapters/ch018/clean-art/page-009.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: The ribbon of light is at the same height on pages 12, 13 and 14.
- Lettering: every listed word is present and correctly spelled, in reading order.
