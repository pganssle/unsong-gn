# Director Brief — ch018, Page 012

## Page purpose
William Blake was right about everything.

## Source trace
- `source/chapters/ch026.txt:L104-L117`

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes only from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png` and `chapters/ch006/finished-pages/page-001.png`.
- Character references:
  - No character reference required.
  - Neil Armstrong has no card. An astronaut in a white 1969 Apollo suit with a plain blue band on the arm. Inside the helmet, a lean, fair-haired, calm face, painted in the book's style and not as a photographic likeness.
  - Buzz Aldrin has no card. An astronaut in a white 1969 Apollo suit with a plain red band on the arm. Inside the helmet, a square, dark-browed, worried face, in the book's style.
  - Houston has no card. Mission controllers in white shirts, thin ties and headsets. The one who speaks is a crew-cut man of about forty.

- Art output, unlettered: `chapters/ch018/clean-art/page-012.png`
- Finished page, after lettering: `chapters/ch018/finished-pages/page-012.png`

## Page layout
Portrait 2:3 comic page, left-hand side. 4 panels, with the exact sizes in `visual-bible/seating/ch018-panels.json`.

## Panel directives
- Panel 1 (top, full width, 27% of the page height): Armstrong's face, center, very close, radiant, laughing gently, like someone who has just been told the answer to a riddle.
- Panel 2 (middle, full bleed to the page edges, 36% of the page height): Aldrin, at the left, large, waist up, stands at the edge of the crack, seen in three-quarter back view with his face visible in profile. A thin ribbon of gold light, 40% of the way down the page, rises out of the crack, passes straight through his chest without hurting him, and runs on across the black sky to the right edge. The loose cable hangs from his hand.
- Panel 3 (bottom left, 44% of the page width, 27% of its height): The controllers, chest up, have taken off their headsets. Some are standing. One has crossed himself.
- Panel 4 (bottom right, 44% of the page width, 27% of its height): Aldrin, chest up, walks away toward us, alone, helmet bowed, with the light behind him.

## Staging (overrides any conflicting placement in this brief)
- People are the subject of every panel.
- Aldrin has a red arm band and Armstrong a blue one, so that the reader can tell them apart in their helmets. Keep their visors clear enough to see their faces.
- On the sphere, the crack is always on the right and the lunar module on the left.
- **The long note:** from page 12 a single thin ribbon of gold light comes up out of the crack and crosses every panel at the same height, about 40% of the way down each page. It runs off the right edge of page 12 and comes in at the left edge of page 13. The letters are added along it afterwards.
- Page 6 repeats the composition of the impact page in ch001 (`chapters/ch001/finished-pages/`), but calm.
- The ribbon of light leaves the page at the right edge.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They aren't part of the image, so don't pass them to the image generator.

- Panel 1, 1 (top), Neil Armstrong, speech balloon: `Houston, William Blake was right about everything.`
- Panel 2, 1 (top), Neil Armstrong, voiceover box: `Holy, holy, holy is the Lord of Hosts. Holy, holy, holy.`
- Panel 2, 2 (along the ribbon), Neil Armstrong, voiceover box: `Holy, holy, hooooly, hooooooooly, hoooooooooooooly`
- Panel 3, 1 (top), Houston, speech balloon: `Please return to the ship. Do you read me, Colonel Aldrin?`
- Panel 4, 1 (top), Buzz Aldrin, speech balloon: `Loud and clear, Houston.`
- Panel 4, 2 (off the right edge), sfx: `oooooooooooooooooooooooooooooooo`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing and bright colorful Juanjo Guarnido European hand-painted watercolor palette on cold-press paper. Portrait 2:3 comic page, character-first framing, a hymn that slowly loses its words. The same people in every panel. Neil Armstrong: An astronaut in a white 1969 Apollo suit with a plain blue band on the arm. Inside the helmet, a lean, fair-haired, calm face, painted in the book's style and not as a photographic likeness. Buzz Aldrin: An astronaut in a white 1969 Apollo suit with a plain red band on the arm. Inside the helmet, a square, dark-browed, worried face, in the book's style. Houston: Mission controllers in white shirts, thin ties and headsets. The one who speaks is a crew-cut man of about forty. Places, unless a panel says otherwise. Each place is one and the same room or location in every panel and on every page. Panels 1, 2, 4: The outside of the crystal sphere: a flat, flawless, glassy plain under black sky, split by one enormous crack full of light. Panel 3: Mission control, Houston. Panel 1 (top, full width, 27% of the page height): Armstrong's face, center, very close, radiant, laughing gently, like someone who has just been told the answer to a riddle. Panel 2 (middle, full bleed to the page edges, 36% of the page height): Aldrin, at the left, large, waist up, stands at the edge of the crack, seen in three-quarter back view with his face visible in profile. A thin ribbon of gold light, 40% of the way down the page, rises out of the crack, passes straight through his chest without hurting him, and runs on across the black sky to the right edge. The loose cable hangs from his hand. Panel 3 (bottom left, 44% of the page width, 27% of its height): The controllers, chest up, have taken off their headsets. Some are standing. One has crossed himself. Panel 4 (bottom right, 44% of the page width, 27% of its height): Aldrin, chest up, walks away toward us, alone, helmet bowed, with the light behind him. Suits, vehicles, screens and papers have no writing or logos. Light from the crack is warm white and gold, never silver. The ribbon of light leaves the page at the right edge. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, empty frames or sound effects. Where a reference image contains lettering, copy only its painting style. Reserve the quiet space by composing the scene so that these areas hold only simple background, painted right up to the panel borders. Keep faces, hands and important objects out of them. Sizes are rough shares of each panel. Panel 1: the top 34%, full width, over white-gold light. Panel 2: the top 24%, full width, over black sky; and a clear band along the ribbon. Panel 3: the top 40%, full width, over dim ceiling. Panel 4: the top 34%, full width, over black sky. Output: `chapters/ch018/clean-art/page-012.png`.

## QC checklist
- Art: it has no writing, balloons, boxes, frames or sound effects.
- Art: clothes and hair match the Clothes lines above, and stay the same from panel to panel and page to page.
- Art: the quiet areas are clear of faces, hands and important objects.
- Art: The ribbon of light is at the same height on pages 12, 13 and 14.
- Lettering: every listed word is present and correctly spelled, in reading order.
