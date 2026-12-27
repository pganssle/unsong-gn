# Director Brief — ch012, Page 005

## Page purpose
Ana pops out for milk, and comes back to a war.

## Source trace
- `source/chapters/ch018.txt:L3-L9`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - `visual-bible/characters/char-002/reference-card.png` (Ana: short, pale blonde bun, cream cardigan, plum top)
- Clothes: Ana: plain pale gray T-shirt with a blank front, cream cable-knit cardigan, blue jeans, ankle boots, pale blonde hair in a loose bun.
- Art output, unlettered: `chapters/ch012/clean-art/page-005.png`
- Finished page, after lettering: `chapters/ch012/finished-pages/page-005.png`

## Page layout
Portrait 2:3 comic page, right-hand side. 5 panels, with the exact sizes in `visual-bible/seating/ch012-panels.json`.

## Panel directives
- Panel 1 (top left, 35% of the page width, 34% of its height): Ana, chest up, hair barely in its bun, one eye open, upends an empty milk carton over a bowl of cereal. One drop falls. Morning light in the kitchen.
- Panel 2 (top right, 52% of the page width, 34% of its height): In a bright convenience store, Ana, waist up, in her T-shirt and cardigan, milk under one arm, faces a glass case of glazed donuts. It's a moral struggle, and she's losing.
- Panel 3 (middle left, 44% of the page width, 22% of its height): Outside in the sun. Ana, chest up, donut in her mouth, shopping bag on her arm, stops walking. Something at the far end of the street has caught her eye.
- Panel 4 (middle right, 44% of the page width, 22% of its height): Extreme close-up of her pale blue eyes, wide. Three tiny black vans are reflected in them, and a spreading stain of darkness.
- Panel 5 (bottom, full bleed to the page edges, 38% of the page height): Ana runs toward us for her life, large, left of center, bag of groceries flapping, donut gone, cardigan streaming, tears starting. Behind her, far down the sunny street, a dome of solid black covers half the block with flashes inside it.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel. Show the hotel room once, on page 7.
- From page 5 on, Ana wears an old pale gray T-shirt under her cream cardigan, with jeans. The front of the T-shirt is blank in the art. The motto is added afterwards, once.
- The silver laptop, Sarah, has a pattern of scratches on its lid. The word AARON on its side is added afterwards, so paint the side blank.
- When Ana is invisible, paint her as a faint, see-through pencil and watercolor outline, so that the reader can follow her while everyone else looks straight through her.
- In the hotel room the desk is on the right and the beds are on the left.
- The T-shirt motto is printed only in Panel 2, afterwards.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top), caption: `Time and chance happeneth to us all. It so happened that Ana woke up hungry, and found herself out of milk.`
- Panel 2, 1 (top), caption: `Seven represents the world. Eleven represents excess. Added together they make eighteen, the value of the Hebrew word “chai”, meaning life. Therefore, 7-11 represents an excess of worldly life-sustaining goods – in other words, too much food.`
- Panel 2, 2 (bottom), caption: `In keeping with the secret laws of God, Ana caved in and bought a box of donuts.`
- Panel 2, 3 (printed on her T-shirt), sfx: `WHO WATCHES THE WATCHMAKER?`
- Panel 4, 1 (bottom), sfx: `BANG! BANG!`
- Panel 5, 1 (top-right), caption: `Only total idiots engaged in magical duels against an armed opponent.`
- Panel 5, 2 (right, below), caption: `So she ran. I don’t know why she didn’t drop the milk.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, sleepy sunshine and donuts, then the light goes out. Clothes and hair, identical in every panel unless a panel says otherwise. Ana: plain pale gray T-shirt with a blank front, cream cable-knit cardigan, blue jeans, ankle boots, pale blonde hair in a loose bun. Places, unless a panel says otherwise. Each place is one and the same room or location in every panel and on every page. Panel 1: Kitchen end of the dining room at Ithaca. Panels 2, 3, 4, 5: Convenience store and street corner near Ithaca. Panel 1 (top left, 35% of the page width, 34% of its height): Ana, chest up, hair barely in its bun, one eye open, upends an empty milk carton over a bowl of cereal. One drop falls. Morning light in the kitchen. Panel 2 (top right, 52% of the page width, 34% of its height): In a bright convenience store, Ana, waist up, in her T-shirt and cardigan, milk under one arm, faces a glass case of glazed donuts. It's a moral struggle, and she's losing. Panel 3 (middle left, 44% of the page width, 22% of its height): Outside in the sun. Ana, chest up, donut in her mouth, shopping bag on her arm, stops walking. Something at the far end of the street has caught her eye. Panel 4 (middle right, 44% of the page width, 22% of its height): Extreme close-up of her pale blue eyes, wide. Three tiny black vans are reflected in them, and a spreading stain of darkness. Panel 5 (bottom, full bleed to the page edges, 38% of the page height): Ana runs toward us for her life, large, left of center, bag of groceries flapping, donut gone, cardigan streaming, tears starting. Behind her, far down the sunny street, a dome of solid black covers half the block with flashes inside it. Signs, screens, clothes and boxes have no writing or logos. The T-shirt motto is printed only in Panel 2, afterwards. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 32%, full width, over plain kitchen wall. Panel 2: the top 38%, full width, over plain shop wall. Panel 3: the top 24%, full width, over blue sky. Panel 4: the bottom 26%, full width, over shadow. Panel 5: the right 38%, top half, over blue sky. Output: `chapters/ch012/clean-art/page-005.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: Shop signs, the T-shirt and the laptop are blank.
- Lettering: every listed word is present and correctly spelled, in reading order.
