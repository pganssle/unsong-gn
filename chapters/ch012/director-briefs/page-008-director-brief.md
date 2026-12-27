# Director Brief — ch012, Page 008

## Page purpose
It really is Sarah, and there's nobody there.

## Source trace
- `source/chapters/ch018.txt:L24-L28`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - `visual-bible/characters/char-002/reference-card.png` (Ana: short, pale blonde bun, cream cardigan, plum top)
- Clothes: Ana: plain pale gray T-shirt with a blank front, cream cable-knit cardigan, blue jeans, ankle boots, pale blonde hair in a loose bun.
- Art output, unlettered: `chapters/ch012/clean-art/page-008.png`
- Finished page, after lettering: `chapters/ch012/finished-pages/page-008.png`

## Page layout
Portrait 2:3 comic page, left-hand side. 5 panels, with the exact sizes in `visual-bible/seating/ch012-panels.json`.

## Panel directives
- Panel 1 (top, full width, 31% of the page height): Ana, at the left, chest up, crouches with her eyes at desk level, nose almost touching the silver laptop at the right, as if it might bite. The scratches on its lid catch the lamplight.
- Panel 2 (middle left, 28% of the page width, 27% of its height): Upside down: Ana's face, hair hanging, looks under the bed. There's nothing there but dust and one lost sock.
- Panel 3 (middle center, 28% of the page width, 27% of its height): Ana, chest up, back flat to the wall, peers sideways through the curtain at an empty parking lot.
- Panel 4 (middle right, 28% of the page width, 27% of its height): Ana's eye and four fingers in the crack of the hotel room door. The corridor is empty.
- Panel 5 (bottom, full width, 32% of the page height): Ana, center, chest up, seen over the top of the laptop as she lifts the lid with shaking hands. White light from the screen floods up over her face. She winces, expecting the worst.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel. Show the hotel room once, on page 7.
- From page 5 on, Ana wears an old pale gray T-shirt under her cream cardigan, with jeans. The front of the T-shirt is blank in the art. The motto is added afterwards, once.
- The silver laptop, Sarah, has a pattern of scratches on its lid. The word AARON on its side is added afterwards, so paint the side blank.
- When Ana is invisible, paint her as a faint, see-through pencil and watercolor outline, so that the reader can follow her while everyone else looks straight through her.
- In the hotel room the desk is on the right and the beds are on the left.
- We never see the screen. The word on the laptop's side is added afterwards.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top), caption: `The same pattern of scratches on the cover. It even had AARON scrawled in black pen on the side.`
- Panel 1, 2 (written on the laptop's side), sfx: `AARON`
- Panel 5, 1 (top), caption: `She hadn’t even known she was going to this hotel before she stumbled across it.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, a one-woman ghost story, all lamplight and long shadows. Clothes and hair, identical in every panel unless a panel says otherwise. Ana: plain pale gray T-shirt with a blank front, cream cable-knit cardigan, blue jeans, ankle boots, pale blonde hair in a loose bun. Places, unless a panel says otherwise. Each place is one and the same room or location in every panel and on every page. Panels 1, 2, 3, 4, 5: A cheap hotel room on the second floor, Pleasanton: two beds, a desk by the window, one lamp. Panel 1 (top, full width, 31% of the page height): Ana, at the left, chest up, crouches with her eyes at desk level, nose almost touching the silver laptop at the right, as if it might bite. The scratches on its lid catch the lamplight. Panel 2 (middle left, 28% of the page width, 27% of its height): Upside down: Ana's face, hair hanging, looks under the bed. There's nothing there but dust and one lost sock. Panel 3 (middle center, 28% of the page width, 27% of its height): Ana, chest up, back flat to the wall, peers sideways through the curtain at an empty parking lot. Panel 4 (middle right, 28% of the page width, 27% of its height): Ana's eye and four fingers in the crack of the hotel room door. The corridor is empty. Panel 5 (bottom, full width, 32% of the page height): Ana, center, chest up, seen over the top of the laptop as she lifts the lid with shaking hands. White light from the screen floods up over her face. She winces, expecting the worst. Signs, screens, clothes and boxes have no writing or logos. We never see the screen. The word on the laptop's side is added afterwards. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 34%, full width, over plain wall. Panel 2: the bottom 22%, full width, over shadow. Panel 3: the top 22%, full width, over curtain. Panel 4: the top 22%, full width, over door. Panel 5: the top 34%, full width, over dark wall. Output: `chapters/ch012/clean-art/page-008.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: Shop signs, the T-shirt and the laptop are blank.
- Lettering: every listed word is present and correctly spelled, in reading order.
