# Director Brief — ch009, Page 014

## Page purpose
Dylan's secret: he makes himself the protagonist, and the protagonist never dies.

## Source trace
- `source/chapters/ch014.txt:L154-L171`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - `visual-bible/characters/char-018/reference-card.png` (Dylan Alvarez)
  - Mark McCarthy has no card. About thirty, thin, sandy hair, tired kind eyes, short beard. Gray hooded robe. Dark, twisted mesquite staff.
- Clothes: Dylan: exactly the rust-colored robe and blue shirt on his reference card.
- Art output, unlettered: `chapters/ch009/clean-art/page-014.png`
- Finished page, after lettering: `chapters/ch009/finished-pages/page-014.png`

## Page layout
Portrait 2:3 comic page, left-hand side. 4 panels, with the exact sizes in `visual-bible/seating/ch009-panels.json`.

## Panel directives
- Panel 1 (top left, 44% of the page width, 29% of its height): A younger Dylan in a torn gray apprentice robe, chest up, is thrown out through tall oak doors by two robed officials. He is already smiling.
- Panel 2 (top right, 44% of the page width, 29% of its height): A charismatic healer in a colorful tent, chest up, holds a bubbling blue flask up to a crowd whose faces shine with belief.
- Panel 3 (middle, full bleed to the page edges, 40% of the page height): Dylan as he sees himself, painted like the greatest movie poster ever made: gigantic, low angle, robe and curls streaming in the wind, crooked staff raised against a blazing orange sun. Bullets curve politely around him. In the crowd at his feet every face, friend and enemy, looks up at him.
- Panel 4 (bottom, full width, 22% of the page height): Back in the hall. Mark, very close, at the left, candlelight on one side of his face. He has understood the rule, and where that leaves him.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel. The whole hall is shown once, on page 3.
- **Fixed map:** the camera stays to the south, looking north, so west is on the left. Ronald stands at the north, far side. Daniel stands at the south, near side. Mark is at the west, on the left. Clara is at the east, on the right. Carolyn is in the center, over Kansas. These are the marks for the ritual, from page 4 panel 4 to page 6 panel 6. Before and after that, people move about as each panel says.
- Where all five are visible (page 4 panel 4 and page 5 panel 5), set the camera a little southwest of center, looking northeast, so that Daniel is near right, clear of Carolyn, and Ronald is far left.
- The trap door is a plain wooden rectangle in the floor where Wyoming is, left of center and toward the far side. The exit is on the right.
- Each archmage keeps the same staff throughout. Mark's is mesquite, even at the end, where the novel slips and calls it cottonwood.
- The four deaths are shown through silhouette, falling staffs and faces. No blood and no wounds.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top), caption: `All the others expelled from the Board had begged to be let back in. Dylan declared war. And Reality had eaten it up.`
- Panel 2, 1 (top), caption: `Ambience was only a subset of a stronger power. The power of narrative.`
- Panel 3, 1 (top-left), caption: `He always tried to be the protagonist of whatever story he was in.`
- Panel 3, 2 (bottom), caption: `And the protagonist never dies.`
- Panel 4, 1 (right), caption: `The protagonist’s old college buddy who has sold out to the establishment has no such protection.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, swaggering and mythic, like a painted movie poster. The same people in every panel. Mark McCarthy: About thirty, thin, sandy hair, tired kind eyes, short beard. Gray hooded robe. Dark, twisted mesquite staff. Clothes and hair, identical in every panel unless a panel says otherwise. Dylan: exactly the rust-colored robe and blue shirt on his reference card. Panel 1 (top left, 44% of the page width, 29% of its height): A younger Dylan in a torn gray apprentice robe, chest up, is thrown out through tall oak doors by two robed officials. He is already smiling. Panel 2 (top right, 44% of the page width, 29% of its height): A charismatic healer in a colorful tent, chest up, holds a bubbling blue flask up to a crowd whose faces shine with belief. Panel 3 (middle, full bleed to the page edges, 40% of the page height): Dylan as he sees himself, painted like the greatest movie poster ever made: gigantic, low angle, robe and curls streaming in the wind, crooked staff raised against a blazing orange sun. Bullets curve politely around him. In the crowd at his feet every face, friend and enemy, looks up at him. Panel 4 (bottom, full width, 22% of the page height): Back in the hall. Mark, very close, at the left, candlelight on one side of his face. He has understood the rule, and where that leaves him. The chalk map has only outlines, with no letters or names. Any cracks in the sky are a fine glowing web, never lightning. No blood and no wounds. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 36%, full width, over stone wall. Panel 2: the top 40%, full width, over tent cloth. Panel 3: the left 34%, top 40%, over orange sky; and the bottom 12%, full width. Panel 4: the right 50%, full height, over darkness. Output: `chapters/ch009/clean-art/page-014.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: Each archmage matches the description under Reference lock, with the right staff.
- Art: There's no blood.
- Lettering: every listed word is present and correctly spelled, in reading order.
