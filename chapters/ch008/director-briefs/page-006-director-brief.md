# Director Brief — ch008, Page 006

## Page purpose
Aaron recites beginner's Aramaic with total conviction, and Bill hands over the laptop to save his pride.

## Source trace
- `source/chapters/ch013.txt:L52-L54`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - `visual-bible/characters/char-001/reference-card.png` (Aaron: NO glasses from May 11, 2017 onward, clean-shaven, gray-blue hoodie)
  - `visual-bible/characters/char-010/reference-card.png` (Bill Dodd: plaid shirt over a plain teal T-shirt)
- Clothes: Aaron: open gray-blue zip hoodie, plain gray T-shirt, blue jeans, canvas shoes, messy dark brown hair, NO glasses.
- Clothes: Bill: red plaid shirt over a plain teal T-shirt, boxer shorts, socks.
- Art output, unlettered: `chapters/ch008/clean-art/page-006.png`
- Finished page, after lettering: `chapters/ch008/finished-pages/page-006.png`

## Page layout
Portrait 2:3 comic page, left-hand side. 5 panels, with the exact sizes in `visual-bible/seating/ch008-panels.json`.

## Panel directives
- Panel 1 (top left, 44% of the page width, 32% of its height): Aaron, chest up, declaims to the heavens with one arm outstretched, eyes shining with ancient wisdom.
- Panel 2 (top right, 44% of the page width, 32% of its height): Bill, chest up, listens with enormous concentration, chin in his hand, nodding very slightly. A single bead of sweat has started down his temple.
- Panel 3 (middle left, 44% of the page width, 25% of its height): Even closer on Aaron: only the eyes and brows, burning with sincerity.
- Panel 4 (middle right, 44% of the page width, 25% of its height): Even closer on Bill: only the eyes, darting sideways, trapped. Several beads of sweat.
- Panel 5 (bottom, full width, 32% of the page height): Bill, at the right, presses a sleek dark gray laptop into Aaron's half-open backpack but hasn't let go of it. He leans in until their foreheads almost touch, deadly serious. Aaron, at the left, clutches the bag to his chest, nodding fast, already leaning toward the door.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel. Show each room once, then keep backgrounds simple.
- **Aaron has no glasses in the present.** The Name in ch007 healed his eyes. Only the two flashbacks, page 5 panel 4 and page 10 panel 2, show glasses.
- The cracks in the sky are a fine glowing web, never lightning.
- Computers and books are blank, without logos or writing.
- Bill's laptop is dark gray, to tell it apart from Sarah, which is silver. Its lid is blank.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top), Aaron, speech balloon: `<The dog is in the house. The dog is big and brown.>`
- Panel 2, 1 (top-left), Aaron, balloon with its tail leaving the panel: `<Simeon is going to the synagogue.>`
- Panel 3, 1 (bottom), Aaron, speech balloon: `<The dog is not going to the synagogue.>`
- Panel 4, 1 (top), caption: `He could accept it, or admit that he did not know everything.`
- Panel 5, 1 (top-left), Bill, speech balloon: `Rabbi Tzion was a very wise man.`
- Panel 5, 2 (top-right, below), Bill, speech balloon: `If anything happens to that, I will hunt you down and kill you.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, a silent duel of faces, like a western. Clothes and hair, identical in every panel unless a panel says otherwise. Aaron: open gray-blue zip hoodie, plain gray T-shirt, blue jeans, canvas shoes, messy dark brown hair, NO glasses. Bill: red plaid shirt over a plain teal T-shirt, boxer shorts, socks. Panel 1 (top left, 44% of the page width, 32% of its height): Aaron, chest up, declaims to the heavens with one arm outstretched, eyes shining with ancient wisdom. Panel 2 (top right, 44% of the page width, 32% of its height): Bill, chest up, listens with enormous concentration, chin in his hand, nodding very slightly. A single bead of sweat has started down his temple. Panel 3 (middle left, 44% of the page width, 25% of its height): Even closer on Aaron: only the eyes and brows, burning with sincerity. Panel 4 (middle right, 44% of the page width, 25% of its height): Even closer on Bill: only the eyes, darting sideways, trapped. Several beads of sweat. Panel 5 (bottom, full width, 32% of the page height): Bill, at the right, presses a sleek dark gray laptop into Aaron's half-open backpack but hasn't let go of it. He leans in until their foreheads almost touch, deadly serious. Aaron, at the left, clutches the bag to his chest, nodding fast, already leaning toward the door. Aaron never wears glasses, unless a panel says so. Cracks in the sky are a fine glowing web, never lightning. Computers, books and cards are blank. Bill's laptop is dark gray, to tell it apart from Sarah, which is silver. Its lid is blank. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 32%, full width, over plain wall. Panel 2: the top 32%, full width, over plain wall. Panel 3: the bottom 30%, full width, over shadow. Panel 4: the top 34%, full width, over shadow. Panel 5: the top 40%, full width, over plain wall. Output: `chapters/ch008/clean-art/page-006.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: Aaron has no glasses, except in the two flashbacks named under Staging.
- Lettering: every listed word is present and correctly spelled, in reading order.
