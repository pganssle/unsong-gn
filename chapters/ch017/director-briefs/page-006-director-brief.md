# Director Brief — ch017, Page 006

## Page purpose
Why Uriel didn't save her.

## Source trace
- `source/chapters/ch025.txt:L62-L71`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - `visual-bible/characters/char-009/reference-card.png` (Sohu, eight years old)
  - `visual-bible/characters/char-008/reference-card.png` (Uriel)
  - `visual-bible/characters/char-016/reference-card.png` (Thamiel)
- Clothes: Sohu: long white nightgown, blue cardigan, bare feet, black hair in braids, big dark brushstroke marks on her face, hands and forearms.
- Clothes: Uriel: white robe with gold trim, great golden wings, long golden hair, eyes that glow gold.
- Clothes: Thamiel: very black suit, white shirt, black tie, close-cropped hair.
- Art output, unlettered: `chapters/ch017/clean-art/page-006.png`
- Finished page, after lettering: `chapters/ch017/finished-pages/page-006.png`

## Page layout
Portrait 2:3 comic page, left-hand side. 4 panels, with the exact sizes in `visual-bible/seating/ch017-panels.json`.

## Panel directives
- Panel 1 (top left, 44% of the page width, 23% of its height): Sohu, chest up, eyes red, asks what she has wanted to ask since yesterday.
- Panel 2 (top right, 44% of the page width, 23% of its height): Uriel's face, close, very tired.
- Panel 3 (middle, full bleed to the page edges, 36% of the page height): The War in Heaven. In the foreground Thamiel, at the right, large, waist up, black suit unruffled, stands with his iron staff among fallen archangels whose broken wings lie heaped like snow. His second head, on the right of his neck, screams silently. At the left one last angel, Uriel, waist up, much younger, on his knees, isn't looking at the enemy. He's looking at a sum that he has scratched in the dust.
- Panel 4 (bottom, full width, 31% of the page height): Uriel, center, waist up, alone, pulls a bright net of numbers and curves over the whole burning sky, like someone drawing a sheet over a bed. At the right Thamiel, reaching for him, is turning flat and pale like a picture in a book.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel.
- Uriel stands waist-deep in the sea and never floats. Sohu's cloud hangs level with his face. Sohu is on the left and Uriel on the right, as in ch014.
- From page 2 on, Sohu's face, hands and forearms have big dark raised marks, like brushstrokes. They're shapes and not readable letters. They don't bleed or hurt.
- Sohu wears a long white nightgown under a blue cardigan.
- The Comet King is seen only as hands and a silhouette.
- The fallen archangels are unbloodied and their faces are turned away.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top), Sohu, speech balloon: `Why did you let Thamiel do that to me? Why didn’t you just kill him?`
- Panel 2, 1 (top), Uriel, Uriel's plaque: `UM. I AM TRYING TO KEEP THE WORLD FROM ENDING.`
- Panel 3, 1 (top), Uriel, voiceover box: `ALL OF THE ARCHANGELS FOUGHT THAMIEL, AND THAMIEL WON. I DID NOT LIKE THIS RESULT.`
- Panel 4, 1 (top), Uriel, voiceover box: `SO I CONVERTED THE WORLD FROM DIVINE LIGHT TO MATHEMATICS. ANGELS AND DEMONS COULD NOT EXIST IN ANY MORE THAN A METAPHORICAL WAY.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, hushed, then ancient and immense. Clothes and hair, identical in every panel unless a panel says otherwise. Sohu: long white nightgown, blue cardigan, bare feet, black hair in braids, big dark brushstroke marks on her face, hands and forearms. Uriel: white robe with gold trim, great golden wings, long golden hair, eyes that glow gold. Thamiel: very black suit, white shirt, black tie, close-cropped hair. Panel 1 (top left, 44% of the page width, 23% of its height): Sohu, chest up, eyes red, asks what she has wanted to ask since yesterday. Panel 2 (top right, 44% of the page width, 23% of its height): Uriel's face, close, very tired. Panel 3 (middle, full bleed to the page edges, 36% of the page height): The War in Heaven. In the foreground Thamiel, at the right, large, waist up, black suit unruffled, stands with his iron staff among fallen archangels whose broken wings lie heaped like snow. His second head, on the right of his neck, screams silently. At the left one last angel, Uriel, waist up, much younger, on his knees, isn't looking at the enemy. He's looking at a sum that he has scratched in the dust. Panel 4 (bottom, full width, 31% of the page height): Uriel, center, waist up, alone, pulls a bright net of numbers and curves over the whole burning sky, like someone drawing a sheet over a bed. At the right Thamiel, reaching for him, is turning flat and pale like a picture in a book. Sohu's marks are abstract brush shapes, never readable letters. Uriel stands waist-deep in the sea and never floats. The Comet King's face is never seen. The fallen archangels are unbloodied and their faces are turned away. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 40%, full width, over cloud. Panel 2: the top 40%, full width, over gold light. Panel 3: the top 28%, full width, over burning clouds. Panel 4: the top 32%, full width, over starry net. Output: `chapters/ch017/clean-art/page-006.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: Sohu's marks are the same on every page from page 2.
- Art: Uriel stands in the sea.
- Lettering: every listed word is present and correctly spelled, in reading order.
