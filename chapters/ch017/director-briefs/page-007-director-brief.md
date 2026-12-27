# Director Brief — ch017, Page 007

## Page purpose
Then we broke it, and now it's running down.

## Source trace
- `source/chapters/ch025.txt:L72-L77`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - `visual-bible/characters/char-008/reference-card.png` (Uriel)
  - `visual-bible/characters/char-009/reference-card.png` (Sohu, eight years old)
- Clothes: Uriel: exactly as on the reference card: long WHITE hair (never blond), skin as white as marble, a gold laurel in the hair, glowing gold eyes with no pupils, white robe with gold trim, great golden wings.
- Clothes: Sohu: long white nightgown, blue cardigan, bare feet, black hair in braids, big dark brushstroke marks on her face, hands and forearms.
- Art output, unlettered: `chapters/ch017/clean-art/page-007.png`
- Finished page, after lettering: `chapters/ch017/finished-pages/page-007.png`

## Page layout
Portrait 2:3 comic page, right-hand side. 5 panels, with the exact sizes in `visual-bible/seating/ch017-panels.json`.

## Panel directives
- Panel 1 (top left, 44% of the page width, 34% of its height): Three astronauts, chest up, crammed in a tiny capsule, read aloud from a small book. Cracks of white light spread across the window behind them.
- Panel 2 (top right, 44% of the page width, 34% of its height): Uriel, chest up, throws both arms round a gigantic golden wheel that's coming off its axle, eyes wide.
- Panel 3 (middle, full bleed to the page edges, 31% of the page height): Uriel, at the right, waist up, holds open his cupped hands. In them lies a pool of liquid gold light, much smaller than the hands, trickling away between his fingers in bright threads. Sohu, at the left, chest up, leans over the edge of her cloud to look, her marked face lit gold from below.
- Panel 4 (bottom left, 44% of the page width, 25% of its height): Sohu, chest up, very quiet.
- Panel 5 (bottom right, 44% of the page width, 25% of its height): Uriel's face, close, stating a fact.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel.
- Uriel stands waist-deep in the sea and never floats. Sohu's cloud hangs level with his face. Sohu is on the left and Uriel on the right, as in ch014.
- From page 2 on, Sohu's face, hands and forearms have big dark raised marks, like brushstrokes. They're shapes and not readable letters. They don't bleed or hurt.
- Sohu wears a long white nightgown under a blue cardigan.
- The Comet King is seen only as hands and a silhouette.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top), Sohu, voiceover box: `And then we crashed Apollo 8 into the edge of the world.`
- Panel 2, 1 (top), Uriel, voiceover box: `YOU RECITED THE BIBLE. YOU INJECTED THE CODE FOR THE ORIGINAL SYSTEM VIA A BUFFER OVERFLOW ATTACK. MY SYSTEM WAS CATASTROPHICALLY DESTABILIZED. EVEN DRAWING ON THE RESERVES OF DIVINE LIGHT, I WAS ONLY ABLE TO PARTIALLY STABILIZE IT.`
- Panel 3, 1 (top-left), Sohu, speech balloon: `Can your reservoir of divine light run out?`
- Panel 3, 2 (top-right), Uriel, Uriel's plaque: `YES. IN ABOUT FIFTY YEARS. EACH GREAT MIRACLE I PERFORM DEPLETES IT FURTHER.`
- Panel 4, 1 (top), Sohu, speech balloon: `What happens when it collapses?`
- Panel 5, 1 (top), Uriel, Uriel's plaque: `HUMAN TECHNOLOGY CEASES TO WORK. THAMIEL BECOMES INVINCIBLE. THE WORLD ENDS.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, awed and hushed, gold draining like sand. Clothes and hair, identical in every panel unless a panel says otherwise. Uriel: exactly as on the reference card: long WHITE hair (never blond), skin as white as marble, a gold laurel in the hair, glowing gold eyes with no pupils, white robe with gold trim, great golden wings. Sohu: long white nightgown, blue cardigan, bare feet, black hair in braids, big dark brushstroke marks on her face, hands and forearms. Places, unless a panel says otherwise. Each place is one and the same room or location in every panel and on every page. Panels 3, 4, 5: Sohu's cloud and cottage beside Uriel, in the eye of the hurricane. Panel 1 (top left, 44% of the page width, 34% of its height): Three astronauts, chest up, crammed in a tiny capsule, read aloud from a small book. Cracks of white light spread across the window behind them. Panel 2 (top right, 44% of the page width, 34% of its height): Uriel, chest up, throws both arms round a gigantic golden wheel that's coming off its axle, eyes wide. Panel 3 (middle, full bleed to the page edges, 31% of the page height): Uriel, at the right, waist up, holds open his cupped hands. In them lies a pool of liquid gold light, much smaller than the hands, trickling away between his fingers in bright threads. Sohu, at the left, chest up, leans over the edge of her cloud to look, her marked face lit gold from below. Panel 4 (bottom left, 44% of the page width, 25% of its height): Sohu, chest up, very quiet. Panel 5 (bottom right, 44% of the page width, 25% of its height): Uriel's face, close, stating a fact. Sohu's marks are abstract brush shapes, never readable letters. Uriel stands waist-deep in the sea and never floats. Uriel is five hundred feet tall, the size of a skyscraper: next to Uriel, Sohu is as small as a bird, and in close shots Uriel's face or hands overfill the panel. Never show Uriel and Sohu at similar sizes unless Sohu is very close to us and Uriel is far behind her. The Comet King's face is never seen. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 32%, full width, over dark capsule. Panel 2: the top 46%, full width, over cracked sky. Panel 3: the top 34%, full width, over storm cloud. Panel 4: the top 34%, full width, over cloud. Panel 5: the top 46%, full width, over gold light. Output: `chapters/ch017/clean-art/page-007.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: Sohu's marks are the same on every page from page 2.
- Art: Uriel stands in the sea.
- Lettering: every listed word is present and correctly spelled, in reading order.
