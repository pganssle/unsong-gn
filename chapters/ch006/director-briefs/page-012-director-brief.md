# Director Brief — ch006, Page 012

## Page purpose
Open Part IV with the hilarious 'Harold vs. Juan' pun duel, then drop the emotional turn when Aaron asks Ana out and she tells him she's asexual.

## Source trace
- `source/chapters/ch010.txt` (Harold and Juan, the question, Ana's answer)

## Reference lock
- Style guide: `visual-bible/style.md`
- Style benchmark: `visual-bible/style-bakeoff/hybrid-blacksad-monstress-v2/scene-3-apollo8-omens.png` (painting style only; ignore its captions, balloons and sound effects)
- Character references:
  - `visual-bible/characters/char-001/reference-card.png` (Aaron — glasses, clean-shaven)
  - `visual-bible/characters/char-002/reference-card.png` (Ana — short, pale blonde bun, cream cardigan)
- Art output, unlettered: `chapters/ch006/clean-art/page-012.png`
- Finished page, after lettering: `chapters/ch006/finished-pages/page-012.png`

## Page layout
Portrait 2:3 comic page with warm flashback margins. 4 panels, with the exact sizes in `visual-bible/seating/ch006-dinner-panels.json`. One warm view of the common room across the top, two fast close panels of the pun duel, and a wide, quiet close-up in which everything changes.

## Panel directives
- Panel 1 (top, full width, 27% height): The one view of the common room, and still about the two people. On the tan sofa, both large and seen from the knees up, Aaron (`char-001`, glasses) is left of center, damp-haired from moving furniture, pointing at Ana with a half-empty bottle of orange sports drink. Ana (`char-002`) is right of center, feet tucked up, an open hardback face down on her knee, already grinning at a better answer. Afternoon sun through the big window behind, bookcases cropped on both sides.
- Panel 2 (middle left, 44% width, 36% height): They have both leaned in until they are almost nose to nose. Aaron, at the left, sings the line with one hand on the heart. Ana, at the right, one hand over her eyes as in prayer, peeks through her fingers, delighted with herself.
- Panel 3 (middle right, 44% width, 36% height): Ana, at the right and larger, up on her knees on the sofa, both arms thrown up in victory like a prizefighter, laughing with her whole face. Aaron, at the left and lower, has forgotten the argument and is simply looking up at her, mouth slightly open, completely lost.
- Panel 4 (bottom, full width, 28% height): Quiet. A close two-shot in cooler, paler light, with a wide space between them. Aaron, at the left, leans forward, terrified and hopeful, the sports drink bottle crushed a little in both hands. Ana, at the right, has lowered her arms. Her smile is fading into something kind, serious and sorry, and she looks straight at Aaron.

## Staging (overrides any conflicting placement in this brief)
- The people are the subject of every panel.
- Room: follow `visual-bible/seating/ch006-common-room.md`. The camera stays south of the sofa, so Aaron is always on the left and Ana on the right.
- Only Panel 1 shows the room. In the other panels the background is pale window light and a crop of curtain or bookcase, and never a bare wall.
- Ana says no clearly and kindly. She isn't coy, cold or embarrassed.
- The bottle and all book covers are blank.
- Don't paint from the older 3D views of this page, which were made for a different layout.
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top-left), caption: `I remember the day I asked Ana on a date.`
- Panel 1, 2 (left, below), caption: `It was my third week in Ithaca. Somehow we’d gotten onto the Shem haMephorash.`
- Panel 1, 3 (top-center), Aaron, speech balloon: `The Explicit Name is ‘Harold’.`
- Panel 1, 4 (top-right), Ana, speech balloon: `No. The Explicit Name is ‘Juan’.`
- Panel 2, 1 (top-left), Aaron, speech balloon: `In the Lord’s Prayer: ‘Our Father in Heaven, Harold be thy name.’ And ‘Hark, the Harold angels sing!’`
- Panel 2, 2 (bottom-right), Ana, speech balloon: `In the Shema: ‘Hear O Israel – the Lord is Juan.’ And the Aleinu ends ‘God is Juan, and His name is Juan.’`
- Panel 3, 1 (top-left), Aaron, speech balloon: `Christians say Jesus H. Christ. What might the H stand for? Harold!`
- Panel 3, 2 (top-right, below), Ana, speech balloon: `Who names their kids Jesus? Mexican people! And what kind of names do Mexican people have? Names like Juan! Q period E period D period!`
- Panel 3, 3 (bottom-left), caption: `She actually said Q period E period D period. A wave of affection crashed over me, stronger than any I had ever known.`
- Panel 4, 1 (top-left), Aaron, speech balloon: `Ana, would you go on a date with me?`
- Panel 4, 2 (right), Ana, speech balloon: `Aaron. I’m asexual.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper, warm golden-amber flashback margins. Portrait 2:3 comic page, character-first framing, two people having the best conversation of their lives, until one sentence. Panel 1 (top, full width, 27% height): The one view of the common room, and still about the two people. On the tan sofa, both large and seen from the knees up, Aaron (`char-001`, glasses) is left of center, damp-haired from moving furniture, pointing at Ana with a half-empty bottle of orange sports drink. Ana (`char-002`) is right of center, feet tucked up, an open hardback face down on her knee, already grinning at a better answer. Afternoon sun through the big window behind, bookcases cropped on both sides. Panel 2 (middle left, 44% width, 36% height): They have both leaned in until they are almost nose to nose. Aaron, at the left, sings the line with one hand on the heart. Ana, at the right, one hand over her eyes as in prayer, peeks through her fingers, delighted with herself. Panel 3 (middle right, 44% width, 36% height): Ana, at the right and larger, up on her knees on the sofa, both arms thrown up in victory like a prizefighter, laughing with her whole face. Aaron, at the left and lower, has forgotten the argument and is simply looking up at her, mouth slightly open, completely lost. Panel 4 (bottom, full width, 28% height): Quiet. A close two-shot in cooler, paler light, with a wide space between them. Aaron, at the left, leans forward, terrified and hopeful, the sports drink bottle crushed a little in both hands. Ana, at the right, has lowered her arms. Her smile is fading into something kind, serious and sorry, and she looks straight at Aaron. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top left, about 30% wide and 55% high, over bookcase in shadow; and the top 24%, full width. Panel 2: the top left, about 65% wide and 25% high; and the bottom right, about 65% wide and 25% high, over sofa and clothes. Panel 3: the top 36%, full width; and the bottom left, about 60% wide and 20% high, over sofa. Panel 4: the top left, about 30% wide and 35% high; and the right edge, about 20% wide and 30% high, level with Ana's head. Output: `chapters/ch006/clean-art/page-012.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: The mood clearly changes between Panels 3 and 4.
- Lettering: every listed word is present and correctly spelled in reading order.
