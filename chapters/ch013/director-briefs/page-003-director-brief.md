# Director Brief — ch013, Page 003

## Page purpose
What the news really is.

## Source trace
- `source/chapters/ch020.txt:L7-L19`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - `visual-bible/characters/char-001/reference-card.png` (Aaron: NO glasses from May 11, 2017 onward, clean-shaven, gray-blue hoodie)
  - `visual-bible/characters/char-002/reference-card.png` (Ana: short, pale blonde bun, cream cardigan, plum top)

- Art output, unlettered: `chapters/ch013/clean-art/page-003.png`
- Finished page, after lettering: `chapters/ch013/finished-pages/page-003.png`

## Page layout
Portrait 2:3 comic page, right-hand side. 4 panels, with the exact sizes in `visual-bible/seating/ch013-panels.json`.

## Panel directives
- Panel 1 (top, full width, 27% of the page height): Dawn over San Jose. A paperboy on a bicycle, large, waist up, flings a rolled newspaper toward us as he passes. Behind him, along the street, people in dressing gowns have just opened theirs. Every single one of them looks as if they have been slapped.
- Panel 2 (middle, full bleed to the page edges, 38% of the page height): The making of the first man. Two vast hands of light, coming down from above, press together a human figure out of dust. The dust streams in from the four corners of the panel, a different color from each: white, red, black and green. Adam, center, large, waist up, is still clay to the chest, but his face is already alive, and he has just opened his eyes.
- Panel 3 (bottom left, 44% of the page width, 25% of its height): Aaron, chest up, in glasses, on the common room sofa, leans in with the face of a man about to be hit with a cushion.
- Panel 4 (bottom right, 44% of the page width, 25% of its height): Ana, chest up, stares at him with no expression at all. She's already reaching for the cushion.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel.
- Erica wears a plain dark T-shirt with no print. She puts on her leather jacket and a black backpack on page 6 and keeps them to the end.
- Pirindiel's halo is a thin, tired gold ring that flickers. It brightens only when he drinks the holy water. His wings are white and a little ragged.
- In Pirindiel's room, Erica is on the left and Pirindiel on the right.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top-left), caption: `The overt meaning of “news” is “new things”.`
- Panel 1, 2 (top-right), caption: `The kabbalistic meaning of “news” is “the record of how the world undoes human ambitions”.`
- Panel 2, 1 (top-left), caption: `This we derive by notarikon, interpreting “news” as the four cardinal points: north, east, west, and south.`
- Panel 2, 2 (bottom-right), caption: `When God took dust from the four corners of the world to make the first man, He named him after those four corners in Greek: arktos, dysis, anatole, mesembria. “Adam”.`
- Panel 3, 1 (top-left), caption: `I added that there was a third word in this class, that being “snew”.`
- Panel 3, 2 (top-right), Ana, balloon with its tail leaving the panel: `What’s snew?`
- Panel 4, 1 (top-left), Aaron, balloon with its tail leaving the panel: `Not much! What’s snew with you?`
- Panel 4, 2 (top-right), caption: `She refused to speak to me for the rest of the day.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, a slap, a miracle and a terrible pun. Places, unless a panel says otherwise. Each place is one and the same room or location in every panel and on every page. Panel 1: Back yards, park and cafe, San Jose. Panels 3, 4: Common room at Ithaca, flashback. Panel 1 (top, full width, 27% of the page height): Dawn over San Jose. A paperboy on a bicycle, large, waist up, flings a rolled newspaper toward us as he passes. Behind him, along the street, people in dressing gowns have just opened theirs. Every single one of them looks as if they have been slapped. Panel 2 (middle, full bleed to the page edges, 38% of the page height): The making of the first man. Two vast hands of light, coming down from above, press together a human figure out of dust. The dust streams in from the four corners of the panel, a different color from each: white, red, black and green. Adam, center, large, waist up, is still clay to the chest, but his face is already alive, and he has just opened his eyes. Panel 3 (bottom left, 44% of the page width, 25% of its height): Aaron, chest up, in glasses, on the common room sofa, leans in with the face of a man about to be hit with a cushion. Panel 4 (bottom right, 44% of the page width, 25% of its height): Ana, chest up, stares at him with no expression at all. She's already reaching for the cushion. Posters, phones, books, signs, bottles and train cars have no writing on them. Erica's T-shirt is plain. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 40%, full width, over dawn sky. Panel 2: the top left, about 38% wide and 34% high, and the bottom right, about 38% wide and 26% high, over dust. Panel 3: the top 40%, full width, over plain wall. Panel 4: the top 44%, full width, over plain wall. Output: `chapters/ch013/clean-art/page-003.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: Erica's T-shirt has no print or lettering.
- Art: Aaron wears glasses.
- Art: Newspapers have no readable writing.
- Lettering: every listed word is present and correctly spelled, in reading order.
