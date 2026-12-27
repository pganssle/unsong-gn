# Director Brief — ch013, Page 005

## Page purpose
Erica writes the news as if it were the Crusades, and then it really happens.

## Source trace
- `source/chapters/ch020.txt:L6-L21`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - `visual-bible/characters/char-004/reference-card.png` (Erica: plain dark shirt with no print, black leather jacket)
- Clothes: Erica: completely plain dark T-shirt with no print, black leather jacket, ripped black jeans, black boots, dark mohawk with shaved sides.
- Art output, unlettered: `chapters/ch013/clean-art/page-005.png`
- Finished page, after lettering: `chapters/ch013/finished-pages/page-005.png`

## Page layout
Portrait 2:3 comic page, right-hand side. 5 panels, with the exact sizes in `visual-bible/seating/ch013-panels.json`.

## Panel directives
- Panel 1 (top, full width, 32% of the page height): Sunrise. Erica, large, center, chest up, sits against her headboard in her plain dark T-shirt with a laptop on her knees, typing like a concert pianist, hair spiky from sleep, eyes shining with glory.
- Panel 2 (middle left, 44% of the page width, 29% of its height): What happened: five wet people in the rain, chest up, hold up drooping blank signs outside a sandwich shop. One of them is eating a sandwich.
- Panel 3 (middle right, 44% of the page width, 29% of its height): What she wrote: the very same five people, in the same poses, as crusaders in shining armor on a mountaintop under a blazing sky. The sandwich is a holy relic.
- Panel 4 (bottom left, 44% of the page width, 29% of its height): Late morning. Erica, chest up, still typing. The window behind her has turned completely black, and her face is lit only by the screen. She hasn't noticed.
- Panel 5 (bottom right, 44% of the page width, 29% of its height): Erica, very close, lifts her eyes from the screen. Slowly, one corner of her mouth goes up. She has been waiting for this all her life.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel.
- Erica wears a plain dark T-shirt with no print. She puts on her leather jacket and a black backpack on page 6 and keeps them to the end.
- Pirindiel's halo is a thin, tired gold ring that flickers. It brightens only when he drinks the holy water. His wings are white and a little ragged.
- In Pirindiel's room, Erica is on the left and Pirindiel on the right.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top-left), caption: `And so: Erica Lowry watched the sun rise and wrote the news.`
- Panel 1, 2 (top-right), caption: `She had a gift for taking things seriously. Her heart was convinced that whatever she and anyone in her vicinity were doing was the most important thing.`
- Panel 2, 1 (top), caption: `What happened.`
- Panel 3, 1 (top), caption: `What she wrote.`
- Panel 4, 1 (top), sfx: `BANG! BANG!`
- Panel 5, 1 (top), caption: `UNSONG had finally found them. She had known this day would come.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, warm, self-dramatizing sunrise, then sudden dark and a wicked calm. Clothes and hair, identical in every panel unless a panel says otherwise. Erica: completely plain dark T-shirt with no print, black leather jacket, ripped black jeans, black boots, dark mohawk with shaved sides. Places, unless a panel says otherwise. Each place is one and the same room or location in every panel and on every page. Panels 1, 4, 5: Erica's bedroom at Ithaca: posters without writing, band equipment, a window with a big tree outside. Panel 1 (top, full width, 32% of the page height): Sunrise. Erica, large, center, chest up, sits against her headboard in her plain dark T-shirt with a laptop on her knees, typing like a concert pianist, hair spiky from sleep, eyes shining with glory. Panel 2 (middle left, 44% of the page width, 29% of its height): What happened: five wet people in the rain, chest up, hold up drooping blank signs outside a sandwich shop. One of them is eating a sandwich. Panel 3 (middle right, 44% of the page width, 29% of its height): What she wrote: the very same five people, in the same poses, as crusaders in shining armor on a mountaintop under a blazing sky. The sandwich is a holy relic. Panel 4 (bottom left, 44% of the page width, 29% of its height): Late morning. Erica, chest up, still typing. The window behind her has turned completely black, and her face is lit only by the screen. She hasn't noticed. Panel 5 (bottom right, 44% of the page width, 29% of its height): Erica, very close, lifts her eyes from the screen. Slowly, one corner of her mouth goes up. She has been waiting for this all her life. Posters, phones, books, signs, bottles and train cars have no writing on them. Erica's T-shirt is plain. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 34%, full width, over plain wall in sunrise light. Panel 2: the top 26%, full width, over rain. Panel 3: the top 26%, full width, over blazing sky. Panel 4: the top 28%, full width, over dark wall. Panel 5: the top 32%, full width, over dark wall. Output: `chapters/ch013/clean-art/page-005.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: Erica's T-shirt has no print or lettering.
- Lettering: every listed word is present and correctly spelled, in reading order.
