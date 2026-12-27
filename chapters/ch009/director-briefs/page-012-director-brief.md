# Director Brief — ch009, Page 012

## Page purpose
Clara fights with holy Latin, and Dylan answers from a beginner's textbook.

## Source trace
- `source/chapters/ch014.txt:L107-L114`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - `visual-bible/characters/char-018/reference-card.png` (Dylan Alvarez)
  - Clara Lowell has no card. About sixty, upright and elegant, steel-gray hair in a tight chignon, pearl earrings. The same long gray hooded robe as the others. Straight pale staff of white oak.
- Clothes: Dylan: exactly the rust-colored robe and blue shirt on his reference card.
- Art output, unlettered: `chapters/ch009/clean-art/page-012.png`
- Finished page, after lettering: `chapters/ch009/finished-pages/page-012.png`

## Page layout
Portrait 2:3 comic page, left-hand side. 4 panels, with the exact sizes in `visual-bible/seating/ch009-panels.json`.

## Panel directives
- Panel 1 (top, full width, 31% of the page height): Clara, at the left, white-hot with fury, hair streaming loose, and Dylan, at the right, dancing, cross staffs in a burst of gold sparks. Their faces are inches apart. She means every word. He is trying not to laugh.
- Panel 2 (middle left, 44% of the page width, 29% of its height): Clara, chest up, eyes blazing, understands that she is being made fun of.
- Panel 3 (middle right, 44% of the page width, 29% of its height): Dylan, chest up, charges straight at us with the crooked staff over his head, bellowing it like a battle cry.
- Panel 4 (bottom, full width, 31% of the page height): Dylan, in the left foreground, rolls low out of the way with his robe swirling, looking back over his shoulder with a grin. Behind him the huge brass pendulum, still following him, swings through the place where he was. Clara, a small gray figure at the right with her staff braced, sees it a moment too late.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel. The whole hall is shown once, on page 5.
- **Fixed map:** the camera stays to the south, looking north, so west is on the left. Ronald stands at the north, far side. Daniel stands at the south, near side. Mark is at the west, on the left. Clara is at the east, on the right. Carolyn is in the center, over Kansas. These are the marks for the ritual, from page 6 panel 4 to page 8 panel 6. Before and after that, people move about as each panel says.
- Where all five are visible (page 6 panel 4 and page 7 panel 5), set the camera a little southwest of center, looking northeast, so that Daniel is near right, clear of Carolyn, and Ronald is far left.
- The trap door is a plain wooden rectangle in the floor where Wyoming is, left of center and toward the far side. The exit is on the right.
- Each archmage keeps the same staff throughout. Mark's is mesquite, even at the end, where the novel slips and calls it cottonwood.
- The four deaths are shown through silhouette, falling staffs and faces. No blood and no wounds.
- In this fight Clara is on the left and Dylan on the right in Panel 1, because she speaks first. The last panel stops before the pendulum hits.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top-left), Clara Lowell, speech balloon: `Imperet illi Deus, deprecamur! Defende nos in proelio!`
- Panel 1, 2 (top-right, below), Dylan, speech balloon: `Caecilius est in horto! Servus est in atrio!`
- Panel 2, 1 (top), Clara Lowell, speech balloon: `Veni in auxilium hominum! Fugite partes adversae!`
- Panel 3, 1 (top), Dylan, speech balloon: `Cerberus est canis! Canis est in culina!`
- Panel 4, 1 (top-left), caption: `The pendulum was still tracking his movement.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, a wizard duel played half as opera and half as vaudeville. The same people in every panel. Clara Lowell: About sixty, upright and elegant, steel-gray hair in a tight chignon, pearl earrings. The same long gray hooded robe as the others. Straight pale staff of white oak. Clothes and hair, identical in every panel unless a panel says otherwise. Dylan: exactly the rust-colored robe and blue shirt on his reference card. Places, unless a panel says otherwise. Each place is one and the same room or location in every panel and on every page. Panels 1, 2, 3, 4: Banquet hall of an old mansion outside Agloe. Bare hardwood floor, tall windows, candles, a chalk map of the United States and a pendulum. Panel 1 (top, full width, 31% of the page height): Clara, at the left, white-hot with fury, hair streaming loose, and Dylan, at the right, dancing, cross staffs in a burst of gold sparks. Their faces are inches apart. She means every word. He is trying not to laugh. Panel 2 (middle left, 44% of the page width, 29% of its height): Clara, chest up, eyes blazing, understands that she is being made fun of. Panel 3 (middle right, 44% of the page width, 29% of its height): Dylan, chest up, charges straight at us with the crooked staff over his head, bellowing it like a battle cry. Panel 4 (bottom, full width, 31% of the page height): Dylan, in the left foreground, rolls low out of the way with his robe swirling, looking back over his shoulder with a grin. Behind him the huge brass pendulum, still following him, swings through the place where he was. Clara, a small gray figure at the right with her staff braced, sees it a moment too late. Every scene in the hall is in one and the same room, as in Panel 1 of page 5: dark wide floorboards, walls of old cream plaster above waist-high dark wood paneling, heavy dark timber roof beams, and tall arched windows. It is never a stone church, cellar or dungeon, and never has a stone or tiled floor. The pendulum is always a smooth round brass ball with a small point underneath, hanging from a rope. The trap door is a flat wooden rectangle set flush in the floorboards, inside the chalk map, where Wyoming is. The chalk map has only outlines, with no letters or names. Any cracks in the sky are a fine glowing web, never lightning. No blood and no wounds. In this fight Clara is on the left and Dylan on the right in Panel 1, because she speaks first. The last panel stops before the pendulum hits. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 38%, full width, over dark wall. Panel 2: the top 40%, full width, over dark wall. Panel 3: the top 40%, full width, over dark wall. Panel 4: the top 26%, full width, over dark ceiling. Output: `chapters/ch009/clean-art/page-012.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: Each archmage matches the description under Reference lock, with the right staff.
- Art: There's no blood.
- Lettering: every listed word is present and correctly spelled, in reading order.
