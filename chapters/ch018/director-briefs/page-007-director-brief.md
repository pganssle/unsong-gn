# Director Brief — ch018, Page 007

## Page purpose
Somebody has to go down there.

## Source trace
- `source/chapters/ch026.txt:L55-L58`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - No character reference required.
  - Buzz Aldrin has no card. An astronaut in a white 1969 Apollo suit with a plain red band on the arm. Inside the helmet, a square, dark-browed, worried face, in the book's style.
  - Neil Armstrong has no card. An astronaut in a white 1969 Apollo suit with a plain blue band on the arm. Inside the helmet, a lean, fair-haired, calm face, painted in the book's style and not as a photographic likeness.

- Art output, unlettered: `chapters/ch018/clean-art/page-007.png`
- Finished page, after lettering: `chapters/ch018/finished-pages/page-007.png`

## Page layout
Portrait 2:3 comic page, right-hand side. 4 panels, with the exact sizes in `visual-bible/seating/ch018-panels.json`.

## Panel directives
- Panel 1 (top, full width, 31% of the page height): Armstrong and Aldrin, side by side, chest up, lean forward and look down into the crack at the right. Gold light floods up over their suits and faces. Both have forgotten to close their mouths.
- Panel 2 (middle left, 44% of the page width, 29% of its height): They turn and look at each other, chest up. Each politely gestures: after you.
- Panel 3 (middle right, 44% of the page width, 29% of its height): Aldrin, chest up, folds his arms. His face says that he has won.
- Panel 4 (bottom, full width, 31% of the page height): Armstrong, right of center, waist up, a climbing hook in each hand and a cable at his belt, lowers himself backward over the glowing edge and looks up at Aldrin, at the left, chest up, who is kneeling with the cable in both fists. Neither is joking any more.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel.
- Aldrin has a red arm band and Armstrong a blue one, so that the reader can tell them apart in their helmets. Keep their visors clear enough to see their faces.
- On the sphere, the crack is always on the right and the lunar module on the left.
- **The long note:** from page 12 a single thin ribbon of gold light comes up out of the crack and crosses every panel at the same height, about 40% of the way down each page. It runs off the right edge of page 12 and comes in at the left edge of page 13. The letters are added along it afterwards.
- Page 6 repeats the composition of the impact page in ch001 (`chapters/ch001/finished-pages/`), but calm.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top), Neil Armstrong, speech balloon: `Houston, I’m looking into the crack. It’s very bright. It’s like a skin. I…I think we can reach the light with what we’ve got.`
- Panel 3, 1 (top), caption: `If Armstrong loved being first to do things so much, maybe he should show the same initiative when it was something important and scary instead of just a photo op.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, two professionals bickering at the edge of the infinite. The same people in every panel. Buzz Aldrin: An astronaut in a white 1969 Apollo suit with a plain red band on the arm. Inside the helmet, a square, dark-browed, worried face, in the book's style. Neil Armstrong: An astronaut in a white 1969 Apollo suit with a plain blue band on the arm. Inside the helmet, a lean, fair-haired, calm face, painted in the book's style and not as a photographic likeness. Places, unless a panel says otherwise. Each place is one and the same room or location in every panel and on every page. Panels 1, 2, 3, 4: The outside of the crystal sphere: a flat, flawless, glassy plain under black sky, split by one enormous crack full of light. Panel 1 (top, full width, 31% of the page height): Armstrong and Aldrin, side by side, chest up, lean forward and look down into the crack at the right. Gold light floods up over their suits and faces. Both have forgotten to close their mouths. Panel 2 (middle left, 44% of the page width, 29% of its height): They turn and look at each other, chest up. Each politely gestures: after you. Panel 3 (middle right, 44% of the page width, 29% of its height): Aldrin, chest up, folds his arms. His face says that he has won. Panel 4 (bottom, full width, 31% of the page height): Armstrong, right of center, waist up, a climbing hook in each hand and a cable at his belt, lowers himself backward over the glowing edge and looks up at Aldrin, at the left, chest up, who is kneeling with the cable in both fists. Neither is joking any more. Suits, vehicles, screens and papers have no writing or logos. Light from the crack is warm white and gold, never silver. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 38%, full width, over black sky. Panel 2: the top 24%, full width, over black sky. Panel 3: the top 50%, full width, over black sky. Panel 4: the top 24%, full width, over black sky. Output: `chapters/ch018/clean-art/page-007.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: The ribbon of light is at the same height on pages 12, 13 and 14.
- Lettering: every listed word is present and correctly spelled, in reading order.
