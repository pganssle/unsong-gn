# Director Brief — ch017, Page 005

## Page purpose
He can't take it back.

## Source trace
- `source/chapters/ch025.txt:L43-L61`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - `visual-bible/characters/char-009/reference-card.png` (Sohu, eight years old)
  - `visual-bible/characters/char-008/reference-card.png` (Uriel)
- Clothes: Sohu: long white nightgown, blue cardigan, bare feet, black hair in braids, big dark brushstroke marks on her face, hands and forearms.
- Clothes: Uriel: exactly as on the reference card: long WHITE hair (never blond), skin as white as marble, a gold laurel in the hair, glowing gold eyes with no pupils, white robe with gold trim, great golden wings.
- Art output, unlettered: `chapters/ch017/clean-art/page-005.png`
- Finished page, after lettering: `chapters/ch017/finished-pages/page-005.png`

## Page layout
Portrait 2:3 comic page, right-hand side. 4 panels, with the exact sizes in `visual-bible/seating/ch017-panels.json`.

## Panel directives
- Panel 1 (top, full width, 29% of the page height): Uriel, at the right, looks everywhere except at Sohu and talks very fast, with glowing diagrams tangling round his head. Sohu, at the left, chest up, folds her marked arms and waits.
- Panel 2 (middle left, 44% of the page width, 29% of its height): Uriel's face, close, eyes sliding away.
- Panel 3 (middle right, 44% of the page width, 29% of its height): Sohu, chest up, sits down on the cloud with a bump and howls, fists in her eyes, like the eight-year-old that she is.
- Panel 4 (bottom, full width, 32% of the page height): Sohu, at the left, chest up, sniffing, wipes her nose on her cardigan. Uriel, at the right, has sunk down until his chin is on the edge of the cloud beside her, wings drooping, the most wretched creature in the universe. She has put one small marked hand on his nose.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel.
- Uriel stands waist-deep in the sea and never floats. Sohu's cloud hangs level with his face. Sohu is on the left and Uriel on the right, as in ch014.
- From page 2 on, Sohu's face, hands and forearms have big dark raised marks, like brushstrokes. They're shapes and not readable letters. They don't bleed or hurt.
- Sohu wears a long white nightgown under a blue cardigan.
- The Comet King is seen only as hands and a silhouette.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top-right), Uriel, Uriel's plaque: `UM, ACTUALLY, IT IS NOT ALWAYS POSSIBLE TO RETRACE A COMBINATION OF SPIRITUAL PATHS WITHOUT SOLVING AN NP-COMPLETE PROBLEM THE SIZE OF THE UNIVERSE.`
- Panel 1, 2 (left, below), Sohu, speech balloon: `Are you saying you can’t take it back?`
- Panel 2, 1 (top), Uriel, Uriel's plaque: `MAYBE. SORT OF. YES.`
- Panel 4, 1 (top-right), Uriel, Uriel's plaque: `I DON’T THINK I AM A VERY GOOD FRIEND.`
- Panel 4, 2 (top-left), Sohu, speech balloon: `It’s…okay. You tried to help, I guess.`
- Panel 4, 3 (right, below), Uriel, Uriel's plaque: `YOU SEEMED SO SCARED.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, bluster, tears and a very small voice from a very large angel. Clothes and hair, identical in every panel unless a panel says otherwise. Sohu: long white nightgown, blue cardigan, bare feet, black hair in braids, big dark brushstroke marks on her face, hands and forearms. Uriel: exactly as on the reference card: long WHITE hair (never blond), skin as white as marble, a gold laurel in the hair, glowing gold eyes with no pupils, white robe with gold trim, great golden wings. Places, unless a panel says otherwise. Each place is one and the same room or location in every panel and on every page. Panels 1, 2, 3, 4: Sohu's cloud and cottage beside Uriel, in the eye of the hurricane. Panel 1 (top, full width, 29% of the page height): Uriel, at the right, looks everywhere except at Sohu and talks very fast, with glowing diagrams tangling round his head. Sohu, at the left, chest up, folds her marked arms and waits. Panel 2 (middle left, 44% of the page width, 29% of its height): Uriel's face, close, eyes sliding away. Panel 3 (middle right, 44% of the page width, 29% of its height): Sohu, chest up, sits down on the cloud with a bump and howls, fists in her eyes, like the eight-year-old that she is. Panel 4 (bottom, full width, 32% of the page height): Sohu, at the left, chest up, sniffing, wipes her nose on her cardigan. Uriel, at the right, has sunk down until his chin is on the edge of the cloud beside her, wings drooping, the most wretched creature in the universe. She has put one small marked hand on his nose. Sohu's marks are abstract brush shapes, never readable letters. Uriel stands waist-deep in the sea and never floats. Uriel is five hundred feet tall, the size of a skyscraper: next to Uriel, Sohu is as small as a bird, and in close shots Uriel's face or hands overfill the panel. Never show Uriel and Sohu at similar sizes unless Sohu is very close to us and Uriel is far behind her. The Comet King's face is never seen. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 44%, full width, over storm cloud. Panel 2: the top 32%, full width, over gold light. Panel 3: the top 24%, full width, over cloud. Panel 4: the top 40%, full width, over storm cloud. Output: `chapters/ch017/clean-art/page-005.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: Sohu's marks are the same on every page from page 2.
- Art: Uriel stands in the sea.
- Art: Uriel's chin rests at the edge of the cloud because he's standing in the sea.
- Lettering: every listed word is present and correctly spelled, in reading order.
