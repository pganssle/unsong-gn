# Director Brief — ch018, Page 008

## Page purpose
Down the crack, meter by meter.

## Source trace
- `source/chapters/ch026.txt:L59-L70`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - No character reference required.
  - Neil Armstrong has no card. An astronaut in a white 1969 Apollo suit with a plain blue band on the arm. Inside the helmet, a lean, fair-haired, calm face, painted in the book's style and not as a photographic likeness.
  - Houston has no card. Mission controllers in white shirts, thin ties and headsets. The one who speaks is a crew-cut man of about forty.

- Art output, unlettered: `chapters/ch018/clean-art/page-008.png`
- Finished page, after lettering: `chapters/ch018/finished-pages/page-008.png`

## Page layout
Portrait 2:3 comic page, left-hand side. 4 panels, with the exact sizes in `visual-bible/seating/ch018-panels.json`.

## Panel directives
- Panel 1 (top left, 44% of the page width, 29% of its height): Armstrong, chest up, between two sheer walls of glass, gold light on the soles of his boots and under his chin.
- Panel 2 (top right, 44% of the page width, 29% of its height): Mission control. Rows of controllers, chest up, in headsets, no one breathing. The crew-cut man in front grips his microphone.
- Panel 3 (middle, full width, 25% of the page height): The point of the climbing hook, close, dips into the surface of the light. There's no splash and no ripple. Armstrong's intent face is reflected upside down in it.
- Panel 4 (bottom, full bleed to the page edges, 40% of the page height): Armstrong, left of center, large, waist up, hangs by one hand just above the light and stretches out one gloved finger to touch it. The glove passes in to the second knuckle. His face, lit gold through the visor, has lost every trace of the professional. He looks like a boy touching snow.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel.
- Aldrin has a red arm band and Armstrong a blue one, so that the reader can tell them apart in their helmets. Keep their visors clear enough to see their faces.
- On the sphere, the crack is always on the right and the lunar module on the left.
- **The long note:** from page 12 a single thin ribbon of gold light comes up out of the crack and crosses every panel at the same height, about 40% of the way down each page. It runs off the right edge of page 12 and comes in at the left edge of page 13. The letters are added along it afterwards.
- Page 6 repeats the composition of the impact page in ch001 (`chapters/ch001/finished-pages/`), but calm.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top), Neil Armstrong, speech balloon: `Houston, I’m down about three meters now. I think it’s an object, or a barrier, or a transition or something.`
- Panel 2, 1 (top), Houston, speech balloon: `Roger that, Commander Armstrong.`
- Panel 3, 1 (top), Neil Armstrong, speech balloon: `The hook passes through. It is still intact.`
- Panel 4, 1 (top), Neil Armstrong, speech balloon: `I’m going to touch the light source now…I don’t feel anything. My finger passes right through.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, procedural, hushed and warmer in every panel. The same people in every panel. Neil Armstrong: An astronaut in a white 1969 Apollo suit with a plain blue band on the arm. Inside the helmet, a lean, fair-haired, calm face, painted in the book's style and not as a photographic likeness. Houston: Mission controllers in white shirts, thin ties and headsets. The one who speaks is a crew-cut man of about forty. Places, unless a panel says otherwise. Each place is one and the same room or location in every panel and on every page. Panels 1, 3, 4: The outside of the crystal sphere: a flat, flawless, glassy plain under black sky, split by one enormous crack full of light. Panel 2: Mission control, Houston. Panel 1 (top left, 44% of the page width, 29% of its height): Armstrong, chest up, between two sheer walls of glass, gold light on the soles of his boots and under his chin. Panel 2 (top right, 44% of the page width, 29% of its height): Mission control. Rows of controllers, chest up, in headsets, no one breathing. The crew-cut man in front grips his microphone. Panel 3 (middle, full width, 25% of the page height): The point of the climbing hook, close, dips into the surface of the light. There's no splash and no ripple. Armstrong's intent face is reflected upside down in it. Panel 4 (bottom, full bleed to the page edges, 40% of the page height): Armstrong, left of center, large, waist up, hangs by one hand just above the light and stretches out one gloved finger to touch it. The glove passes in to the second knuckle. His face, lit gold through the visor, has lost every trace of the professional. He looks like a boy touching snow. Suits, vehicles, screens and papers have no writing or logos. Light from the crack is warm white and gold, never silver. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 44%, full width, over dark glass. Panel 2: the top 34%, full width, over dim ceiling. Panel 3: the top 30%, full width, over dark glass. Panel 4: the top 26%, full width, over dark glass. Output: `chapters/ch018/clean-art/page-008.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: The ribbon of light is at the same height on pages 12, 13 and 14.
- Lettering: every listed word is present and correctly spelled, in reading order.
