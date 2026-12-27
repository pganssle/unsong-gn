# Director Brief — ch017, Page 003

## Page purpose
Uriel explains his present.

## Source trace
- `source/chapters/ch025.txt:L16-L30`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - `visual-bible/characters/char-009/reference-card.png` (Sohu, eight years old)
  - `visual-bible/characters/char-008/reference-card.png` (Uriel)
- Clothes: Sohu: long white nightgown, blue cardigan, bare feet, black hair in braids, big dark brushstroke marks on her face, hands and forearms.
- Clothes: Uriel: white robe with gold trim, great golden wings, long golden hair, eyes that glow gold.
- Art output, unlettered: `chapters/ch017/clean-art/page-003.png`
- Finished page, after lettering: `chapters/ch017/finished-pages/page-003.png`

## Page layout
Portrait 2:3 comic page, right-hand side. 5 panels, with the exact sizes in `visual-bible/seating/ch017-panels.json`.

## Panel directives
- Panel 1 (top, full width, 31% of the page height): Uriel, right of center, huge, beams down with the shy pride of a child who has made his mother a card. Sohu, at the lower left, chest up, small, looks up with her mouth open.
- Panel 2 (middle left, 44% of the page width, 29% of its height): Sohu runs in circles on her cloud, shown three times in one panel, braids flying, arms in the air.
- Panel 3 (middle right, 44% of the page width, 29% of its height): Uriel, chest up, watches her go round. He's trying very hard to be helpful.
- Panel 4 (bottom left, 44% of the page width, 31% of its height): Uriel's face, close, glad to have good news.
- Panel 5 (bottom right, 44% of the page width, 31% of its height): Sohu, chest up, seen from behind. She has stopped dead in the middle of a step. One braid is still swinging.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel.
- Uriel stands waist-deep in the sea and never floats. Sohu's cloud hangs level with his face. Sohu is on the left and Uriel on the right, as in ch014.
- From page 2 on, Sohu's face, hands and forearms have big dark raised marks, like brushstrokes. They're shapes and not readable letters. They don't bleed or hurt.
- Sohu wears a long white nightgown under a blue cardigan.
- The Comet King is seen only as hands and a silhouette.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top), Uriel, Uriel's plaque: `I WANTED TO DO SOMETHING NICE FOR YOU. YOU SAID ‘PLEASE DON’T LET ME DIE’. NOW YOU ARE IMMORTAL. IT WAS VERY HARD.`
- Panel 2, 1 (top), Sohu, speech balloon: `I meant I didn’t want to die right then! Not I didn’t want to die ever!`
- Panel 3, 1 (top), Uriel, Uriel's plaque: `IF YOU EVER FEEL LIKE DYING, LET ME KNOW. THAT IS ACTUALLY MUCH EASIER THAN GRANTING IMMORTALITY.`
- Panel 4, 1 (top), Uriel, Uriel's plaque: `PLEASE DO NOT WORRY. I MADE SURE YOU WILL NOT GROW OLDER.`
- Panel 5, 1 (top), Sohu, speech balloon: `Wait. Not grow older at all.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, funnier and funnier, until it stops. Clothes and hair, identical in every panel unless a panel says otherwise. Sohu: long white nightgown, blue cardigan, bare feet, black hair in braids, big dark brushstroke marks on her face, hands and forearms. Uriel: white robe with gold trim, great golden wings, long golden hair, eyes that glow gold. Panel 1 (top, full width, 31% of the page height): Uriel, right of center, huge, beams down with the shy pride of a child who has made his mother a card. Sohu, at the lower left, chest up, small, looks up with her mouth open. Panel 2 (middle left, 44% of the page width, 29% of its height): Sohu runs in circles on her cloud, shown three times in one panel, braids flying, arms in the air. Panel 3 (middle right, 44% of the page width, 29% of its height): Uriel, chest up, watches her go round. He's trying very hard to be helpful. Panel 4 (bottom left, 44% of the page width, 31% of its height): Uriel's face, close, glad to have good news. Panel 5 (bottom right, 44% of the page width, 31% of its height): Sohu, chest up, seen from behind. She has stopped dead in the middle of a step. One braid is still swinging. Sohu's marks are abstract brush shapes, never readable letters. Uriel stands waist-deep in the sea and never floats. The Comet King's face is never seen. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 42%, full width, over gold light. Panel 2: the top 38%, full width, over cloud. Panel 3: the top 44%, full width, over gold light. Panel 4: the top 44%, full width, over gold light. Panel 5: the top 40%, full width, over cloud. Output: `chapters/ch017/clean-art/page-003.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: Sohu's marks are the same on every page from page 2.
- Art: Uriel stands in the sea.
- Lettering: every listed word is present and correctly spelled, in reading order.
