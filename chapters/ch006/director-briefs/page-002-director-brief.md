# Director Brief — ch006, Page 002

## Page purpose
Introduce the Sunday dinner guests so clearly that every voice is recognizable during the Book of Job debate, and make the reader like them.

## Source trace
- `source/chapters/ch010.txt` (Sunday dinner, the guests, Zoe's shirt, "You're late", the name of the house)

## Reference lock
- Style guide: `visual-bible/style.md`
- Style benchmark: `visual-bible/style-bakeoff/hybrid-blacksad-monstress-v2/scene-3-apollo8-omens.png` (painting style only; ignore its captions, balloons and sound effects)
- Character references:
  - `visual-bible/characters/char-001/reference-card.png` (Aaron — glasses, clean-shaven)
  - `visual-bible/characters/char-004/reference-card.png` (Erica — plain dark shirt)
  - `visual-bible/characters/char-010/reference-card.png` (Bill Dodd — plain teal T-shirt under the plaid shirt)
  - `visual-bible/characters/char-013/reference-card.png` (Eli Foss — burgundy cardigan, moustache)
  - `visual-bible/characters/char-014/reference-card.png` (Ally Hu — teal jacket, coral blouse)
  - `visual-bible/characters/char-015/reference-card.png` (Zoe Farr — pink T-shirt with an upright black yud)
- Art output, unlettered: `chapters/ch006/clean-art/page-002.png`
- Finished page, after lettering: `chapters/ch006/finished-pages/page-002.png`

## Page layout
Portrait 2:3 comic page with warm flashback margins. Six panels in three rows, with the exact sizes in `visual-bible/seating/ch006-dinner-panels.json`: Panel 1 across the top; Panels 2, 3 and 4 as three equal tall portraits side by side; Panel 5 bottom left and Panel 6 bottom right.

## Panel directives
- Panel 1 (top, full width, 29% height): The one view of the whole room, and still about the people. Low camera at the west end of the table, behind and slightly to the right of Ana's empty wooden chair, looking along the table to the kitchen. The chair is cropped in the lower left foreground. Aaron (`char-001`, glasses) is large and nearest on the left side of the table, laughing. Ally (`char-014`) and Bill (`char-010`) sit beyond him on the same side, overlapping in depth, not in a row. Eli (`char-013`) is on the right side of the table in three-quarter back view. At the far end Erica (`char-004`) comes out of the bright kitchen doorway with a big steaming soup pot, grinning with pride, and every head turns toward her. She is backlit and stands out clearly.
- Panel 2 (middle left, one third width, 31% height): Portrait of Bill, chest up, turned to the right and leaning toward the next panel, one finger raised, eyebrows up, enjoying the sound of his own voice. Plain warm dark wash behind him.
- Panel 3 (middle center, one third width, 31% height): Portrait of Eli, chest up, turned to the left toward Bill, both hands around a mug, listening with endless patience and the smallest smile. Plain warm dark wash behind him.
- Panel 4 (middle right, one third width, 31% height): Portrait of Ally, chest up, turned to the left toward Eli, sitting very straight with her hands folded on the table, her polite smile held a moment too long. Plain warm dark wash behind her.
- Panel 5 (bottom left, 53% width, 40% height): Zoe (`char-015`) stands in the open front door, thighs up, facing us, breezy and unbothered, with the upright black yud (`י`) large and clear on her tight pink T-shirt and dark blue night behind her. The door opens inward and is hinged on the right. Aaron is at the left, waist up, one hand on the door frame, looking at the shirt with dawning recognition. Erica is large in the right foreground, chest up, in profile facing Zoe, a steaming soup ladle raised, honestly baffled that anyone would risk missing dinner. She stands closer to us than the open door, and must not block Zoe. No stairs and no other furniture.
- Panel 6 (bottom right, 45% width, 40% height): Close two-shot at the table. Bill, on the right, leans in to Ally with narrowed, curious eyes. Ally, on the left, giggles with a finger to her lips and her shoulders up, properly relaxed for the first time. Their heads are close together in the middle of the panel. Candlelight from below, and plain warm wash behind.

## Staging (overrides any conflicting placement in this brief)
- The people are the subject of every panel. Panel 1 is this scene's only view of the whole room.
- Seats: follow `visual-bible/seating/ch006-dinner.md`. North side from the west end: Aaron, Ally, Bill. South side: an empty chair, Eli, an empty chair. Ana's chair at the west end is empty, and so is Erica's at the east end, because Erica is on her feet.
- Panel 1 looks east from the west end, so the north side is on the left and the south side is on the right.
- Panels 2, 3 and 4 play as one conversation across the gutters: Bill talks to the right, and Eli and Ally look to the left. Keep the three heads the same size and at the same height.
- Panel 5 looks west at the front door, from inside the room.
- Panel 6 looks north, so Ally is on the left and Bill is on the right.
- Don't paint from the older 3D views of this page (`dining-13/p02-*.png`). They were made for a different layout.
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- The house is old but cared for: hairline cracks at most, with no bare brick and no ceiling beams.
- On the table: the long white runner, two candles in low holders, and a soup bowl and a mug at every place. No plates, no pasta and no books yet.
- If the navy banner shows in Panel 1, it hangs flat on the left wall with its gold yud upright. Windows are dark blue.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top-left), caption: `Every Sunday, Erica hosted a dinner party. She’d poured blood and sweat and tears into our little community, but the secret ingredient had turned out to be soup.`
- Panel 1, 2 (bottom-right), caption: `Tonight was Ana’s turn.`
- Panel 2, 1 (top-right), Bill, speech balloon: `As a physicist, I think…`
- Panel 2, 2 (bottom-left), caption: `Bill Dodd. Washed-up physics grad student.`
- Panel 3, 1 (bottom-left), caption: `Eliot “Eli” Foss. Rumor had it he was actually religious, not meta-ironically.`
- Panel 4, 1 (bottom-left), caption: `Ally Hu. Her family had fled the Harmonious Jade Dragon Empire.`
- Panel 5, 1 (top-left), caption: `Zoe Farr. Karen Happick had been selling those shirts at cost. I had a white one somewhere, unworn.`
- Panel 5, 2 (bottom-right), Erica, speech balloon: `You’re late.`
- Panel 6, 1 (top-right), Bill, speech balloon: `Why’s the house called Ithaca?`
- Panel 6, 2 (bottom-left), Ally Hu, speech balloon: `I’m sworn to secrecy!`
- Panel 6, 3 (bottom-right), SFX: `DING-DONG`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper, warm golden-amber flashback margins. Portrait 2:3 comic page, character-first framing, a warm and funny ensemble introduction. Panel 1 (top, full width, 29% height): The one view of the whole room, and still about the people. Low camera at the west end of the table, behind and slightly to the right of Ana's empty wooden chair, looking along the table to the kitchen. The chair is cropped in the lower left foreground. Aaron (`char-001`, glasses) is large and nearest on the left side of the table, laughing. Ally (`char-014`) and Bill (`char-010`) sit beyond him on the same side, overlapping in depth, not in a row. Eli (`char-013`) is on the right side of the table in three-quarter back view. At the far end Erica (`char-004`) comes out of the bright kitchen doorway with a big steaming soup pot, grinning with pride, and every head turns toward her. She is backlit and stands out clearly. Panel 2 (middle left, one third width, 31% height): Portrait of Bill, chest up, turned to the right and leaning toward the next panel, one finger raised, eyebrows up, enjoying the sound of his own voice. Plain warm dark wash behind him. Panel 3 (middle center, one third width, 31% height): Portrait of Eli, chest up, turned to the left toward Bill, both hands around a mug, listening with endless patience and the smallest smile. Plain warm dark wash behind him. Panel 4 (middle right, one third width, 31% height): Portrait of Ally, chest up, turned to the left toward Eli, sitting very straight with her hands folded on the table, her polite smile held a moment too long. Plain warm dark wash behind her. Panel 5 (bottom left, 53% width, 40% height): Zoe (`char-015`) stands in the open front door, thighs up, facing us, breezy and unbothered, with the upright black yud (`י`) large and clear on her tight pink T-shirt and dark blue night behind her. The door opens inward and is hinged on the right. Aaron is at the left, waist up, one hand on the door frame, looking at the shirt with dawning recognition. Erica is large in the right foreground, chest up, in profile facing Zoe, a steaming soup ladle raised, honestly baffled that anyone would risk missing dinner. She stands closer to us than the open door, and must not block Zoe. No stairs and no other furniture. Panel 6 (bottom right, 45% width, 40% height): Close two-shot at the table. Bill, on the right, leans in to Ally with narrowed, curious eyes. Ally, on the left, giggles with a finger to her lips and her shoulders up, properly relaxed for the first time. Their heads are close together in the middle of the panel. Candlelight from below, and plain warm wash behind. The table has a long white runner, two candles in low holders, and soup bowls and mugs. The walls are old but cared for. Apart from the yud on Zoe's shirt and on the navy banner, this is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, such as plain wall, shadow, tabletop or cloth, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the upper left, about 42% wide and 30% high, over plain wall; and the lower right, about 25% wide and 15% high, over shadowed floor. Panels 2, 3 and 4: the bottom 25%, full width, over the tabletop or clothes; and in Panel 2 also the top 22%. Panel 5: the top left, about 60% wide and 20% high, over plain wall; and the bottom right, about 35% wide and 14% high, over Erica's jacket. Panel 6: the top right, about 60% wide and 18% high; the lower left, about 60% wide and 14% high, over the tabletop; and the bottom right corner, about 45% wide and 12% high. Output: `chapters/ch006/clean-art/page-002.png`.

## QC checklist
- Art: the yud on Zoe's shirt and the banner is the only writing. There are no balloons, boxes, frames or sound effects.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: Bill, Eli and Ally each have a different, readable expression, and they look at each other across the gutters.
- Art: Ana's empty chair is easy to notice in Panel 1.
- Lettering: every listed word is present and correctly spelled in reading order.
