# Director Brief — ch010, Page 007

## Page purpose
Uriel draws God's machine in fire, and admits that he hacked it.

## Source trace
- `source/chapters/ch015.txt:L65-L72`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - `visual-bible/characters/char-009/reference-card.png` (Sohu, eight years old)
  - `visual-bible/characters/char-008/reference-card.png` (Uriel)
- Clothes: Sohu: exactly the clothes on her reference card, black hair in braids.
- Clothes: Uriel: white robe with gold trim, great golden wings, long golden hair, eyes that glow gold.
- Art output, unlettered: `chapters/ch010/clean-art/page-007.png`
- Finished page, after lettering: `chapters/ch010/finished-pages/page-007.png`

## Page layout
Portrait 2:3 comic page, right-hand side. 4 panels, with the exact sizes in `visual-bible/seating/ch010-panels.json`.

## Panel directives
- Panel 1 (top, full bleed to the page edges, 57% of the page height): Dusk. Uriel, right of center, tremendous, draws in lines of fire on the sky with one fingertip: ten blazing sapphire globes joined by twenty-two burning paths, in the classic Tree of Life pattern of three columns. Its blue and gold light pours over the sea. Sohu, large in the left foreground in three-quarter back view, frying pan forgotten in her hand, looks up at it with her mouth open.
- Panel 2 (bottom left, 28% of the page width, 38% of its height): Uriel, chest up, lit by the fire, says something tremendous in the voice of someone who fixed the office printer.
- Panel 3 (bottom center, 28% of the page width, 38% of its height): Sohu, chest up, blue and gold light on her face, tries to take this in.
- Panel 4 (bottom right, 28% of the page width, 38% of its height): Uriel, chest up, perfectly serious, both palms turned up.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel, and both of them are funny because they mean it. Show the whole cloud once, on page 1.
- Uriel stands waist-deep in the sea and never floats. He is five hundred feet tall, so beside Sohu we usually see only his face, or one hand. His eyes are level and glow gold, as on his card.
- Sohu and her kayak keep the proportions of `chapters/ch003/finished-pages/page-008.png`, panel 3.
- Sohu is on the left and Uriel on the right, unless a panel says otherwise.
- The fish is gross and funny, never gory. Its blood is a small dark splash.
- The diagram has exactly ten globes in three columns (three, four and three, with the four in the middle) and no letters. If the generator can't draw it, paint the glow and add the diagram afterwards.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top-left), Uriel, Uriel's plaque: `THE TEN SEPHIROT ARE A SERIES OF JEWELS THROUGH WHICH DIVINE POWER FLOWS FROM GOD TO THE FINITE WORLD. THERE ARE TWENTY-TWO PATHS BETWEEN THESE JEWELS.`
- Panel 1, 2 (bottom-right), Sohu, speech balloon: `Okay. But what does all this mean?`
- Panel 2, 1 (top), Uriel, Uriel's plaque: `THIS WAS GOD’S MACHINE FOR CREATING THE WORLD. IT HAD MANY PROBLEMS. SO I HACKED INTO IT AND MADE IT EMULATE A DIFFERENT MACHINE WHICH RUNS THE WORLD MY WAY.`
- Panel 3, 1 (top), Sohu, speech balloon: `So the whole universe runs on this system of sapphires connected by paths?`
- Panel 4, 1 (top), Uriel, Uriel's plaque: `MOST OF IT RUNS ON SAPPHIRES ON PATHS, BUT I USE RUBY ON RAILS FOR THE DATABASES.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, holy fire against a darkening sky, then a programmer's shrug. Clothes and hair, identical in every panel unless a panel says otherwise. Sohu: exactly the clothes on her reference card, black hair in braids. Uriel: white robe with gold trim, great golden wings, long golden hair, eyes that glow gold. Panel 1 (top, full bleed to the page edges, 57% of the page height): Dusk. Uriel, right of center, tremendous, draws in lines of fire on the sky with one fingertip: ten blazing sapphire globes joined by twenty-two burning paths, in the classic Tree of Life pattern of three columns. Its blue and gold light pours over the sea. Sohu, large in the left foreground in three-quarter back view, frying pan forgotten in her hand, looks up at it with her mouth open. Panel 2 (bottom left, 28% of the page width, 38% of its height): Uriel, chest up, lit by the fire, says something tremendous in the voice of someone who fixed the office printer. Panel 3 (bottom center, 28% of the page width, 38% of its height): Sohu, chest up, blue and gold light on her face, tries to take this in. Panel 4 (bottom right, 28% of the page width, 38% of its height): Uriel, chest up, perfectly serious, both palms turned up. The streams of light around Uriel are tiny soft sparks, too small to read as letters. Bottles and books are blank. Uriel stands waist-deep in the sea and never floats. The diagram has exactly ten globes in three columns (three, four and three, with the four in the middle) and no letters. If the generator can't draw it, paint the glow and add the diagram afterwards. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top left, about 45% wide and 24% high, over dusk sky; and the bottom right, about 45% wide and 14% high, over dark sea. Panel 2: the top 52%, full width, over dusk sky. Panel 3: the top 46%, full width, over dusk sky. Panel 4: the top 46%, full width, over dusk sky. Output: `chapters/ch010/clean-art/page-007.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: Uriel is in the water, not floating, and his eyes glow gold.
- Art: Sohu looks about eight, with light brown skin and black braids.
- Art: The diagram has ten globes in three columns, and no letters.
- Lettering: every listed word is present and correctly spelled, in reading order.
