# Director Brief — ch002, Page 008

## Page purpose
Introduce Erica Lowry in her full role and give Ana Thurmond her unforgettable first in-person entrance alongside Bill Dodd and Karen Happick.

Emotional turn: Warm basement bustle quiets suddenly around one unforgettable face.

## Source trace
- `source/chapters/ch006.txt:L12-L18`
- Story beats: info-105

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes ONLY from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png`, and `chapters/ch006/finished-pages/page-001.png` (ignore baked-in lettering on finished pages; paint completely fresh rather than tracing older smoothed versions).
- Character references:
  - `visual-bible/characters/char-004/reference-card.png` (Erica Lowry: tall, dark hair in huge spiked crest with shaved sides, studded black leather punk jacket over dark hoodie and **PLAIN dark charcoal T-shirt with ZERO print, letters, or skull**, shoulder tattoo covered)
  - `visual-bible/characters/char-001/reference-card.png` (Aaron Smith-Teller: rumpled dark brown hair, clean-shaven, **black-framed glasses ON**, open slate-grey zip hoodie over plain grey T-shirt, jeans, NO lanyard)
  - `visual-bible/characters/char-002/reference-card.png` (Ana Thurmond: **short 5'4"**, pale blonde hair in loose bun, pale blue eyes, cream cable-knit cardigan over plum top, blue jeans, thick brown book)
  - `visual-bible/characters/char-010/reference-card.png` (Bill Dodd: tousled sandy hair, short beard, open red/rust plaid flannel shirt over muted green T-shirt, jeans)
  - Karen Happick has no card: chin-length auburn/red bob, olive-green corduroy jacket over brown shirt, blue jeans.
- Setting `set-005`: Canonical Ithaca basement per `visual-bible/seating/ch002-basement.md` (worn hardwood planks, cracked cream plaster walls, dark timber joists, oxidized copper pipes, hanging dark-metal dome pendant lamps — zero bare bulbs — solid wooden podium centered at North wall, tall East wooden bookcases, SW doorway & stairs).
- Art output, unlettered: `chapters/ch002/clean-art/page-008.png` (`2048 × 3072 px`, 2:3 vertical portrait)
- Finished page, after lettering: `chapters/ch002/finished-pages/page-008.png`

## Page layout
Portrait 2:3 comic page (`2048 × 3072 px`), left-hand side, read left to right and top to bottom. Warm cream paper margins (`#F8F1E2`) and fine dark ink gutters. Keep faces and key props inside the 5% safe zone.

Two busy panels across the top, a dominant wide panel of Ana across the center, then a wide doorway strip at the foot.

- Panel 1: left, 42% of page width, 26% of page height, from the top.
- Panel 2: right, 58% of page width, 26% of page height, from the top.
- Panel 3: full width, 48% of page height, starting 26% down; full-bleed at the sides, crowd softly blurred around Ana.
- Panel 4: full width, 26% of page height, starting 74% down.

## Panel directives
Light and colour: Rich warm amber basement lamplight on textured cracked plaster and wood grain, brightest and softest around Ana in Panel 3.

- Panel 1 (medium, slightly low angle looking NORTH): Canonical `set-005` looking toward the North wall. Tall Erica Lowry (`char-004`, studded black leather punk jacket over dark hoodie and **plain dark charcoal T-shirt with zero print/letters/skull**, spiked dark hair crest) stands beside the **canonical solid wooden podium** with ONLY the **cracked cream North plaster wall**, overhead beams, oxidized copper pipe, and hanging metal-shade pendant lamp behind her (**ZERO rows of seated chairs behind the podium!**). She breaks off chatting with an unnamed bearded man in a leather jacket (not Bill Dodd) and lights up happily toward off-panel Aaron. Acting: Erica delighted, center.
- Panel 2 (medium two-shot, eye-level): Canonical `set-005` at the foot of the **SW wooden basement stairs** and adjacent SW paneled doorway. Tall Erica (left) greets Aaron (`char-001`, right, **glasses ON**, slate-grey zip hoodie, no lanyard) with an amused smile; Aaron wears a suppressed grin about what happened at work. Acting: Erica amused, left; Aaron suppressed grin, right.
- Panel 3 (medium full-figure, eye-level, full-bleed sides): Iconic dominant first look at **Ana Thurmond (`char-002`)** from Aaron's POV across `set-005`: noticeably **short (`5'4"`)**, pale blonde hair in a loose bun, pale blue eyes just lifting from a thick brown book with a sly half-smile, cream cable-knit cardigan over plum top, blue jeans. The chatting basement crowd is softly blurred in warm watercolor bokeh around her beneath dark timber beams, copper pipes, hanging metal-shade pendant lamps, and tall East wooden bookcases. **CRITICAL FIX: ZERO Aaron clone in the background crowd!** (Do NOT place any bespectacled dark-haired man in a grey hoodie behind Ana's shoulder.) Acting: Ana sly half-smile, center.
- Panel 4 (wide, eye-level looking SOUTH-WEST): Inside `set-005` — Ana (`char-002`) sits/stands in foreground left beside the **tall East wooden bookcases**, eyes casually back down on her thick brown book with a deadpan smirk. On the right, **Bill Dodd (`char-010`, tousled sandy hair, short beard, open red/rust plaid flannel over muted green tee)** and **Karen Happick (auburn bob, olive-green corduroy jacket over brown shirt)** step arm in arm through the brightly lit **SW paneled basement doorway**. Leave clean quiet warm-wall space in upper-left/middle-left above Ana for her programmatic pale-blue gold-filigree telepathy frame. Acting: Ana deadpan, left; Bill Dodd smug, right; Karen Happick happy, right.

## Staging
- Strictly follow `visual-bible/seating/ch002-basement.md` (`set-005`).
- Erica's shirt under her studded leather jacket MUST be **plain dark charcoal** with zero skull, logo, or lettering (`visual-bible/style.md`).
- Zero rows of chairs behind Erica's podium in Panel 1; zero Aaron lookalike in Panel 3's blurred background.
- Ana is visibly short (`5'4"`), the ONLY blonde-bun woman in the room, and holds her thick brown book.
- Do NOT paint any telepathy frame or thought dots in Panel 4 — `letter_page.py` places Ana's pale-blue gold-filigree frame programmatically.

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They are not painted into the unlettered art layer. Ana's telepathy frame uses pale-blue gold filigree (`telepathy-frame-blue.png`) with upright Caslon and **ZERO square brackets `[ ]`**.

- Panel 1, 1 (bottom-left), caption: `ERICA LOWRY: our fearless leader, and editor of the Stevensite Standard. Also the leaseholder for our group home. Also Ana’s cousin.`
- Panel 2, 1 (top-left), Erica, speech balloon: `Aaron! I was worried you wouldn't make it!`
- Panel 2, 2 (bottom-right), Aaron, speech balloon: `Stuff happened at work today. Also, the CalTrain was delayed in Palo Alto for like ten minutes, for kabbalistic reasons.`
- Panel 3, 1 (top-left), caption: `ANA THURMOND`
- Panel 3, 2 (middle-left), caption: `Love of my life and partner in Biblical whale pun telepathy.`
- Panel 3, 3 (bottom-right), caption: `She was reading a book and pretending to ignore everybody.`
- Panel 4, 1 (top-left), caption: `Bill Dodd and Karen Happick came through the door arm in arm.`
- Panel 4, 2 (middle-left), Ana, telepathy frame (pale blue, no brackets): `Oh no, they've finally started dating. God Most High help them both.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing, mature semi-realistic adult faces (~6.7 heads tall), weathered cracked plaster and wood-grain textures, and earthy European hand-painted watercolor on cold-press paper with organic granulation, anchored strictly to `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png`, and `chapters/ch006/finished-pages/page-001.png`. Portrait 2:3 comic page (`2048 × 3072 px`) with warm cream paper margins (`#F8F1E2`) and fine dark ink gutters. Layout: two panels across top (42% left, 58% right, 26% height), dominant wide Ana panel across middle (full width, 48% height, full-bleed sides), doorway strip across foot (full width, 26% height). Light and colour: warm amber basement lamplight from hanging dark-metal dome pendant lamps (zero bare bulbs), brightest and softest around Ana in Panel 3. Match characters to their reference cards: Erica Lowry (`visual-bible/characters/char-004/reference-card.png`: tall, black hair in huge spiked crest with shaved sides, studded black leather jacket over dark hoodie and PLAIN dark charcoal T-shirt with zero skull, logo, or print, tattoo covered); Aaron Smith-Teller (`visual-bible/characters/char-001/reference-card.png`: rumpled dark brown hair, black-framed glasses ON, slate-grey zip hoodie over plain grey tee, jeans, no lanyard); Ana Thurmond (`visual-bible/characters/char-002/reference-card.png`: short 5'4", pale blonde hair in loose bun, pale blue eyes, cream cable-knit cardigan over plum top, blue jeans, thick brown book); Bill Dodd (`visual-bible/characters/char-010/reference-card.png`: tousled sandy hair, short beard, open red/rust plaid flannel over muted green tee, jeans); Karen Happick (no card: chin-length auburn bob, olive-green corduroy jacket over brown shirt, jeans). Canonical Ithaca basement (`set-005`): worn hardwood planks, cracked cream plaster walls, dark timber ceiling joists, oxidized copper pipes, hanging metal-shade dome pendant lamps, solid wooden podium at North wall, tall East wooden bookcases, SW doorway & wooden stairs. Panel 1 (left, 42% width, 26% height): Looking NORTH; tall Erica (plain dark charcoal tee under studded leather jacket) beside the solid wooden podium with ONLY the cracked cream North plaster wall behind her (zero chairs seated behind podium), breaking off chatting with an unnamed leather-jacketed man and lighting up happily. Panel 2 (right, 58% width, 26% height): Foot of the SW wooden basement stairs and paneled doorway; tall Erica (left, amused) greets Aaron (right, glasses ON, grey hoodie, suppressed grin). Panel 3 (full width, 48% height, starting 26% down, full-bleed sides): Dominant POV shot of short Ana standing/seated in warm light, pale blue eyes lifting over her thick brown book with a sly half-smile, softly blurred crowd around her beneath beams, copper pipes, metal-shade pendants, and East bookcases — strictly zero dark-haired bespectacled man in a grey hoodie anywhere in the blurred crowd. Panel 4 (full width, 26% height, starting 74% down): Looking south-west; Ana in foreground left beside tall East wooden bookcases keeps her eyes down on her book with a deadpan look while smug Bill Dodd and happy Karen Happick step arm in arm through the lit SW basement doorway on the right. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, speech balloons, caption boxes, telepathy frames, thought dots, or sound effects (keep book covers and shirts completely blank). Where a reference page contains lettering, copy only its painting style. Reserve quiet simple background areas clear of faces and hands: Panel 1 bottom 32% full width over lower podium/wall; Panel 2 top-left 30% and lower-right 36% over wall/stair shadow; Panel 3 left 34% upper-to-middle and bottom-right 22% over softly blurred amber crowd/wall; Panel 4 top-left 24% and middle-left 34% above Ana's head/between Ana and the doorway over plain plaster/bookcase shadow. Output: `chapters/ch002/clean-art/page-008.png`.

## QC checklist
- Art: unlettered clean art (`2048 × 3072 px`) matching `page-008.png` watercolor granulation (zero baked-in lettering, balloons, or telepathy frames).
- Art: Panel 1 has ONLY the North plaster wall behind Erica (no chairs behind podium) and Erica wears a plain dark charcoal tee (no skull/print).
- Art: Panel 3 has NO Aaron clone behind Ana; Ana is noticeably short (`5'4"`), pale blonde bun, pale blue eyes.
- Art: Panel 4 clearly shows Bill Dodd and Karen Happick entering arm in arm through the SW doorway while Ana looks down at her book.
- Lettering: Erica's full caption (including leaseholder & Ana's cousin), dialogue, and Ana's bracketless pale-blue telepathy frame render cleanly to `chapters/ch002/finished-pages/page-008.png`.
