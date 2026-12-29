# Director Brief — ch018, Page 021

## Page purpose
Years later, a ten-year-old boy turns the dial.

## Source trace
- `source/chapters/ch026.txt:L118-L123`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - `visual-bible/characters/char-001/reference-card.png` (Aaron: ten years old here, wearing big glasses)
  - Aaron's uncle has no card. A warm, slightly graying man in his forties in a casual button-down shirt.
- Clothes: Aaron: ten years old, striped pajamas, big glasses, dark hair on end.
- Art output, unlettered: `chapters/ch018/clean-art/page-021.png`
- Finished page, after lettering: `chapters/ch018/finished-pages/page-021.png`

## Page layout
Portrait 2:3 comic page, right-hand side. 4 panels, with the exact sizes in `visual-bible/seating/ch018-panels.json`.

## Panel directives
- Panel 1 (top, full width, 29% of the page height): Aaron at ten years old, center, chest up, in striped pajamas and big glasses, hair on end, sits in a tent made of a blanket with a battered ham radio in his lap and a flashlight between his knees. He is in Heaven. The thin ribbon of gold light comes in from the left edge and touches the radio's dial.
- Panel 2 (middle left, 44% of the page width, 31% of its height): His small fingers, very close, turn the radio dial by a hair. The ribbon of gold light brightens.
- Panel 3 (middle right, 44% of the page width, 31% of its height): Young Aaron's face, very close, big headphones on over his glasses, bathed in soft gold light. He has gone completely still. His mouth has come open.
- Panel 4 (bottom, full width, 31% of the page height): Aaron's uncle, at the right, chest up, sits on the edge of the bed with one of the headphones held to his ear. His face has gone gentle and far away. Young Aaron, at the left, chest up, watches him.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel.
- Aldrin has a red arm band and Armstrong a blue one, so that the reader can tell them apart in their helmets. Keep their visors clear enough to see their faces.
- On the sphere, the crack is always on the right and the lunar module on the left.
- All radio speech uses one consistent radio balloon style.
- **The long note:** from page 20 a single thin ribbon of gold light comes up out of the crack and crosses every panel at the same height, about 40% of the way down each page. It runs off the right edge of page 20, comes in at the left edge of page 21, and leaves through the window on page 22. The letters are added along it afterwards.
- Page 10 repeats the composition of the impact page in ch001 (`chapters/ch001/finished-pages/`), but calm.
- The thin ribbon of gold light enters from the left edge of page 21 at 40% height, continuing straight from page 20, and touches young Aaron's ham radio dial.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top), caption: `When I was ten years old, I got my first ham radio. A ham radio is a treasure when you are ten. I listened to boats off the coast, heard the reports from the ranger stations in the nearby forests, even picked up the chatter between policemen patrolling the local streets.`
- Panel 2, 1 (top), caption: `One day I turned to a new frequency, and I heard a strange sound, a single pure note unlike any I had ever heard before.`
- Panel 2, 2 (bottom), sfx: `kssshhhh`
- Panel 3, 1 (top), caption: `The sound was:`
- Panel 3, 2 (along the ribbon), sfx: `oooooooooooooooooooooooooooooooo`
- Panel 4, 1 (top), caption: `I brought the radio to my uncle, and I asked him what station that was, and he told me it was the frequency NASA used for its communications, once upon a time. Then a man had taken a radio tuned to that band into a crack in the sky, and it had started broadcasting with such power that it drowned out all the other radio noise and the whole frequency had to be abandoned.`
- Panel 4, 2 (bottom), caption: `But what was that unearthly note?`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, warm childhood wonder meeting a quiet cosmic mystery. The same people in every panel. Aaron's uncle: A warm, slightly graying man in his forties in a casual button-down shirt. Clothes and hair, identical in every panel unless a panel says otherwise. Aaron: ten years old, striped pajamas, big glasses, dark hair on end. Places, unless a panel says otherwise. Each place is one and the same room or location in every panel and on every page. Panels 1, 2, 3, 4: Aaron's bedroom, when he was ten. Panel 1 (top, full width, 29% of the page height): Aaron at ten years old, center, chest up, in striped pajamas and big glasses, hair on end, sits in a tent made of a blanket with a battered ham radio in his lap and a flashlight between his knees. He is in Heaven. The thin ribbon of gold light comes in from the left edge and touches the radio's dial. Panel 2 (middle left, 44% of the page width, 31% of its height): His small fingers, very close, turn the radio dial by a hair. The ribbon of gold light brightens. Panel 3 (middle right, 44% of the page width, 31% of its height): Young Aaron's face, very close, big headphones on over his glasses, bathed in soft gold light. He has gone completely still. His mouth has come open. Panel 4 (bottom, full width, 31% of the page height): Aaron's uncle, at the right, chest up, sits on the edge of the bed with one of the headphones held to his ear. His face has gone gentle and far away. Young Aaron, at the left, chest up, watches him. Suits, vehicles, screens and papers have no writing or logos. Light from the crack is warm white and gold, never silver. The thin ribbon of gold light enters from the left edge of page 21 at 40% height, continuing straight from page 20, and touches young Aaron's ham radio dial. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 38%, full width, over warm blanket-tent roof. Panel 2: the top 38%, full width, over dark blanket shadow. Panel 3: the top 28%, full width, over warm-lit blanket. Panel 4: the top 42% and bottom 18%, full width, over bedroom wall. Output: `chapters/ch018/clean-art/page-021.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: The ribbon of light is at the same height on pages 20, 21 and 22.
- Art: Aaron is ten and wears glasses.
- Lettering: every listed word is present and correctly spelled, in reading order.
