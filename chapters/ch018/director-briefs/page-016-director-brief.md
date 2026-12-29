# Director Brief — ch018, Page 016

## Page purpose
Aldrin tries to go after him; Houston orders him back.

## Source trace
- `source/chapters/ch026.txt:L86-L89`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - No character reference required.
  - Buzz Aldrin has no card. An astronaut in a white 1969 Apollo suit with a plain red band on the arm. Inside the helmet, a square, dark-browed, worried face, painted in the book's style.
  - Houston has no card. Mission controllers in white short-sleeve shirts, thin dark ties and headsets. The one who speaks is a crew-cut man of about forty.
- Art output, unlettered: `chapters/ch018/clean-art/page-016.png`
- Finished page, after lettering: `chapters/ch018/finished-pages/page-016.png`

## Page layout
Portrait 2:3 comic page, left-hand side. 3 panels, with the exact sizes in `visual-bible/seating/ch018-panels.json`.

## Panel directives
- Panel 1 (top, full width, 30% of the page height): Aldrin, chest up, has one boot already braced over the glowing edge of the crack, gripping the empty cable clip.
- Panel 2 (middle, full width, 30% of the page height): The crew-cut controller slaps his headset back on, leaning hard over the console with a senior flight director's hand on his shoulder.
- Panel 3 (bottom, full width, 31% of the page height): Aldrin pauses half-knelt at the edge, holding the coil of cable out toward the golden abyss, pleading through his visor.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel.
- Aldrin has a red arm band and Armstrong a blue one, so that the reader can tell them apart in their helmets. Keep their visors clear enough to see their faces.
- On the sphere, the crack is always on the right and the lunar module on the left.
- All radio speech uses one consistent radio balloon style.
- **The long note:** from page 20 a single thin ribbon of gold light comes up out of the crack and crosses every panel at the same height, about 40% of the way down each page. It runs off the right edge of page 20, comes in at the left edge of page 21, and leaves through the window on page 22. The letters are added along it afterwards.
- Page 10 repeats the composition of the impact page in ch001 (`chapters/ch001/finished-pages/`), but calm.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top), Buzz Aldrin, radio balloon: `I never should have let him…I’m going down after him.`
- Panel 2, 1 (top), Houston, speech balloon: `No, Colonel Aldrin, this is Ground Control. You are ordered to collect the cable and leave the crack. I repeat, collect the cable and leave the crack.`
- Panel 3, 1 (top-left), Buzz Aldrin, radio balloon: `Wait, what if I lower the cable back down to him, maybe if he’s down there he can grab on to…`
- Panel 3, 2 (bottom-right), Houston, radio balloon: `Colonel Aldrin, I repeat, your direct order is to collect the cable and leave the crack.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, desperate grief colliding with rigid command. The same people in every panel. Buzz Aldrin: An astronaut in a white 1969 Apollo suit with a plain red band on the arm. Inside the helmet, a square, dark-browed, worried face, painted in the book's style. Houston: Mission controllers in white short-sleeve shirts, thin dark ties and headsets. The one who speaks is a crew-cut man of about forty. Places, unless a panel says otherwise. Each place is one and the same room or location in every panel and on every page. Panels 1, 3: The outside of the crystal sphere: a flat, flawless, glassy plain under black sky, split by one enormous crack full of warm white-gold light. Panel 2: Mission control, Houston, 1969. Panel 1 (top, full width, 30% of the page height): Aldrin, chest up, has one boot already braced over the glowing edge of the crack, gripping the empty cable clip. Panel 2 (middle, full width, 30% of the page height): The crew-cut controller slaps his headset back on, leaning hard over the console with a senior flight director's hand on his shoulder. Panel 3 (bottom, full width, 31% of the page height): Aldrin pauses half-knelt at the edge, holding the coil of cable out toward the golden abyss, pleading through his visor. Suits, vehicles, screens and papers have no writing or logos. Light from the crack is warm white and gold, never silver. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 36%, full width, over black sky. Panel 2: the top 40%, full width, over dark Mission Control wall. Panel 3: the top 42%, full width, over black sky. Output: `chapters/ch018/clean-art/page-016.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: The ribbon of light is at the same height on pages 20, 21 and 22.
- Lettering: every listed word is present and correctly spelled, in reading order.
