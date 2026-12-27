# Director Brief — ch006, Page 017

## Page purpose
Pay off the entire two-chapter flashback with tender stillness followed by the first telepathic transmission in history: [Ruth and Bowhead].

## Source trace
- `source/chapters/ch010.txt` (The first telepathic message)

## Reference lock
- Style guide: `visual-bible/style.md`
- Style benchmark: `visual-bible/style-bakeoff/hybrid-blacksad-monstress-v2/scene-3-apollo8-omens.png` (painting style only; ignore its captions, balloons and sound effects)
- Character references:
  - `visual-bible/characters/char-001/reference-card.png` (Aaron — glasses, clean-shaven)
  - `visual-bible/characters/char-002/reference-card.png` (Ana — short, pale blonde bun, cream cardigan)
- Art output, unlettered: `chapters/ch006/clean-art/page-017.png`
- Finished page, after lettering: `chapters/ch006/finished-pages/page-017.png`

## Page layout
Portrait 2:3 comic page with warm flashback margins. 3 panels, with the exact sizes in `visual-bible/seating/ch006-dinner-panels.json`. Two luminous close panels that lean closer and closer, then a full-bleed panel where the tenderness collapses into comedy under the whole evening sky.

## Panel directives
- Panel 1 (top, full width, 27% height): Very close two-shot at dusk, face to face, warm candlelight from below and deep blue behind. Aaron (`char-001`, glasses), left of center, hardly breathing, hope written all over the face, candle flames reflected in the glasses. Ana (`char-002`), right of center, looks back with her head slightly tilted, curious, listening for something inside her own head.
- Panel 2 (middle, full width, 30% height): The same two, a little wider, chest up. Aaron, at the left, has the smallest, most innocent smile in the world. Ana, at the right, has just received it: eyes huge, mouth falling open, one hand flying to her temple, wonder and horror arriving at the same moment. Fine threads of gold light drift between their foreheads. A clear dark space hangs between and above them.
- Panel 3 (bottom, full bleed, 37% height): Low camera from the grass, both seen from the knees up. Aaron, left of center, rocks back on both heels, delighted and shameless, arms spread like a showman. Ana, right of center, is bent sideways with both hands clamped over her ears, howling, furious, and helplessly starting to laugh. Behind them is the vast violet and gold evening sky with its fine web of glowing cracks. Two candles burn low in the foreground, and the dark house roof is only a small shape at one edge.

## Staging (overrides any conflicting placement in this brief)
- The people are the subject of every panel.
- Yard: follow `visual-bible/seating/ch006-back-yard.md`. Aaron is always on the left and Ana on the right, standing face to face in the square of candles.
- Match the light, sky and clothes on the current `chapters/ch006/clean-art/page-016.png`, which comes just before this. Use it for continuity only, not for style.
- There are four candles in the yard. Never show more than the two nearest ones here. No candles on steps, and no sand letters.
- The house wall doesn't fill any background. Panels 1 and 2 are plain dusk blue with a little glow.
- Don't paint any frame or thought bubbles for the telepathy. They're added afterwards.
- Don't paint from the older 3D views of this page, which were made for a different layout.
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (left), caption: `We stared into each other’s eyes for a moment after that. Looking back, I think I secretly hoped that it would fill her with love for me. What she hoped, if anything, I don’t know.`
- Panel 1, 2 (right), Ana, speech balloon: `Wait. Think something at me.`
- Panel 2, 1 (top-center), Aaron, telepathy frame: `[Ruth and Bowhead]`
- Panel 2, 2 (bottom-center), Ana, speech balloon: `Holy euphemism the first thing ever in history communicated telepathically and it’s one of your stupid Biblical whale puns, that wasn’t even a good one, I am so done with this.`
- Panel 3, 1 (top-left), Aaron, telepathy frame: `[Shamu Yisrael, HaShem elokeinu…]`
- Panel 3, 2 (right), Ana, speech balloon: `Aaaagh, stop, why did I give you the ability to communicate with me telepathically? Why? WHY? What’s that thing Erica always says? Oh, right. This was the biggest mistake of my life and I hope I die.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper, warm golden-amber flashback margins. Portrait 2:3 comic page, character-first framing, breathless tenderness, then the worst pun in history. Panel 1 (top, full width, 27% height): Very close two-shot at dusk, face to face, warm candlelight from below and deep blue behind. Aaron (`char-001`, glasses), left of center, hardly breathing, hope written all over the face, candle flames reflected in the glasses. Ana (`char-002`), right of center, looks back with her head slightly tilted, curious, listening for something inside her own head. Panel 2 (middle, full width, 30% height): The same two, a little wider, chest up. Aaron, at the left, has the smallest, most innocent smile in the world. Ana, at the right, has just received it: eyes huge, mouth falling open, one hand flying to her temple, wonder and horror arriving at the same moment. Fine threads of gold light drift between their foreheads. A clear dark space hangs between and above them. Panel 3 (bottom, full bleed, 37% height): Low camera from the grass, both seen from the knees up. Aaron, left of center, rocks back on both heels, delighted and shameless, arms spread like a showman. Ana, right of center, is bent sideways with both hands clamped over her ears, howling, furious, and helplessly starting to laugh. Behind them is the vast violet and gold evening sky with its fine web of glowing cracks. Two candles burn low in the foreground, and the dark house roof is only a small shape at one edge. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the left 26%, full height; and the right edge, about 20% wide and 30% high, level with Ana's forehead. Panel 2: the top center, about 30% wide and 28% high; and the center from 40% to 95% of the way down, about 30% wide, between the two bodies. Panel 3: the top left, about 28% wide and 24% high, over plain sky; and the right edge, about 34% wide and 36% high, above Ana's head. Output: `chapters/ch006/clean-art/page-017.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: Ana's expressions in the three panels are clearly different.
- Art: No telepathy frame, bubble or dots have been painted.
- Lettering: every listed word is present and correctly spelled in reading order.
