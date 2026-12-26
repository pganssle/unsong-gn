# Director Brief — ch006, Page 006

## Page purpose
Move from comic impressions (overbearing mother, condescending doctor) to Ally Hu's sudden, quiet, heartbreaking hypothesis.

## Source trace
- `source/chapters/ch010.txt` (Erica's mother act, Zoe's doctor, Ally's escape from the Harmonious Jade Dragon Empire)

## Reference lock
- Style guide: `visual-bible/style.md`
- Style benchmark: `visual-bible/style-bakeoff/hybrid-blacksad-monstress-v2/scene-3-apollo8-omens.png` (painting style only; ignore its captions, balloons and sound effects)
- Character references:
  - `visual-bible/characters/char-001/reference-card.png` (Aaron — glasses, clean-shaven)
  - `visual-bible/characters/char-002/reference-card.png` (Ana — short, pale blonde bun, cream cardigan)
  - `visual-bible/characters/char-004/reference-card.png` (Erica — plain dark shirt)
  - `visual-bible/characters/char-005/reference-card.png` (Pirindiel — chest-length blond hair, denim jacket, white wings)
  - `visual-bible/characters/char-010/reference-card.png` (Bill Dodd — plain teal T-shirt under the plaid shirt)
  - `visual-bible/characters/char-013/reference-card.png` (Eli Foss — burgundy cardigan, moustache)
  - `visual-bible/characters/char-014/reference-card.png` (Ally Hu — teal jacket, coral blouse)
  - `visual-bible/characters/char-015/reference-card.png` (Zoe Farr — pink T-shirt)
- Art output, unlettered: `chapters/ch006/clean-art/page-006.png`
- Finished page, after lettering: `chapters/ch006/finished-pages/page-006.png`

## Page layout
Portrait 2:3 comic page with warm flashback margins. 3 panels, with the exact sizes in `visual-bible/seating/ch006-dinner-panels.json`. Two comic close panels across the top, then a wide, quiet, full-bleed panel of Ally that takes the laughter away.

## Panel directives
- Panel 1 (top left, 44% width, 40% height): Erica (`char-004`) towers at the left, standing, one fist on her hip and a wooden spoon wagging, doing a perfect outraged mother with her chin tucked in. At the right, Pirindiel (`char-005`) looks up at her, brow furrowed, honestly troubled. Between them, lower, Zoe (`char-015`) and Eli (`char-013`) are helpless with laughter, Eli's hand over his eyes. Waist up and close together.
- Panel 2 (top right, 44% width, 40% height): Zoe, center and largest, peers down her nose through a ring made of finger and thumb like a pompous doctor's eyeglass. Erica, at the left, is snorting with laughter, forehead almost on Zoe's shoulder. Ana (`char-002`) is large in the right foreground in profile, leaning in with one hand flat out to pull everyone back to the question, half laughing but meaning it.
- Panel 3 (bottom, full bleed, 55% height): The color drains to cool blue and gray. Ally (`char-014`) is just left of center, large, waist up, looking down at her own folded hands, very still, her polite smile gone. The candle in front of her is the only warm thing. Out of the dark behind her right shoulder, painted loosely like something half remembered, a small girl with the same dark bob is being hurried by the hand up a ship's gangway at night, looking back at us. At the right edge Bill (`char-010`), softer and smaller, has just realized that this isn't a joke, his mouth still open from his correction. At the left edge Aaron (`char-001`) has turned to look at her, saying nothing.

## Staging (overrides any conflicting placement in this brief)
- The people are the subject of every panel. Page 2 has already shown the room, so keep the background to a plain warm wash with at most a crop of a doorway, dark blue window or picture frame.
- If Zoe's T-shirt shows, hide its mark behind an arm, hair or the panel border, or paint the shirt plain so that a real yud can be added afterwards. Never let the generator draw the letter.
- Panel 1 looks south from the north side, so that Erica, who speaks first, is on the left. Then Zoe, Eli and Pirindiel.
- Panel 2 looks southeast across Ana's shoulder, from just behind her on the north side, with Eli and Pirindiel cropped out below: Erica on the left at the far end, Zoe in the center, Ana in the right foreground.
- Panel 3 looks north: Aaron, Ally, Bill.
- On the table: soup bowls, mugs, the white runner and two low candles. No plates, pasta or wine. Books are slim paperbacks with blank covers.
- The old caption "Everyone was quiet for a second" is gone, because the faces have to show it.
- Seats: follow `visual-bible/seating/ch006-dinner.md`. Don't paint from the older 3D views of this page, which were made for a different layout.
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top-left), Erica, speech balloon: `Who darkeneth counsel with words without knowledge? Canst thou graduate college? When the dishwasher breaketh, is it thou who repairest it?`
- Panel 1, 2 (bottom-right), Pirindiel, speech balloon: `Do parents really talk that way?`
- Panel 2, 1 (top-center), Zoe Farr, speech balloon: `My doctor talks that way: ‘Which one of us went to medical school?’`
- Panel 2, 2 (left), Erica, speech balloon: `The book of Job makes a hell of a lot of sense if you suppose God is a doctor.`
- Panel 2, 3 (center, below), Zoe Farr, speech balloon: `And it would explain why doctors think they’re God!`
- Panel 2, 4 (bottom-right), Ana, speech balloon: `Seriously! God knows the answer—why rub in His omnipotence instead of telling Job?`
- Panel 3, 1 (top-left), Ally Hu, speech balloon: `When we left the Harmonious Jade Dragon Empire, I kept asking my parents, ‘What is happening?’ They got angry and told me I should mind my own beehive.`
- Panel 3, 2 (right), Bill Dodd, speech balloon: `Beeswax.`
- Panel 3, 3 (bottom-right), Ally Hu, speech balloon: `But they were trying to protect me. Maybe the real reason God allows evil is something terrible. Maybe He is trying to protect us from knowing something.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper, warm golden-amber flashback margins. Portrait 2:3 comic page, character-first framing, two panels of laughter, then sudden cold quiet. Panel 1 (top left, 44% width, 40% height): Erica (`char-004`) towers at the left, standing, one fist on her hip and a wooden spoon wagging, doing a perfect outraged mother with her chin tucked in. At the right, Pirindiel (`char-005`) looks up at her, brow furrowed, honestly troubled. Between them, lower, Zoe (`char-015`) and Eli (`char-013`) are helpless with laughter, Eli's hand over his eyes. Waist up and close together. Panel 2 (top right, 44% width, 40% height): Zoe, center and largest, peers down her nose through a ring made of finger and thumb like a pompous doctor's eyeglass. Erica, at the left, is snorting with laughter, forehead almost on Zoe's shoulder. Ana (`char-002`) is large in the right foreground in profile, leaning in with one hand flat out to pull everyone back to the question, half laughing but meaning it. Panel 3 (bottom, full bleed, 55% height): The color drains to cool blue and gray. Ally (`char-014`) is just left of center, large, waist up, looking down at her own folded hands, very still, her polite smile gone. The candle in front of her is the only warm thing. Out of the dark behind her right shoulder, painted loosely like something half remembered, a small girl with the same dark bob is being hurried by the hand up a ship's gangway at night, looking back at us. At the right edge Bill (`char-010`), softer and smaller, has just realized that this isn't a joke, his mouth still open from his correction. At the left edge Aaron (`char-001`) has turned to look at her, saying nothing. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 30%, full width; and the bottom right, about 55% wide and 14% high, over the jacket. Panel 2: the top 22%, full width; the left edge from 45% to 62% of the way down, about 40% wide; and the bottom 30%, full width, over tabletop and sleeves. Panel 3: the top left, about 40% wide and 26% high; the right edge from 28% to 38% of the way down, about 16% wide; and the bottom right, about 42% wide and 26% high, over dark tabletop. Output: `chapters/ch006/clean-art/page-006.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: Panel 3 is colder and stiller than the two above it.
- Art: Everyone laughs in Panel 1 except Pirindiel.
- Lettering: every listed word is present and correctly spelled in reading order.
