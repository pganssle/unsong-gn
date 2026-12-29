# Director Brief — ch018, Page 012

## Page purpose
Down the crack, meter by meter: flat radio procedure.

## Source trace
- `source/chapters/ch026.txt:L59-L65`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - No character reference required.
  - Neil Armstrong has no card. An astronaut in a white 1969 Apollo suit with a plain blue band on the arm. Inside the helmet, a lean, fair-haired, calm face, painted in the book's style and not as a photographic likeness.
  - Houston has no card. Mission controllers in white short-sleeve shirts, thin dark ties and headsets. The one who speaks is a crew-cut man of about forty.
  - Buzz Aldrin has no card. An astronaut in a white 1969 Apollo suit with a plain red band on the arm. Inside the helmet, a square, dark-browed, worried face, painted in the book's style.
- Art output, unlettered: `chapters/ch018/clean-art/page-012.png`
- Finished page, after lettering: `chapters/ch018/finished-pages/page-012.png`

## Page layout
Portrait 2:3 comic page, left-hand side. 4 panels, with the exact sizes in `visual-bible/seating/ch018-panels.json`.

## Panel directives
- Panel 1 (top, full width, 29% of the page height): Armstrong, chest up, suspended between two sheer walls of dark glass, warm gold light illuminating the soles of his boots and the underside of his chin.
- Panel 2 (middle left, 44% of the page width, 31% of its height): Mission control. Rows of controllers, chest up, in headsets, no one breathing. The crew-cut man in front grips his microphone.
- Panel 3 (middle right, 44% of the page width, 31% of its height): Aldrin kneeling at the edge of the crack, hands braced firmly on the taut cable, peering down into the warm gold light.
- Panel 4 (bottom, full width, 31% of the page height): The steel point of the climbing hook, close, dips into the smooth surface of the gold light. There is no splash and no ripple. Armstrong's intent face is reflected upside down in the glass beside it.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel.
- Aldrin has a red arm band and Armstrong a blue one, so that the reader can tell them apart in their helmets. Keep their visors clear enough to see their faces.
- On the sphere, the crack is always on the right and the lunar module on the left.
- All radio speech uses one consistent radio balloon style.
- **The long note:** from page 20 a single thin ribbon of gold light comes up out of the crack and crosses every panel at the same height, about 40% of the way down each page. It runs off the right edge of page 20, comes in at the left edge of page 21, and leaves through the window on page 22. The letters are added along it afterwards.
- Page 10 repeats the composition of the impact page in ch001 (`chapters/ch001/finished-pages/`), but calm.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top-left), Neil Armstrong, radio balloon: `Houston, I’m in the crack. I’m down about three meters now, out of a hundred meters of cable. The light is noticeably closer. I don’t think it’s far off. I think it’s an object, or a barrier, or a transition or something.`
- Panel 1, 2 (bottom-right), Neil Armstrong, radio balloon: `Houston, the light source is definitely getting closer. I think it’s only another couple of meters down.`
- Panel 2, 1 (top), Houston, speech balloon: `Roger that, Commander Armstrong. Colonel Aldrin, is everything all right from your perspective?`
- Panel 3, 1 (top), Buzz Aldrin, radio balloon: `Houston, cable is fixed in place. Commander Armstrong is still within visual range.`
- Panel 3, 2 (bottom-right), Houston, radio balloon: `Roger that, Colonel Aldrin.`
- Panel 4, 1 (top-left), Neil Armstrong, radio balloon: `Houston, I’m going to touch the light source with my climbing hook and see if anything happens.`
- Panel 4, 2 (top-right), Houston, radio balloon: `Proceed as you see fit, Commander.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, clinical procedural tension bathed in golden glow. The same people in every panel. Neil Armstrong: An astronaut in a white 1969 Apollo suit with a plain blue band on the arm. Inside the helmet, a lean, fair-haired, calm face, painted in the book's style and not as a photographic likeness. Houston: Mission controllers in white short-sleeve shirts, thin dark ties and headsets. The one who speaks is a crew-cut man of about forty. Buzz Aldrin: An astronaut in a white 1969 Apollo suit with a plain red band on the arm. Inside the helmet, a square, dark-browed, worried face, painted in the book's style. Places, unless a panel says otherwise. Each place is one and the same room or location in every panel and on every page. Panels 1, 3, 4: The outside of the crystal sphere: a flat, flawless, glassy plain under black sky, split by one enormous crack full of warm white-gold light. Panel 2: Mission control, Houston, 1969. Panel 1 (top, full width, 29% of the page height): Armstrong, chest up, suspended between two sheer walls of dark glass, warm gold light illuminating the soles of his boots and the underside of his chin. Panel 2 (middle left, 44% of the page width, 31% of its height): Mission control. Rows of controllers, chest up, in headsets, no one breathing. The crew-cut man in front grips his microphone. Panel 3 (middle right, 44% of the page width, 31% of its height): Aldrin kneeling at the edge of the crack, hands braced firmly on the taut cable, peering down into the warm gold light. Panel 4 (bottom, full width, 31% of the page height): The steel point of the climbing hook, close, dips into the smooth surface of the gold light. There is no splash and no ripple. Armstrong's intent face is reflected upside down in the glass beside it. Suits, vehicles, screens and papers have no writing or logos. Light from the crack is warm white and gold, never silver. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 42%, full width, over dark crystal walls. Panel 2: the top 38%, full width, over dim Mission Control ceiling. Panel 3: the top 42%, full width, over black sky. Panel 4: the top 36%, full width, over dark glass wall. Output: `chapters/ch018/clean-art/page-012.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: The ribbon of light is at the same height on pages 20, 21 and 22.
- Lettering: every listed word is present and correctly spelled, in reading order.
