# Director Brief — ch013, Page 013

## Page purpose
Erica is safe. The angel she used is left behind.

## Source trace
- `source/chapters/ch020.txt:L74-L78`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - `visual-bible/characters/char-005/reference-card.png` (Pirindiel: long blond hair, white wings, denim jacket)
  - `visual-bible/characters/char-004/reference-card.png` (Erica: plain dark shirt with no print, black leather jacket)
- Clothes: Pirindiel: faded blue denim jacket over a white T-shirt, long blond hair, ragged white wings, thin dim gold halo.
- Clothes: Erica: completely plain dark T-shirt with no print, black leather jacket, ripped black jeans, black boots, dark mohawk with shaved sides.
- Art output, unlettered: `chapters/ch013/clean-art/page-013.png`
- Finished page, after lettering: `chapters/ch013/finished-pages/page-013.png`

## Page layout
Portrait 2:3 comic page, right-hand side. 4 panels, with the exact sizes in `visual-bible/seating/ch013-panels.json`.

## Panel directives
- Panel 1 (top, full width, 31% of the page height): Beside the empty track at sunset, Pirindiel sits where he fell, large, right of center, waist up, in the gravel with his legs stuck out, feathers everywhere, halo guttering. He's still smiling and waving at a train that has already gone. The smile is just beginning to slip.
- Panel 2 (middle left, 44% of the page width, 25% of its height): In a dim luggage car stacked with trunks, Erica, chest up, slides down against a suitcase and lets out a long breath.
- Panel 3 (middle right, 44% of the page width, 25% of its height): Erica's phone, close, held in both hands. Its light on her face goes from pale blue to nothing.
- Panel 4 (bottom, full bleed to the page edges, 38% of the page height): Erica, large, center, asleep against the luggage with her mouth a little open and her arms around her backpack. All the toughness has gone out of her face. One long white feather is caught in her mohawk.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel.
- Erica wears a plain dark T-shirt with no print. She puts on her leather jacket and a black backpack on page 6 and keeps them to the end.
- Pirindiel's halo is a thin, tired gold ring that flickers. It brightens only when he drinks the holy water. His wings are white and a little ragged.
- In Pirindiel's room, Erica is on the left and Pirindiel on the right.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 2, 1 (top), caption: `She’d told him Washington. She’d get off in Manhattan and let UNSONG search DC to their hearts’ content.`
- Panel 3, 1 (top), caption: `Nothing from Aaron. Nothing from Ana.`
- Panel 4, 1 (top), caption: `They both had good heads on their shoulders. Well, sort of. Okay, not really. But they were book-smart. That had to be worth something, right?`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, the glow fading, lonely and tender. Clothes and hair, identical in every panel unless a panel says otherwise. Pirindiel: faded blue denim jacket over a white T-shirt, long blond hair, ragged white wings, thin dim gold halo. Erica: completely plain dark T-shirt with no print, black leather jacket, ripped black jeans, black boots, dark mohawk with shaved sides. Places, unless a panel says otherwise. Each place is one and the same room or location in every panel and on every page. Panels 1, 2, 3, 4: The California Zephyr. Panel 1 (top, full width, 31% of the page height): Beside the empty track at sunset, Pirindiel sits where he fell, large, right of center, waist up, in the gravel with his legs stuck out, feathers everywhere, halo guttering. He's still smiling and waving at a train that has already gone. The smile is just beginning to slip. Panel 2 (middle left, 44% of the page width, 25% of its height): In a dim luggage car stacked with trunks, Erica, chest up, slides down against a suitcase and lets out a long breath. Panel 3 (middle right, 44% of the page width, 25% of its height): Erica's phone, close, held in both hands. Its light on her face goes from pale blue to nothing. Panel 4 (bottom, full bleed to the page edges, 38% of the page height): Erica, large, center, asleep against the luggage with her mouth a little open and her arms around her backpack. All the toughness has gone out of her face. One long white feather is caught in her mohawk. Posters, phones, books, signs, bottles and train cars have no writing on them. Erica's T-shirt is plain. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the left 40%, top half, over sunset sky. Panel 2: the top 40%, full width, over dark luggage. Panel 3: the top 32%, full width, over darkness. Panel 4: the top 34%, full width, over dark luggage. Output: `chapters/ch013/clean-art/page-013.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: Erica's T-shirt has no print or lettering.
- Lettering: every listed word is present and correctly spelled, in reading order.
