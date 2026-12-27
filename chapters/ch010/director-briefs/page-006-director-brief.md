# Director Brief — ch010, Page 006

## Page purpose
Tens and twenty-twos. Sohu counts her piles.

## Source trace
- `source/chapters/ch015.txt:L54-L64`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - `visual-bible/characters/char-008/reference-card.png` (Uriel)
  - `visual-bible/characters/char-009/reference-card.png` (Sohu, eight years old)
- Clothes: Uriel: white robe with gold trim, great golden wings, long golden hair, eyes that glow gold.
- Clothes: Sohu: exactly the clothes on her reference card, black hair in braids.
- Art output, unlettered: `chapters/ch010/clean-art/page-006.png`
- Finished page, after lettering: `chapters/ch010/finished-pages/page-006.png`

## Page layout
Portrait 2:3 comic page, left-hand side. 5 panels, with the exact sizes in `visual-bible/seating/ch010-panels.json`.

## Panel directives
- Panel 1 (top left, 44% of the page width, 25% of its height): Uriel, chest up, holds up both hands with all ten fingers spread, delighted with them.
- Panel 2 (top right, 44% of the page width, 25% of its height): Uriel, even more delighted, eyes blazing.
- Panel 3 (middle, full width, 36% of the page height): Seen from above. Sohu sits back on her heels at the left, wiping her hands on her life jacket, and looks at her neat rows of strange, rubbery, colorful fish organs laid out on the white cloud. There are exactly twenty-two of them, in two rows of eleven. Her finger has stopped in the middle of counting.
- Panel 4 (bottom left, 44% of the page width, 29% of its height): Uriel leans in close, his great glowing face lowered and quiet, as if telling her a secret.
- Panel 5 (bottom right, 44% of the page width, 29% of its height): Sohu, chest up, at the stove, a frying pan of gray lumps in one hand, whirls round, pointing the spatula. A thin blue flame burns under the pan.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel, and both of them are funny because they mean it. Show the whole cloud once, on page 1.
- Uriel stands waist-deep in the sea and never floats. He is five hundred feet tall, so beside Sohu we usually see only his face, or one hand. His eyes are level and glow gold, as on his card.
- Sohu and her kayak keep the proportions of `chapters/ch003/finished-pages/page-008.png`, panel 3.
- Sohu is on the left and Uriel on the right, unless a panel says otherwise.
- The fish is gross and funny, never gory. Its blood is a small dark splash.
- Panel 3 shows exactly twenty-two organs. If the generator can't count them, paint two separate rows of eleven.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top), Uriel, Uriel's plaque: `TEN COMMANDMENTS. TEN FINGERS. TEN CELESTIAL BODIES IN THE SKY.`
- Panel 2, 1 (top), Uriel, Uriel's plaque: `TWENTY-TWO BOOKS IN THE HEBREW BIBLE. TWENTY-TWO LETTERS IN THE HEBREW ALPHABET. TWENTY-TWO CONSTELLATIONS IN EACH QUARTER OF THE SKY.`
- Panel 3, 1 (top-left), Sohu, speech balloon: `Huh.`
- Panel 4, 1 (top), Uriel, Uriel's plaque: `ONCE THE ORGANIZATIONAL PRINCIPLES OF THE UNIVERSE ARE UNDERSTOOD, THEY CAN BE CHANGED. IT IS AS EASY AS SHOOTING FISH IN A BARREL.`
- Panel 5, 1 (top), Sohu, speech balloon: `You’re doing it on purpose now!`
- Panel 5, 2 (bottom), Uriel, Uriel's plaque: `THERE ARE MANY FISH METAPHORS.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, deadpan comedy with awe leaking in at the edges. Clothes and hair, identical in every panel unless a panel says otherwise. Uriel: white robe with gold trim, great golden wings, long golden hair, eyes that glow gold. Sohu: exactly the clothes on her reference card, black hair in braids. Panel 1 (top left, 44% of the page width, 25% of its height): Uriel, chest up, holds up both hands with all ten fingers spread, delighted with them. Panel 2 (top right, 44% of the page width, 25% of its height): Uriel, even more delighted, eyes blazing. Panel 3 (middle, full width, 36% of the page height): Seen from above. Sohu sits back on her heels at the left, wiping her hands on her life jacket, and looks at her neat rows of strange, rubbery, colorful fish organs laid out on the white cloud. There are exactly twenty-two of them, in two rows of eleven. Her finger has stopped in the middle of counting. Panel 4 (bottom left, 44% of the page width, 29% of its height): Uriel leans in close, his great glowing face lowered and quiet, as if telling her a secret. Panel 5 (bottom right, 44% of the page width, 29% of its height): Sohu, chest up, at the stove, a frying pan of gray lumps in one hand, whirls round, pointing the spatula. A thin blue flame burns under the pan. The streams of light around Uriel are tiny soft sparks, too small to read as letters. Bottles and books are blank. Uriel stands waist-deep in the sea and never floats. Panel 3 shows exactly twenty-two organs. If the generator can't count them, paint two separate rows of eleven. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 40%, full width, over sky. Panel 2: the top 46%, full width, over sky. Panel 3: the top 22%, full width, over white cloud. Panel 4: the top 46%, full width, over sky. Panel 5: the top 40%, full width, over sky. Output: `chapters/ch010/clean-art/page-006.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: Uriel is in the water, not floating, and his eyes glow gold.
- Art: Sohu looks about eight, with light brown skin and black braids.
- Art: There are exactly twenty-two organs in Panel 3.
- Lettering: every listed word is present and correctly spelled, in reading order.
