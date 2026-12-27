# Director Brief — ch006, Page 009

## Page purpose
Serve pasta (with a Pirindiel gag), let Ana ask why God hid the Names behind klipot, and let Bill's 'God is kind of dumb' alarm Pirindiel.

## Source trace
- `source/chapters/ch010.txt` (Garlic angel hair, why the Names are hidden, Uriel, Aquinas, blasphemy)

## Reference lock
- Style guide: `visual-bible/style.md`
- Style benchmark: `visual-bible/style-bakeoff/hybrid-blacksad-monstress-v2/scene-3-apollo8-omens.png` (painting style only; ignore its captions, balloons and sound effects)
- Character references:
  - `visual-bible/characters/char-001/reference-card.png` (Aaron — glasses, clean-shaven)
  - `visual-bible/characters/char-002/reference-card.png` (Ana — short, pale blonde bun, cream cardigan)
  - `visual-bible/characters/char-004/reference-card.png` (Erica — plain dark shirt)
  - `visual-bible/characters/char-005/reference-card.png` (Pirindiel — chest-length blond hair, denim jacket, white wings)
  - `visual-bible/characters/char-010/reference-card.png` (Bill Dodd — plain teal T-shirt under the plaid shirt)
  - `visual-bible/characters/char-014/reference-card.png` (Ally Hu — teal jacket, coral blouse)
  - `visual-bible/characters/char-015/reference-card.png` (Zoe Farr — pink T-shirt)
- Art output, unlettered: `chapters/ch006/clean-art/page-009.png`
- Finished page, after lettering: `chapters/ch006/finished-pages/page-009.png`

## Page layout
Portrait 2:3 comic page with warm flashback margins. 4 panels, with the exact sizes in `visual-bible/seating/ch006-dinner-panels.json`. Four tall panels in two rows of two: the pasta arrives, Ana asks the biggest question of the night, Bill and Zoe spar, and Pirindiel starts to worry.

## Panel directives
- Panel 1 (top left, 44% width, 46% height): Erica (`char-004`), standing at the left, plants a huge steaming pot of pasta on the table with a triumphant flourish of tongs. At the right Pirindiel (`char-005`), chest up, very grave and faintly alarmed, lowers a dangling forkful of angel hair into a mug of soup, looking up at her for an answer.
- Panel 2 (top right, 44% width, 46% height): Ana (`char-002`), at the left, chest up, has forgotten that she is eating. A fork of pasta hangs in one hand while the other closes slowly in the air as if around something locked away. She is asking because she truly doesn't know. Aaron (`char-001`, glasses), at the right and slightly nearer, in profile, has stopped chewing to listen.
- Panel 3 (bottom left, 44% width, 46% height): Bill (`char-010`), at the left, tips back in his chair, waving a breadstick like a conductor, smug. Zoe (`char-015`), at the right and nearer, twirls pasta without looking up, one eyebrow raised, about to beat him with a quotation. Ally (`char-014`), cropped at the far left edge, snorts into her mug.
- Panel 4 (bottom right, 44% width, 46% height): Pirindiel fills the center, hands gripping the table edge, eyes wide with real fear, wings half opened and feathers on end, a first faint gold light along their edges. Bill is in the left foreground from behind, shrugging, unaware. Ana, at the right, has put a calming hand on Pirindiel's sleeve and looks past us at Bill with a warning smile.

## Staging (overrides any conflicting placement in this brief)
- The people are the subject of every panel. Page 2 has already shown the room, so keep the background to a plain warm wash with at most a crop of a doorway, dark blue window or picture frame.
- If Zoe's T-shirt shows, hide its mark behind an arm, hair or the panel border, or paint the shirt plain so that a real yud can be added afterwards. Never let the generator draw the letter.
- Panel 1 looks south from the north side: Erica on the left and Pirindiel on the right.
- Panel 2 looks northwest across the corner of the table: Ana on the left and Aaron on the right.
- Panel 3 looks east along the table: Ally at the far left edge, then Bill, then Zoe on the right.
- Panel 4 looks southwest over Bill's shoulder: Bill low at the left, Pirindiel, Ana. Leave Ally and Aaron out.
- On the table from now on: plates of pasta and the big pot, as well as the mugs, the white runner and two low candles. No wine.
- The narration in Panel 1 is gone. Pirindiel now asks about the garlic angels out loud.
- Seats: follow `visual-bible/seating/ch006-dinner.md`. Don't paint from the older 3D views of this page, which were made for a different layout.
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top-left), Erica, speech balloon: `Garlic angel hair!`
- Panel 1, 2 (right), Pirindiel, speech balloon: `Where does one find these garlic angels?`
- Panel 2, 1 (top), Ana, speech balloon: `Why does God have these Names that work miracles, but not tell us what they are? Why would He create enough magic to make the world a paradise, then place it somewhere it can be kept in a locked vault to enrich the few?`
- Panel 3, 1 (top-left), Bill Dodd, speech balloon: `We all know the Bible was given by Uriel, not God. Job asks a hard question and gets yelled at. Sounds exactly like Uriel on a bad day.`
- Panel 3, 2 (bottom-right), Zoe Farr, speech balloon: `Thomas Aquinas tells us God is not a person, but can be compared to one—like calling the brain a telephone switchboard.`
- Panel 4, 1 (top-left), Bill Dodd, speech balloon: `Well, whatever it is He is, it’s got to be kind of dumb.`
- Panel 4, 2 (top-right, below Bill's), Pirindiel, speech balloon: `Oh, oh. You shouldn’t say that. That’s blasphemy.`
- Panel 4, 3 (bottom-right), Ana, speech balloon: `Be nice, Bill, there are angels here.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper, warm golden-amber flashback margins. Portrait 2:3 comic page, character-first framing, comic relief that slowly tightens. Panel 1 (top left, 44% width, 46% height): Erica (`char-004`), standing at the left, plants a huge steaming pot of pasta on the table with a triumphant flourish of tongs. At the right Pirindiel (`char-005`), chest up, very grave and faintly alarmed, lowers a dangling forkful of angel hair into a mug of soup, looking up at her for an answer. Panel 2 (top right, 44% width, 46% height): Ana (`char-002`), at the left, chest up, has forgotten that she is eating. A fork of pasta hangs in one hand while the other closes slowly in the air as if around something locked away. She is asking because she truly doesn't know. Aaron (`char-001`, glasses), at the right and slightly nearer, in profile, has stopped chewing to listen. Panel 3 (bottom left, 44% width, 46% height): Bill (`char-010`), at the left, tips back in his chair, waving a breadstick like a conductor, smug. Zoe (`char-015`), at the right and nearer, twirls pasta without looking up, one eyebrow raised, about to beat him with a quotation. Ally (`char-014`), cropped at the far left edge, snorts into her mug. Panel 4 (bottom right, 44% width, 46% height): Pirindiel fills the center, hands gripping the table edge, eyes wide with real fear, wings half opened and feathers on end, a first faint gold light along their edges. Bill is in the left foreground from behind, shrugging, unaware. Ana, at the right, has put a calming hand on Pirindiel's sleeve and looks past us at Bill with a warning smile. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top left, about 60% wide and 15% high; and the right side from 16% to 32% of the way down, about 50% wide. Panel 2: the top 36%, full width. Panel 3: the top 28%, full width; and the bottom right, about 70% wide and 20% high, over tabletop. Panel 4: the top 32%, full width; and the bottom right, about 60% wide and 15% high. Output: `chapters/ch006/clean-art/page-009.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: Pirindiel's fear in Panel 4 is real and not comic.
- Lettering: every listed word is present and correctly spelled in reading order.
