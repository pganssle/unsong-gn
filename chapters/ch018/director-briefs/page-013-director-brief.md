# Director Brief — ch018, Page 013

## Page purpose
Years later, a boy turns the dial.

## Source trace
- `source/chapters/ch026.txt:L118-L122`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - `visual-bible/characters/char-001/reference-card.png` (Aaron: NO glasses from May 11, 2017 onward, clean-shaven, gray-blue hoodie)
  - Uncle has no card. A kind, stooped man in his fifties in a cardigan.
- Clothes: Aaron: ten years old, striped pajamas, big glasses, dark hair on end.
- Art output, unlettered: `chapters/ch018/clean-art/page-013.png`
- Finished page, after lettering: `chapters/ch018/finished-pages/page-013.png`

## Page layout
Portrait 2:3 comic page, right-hand side. 4 panels, with the exact sizes in `visual-bible/seating/ch018-panels.json`.

## Panel directives
- Panel 1 (top, full width, 32% of the page height): Aaron at ten years old, center, chest up, in striped pajamas and big glasses, hair on end, sits in a tent made of a blanket with a battered ham radio in his lap and a flashlight between his knees. He's in Heaven. The ribbon of gold light comes in thinly from the left edge and touches the radio's dial.
- Panel 2 (middle left, 44% of the page width, 27% of its height): His small fingers, very close, turn the dial by a hair. The ribbon of light brightens.
- Panel 3 (middle right, 44% of the page width, 27% of its height): Young Aaron's face, very close, headphones on over his glasses. He has gone completely still. His mouth has come open.
- Panel 4 (bottom, full width, 31% of the page height): Aaron's uncle, at the right, chest up, sits on the edge of the bed with one of the headphones held to his ear. His face has gone gentle and far away. Young Aaron, at the left, chest up, watches him.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel.
- Aldrin has a red arm band and Armstrong a blue one, so that the reader can tell them apart in their helmets. Keep their visors clear enough to see their faces.
- On the sphere, the crack is always on the right and the lunar module on the left.
- **The long note:** from page 12 a single thin ribbon of gold light comes up out of the crack and crosses every panel at the same height, about 40% of the way down each page. It runs off the right edge of page 12 and comes in at the left edge of page 13. The letters are added along it afterwards.
- Page 6 repeats the composition of the impact page in ch001 (`chapters/ch001/finished-pages/`), but calm.
- The ribbon of light enters at the left edge, at the height where it left page 12. Aaron wears glasses here.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top), caption: `When I was ten years old, I got my first ham radio. I listened to boats off the coast, and policemen patrolling the local streets.`
- Panel 2, 1 (top), sfx: `kssshhhh`
- Panel 3, 1 (along the ribbon), sfx: `oooooooooooooooooooooooooooooooo`
- Panel 4, 1 (top), caption: `He told me a man had taken a radio into a crack in the sky, and it had started broadcasting with such power that the whole frequency had to be abandoned.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, blankets, lamplight and static, as cozy as a den. The same people in every panel. Uncle: A kind, stooped man in his fifties in a cardigan. Clothes and hair, identical in every panel unless a panel says otherwise. Aaron: ten years old, striped pajamas, big glasses, dark hair on end. Places, unless a panel says otherwise. Each place is one and the same room or location in every panel and on every page. Panels 1, 2, 3, 4: Aaron's bedroom, when he was ten. Panel 1 (top, full width, 32% of the page height): Aaron at ten years old, center, chest up, in striped pajamas and big glasses, hair on end, sits in a tent made of a blanket with a battered ham radio in his lap and a flashlight between his knees. He's in Heaven. The ribbon of gold light comes in thinly from the left edge and touches the radio's dial. Panel 2 (middle left, 44% of the page width, 27% of its height): His small fingers, very close, turn the dial by a hair. The ribbon of light brightens. Panel 3 (middle right, 44% of the page width, 27% of its height): Young Aaron's face, very close, headphones on over his glasses. He has gone completely still. His mouth has come open. Panel 4 (bottom, full width, 31% of the page height): Aaron's uncle, at the right, chest up, sits on the edge of the bed with one of the headphones held to his ear. His face has gone gentle and far away. Young Aaron, at the left, chest up, watches him. Suits, vehicles, screens and papers have no writing or logos. Light from the crack is warm white and gold, never silver. The ribbon of light enters at the left edge, at the height where it left page 12. Aaron wears glasses here. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 34%, full width, over dark blanket. Panel 2: the top 24%, full width, over dark radio. Panel 3: the bottom 26%, full width, over dark blanket. Panel 4: the top 44%, full width, over dim bedroom wall. Output: `chapters/ch018/clean-art/page-013.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: The ribbon of light is at the same height on pages 12, 13 and 14.
- Art: Aaron is ten and wears glasses.
- Lettering: every listed word is present and correctly spelled, in reading order.
