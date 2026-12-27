# Director Brief — ch013, Page 007

## Page purpose
Nobody answers her coded message.

## Source trace
- `source/chapters/ch020.txt:L29-L33`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - `visual-bible/characters/char-004/reference-card.png` (Erica: plain dark shirt with no print, black leather jacket)
  - Police officer has no card. A round-faced young policeman with a paper bag of bagels.
- Clothes: Erica: completely plain dark T-shirt with no print, black leather jacket, ripped black jeans, black boots, dark mohawk with shaved sides.
- Art output, unlettered: `chapters/ch013/clean-art/page-007.png`
- Finished page, after lettering: `chapters/ch013/finished-pages/page-007.png`

## Page layout
Portrait 2:3 comic page, right-hand side. 4 panels, with the exact sizes in `visual-bible/seating/ch013-panels.json`.

## Panel directives
- Panel 1 (top, full width, 31% of the page height): Erica, left of center, chest up, hunched over a battered little phone behind a raised menu, types with her thumbs like a spy.
- Panel 2 (middle left, 44% of the page width, 29% of its height): The phone lies beside an empty coffee cup, close. Its dark screen reflects Erica's waiting face.
- Panel 3 (middle right, 44% of the page width, 29% of its height): Erica, chest up, the phone forgotten in her hand. With no one watching, she has let her face go. She looks about nineteen, and very worried.
- Panel 4 (bottom, full width, 31% of the page height): In the cafe doorway Erica, at the left, comes nose to nose with a young policeman, at the right, who is carrying a paper bag of bagels. Both chest up. She gives him a sweet little smile. He smiles back, awkward and pink.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel.
- Erica wears a plain dark T-shirt with no print. She puts on her leather jacket and a black backpack on page 6 and keeps them to the end.
- Pirindiel's halo is a thin, tired gold ring that flickers. It brightens only when he drinks the holy water. His wings are white and a little ragged.
- In Pirindiel's room, Erica is on the left and Pirindiel on the right.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (right), Erica, voiceover box: `Hey. Santa Barbara is lovely this time of year. Wish you were here.`
- Panel 1, 2 (right, below), caption: `If UNSONG had their phones, it would knock them off the trail.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, cocky, then a small cold gap, then cocky again on purpose. The same people in every panel. Police officer: A round-faced young policeman with a paper bag of bagels. Clothes and hair, identical in every panel unless a panel says otherwise. Erica: completely plain dark T-shirt with no print, black leather jacket, ripped black jeans, black boots, dark mohawk with shaved sides. Places, unless a panel says otherwise. Each place is one and the same room or location in every panel and on every page. Panels 1, 2, 3, 4: Back yards, park and cafe, San Jose. Panel 1 (top, full width, 31% of the page height): Erica, left of center, chest up, hunched over a battered little phone behind a raised menu, types with her thumbs like a spy. Panel 2 (middle left, 44% of the page width, 29% of its height): The phone lies beside an empty coffee cup, close. Its dark screen reflects Erica's waiting face. Panel 3 (middle right, 44% of the page width, 29% of its height): Erica, chest up, the phone forgotten in her hand. With no one watching, she has let her face go. She looks about nineteen, and very worried. Panel 4 (bottom, full width, 31% of the page height): In the cafe doorway Erica, at the left, comes nose to nose with a young policeman, at the right, who is carrying a paper bag of bagels. Both chest up. She gives him a sweet little smile. He smiles back, awkward and pink. Posters, phones, books, signs, bottles and train cars have no writing on them. Erica's T-shirt is plain. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the right 45%, full height, over plain cafe wall. Panel 2: the top 24%, full width, over table. Panel 3: the top 28%, full width, over plain cafe wall. Panel 4: the top 26%, full width, over plain wall. Output: `chapters/ch013/clean-art/page-007.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: Erica's T-shirt has no print or lettering.
- Lettering: every listed word is present and correctly spelled, in reading order.
