# Director Brief — ch015, Page 006

## Page purpose
She asks, and he tells the truth, which won't save him.

## Source trace
- `source/chapters/ch023.txt:L55-L67`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - `visual-bible/characters/char-017/reference-card.png` (Malia Ngo)
  - `visual-bible/characters/char-001/reference-card.png` (Aaron: NO glasses from May 11, 2017 onward, clean-shaven, gray-blue hoodie)
- Clothes: Ngo: purple dress, single string of pearls, pearl studs, low black heels, dark hair streaked with silver.
- Clothes: Aaron: open gray-blue zip hoodie, plain gray T-shirt, blue jeans, canvas shoes, messy, dusty dark brown hair, NO glasses. Everything he wears is powdered with plaster dust.
- Art output, unlettered: `chapters/ch015/clean-art/page-006.png`
- Finished page, after lettering: `chapters/ch015/finished-pages/page-006.png`

## Page layout
Portrait 2:3 comic page, left-hand side. 5 panels, with the exact sizes in `visual-bible/seating/ch015-panels.json`.

## Panel directives
- Panel 1 (top left, 44% of the page width, 29% of its height): Ngo, chest up, hands folded on the table.
- Panel 2 (top right, 44% of the page width, 29% of its height): Aaron, chest up, sweating, meets her eyes.
- Panel 3 (middle left, 44% of the page width, 29% of its height): Ngo's face, closer.
- Panel 4 (middle right, 44% of the page width, 29% of its height): Aaron's face, closer. A drop of sweat runs down past his eye.
- Panel 5 (bottom, full width, 32% of the page height): Ngo's eyes, huge, black and lightless, fill the whole right side of the panel. Reflected in them, or rather not reflected at all, is the place where Aaron should be. He's small at the left edge, chest up, pinned to his chair.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel. Show the conference room once, on page 3.
- **The wrongness:** in every panel where something is horribly wrong, all shadows lean the same way, against the light, and the upright lines of walls and doors bend very slightly. It grows stronger on each page. On the last page, after Aaron has gone, the walls are still bent around Ngo.
- Aaron has no glasses. He is dusty from the raid. He has a plain cloth gag until page 5.
- In the conference room Aaron sits on the left and Ngo is on the right, across the near corner of the table. Ngo's two guards stand behind Aaron, one on each side. The shadows follow Ngo from the door to her seat.
- Ngo is five feet tall, so everyone looks down at her, and everyone is afraid of her. She doesn't blink. She smiles kindly.
- Never illustrate the dog and the tree.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top), Ngo, speech balloon: `Please tell me the truth. Do you know any Divine Names of potential military value?`
- Panel 2, 1 (top), Aaron, speech balloon: `No. I don’t know any such Name.`
- Panel 2, 2 (bottom), caption: `It was God’s own truth. Because I had forgotten it. Because I was a moron.`
- Panel 3, 1 (top), Ngo, speech balloon: `Did you speak a Name that allowed you to find the location of the Moon?`
- Panel 4, 1 (top), Aaron, speech balloon: `I did.`
- Panel 5, 1 (top-right), Ngo, speech balloon: `How did you learn that Name?`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, a duel of close-ups, closer every time. Clothes and hair, identical in every panel unless a panel says otherwise. Ngo: purple dress, single string of pearls, pearl studs, low black heels, dark hair streaked with silver. Aaron: open gray-blue zip hoodie, plain gray T-shirt, blue jeans, canvas shoes, messy, dusty dark brown hair, NO glasses. Everything he wears is powdered with plaster dust. Places, unless a panel says otherwise. Each place is one and the same room or location in every panel and on every page. Panels 1, 2, 3, 4, 5: UNSONG conference room: one long table, two chairs, one door, a dim strip light. Panel 1 (top left, 44% of the page width, 29% of its height): Ngo, chest up, hands folded on the table. Panel 2 (top right, 44% of the page width, 29% of its height): Aaron, chest up, sweating, meets her eyes. Panel 3 (middle left, 44% of the page width, 29% of its height): Ngo's face, closer. Panel 4 (middle right, 44% of the page width, 29% of its height): Aaron's face, closer. A drop of sweat runs down past his eye. Panel 5 (bottom, full width, 32% of the page height): Ngo's eyes, huge, black and lightless, fill the whole right side of the panel. Reflected in them, or rather not reflected at all, is the place where Aaron should be. He's small at the left edge, chest up, pinned to his chair. Aaron never wears glasses. Doors, uniforms and walls have no writing. No blood. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 42%, full width, over plain wall. Panel 2: the top 44%, full width, over plain wall. Panel 3: the top 38%, full width, over plain wall. Panel 4: the top 28%, full width, over plain wall. Panel 5: the top 24%, full width, over shadow. Output: `chapters/ch015/clean-art/page-006.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: Aaron has no glasses.
- Art: Ngo looks human, with dark eyes that catch no light.
- Lettering: every listed word is present and correctly spelled, in reading order.
