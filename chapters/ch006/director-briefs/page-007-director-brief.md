# Director Brief — ch006, Page 007

## Page purpose
Move briskly around the table so Eli, Aaron, Bill, and Zoe each deliver one crisp classical theodicy, setting up Zoe's 'absence of good' for Ana's explosive rebuttal.

## Source trace
- `source/chapters/ch010.txt` (Rabbi Akiva, random suffering, evil as the absence of good)

## Reference lock
- Style guide: `visual-bible/style.md`
- Style benchmark: `visual-bible/style-bakeoff/hybrid-blacksad-monstress-v2/scene-3-apollo8-omens.png` (painting style only; ignore its captions, balloons and sound effects)
- Character references:
  - `visual-bible/characters/char-001/reference-card.png` (Aaron — glasses, clean-shaven)
  - `visual-bible/characters/char-002/reference-card.png` (Ana — short, pale blonde bun, cream cardigan)
  - `visual-bible/characters/char-004/reference-card.png` (Erica — plain dark shirt)
  - `visual-bible/characters/char-010/reference-card.png` (Bill Dodd — plain teal T-shirt under the plaid shirt)
  - `visual-bible/characters/char-013/reference-card.png` (Eli Foss — burgundy cardigan, moustache)
  - `visual-bible/characters/char-015/reference-card.png` (Zoe Farr — pink T-shirt)
- Art output, unlettered: `chapters/ch006/clean-art/page-007.png`
- Finished page, after lettering: `chapters/ch006/finished-pages/page-007.png`

## Page layout
Portrait 2:3 comic page with warm flashback margins. 4 panels, with the exact sizes in `visual-bible/seating/ch006-dinner-panels.json`. Four tall portraits in two rows of two, each with one speaker who acts out the idea with whatever is on the table. The last one ends on Ana, who has stopped smiling.

## Panel directives
- Panel 1 (top left, 44% width, 46% height): Eli (`char-013`), large at the left in three-quarter view, hands clasped over his soup, speaks gently and seriously. Behind him at the right, Erica (`char-004`) leans in the bright kitchen doorway, arms folded, unimpressed.
- Panel 2 (top right, 44% width, 46% height): Aaron (`char-001`), chest up and alone, eyes alight with a neat argument, both hands open over his soup as if balancing two sides of it. A dark blue window is behind at the right.
- Panel 3 (bottom left, 44% width, 46% height): Bill (`char-010`), chest up and alone, holds a dripping spoon over his bowl and turns up his other palm, certain of himself. A dark blue window is behind at the left.
- Panel 4 (bottom right, 44% width, 46% height): Zoe (`char-015`) is large at the left, chin on her hand, relaxed and half smiling as she remembers. A black yud is on her pink T-shirt. Behind her at the right, smaller but sharp, Ana (`char-002`) sits perfectly still, staring at her, all the fun gone from her face.

## Staging (overrides any conflicting placement in this brief)
- The people are the subject of every panel. Page 2 has already shown the room, so keep the background to a plain warm wash with at most a crop of a doorway, dark blue window or picture frame.
- If Zoe's T-shirt shows, hide its mark behind an arm, hair or the panel border, or paint the shirt plain so that a real yud can be added afterwards. Never let the generator draw the letter.
- Panel 1 shows Eli on the left and Erica in the kitchen doorway on the right, as in the painted page.
- Panels 2 and 3 look north.
- Panel 4 looks southwest from beside Bill: Zoe on the left and Ana on the right, with Eli and Pirindiel between them cropped or softened. The reader's eye must finish on Ana, because the next page opens with her shouting "No!"
- On the table: soup bowls, mugs, the white runner and two low candles. No plates, pasta or wine. Books are slim paperbacks with blank covers.
- Seats: follow `visual-bible/seating/ch006-dinner.md`. Don't paint from the older 3D views of this page, which were made for a different layout.
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top), Eli Foss, speech balloon: `In the Talmud, Rabbi Akiva says apparent evil is always for a greater good—like being turned away from an inn that bandits raid that night.`
- Panel 1, 2 (left, below), Erica, speech balloon: `That’s stupid. God could just make there not be bandits.`
- Panel 2, 1 (top), Aaron, speech balloon: `In a different part of the Talmud, Rabbi Akiva says even the Heaven-bound righteous have a few sins, punished here on Earth—and the Hell-bound wicked have a few virtues, rewarded here on Earth.`
- Panel 3, 1 (top), Bill Dodd, speech balloon: `As a physicist, you’d expect a bimodal distribution of suffering. Instead it seems like suffering happens at random regardless of how good a person you are.`
- Panel 4, 1 (top), Zoe Farr, speech balloon: `I was raised Catholic. We learned evil is just the absence of good—not an active force called Evil, just the world unrestrained by God pouring infinite Good into it.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper, warm golden-amber flashback margins. Portrait 2:3 comic page, character-first framing, four thinkers with four completely different ways of talking. Panel 1 (top left, 44% width, 46% height): Eli (`char-013`), large at the left in three-quarter view, hands clasped over his soup, speaks gently and seriously. Behind him at the right, Erica (`char-004`) leans in the bright kitchen doorway, arms folded, unimpressed. Panel 2 (top right, 44% width, 46% height): Aaron (`char-001`), chest up and alone, eyes alight with a neat argument, both hands open over his soup as if balancing two sides of it. A dark blue window is behind at the right. Panel 3 (bottom left, 44% width, 46% height): Bill (`char-010`), chest up and alone, holds a dripping spoon over his bowl and turns up his other palm, certain of himself. A dark blue window is behind at the left. Panel 4 (bottom right, 44% width, 46% height): Zoe (`char-015`) is large at the left, chin on her hand, relaxed and half smiling as she remembers. A black yud is on her pink T-shirt. Behind her at the right, smaller but sharp, Ana (`char-002`) sits perfectly still, staring at her, all the fun gone from her face. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 32%, full width. Panels 2, 3 and 4: the top 36%, full width. Output: `chapters/ch006/clean-art/page-007.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: The four poses are clearly different from each other.
- Art: Ana's expression at the end of the page is serious.
- Lettering: every listed word is present and correctly spelled in reading order.
