# Director Brief — ch002, Page 014

## Page purpose
Teach the Vanishing Name's exact complementary-situation rule so clearly — via Pittsburgh/Akron labs and San Antonio/Austin hooligans — that readers remember it cold in ch015.

Emotional turn: Showman's glee, visual slapstick, snapping into a dead-serious warning.

## Source trace
- `source/chapters/ch006.txt:L72-L85`
- Story beats: info-110

## Reference lock
- Style guide: `visual-bible/style.md`
- Style comes ONLY from `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png`, and `chapters/ch006/finished-pages/page-001.png` (ignore any baked-in lettering on finished pages).
- Character references:
  - `visual-bible/characters/char-001/reference-card.png` (Aaron Smith-Teller: rumpled dark brown hair, **black-framed glasses ON**, open slate-grey zip hoodie over plain grey tee, jeans, NO lanyard)
  - San Antonio Unitarian choir director (Panels 3–4, no card): woman in her thirties, short curly hair, bright yellow raincoat.
- Setting `set-005`: Canonical Ithaca basement per `visual-bible/seating/ch002-basement.md` (Panels 1 & 5: **flat worn hardwood plank floor — NO raised stage**, **hanging dark-metal dome pendant lamps — NO glass bowls**, **one canonical solid wooden podium — NO tripod music stand**, NO stray dresser, **NO standing grinning crowd behind Aaron's back!**).
- Setting `set-012`: Clean stylized parchment-and-watercolor Rust Belt map (Panel 2) and lively comic alleys (Panels 3–4).
- Art output, unlettered: `chapters/ch002/clean-art/page-014.png` (`2048 × 3072 px`, 2:3 vertical portrait)
- Finished page, after lettering: `chapters/ch002/finished-pages/page-014.png`

## Page layout
Portrait 2:3 comic page (`2048 × 3072 px`), left-hand side, read left to right and top to bottom. Warm cream paper margins (`#F8F1E2`) and dark ink gutters.

Aaron beside a larger Rust Belt teleportation map across the top, two matching twin-alley strips across the middle, then a stern full-width warning across the foot.

- Panel 1: left, 42% of page width, 30% of page height, from the top.
- Panel 2: right, 58% of page width, 30% of page height, from the top; stylized geographic map.
- Panel 3: full width, 19% of page height, starting 30% down; split vertically by a bright white teleportation flash into two matching alleys.
- Panel 4: full width, 19% of page height, starting 49% down; split vertically by a bright white teleportation flash into two beats.
- Panel 5: full width, 32% of page height, starting 68% down; full-bleed at the foot.

## Panel directives
Light and colour: Warm earthy amber basement light in Panels 1 and 5; warm antiqued parchment and cerulean-lake cartography in Panel 2; crisp lively street watercolor in Panels 3–4.

- Panel 1 (medium-wide, eye-level looking NORTH past front row): Canonical `set-005` — **flat worn hardwood plank floor** (remove any raised stage!), **hanging dark-metal dome pendant lamps** (no glass bowls!), **canonical solid honey-oak wooden podium** (replace tripod music stand!). Conspiratorial Aaron (`char-001`, glasses ON, slate-grey hoodie) leans eagerly over the podium while foreground silhouettes of the front row lean in raptly. Leave lower-right quiet space for programmatic `OOOOH` SFX. Acting: Aaron showman, center.
- Panel 2 (map graphic, top-down — **GEOGRAPHY & WORDLESS FIXES**): Stylized hand-painted parchment map of **Pennsylvania, Ohio, and the southern shore of Lake Erie**. Two tiny identical isometric kabbalistic testing laboratories: one placed accurately on the **Pittsburgh dot** (southwestern Pennsylvania) and the second placed **accurately on the Akron dot (northeastern Ohio, directly south of Cleveland / Lake Erie — NOT overshot southwest to Columbus!)**. A glowing golden dotted teleportation arc leaps directly from the Pittsburgh lab to the Akron lab with a tiny lab-coated tester vanishing out of Pittsburgh and popping into Akron! **CRITICAL**: Leave the map completely **WORDLESS** (zero hand-painted city or state names!) with clean open parchment beside both dots so `letter_page.py` adds crisp borderless `"Pittsburgh"` and `"Akron"` labels programmatically.
- Panel 3 (twin wide, eye-level): Split vertically by a bright white teleportation flash. Left half: the San Antonio choir director (30s woman, short curly hair, yellow raincoat) cornered in a warm shadowed alley by three goofy toughs wearing **striped shirts**. Right half: Austin alley, three different toughs wearing **checked/plaid shirts** standing in the **exact same three comical threatening poses**!
- Panel 4 (twin wide, eye-level — **PEPPER SPRAY FIX**): Split vertically by a bright white flash. Left half: she pops right back into the exact first San Antonio alley facing the exact same three **striped-shirt hooligans**, who now blink in faint surprise. Right half: fed up, she extends a small canister and shoots a **pale translucent aerosol mist cone of pepper spray** (NEVER fiery orange flames!) as the three hooligans recoil squinting and covering their eyes. Leave quiet center-bottom space for programmatic `PSSSSHT` SFX.
- Panel 5 (`RECOMPOSED` — medium-wide three-quarter beside podium looking SOUTH-EAST, full-bleed foot): Canonical `set-005` basement (**hanging dark-metal dome pendant lamps**, **canonical solid wooden podium**, NO stray dresser, **STRICTLY ZERO grinning standing crowd behind Aaron's back!**). Frame a strong three-quarter angle beside the podium on the left: **stern, intense Aaron (`char-001`, glasses ON, slate-grey hoodie)** leans grimly forward over the podium against the North wall corner on the left, while across the right half of the frame the **seated congregation faces *toward him* and nods solemnly as one**. Acting: Aaron stern, left; congregation solemn and nodding, right.

## Staging
- Panels 1 and 5 strictly follow `visual-bible/seating/ch002-basement.md` (`set-005`): flat wooden floor, hanging metal-shade dome pendants, canonical solid wooden podium, zero crowd standing behind Aaron's back.
- Panel 2 map MUST land the teleportation arc and second isometric laboratory accurately on **Akron (NE Ohio south of Lake Erie)**, and MUST remain completely wordless in clean art.
- Panel 3–4 hooligans are comic and injury-free: striped shirts in San Antonio, checked/plaid shirts in Austin, exact matching poses, and a pale translucent mist cone (not fire) in Panel 4.
- Aaron's over-illustration lecture lines in Panels 2–4 are rendered programmatically as cool-white **voiceover boxes** (`#E8F0F7`, no tails).

## Text directives
These words are added after the art is drawn, using the lettering system in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`. They are not painted into the unlettered art layer (including `OOOOH`, `PSSSSHT`, and borderless map labels `Pittsburgh` and `Akron`).

- Panel 1, 1 (top-left), Aaron, speech balloon: `Tonight, we're going to practice something very special. This is the Vanishing Name. It was discovered three weeks ago.`
- Panel 1, 2 (bottom-right), sound effect: `OOOOH`
- Panel 2, 1 (top-left), Aaron, voiceover box: `Speak the Name, and you disappear and reappear somewhere else within a few hundred miles. The Vanishing Name teleports you to a situation complementary to the one you were trying to get out of.`
- Panel 2, 2 (bottom-right), Aaron, voiceover box: `So there you are in a laboratory testing a kabbalistic Name in Pittsburgh, and you speak the Name, and you end up in a laboratory testing a kabbalistic Name in Akron.`
- Panel 2, 3 (middle-right), borderless map label: `Pittsburgh`
- Panel 2, 4 (middle-left), borderless map label: `Akron`
- Panel 3, 1 (top-left), Aaron, voiceover box: `The choir director of a Unitarian congregation in San Antonio got accosted by hooligans. So she spoke the Vanishing Name.`
- Panel 3, 2 (bottom-center), Aaron, voiceover box: `It teleported her to the bad part of Austin, where another band of hooligans was looking for someone to accost.`
- Panel 4, 1 (top-center), Aaron, voiceover box: `She used the Name a second time, and ended up back in San Antonio with the first group of hooligans, because the complement of the situation’s complement is just the original situation.`
- Panel 4, 2 (bottom-right), Aaron, voiceover box: `So she went secular and used her pepper spray.`
- Panel 4, 3 (bottom-center), sound effect: `PSSSSHT`
- Panel 5, 1 (top-left), Aaron, speech balloon: `Unless you're in a situation where it is absolutely vital to your well-being and continued survival that you be accosted by a different band of hooligans than the ones who are currently accosting you,`
- Panel 5, 2 (middle-left), Aaron, speech balloon: `this name should be considered UNSONG-bait and therefore verboten.`
- Panel 5, 3 (middle-right), Aaron, speech balloon: `Do you understand?`
- Panel 5, 4 (bottom-right), caption: `The congregation understood.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing, mature semi-realistic adult faces (~6.7 heads tall), and earthy European hand-painted watercolor on cold-press paper with organic granulation, anchored to `chapters/ch002/finished-pages/page-008.png`, `chapters/ch005/finished-pages/page-006.png`, and `chapters/ch006/finished-pages/page-001.png`. Portrait 2:3 comic page (`2048 × 3072 px`) with warm cream paper margins (`#F8F1E2`) and dark ink gutters. Layout: top row splits Aaron (left 42% width, 30% height) beside a Rust Belt map (right 58% width, 30% height); middle rows hold two full-width twin-alley strips split vertically by bright white flashes (Panel 3 19% height, Panel 4 19% height); bottom panel crosses full width (32% height, full-bleed foot). Match Aaron Smith-Teller to `visual-bible/characters/char-001/reference-card.png` (rumpled dark brown hair, black-framed glasses ON, slate-grey zip hoodie over plain grey tee, jeans, no lanyard). Canonical Ithaca basement (`set-005`): flat worn hardwood plank floor (zero raised stage), hanging dark-metal dome pendant lamps (zero glass bowls), solid honey-oak wooden podium (zero tripod stand). Panel 1 (left 42%, 30% height): Looking north past the leaning front row; conspiratorial Aaron leans over the solid wooden podium in warm amber light. Panel 2 (right 58%, 30% height): Top-down hand-painted parchment map of Pennsylvania, Ohio, and the south shore of Lake Erie — completely wordless (zero painted city or state names!) — showing two tiny identical isometric kabbalistic testing labs connected by a glowing golden dotted arc with a tiny lab-coated figure teleporting directly from the Pittsburgh dot (SW Pennsylvania) onto the accurately placed Akron dot in NE Ohio just south of Lake Erie (NOT central Ohio/Columbus!). Panel 3 (full width, 19% height, white vertical flash split): Left alley shows a 30s woman with short curly hair in a yellow raincoat accosted by three comic hooligans in striped shirts; right alley shows her confronting three different hooligans in checked/plaid shirts holding the exact same three poses. Panel 4 (full width, 19% height, white vertical flash split): Left beat pops her back into the first alley with the faintly surprised striped-shirt hooligans; right beat shows her spraying a pale translucent pepper-spray mist cone (strictly pale mist, NEVER orange fire or flames!) as the hooligans squint and recoil. Panel 5 (full width, 32% height, full-bleed foot): Three-quarter view beside the canonical solid wooden podium in `set-005` under hanging metal-shade dome pendants (no stray dresser, strictly ZERO crowd standing behind Aaron's back!) — stern Aaron leans intensely over the podium on the left while the seated congregation across the right half faces *toward him* and nods solemnly as one. This is an unlettered art layer with clean quiet space reserved for programmatic post-lettering: wordless painted artwork, without any writing, map names, speech balloons, voiceover boxes, caption boxes, empty frames, or painted sound effects (do not paint `Pittsburgh`, `Akron`, `OOOOH`, or `PSSSSHT`). Where a reference page contains lettering, copy only its painting style. Reserve quiet background areas clear of faces and key props: Panel 1 top 34% over ceiling/wall and lower-right 20% for programmatic `OOOOH`; Panel 2 top 28% over lake/upper parchment and bottom 28% over lower parchment leaving Pittsburgh, Akron, and the golden arc clean in the middle; Panel 3 top-left 28% and bottom-center 26%; Panel 4 top-center 30% and bottom-right 26% plus center mist gap for `PSSSSHT`; Panel 5 upper 46% across warm plaster/beams and bottom-right 16%. Output: `chapters/ch002/clean-art/page-014.png`.

## QC checklist
- Art: unlettered clean art (`2048 × 3072 px`) with zero painted balloons, voiceover boxes, captions, map names, or SFX (`OOOOH`, `PSSSSHT`).
- Art: Panel 1 uses flat wood floor, hanging metal-shade pendants, and canonical wooden podium; Panel 5 places the nodding seated congregation facing *toward* stern Aaron (zero smiling crowd behind his back!).
- Art: Panel 2 accurately places the teleport destination laboratory directly on **Akron (NE Ohio south of Lake Erie)**, not Columbus.
- Art: Panel 4 depicts a pale translucent pepper-spray mist cone (never orange flames).
- Lettering: restored Pittsburgh/Akron laboratory dialogue, restored `"complement of the situation’s complement"`, borderless map labels `Pittsburgh`/`Akron`, voiceover boxes, and both SFX render cleanly to `chapters/ch002/finished-pages/page-014.png`.
