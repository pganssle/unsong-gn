# Director Brief — ch008, Page 010

## Page purpose
The system behind the story. Ana tries her copy, and it's dead too.

## Source trace
- `source/chapters/ch013.txt:L70-L85`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - `visual-bible/characters/char-001/reference-card.png` (Aaron: NO glasses from May 11, 2017 onward, clean-shaven, gray-blue hoodie)
  - `visual-bible/characters/char-002/reference-card.png` (Ana: short, pale blonde bun, cream cardigan, plum top)
- Clothes: Aaron: open gray-blue zip hoodie, plain gray T-shirt, blue jeans, messy dark brown hair, NO glasses, except in Panel 2, a flashback, where he has glasses and a headset.
- Clothes: Ana: she has just got out of bed: plain plum T-shirt, dark pajama trousers and bare feet, with a cream cable-knit cardigan on top, and a messy pale blonde bun. She has no jeans, shoes or boots.
- Art output, unlettered: `chapters/ch008/clean-art/page-010.png`
- Finished page, after lettering: `chapters/ch008/finished-pages/page-010.png`

## Page layout
Portrait 2:3 comic page, left-hand side. 5 panels, with the exact sizes in `visual-bible/seating/ch008-panels.json`.

## Panel directives
- Panel 1 (top left, 44% of the page width, 31% of its height): Aaron, chest up, eyes closed, taps his temple with a small smug smile. The tiny painted legionnaire, tyrannosaurus and Lincoln march in single file through the air around his head like toys.
- Panel 2 (top right, 44% of the page width, 31% of its height): His gray work cubicle, a few days earlier. Aaron, wearing glasses and a headset, slumps on one fist and recites with dead eyes, a rubber band around his fingers. In the lens of his glasses a tiny bright dinosaur is dancing.
- Panel 3 (middle left, 44% of the page width, 29% of its height): Back in the bedroom. Aaron, large at the right, has seized Ana by both shoulders, wild with a new idea. Ana, at the left, leans back, startled.
- Panel 4 (middle right, 44% of the page width, 29% of its height): Ana, chest up, kneels very straight over the dark gray laptop with her eyes closed and one hand raised, speaking clearly and beautifully.
- Panel 5 (bottom, full width, 31% of the page height): Silence. Ana, at the left, very close, has opened her eyes and is looking at Aaron. She doesn't have to say it. Aaron, at the right, a little out of focus, reads it in her face, and his own falls.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel. Show each room once, then keep backgrounds simple.
- **Aaron has no glasses in the present.** The Name in ch007 healed his eyes. Only the two flashbacks, page 5 panel 4 and page 10 panel 2, show glasses.
- The cracks in the sky are a fine glowing web, never lightning.
- Computers and books are blank, without logos or writing.
- Ana is on the left and Aaron on the right in the bedroom.
- Panel 2 is the past, so Aaron has glasses there.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top), caption: `Every letter has a person, an action, and an object. ROS-AILE becomes a Roman sitting with a lantern. The weirder the story, the better it sticks.`
- Panel 2, 1 (top), caption: `I work eight hours a day reciting meaningless syllables. I’d have gone crazy if I didn’t have some way to make it useful.`
- Panel 3, 1 (top-right), Aaron, speech balloon: `Ana! You have the Name! You try!`
- Panel 3, 2 (top-left, below), Ana, speech balloon: `I only know what I took from your head.`
- Panel 4, 1 (top), Ana, speech balloon: `ROS-AILE-KAPHILUTON-MIRAKOI-KALANIEMI-TSHANA-KAI-KAI-EPHSANDER-GALISDO-TAHUN…`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, cocky and bright at first, then quietly frightening. Clothes and hair, identical in every panel unless a panel says otherwise. Aaron: open gray-blue zip hoodie, plain gray T-shirt, blue jeans, messy dark brown hair, NO glasses, except in Panel 2, a flashback, where he has glasses and a headset. Ana: she has just got out of bed: plain plum T-shirt, dark pajama trousers and bare feet, with a cream cable-knit cardigan on top, and a messy pale blonde bun. She has no jeans, shoes or boots. Panel 1 (top left, 44% of the page width, 31% of its height): Aaron, chest up, eyes closed, taps his temple with a small smug smile. The tiny painted legionnaire, tyrannosaurus and Lincoln march in single file through the air around his head like toys. Panel 2 (top right, 44% of the page width, 31% of its height): His gray work cubicle, a few days earlier. Aaron, wearing glasses and a headset, slumps on one fist and recites with dead eyes, a rubber band around his fingers. In the lens of his glasses a tiny bright dinosaur is dancing. Panel 3 (middle left, 44% of the page width, 29% of its height): Back in the bedroom. Aaron, large at the right, has seized Ana by both shoulders, wild with a new idea. Ana, at the left, leans back, startled. Panel 4 (middle right, 44% of the page width, 29% of its height): Ana, chest up, kneels very straight over the dark gray laptop with her eyes closed and one hand raised, speaking clearly and beautifully. Panel 5 (bottom, full width, 31% of the page height): Silence. Ana, at the left, very close, has opened her eyes and is looking at Aaron. She doesn't have to say it. Aaron, at the right, a little out of focus, reads it in her face, and his own falls. Aaron never wears glasses, unless a panel says so. Cracks in the sky are a fine glowing web, never lightning. Computers, books and cards are blank. Ana is on the left and Aaron on the right in the bedroom. Panel 2 is the past, so Aaron has glasses there. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 38%, full width, over plain wall. Panel 2: the top 34%, full width, over gray cubicle wall. Panel 3: the top 40%, full width, over plain wall. Panel 4: the top 40%, full width, over plain wall. Panel 5: the top 15%, full width, over plain wall. Output: `chapters/ch008/clean-art/page-010.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: Aaron has no glasses, except in the two flashbacks named under Staging.
- Art: Aaron wears glasses only in Panel 2.
- Lettering: every listed word is present and correctly spelled, in reading order.
