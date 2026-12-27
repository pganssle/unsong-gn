# Director Brief — ch018, Page 011

## Page purpose
Nothing has ever been wrong, anywhere.

## Source trace
- `source/chapters/ch026.txt:L94-L103`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - No character reference required.
  - Neil Armstrong has no card. An astronaut in a white 1969 Apollo suit with a plain blue band on the arm. Inside the helmet, a lean, fair-haired, calm face, painted in the book's style and not as a photographic likeness.
  - Houston has no card. Mission controllers in white shirts, thin ties and headsets. The one who speaks is a crew-cut man of about forty.

- Art output, unlettered: `chapters/ch018/clean-art/page-011.png`
- Finished page, after lettering: `chapters/ch018/finished-pages/page-011.png`

## Page layout
Portrait 2:3 comic page, right-hand side. 2 panels, with the exact sizes in `visual-bible/seating/ch018-panels.json`.

## Panel directives
- Panel 1 (top, full bleed to the page edges, 77% of the page height): Neil Armstrong floats at the center of the page, large, helmet gone, arms a little open, head back, smiling with his eyes full of tears. There's no up or down. Around him in every direction open endless facets of warm white and gold light, and in each facet, tiny and perfect, is a moment from this book: a girl in a flying kayak, a man in a hoodie asleep on a library book, an angel laughing in the air above a train, a fisherman, a cow, a mother with a child at the bottom of a cracked pot. All of them shine.
- Panel 2 (bottom, full width, 18% of the page height): Mission control. The crew-cut man, at the left, chest up, tears running down his face without his noticing, speaks into the microphone because it's his job.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel.
- Aldrin has a red arm band and Armstrong a blue one, so that the reader can tell them apart in their helmets. Keep their visors clear enough to see their faces.
- On the sphere, the crack is always on the right and the lunar module on the left.
- **The long note:** from page 12 a single thin ribbon of gold light comes up out of the crack and crosses every panel at the same height, about 40% of the way down each page. It runs off the right edge of page 12 and comes in at the left edge of page 13. The letters are added along it afterwards.
- Page 6 repeats the composition of the impact page in ch001 (`chapters/ch001/finished-pages/`), but calm.
- Armstrong's eyes are ordinary human eyes. There's no silver anywhere.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top-left), Neil Armstrong, speech balloon: `Nothing has ever been wrong, anywhere. The cosmos is like a flawless jewel, each of whose facets is another flawless jewel, and so on to infinity.`
- Panel 1, 2 (bottom-right), Neil Armstrong, speech balloon: `The vessels didn’t shatter, they rearranged themselves. It’s so beautiful, Houston.`
- Panel 2, 1 (right), Houston, speech balloon: `Commander Armstrong, you are ordered to return to the ship.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, overwhelming radiance and perfect peace. The same people in every panel. Neil Armstrong: An astronaut in a white 1969 Apollo suit with a plain blue band on the arm. Inside the helmet, a lean, fair-haired, calm face, painted in the book's style and not as a photographic likeness. Houston: Mission controllers in white shirts, thin ties and headsets. The one who speaks is a crew-cut man of about forty. Panel 1 (top, full bleed to the page edges, 77% of the page height): Neil Armstrong floats at the center of the page, large, helmet gone, arms a little open, head back, smiling with his eyes full of tears. There's no up or down. Around him in every direction open endless facets of warm white and gold light, and in each facet, tiny and perfect, is a moment from this book: a girl in a flying kayak, a man in a hoodie asleep on a library book, an angel laughing in the air above a train, a fisherman, a cow, a mother with a child at the bottom of a cracked pot. All of them shine. Panel 2 (bottom, full width, 18% of the page height): Mission control. The crew-cut man, at the left, chest up, tears running down his face without his noticing, speaks into the microphone because it's his job. Suits, vehicles, screens and papers have no writing or logos. Light from the crack is warm white and gold, never silver. Armstrong's eyes are ordinary human eyes. There's no silver anywhere. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top left, about 40% wide and 18% high, over white-gold light; and the bottom right, about 44% wide and 16% high, over white-gold light. Panel 2: the right 48%, full height, over dim room. Output: `chapters/ch018/clean-art/page-011.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: The ribbon of light is at the same height on pages 12, 13 and 14.
- Lettering: every listed word is present and correctly spelled, in reading order.
