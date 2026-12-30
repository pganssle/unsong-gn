# Director Brief — ch015, Page 010

## Page purpose
The Moon-Finding Name. No way out.

## Source trace
- `source/chapters/ch023.txt:L59-L62`

## Reference lock
- Style guide: `visual-bible/style.md`
- 3D spatial staging: `visual-bible/staging/ione-black-site/views/p08-corner-two-shot.png (corner seating geometry ONLY; do NOT copy 3D rendering)`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - `visual-bible/characters/char-017/reference-card.png` (Malia Ngo)
  - `visual-bible/characters/char-001/reference-card.png` (Aaron: NO glasses from May 11, 2017 onward, clean-shaven, gray-blue hoodie)
- Clothes: Ngo: five feet tall (everyone towers over her), 100% human, knee-length 3/4-sleeve purple sheath dress, single string of pearls, pearl studs, low black heels, dark chin-length bob streaked with silver, wide-set pitch-black eyes with zero white catchlights (omit all white specular highlights from her eyes even if present on her reference card).
- Clothes: Aaron: open gray-blue zip hoodie, plain gray T-shirt, blue jeans, canvas shoes, messy, dusty dark brown hair, NO glasses. Everything he wears is powdered with plaster dust.
- Art output, unlettered: `chapters/ch015/clean-art/page-010.png`
- Finished page, after lettering: `chapters/ch015/finished-pages/page-010.png`

## Page layout
Portrait 2:3 comic page, left-hand side. 4 panels, with the exact sizes in `visual-bible/seating/ch015-panels.json`.

## Panel directives
- Panel 1 (top left, 44% of the page width, 28% of its height): Ngo's face, closer, perfectly still.
- Panel 2 (top right, 44% of the page width, 28% of its height): Aaron's face, closer. A drop of sweat runs down past his eye.
- Panel 3 (middle, full bleed to the page edges, 33% of the page height): Ngo's eyes, huge, black and lightless, fill the whole right side of the panel. Reflected in them, or rather not reflected at all, is the place where Aaron should be. He's small at the left edge, chest up, pinned to his chair.
- Panel 4 (bottom, full width, 29% of the page height): Aaron, at the left, chest up, every muscle visibly rigid, gripping the seat of his chair as Ngo leans across the corner of the table from the right, shadows pooling tightly around both of them.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel. Show the conference room once, on page 5.
- **The wrongness:** in every panel where something is horribly wrong, all shadows lean the same way, against the light, and the upright lines of walls and doors bend very slightly. It grows stronger on each page. On the last page, after Aaron has gone, the walls are still bent around Ngo.
- Aaron has no glasses. He is dusty from the raid. He has a plain cloth gag until page 8.
- In the conference room Aaron sits on the left and Ngo is on the right, across the near corner of the table. Ngo's two guards stand behind Aaron, one on each side. The shadows follow Ngo from the door to her seat.
- Ngo is five feet tall, so everyone looks down at her, and everyone is afraid of her. She doesn't blink. She smiles kindly.
- Never illustrate the dog and the tree having sex.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top), Ngo, speech balloon: `Did you speak a Name that allowed you to find the location of the Moon?`
- Panel 2, 1 (top), Aaron, speech balloon: `I did.`
- Panel 3, 1 (top-right), Ngo, speech balloon: `How did you learn that Name?`
- Panel 4, 1 (top), caption: `Every fiber of my body tensed at her oppressive closeness. It was a fair question. I had no way out this time. Either tell her what had happened, or lie like a rug and see exactly what those nightjar eyes could do.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and muted slate-and-sage Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, closing walls and oppressive proximity. The same people in every panel. Clothes and hair, identical in every panel unless a panel says otherwise. Ngo: five feet tall (everyone towers over her), 100% human, knee-length 3/4-sleeve purple sheath dress, single string of pearls, pearl studs, low black heels, dark chin-length bob streaked with silver, wide-set pitch-black eyes with zero white catchlights (omit all white specular highlights from her eyes even if present on her reference card). Aaron: open gray-blue zip hoodie, plain gray T-shirt, blue jeans, canvas shoes, messy, dusty dark brown hair, NO glasses. Everything he wears is powdered with plaster dust. Places, unless a panel says otherwise. Each place is one and the same room or location in every panel and on every page. Panels 1, 2, 3, 4: UNSONG conference room: one long table, two chairs, one door, a dim strip light. Panel 1 (top left, 44% of the page width, 28% of its height): Ngo's face, closer, perfectly still. Panel 2 (top right, 44% of the page width, 28% of its height): Aaron's face, closer. A drop of sweat runs down past his eye. Panel 3 (middle, full bleed to the page edges, 33% of the page height): Ngo's eyes, huge, black and lightless, fill the whole right side of the panel. Reflected in them, or rather not reflected at all, is the place where Aaron should be. He's small at the left edge, chest up, pinned to his chair. Panel 4 (bottom, full width, 29% of the page height): Aaron, at the left, chest up, every muscle visibly rigid, gripping the seat of his chair as Ngo leans across the corner of the table from the right, shadows pooling tightly around both of them. Aaron never wears glasses. Doors, uniforms and walls have no writing. No blood. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 38%, full width, over plain wall. Panel 2: the top 34%, full width, over plain wall. Panel 3: the top 28%, right half, over dark shadow. Panel 4: the top 40%, full width, over shadowed wall. Output: `chapters/ch015/clean-art/page-010.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: Aaron has no glasses.
- Art: Ngo looks human, with dark eyes that catch no light.
- Lettering: every listed word is present and correctly spelled, in reading order.
