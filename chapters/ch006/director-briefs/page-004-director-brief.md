# Director Brief — ch006, Page 004

## Page purpose
Have Ana frame Job as the Bible's great self-aware disappointment, show why everyone listens to her, then unleash the awe of God's whirlwind speech.

## Source trace
- `source/chapters/ch010.txt` (Book of Job introduction, Ana's voice, God's whirlwind speech)

## Reference lock
- Style guide: `visual-bible/style.md`
- Style benchmark: `visual-bible/style-bakeoff/hybrid-blacksad-monstress-v2/scene-3-apollo8-omens.png` (painting style only; ignore its captions, balloons and sound effects)
- Character references:
  - `visual-bible/characters/char-001/reference-card.png` (Aaron — glasses, clean-shaven)
  - `visual-bible/characters/char-002/reference-card.png` (Ana — short, pale blonde bun, cream cardigan)
  - `visual-bible/characters/char-005/reference-card.png` (Pirindiel — chest-length blond hair, denim jacket, white wings)
  - `visual-bible/characters/char-013/reference-card.png` (Eli Foss — burgundy cardigan, moustache)
  - `visual-bible/characters/char-014/reference-card.png` (Ally Hu — teal jacket, coral blouse)
- Art output, unlettered: `chapters/ch006/clean-art/page-004.png`
- Finished page, after lettering: `chapters/ch006/finished-pages/page-004.png`

## Page layout
Portrait 2:3 comic page with warm flashback margins. Three panels, with the exact sizes in `visual-bible/seating/ch006-dinner-panels.json`: Panel 1 top left, Panel 2 top right, Panel 3 a splash that bleeds off the left, right and bottom edges.

## Panel directives
- Panel 1 (top left, 47% width, 36% height): Close three-shot across the corner of the table. Ana (`char-002`) is at the left, waist up and largest, leaning in with one open hand, completely absorbed in what she is saying. Aaron (`char-001`, glasses) is in the middle, chin on his fist and soup spoon forgotten halfway to his mouth, gazing at Ana's face. Ally (`char-014`) is at the right, nudging the one slim paperback they share toward Aaron and noticing that Aaron isn't reading it, amused. All three faces are in the lower 60% of the panel. Plain warm wash behind them.
- Panel 2 (top right, 40% width, 36% height): Ana alone, chest up, short and adorable and about to do something enormous. She has thrown her shoulders back and filled her cheeks with a huge theatrical breath, eyes shining, the open paperback lifted in both hands like a conductor's score. Her loose hair has just begun to lift, and the first cold blue light touches one edge of her face. Plain dark warm wash behind her.
- Panel 3 (bottom splash, full bleed, 58% height): The awe of the whole chapter. Ana stands at the head of the table just left of center, seen from the knees up and about 40% of the panel's height, one arm flung up and the paperback open in the other hand, booming in her best voice of God. Behind and above her the room is gone: a vast whirlwind of indigo and gold cloud spirals out from her, with the Pleiades as a tight cluster of bright stars and Orion clearly recognizable in fine gold lines, and silver lightning forking toward the edges. Along the bottom edge are the near end of the table, candle flames streaming sideways, and Eli's head and Pirindiel's blond head and white wings from behind, in shadow, looking up at her. No walls, no door, no stairs and no zodiac wheel or other symbols.

## Staging (overrides any conflicting placement in this brief)
- The people are the subject of every panel. Page 2 has already shown the room, so this page never shows it again.
- Panel 1 looks northwest from the south side: Ana on the left at the head of the table, then Aaron, then Ally. Leave Eli, Zoe and Pirindiel out of it.
- Panel 3 looks west along the table at Ana. Pirindiel's seat is on the left and Eli's is beside it, both on the south side.
- For the scale and power of the storm, look at `chapters/ch006/archive/pre-3d-finished/page-004.png`. Ana was too small there, so make her much bigger, and leave out its zodiac wheel and its lettering.
- Aaron and Ally share one paperback. Every book is a slim paperback with a blank cover. On the table there are soup bowls and mugs, and no plates or pasta.
- Seats: follow `visual-bible/seating/ch006-dinner.md`. Don't paint from the older 3D views of this page, which were made for a different layout.
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top-left), caption: `You didn’t always become interested in what Ana was talking about, but it was hard not to become interested in Ana.`
- Panel 1, 2 (top-right), Ana, speech balloon: `The Book of Job. Totally unique among Biblical manuscripts. This thing is old. And Job is…it’s self-aware. If God is good and all-powerful, how come there’s so much evil in the world? Job is the book where someone actually asks God directly.`
- Panel 2, 1 (top-left), Ana, speech balloon: `But it’s also the greatest disappointment in the history of literature. Job demands an answer, and God appears in the whirlwind, and God just says…well, open your books.`
- Panel 3, 1 (top-left), Ana, speech balloon: `“Then the Lord answered Job out of the whirlwind, and said: ‘Where wast thou when I laid the foundations of the earth? … when the morning stars sang together, and all the sons of God shouted for joy?’”`
- Panel 3, 2 (right), Ana, speech balloon: `“Canst thou bind the sweet influences of Pleiades, or loose the bands of Orion? Canst thou send lightnings, that they may go and say unto thee, Here we are?”`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper, warm golden-amber flashback margins. Portrait 2:3 comic page, character-first framing, a warm dinner table opening into cosmic awe. Panel 1 (top left, 47% width, 36% height): Close three-shot across the corner of the table. Ana (`char-002`) is at the left, waist up and largest, leaning in with one open hand, completely absorbed in what she is saying. Aaron (`char-001`, glasses) is in the middle, chin on his fist and soup spoon forgotten halfway to his mouth, gazing at Ana's face. Ally (`char-014`) is at the right, nudging the one slim paperback they share toward Aaron and noticing that Aaron isn't reading it, amused. All three faces are in the lower 60% of the panel. Plain warm wash behind them. Panel 2 (top right, 40% width, 36% height): Ana alone, chest up, short and adorable and about to do something enormous. She has thrown her shoulders back and filled her cheeks with a huge theatrical breath, eyes shining, the open paperback lifted in both hands like a conductor's score. Her loose hair has just begun to lift, and the first cold blue light touches one edge of her face. Plain dark warm wash behind her. Panel 3 (bottom splash, full bleed, 58% height): The awe of the whole chapter. Ana stands at the head of the table just left of center, seen from the knees up and about 40% of the panel's height, one arm flung up and the paperback open in the other hand, booming in her best voice of God. Behind and above her the room is gone: a vast whirlwind of indigo and gold cloud spirals out from her, with the Pleiades as a tight cluster of bright stars and Orion clearly recognizable in fine gold lines, and silver lightning forking toward the edges. Along the bottom edge are the near end of the table, candle flames streaming sideways, and Eli's head and Pirindiel's blond head and white wings from behind, in shadow, looking up at her. No walls, no door, no stairs and no zodiac wheel or other symbols. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 38%, full width. Panel 2: the top 30%, full width. Panel 3: the upper left, about 42% wide and 25% high, over plain dark cloud; and the right side from 45% to 68% of the way down, about 34% wide, over plain cloud with no stars or lightning. Output: `chapters/ch006/clean-art/page-004.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: Aaron is looking at Ana, not at the book, in Panel 1.
- Art: Ana is easy to read against the storm in Panel 3, and is still clearly a small person.
- Art: Orion and the Pleiades are recognizable.
- Lettering: every listed word is present and correctly spelled in reading order.
