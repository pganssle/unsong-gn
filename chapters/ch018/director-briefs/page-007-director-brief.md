# Director Brief — ch018, Page 007

## Page purpose
Scouting the sphere, Nixon meets all three astronauts, and liftoff.

## Source trace
- `source/chapters/ch026.txt:L37-L42`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - `visual-bible/characters/char-006/reference-card.png` (Nixon, as on the char-006 card and in ch001)
  - Neil Armstrong has no card. An astronaut in a white 1969 Apollo suit with a plain blue band on the arm. Inside the helmet, a lean, fair-haired, calm face, painted in the book's style and not as a photographic likeness.
  - Buzz Aldrin has no card. An astronaut in a white 1969 Apollo suit with a plain red band on the arm. Inside the helmet, a square, dark-browed, worried face, painted in the book's style.
  - Michael Collins has no card. An astronaut in a white 1969 Apollo suit with a plain green band on the arm, lean with dark combed hair and a dry, steady expression, painted in the book's style.
- Clothes: Nixon: dark suit, white shirt, dark tie.
- Art output, unlettered: `chapters/ch018/clean-art/page-007.png`
- Finished page, after lettering: `chapters/ch018/finished-pages/page-007.png`

## Page layout
Portrait 2:3 comic page, right-hand side. 3 panels, with the exact sizes in `visual-bible/seating/ch018-panels.json`.

## Panel directives
- Panel 1 (top, full width, 30% of the page height): An Apollo command module drifts far from a small blue Earth toward the vast curving wall of flawless crystal. Inside the glass, tiny luminous stars and planets hang suspended with illusory holographic depth, beside a distant golden crack.
- Panel 2 (middle, full width, 30% of the page height): In the bright Florida sun at Cape Canaveral, three astronauts—Armstrong, Aldrin, and Michael Collins—stand chest up in white suits with helmets under their arms as Nixon, at the left, shakes Armstrong's hand and holds on slightly too long.
- Panel 3 (bottom, full width, 31% of the page height): A crowd on a Florida beach, close together, chest up, faces lit bright orange by the rising Saturn V, all lift their chins at once. A child on someone's shoulders covers her ears.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel.
- Aldrin has a red arm band and Armstrong a blue one, so that the reader can tell them apart in their helmets. Keep their visors clear enough to see their faces.
- On the sphere, the crack is always on the right and the lunar module on the left.
- All radio speech uses one consistent radio balloon style.
- **The long note:** from page 20 a single thin ribbon of gold light comes up out of the crack and crosses every panel at the same height, about 40% of the way down each page. It runs off the right edge of page 20, comes in at the left edge of page 21, and leaves through the window on page 22. The letters are added along it afterwards.
- Page 10 repeats the composition of the impact page in ch001 (`chapters/ch001/finished-pages/`), but calm.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top), caption: `NASA didn’t want to go in blind. First in May, then June, they launched manned missions to investigate the extent and composition of the sphere. As far as they could tell, it was about 250,000 miles in radius, centered on the Earth, and made of perfect flawless crystal except in the vicinity of the cracks. The eidolons of stars and planets seemed to be projected on it in some kind of holographic manner that gave them the illusion of depth.`
- Panel 1, 2 (bottom), caption: `In early June, NASA told Nixon it had reached the limit of what it could determine about the sphere from remote observation.`
- Panel 2, 1 (top), caption: `On July 16, 1969, President Nixon travelled to Cape Canaveral, where he met personally with three astronauts whom NASA had assured him were the best of the best. He wished them godspeed, and told them that the hopes of American people and the people of the whole world were fixed on them.`
- Panel 3, 1 (top-left), caption: `Later that afternoon, Apollo 11 took off.`
- Panel 3, 2 (top-right), sfx: `RRRRRRRRRRRR`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, heroic, sunlit, and bright. The same people in every panel. Neil Armstrong: An astronaut in a white 1969 Apollo suit with a plain blue band on the arm. Inside the helmet, a lean, fair-haired, calm face, painted in the book's style and not as a photographic likeness. Buzz Aldrin: An astronaut in a white 1969 Apollo suit with a plain red band on the arm. Inside the helmet, a square, dark-browed, worried face, painted in the book's style. Michael Collins: An astronaut in a white 1969 Apollo suit with a plain green band on the arm, lean with dark combed hair and a dry, steady expression, painted in the book's style. Clothes and hair, identical in every panel unless a panel says otherwise. Nixon: dark suit, white shirt, dark tie. Places, unless a panel says otherwise. Each place is one and the same room or location in every panel and on every page. Panel 1: The outside of the crystal sphere: a flat, flawless, glassy plain under black sky, split by one enormous crack full of warm white-gold light. Panels 2, 3: White House, American living rooms, and Cape Canaveral, 1969. Panel 1 (top, full width, 30% of the page height): An Apollo command module drifts far from a small blue Earth toward the vast curving wall of flawless crystal. Inside the glass, tiny luminous stars and planets hang suspended with illusory holographic depth, beside a distant golden crack. Panel 2 (middle, full width, 30% of the page height): In the bright Florida sun at Cape Canaveral, three astronauts—Armstrong, Aldrin, and Michael Collins—stand chest up in white suits with helmets under their arms as Nixon, at the left, shakes Armstrong's hand and holds on slightly too long. Panel 3 (bottom, full width, 31% of the page height): A crowd on a Florida beach, close together, chest up, faces lit bright orange by the rising Saturn V, all lift their chins at once. A child on someone's shoulders covers her ears. Suits, vehicles, screens and papers have no writing or logos. Light from the crack is warm white and gold, never silver. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 42%, full width, over deep black space. Panel 2: the top 36%, full width, over bright Florida blue sky. Panel 3: the top 34%, full width, over orange-lit sky. Output: `chapters/ch018/clean-art/page-007.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: The ribbon of light is at the same height on pages 20, 21 and 22.
- Lettering: every listed word is present and correctly spelled, in reading order.
