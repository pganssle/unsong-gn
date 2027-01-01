# Director Brief — ch003, Page 001

## Page purpose
Ask the essay's question as a joke: why would God write Moses's biography before making the world, and why does the legal-Torah explanation fail too?

Emotional turn: A shabby newspaper opens onto the beginning of time and a Talmudic punchline.

## Source trace
- `source/chapters/ch007.txt:L7-L20`
- Story beats: info-201

## Reference lock
- Style guide: `visual-bible/style.md`
- Style benchmarks (painting style only; ignore any lettering in these pages):
  - `chapters/ch002/finished-pages/page-008.png`
  - `chapters/ch005/finished-pages/page-006.png`
  - `chapters/ch006/finished-pages/page-001.png`
  - `visual-bible/style-bakeoff/hybrid-blacksad-monstress-v2/scene-3-apollo8-omens.png` (cosmic/epic watercolor benchmark)
- No character reference required: this page has no carded characters.
- Moses (historical figure, uncarded): small, sun-browned, grey-bearded, dusty plain robes.
- Setting set-012. Ornate explainer art: fine-ink European watercolor illuminated-manuscript and stained-glass style with gold leaf.
- Art output, unlettered (`2048 × 3072 px`): `chapters/ch003/clean-art/page-001.png`
- Finished page, after programmatic lettering: `chapters/ch003/finished-pages/page-001.png`

## Page layout
Portrait 2:3 graphic novel page at native `2048 × 3072 px`, read left to right and top to bottom, with warm cream paper margins (`#F8F1E2`) unless a panel is explicitly full-bleed. Keep faces, key props, and quiet lettering reserves at least 5% inside every edge.

A newspaper across the top, a wide view of the scroll in darkness, then Sinai beside a close-up of Moses.

- Panel 1: full width, 21% of page height, from the top; its lower edge dissolves in gold filigree and ink into Panel 2.
- Panel 2: full width, 27% of page height, starting 21% down; borderless.
- Panel 3: left, 52% of page width, 52% of page height, starting 48% down.
- Panel 4: right, 48% of page width, 52% of page height, starting 48% down.

## Panel directives
Light and colour: Newsprint grey and warm desk wood at the top, spilling into celestial lapis, gold leaf, and desert ochre below.

- Panel 1: insert, top-down angle. A cheaply printed alternative newspaper lies open on a cluttered desk with diegetic headline `THE CODE OF THE WORLD`. Its illuminated article illustration spills off the page in gold filigree and ink into Panel 2.
- Panel 2: wide, floating angle. Blackness before Creation. A single shining Torah scroll unrolls diagonally through the void, illuminated with tiny painted scenes from one man's life.
- Panel 3: wide, low from behind Moses angle. Mount Sinai: a crowd of splendid, winged, indignant angels looms over one small, dusty, grey-bearded Moses ascending the rocky slope. Acting: Moses patient, bottom-center.
- Panel 4: close-up, eye-level angle. Close on Moses positioned center-left with one eyebrow wryly raised, politely holding something back; open sky/wash at upper-right and a clean muted lower band across the bottom of the panel. Acting: Moses wry, center-left.

Continuity and physicality locks:
- Keep the diegetic newsprint headline `THE CODE OF THE WORLD` legible in Panel 1; body copy beneath it is blurred grey lines, not readable sentences.
- Keep the gold-filigree and ink illustration spilling across the lower border of Panel 1 into Panel 2.
- Leave a generous calm dark-ochre/shadowed lower band (~38% of Panel 4 height) beneath Moses's portrait for the full legal-Torah rebuttal caption, and open upper-right sky/wash for his scalloped thought bubble.

## Text directives
These words are added after the art is painted using the programmatic 6-voice lettering pipeline (`visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md` and `visual-bible/typography/lettering/letter_page.py`). They are NOT painted into the clean art — do NOT pass them to the image generator.

- Panel 1, 1 (top-center), caption (centred): `“The Code Of The World”, by Aaron Smith-Teller`
- Panel 1, 2 (bottom-center), caption (centred): `Published in the March 2017 issue of the Stevensite Standard.`
- Panel 2, 1 (top-left), caption: `The Talmud says that God created the Torah nine hundred seventy-four generations before He created the world. Generations of who, I don’t know. The Talmud is kind of crazy.`
- Panel 2, 2 (bottom-right), caption: `But the Torah is basically a few short stories about Creation and the distant past followed by a long and intricate biography of Moses. Why would God care so much about one Israelite guy that He would lovingly sketch out his story long before the first day rose upon the universe in which that guy was to live?`
- Panel 3, 1 (top-left), caption: `There’s another episode in the Talmud, one where Moses is ascending Mt. Sinai to receive the Torah.`
- Panel 3, 2 (top-center), Angels, dual-tail speech balloon: `Who’s he? Some random mortal nobody! We’re angels! Give it to us!`
- Panel 3, 3 (bottom-left), caption: `Moses argues that the people of Israel are sinful and so need it more. The angels accept his reasoning.`
- Panel 4, 1 (top-left), caption: `Moses doesn’t say:`
- Panel 4, 2 (top-right), Moses, scalloped thought balloon (cool pale tint): `Uh, guys, have you even read the Torah? Four of the five books are totally about me, personally. There’s even a section describing how God gives me the Torah, in the Torah. How can you challenge my right to have my own biography?`
- Panel 4, 3 (bottom), caption: `The rabbis explain this by dividing “Torah” into the historical Torah, meaning the records of Moses’ life – and the legal Torah, meaning the ritual code. God wrote the legal Torah beforehand. The angels wanted the legal Torah for themselves. But that doesn’t work either. Take a look at the legal Torah and it’s all sorts of rules about which kinds of animals to eat and which close relatives are too close to have sex with. This also seems like the sort of thing you don’t necessarily need to have finished 974 generations before you create the world. And it also seems like the sort of thing that angels don’t have to worry about. So what’s up?`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing, mature semi-realistic European faces, natural over-the-shoulder and environmental camera blocking, and full-bleed anchor panels where noted, painted in Juanjo Guarnido's bright, fresh, colorful hand-painted watercolor palette on cold-press paper with organic granulation and subtle watercolor texture, without a dark yellow-sepia cast. Portrait 2:3 comic page (`2048 × 3072 px`) with warm cream paper margins (`#F8F1E2`) and clean gutters. Layout: A newspaper across the top, a wide view of the scroll in darkness, then Sinai beside a close-up of Moses. Light and colour: Newsprint grey and warm desk wood at the top, spilling into celestial lapis, gold leaf, and desert ochre below. Panel 1 (full width, 21% of page height, from the top; its lower edge dissolves in gold filigree and ink into Panel 2): A cheaply printed alternative newspaper lies open on a cluttered desk with diegetic headline `THE CODE OF THE WORLD`. Its illuminated article illustration spills off the page in gold filigree and ink into Panel 2. Panel 2 (full width, 27% of page height, starting 21% down; borderless): Blackness before Creation. A single shining Torah scroll unrolls diagonally through the void, illuminated with tiny painted scenes from one man's life. Panel 3 (left, 52% of page width, 52% of page height, starting 48% down): Mount Sinai: a crowd of splendid, winged, indignant angels looms over one small, dusty, grey-bearded Moses ascending the rocky slope. Panel 4 (right, 48% of page width, 52% of page height, starting 48% down): Close on Moses positioned center-left with one eyebrow wryly raised, politely holding something back; open sky/wash at upper-right and a clean muted lower band across the bottom of the panel. Character locks: No recurring main-cast character cards appear on this page; draw mature, finely inked semi-realistic European historical and Biblical figures. Continuity and physicality locks: Keep the diegetic newsprint headline `THE CODE OF THE WORLD` legible in Panel 1; body copy beneath it is blurred grey lines, not readable sentences. Keep the gold-filigree and ink illustration spilling across the lower border of Panel 1 into Panel 2. Leave a generous calm dark-ochre/shadowed lower band (~38% of Panel 4 height) beneath Moses's portrait for the full legal-Torah rebuttal caption, and open upper-right sky/wash for his scalloped thought bubble. Filigree and gold leaf appear strictly on illuminated art, magic, and celestial machinery. Keep ONLY the diegetic newsprint headline `THE CODE OF THE WORLD` in Panel 1 (with blurred illegible newsprint columns beneath it). Everything else on the page is completely wordless painted artwork: omit all caption boxes, speech balloons, scalloped thought clouds, and lettering. This is an unlettered clean-art layer with calm, uncluttered background reserves painted right up to the panel borders for downstream programmatic lettering. Where any style benchmark page contains lettering, copy ONLY its fine-ink and watercolor painting style. Reserve calm quiet space clear of faces, hands, and focal props in these zones: Panel 1 upper-center strip (65% wide, 25% high) and lower-center strip (65% wide, 22% high) clear of the diegetic headline; Panel 2 upper-left cosmic dark space (48% wide, 40% high) and lower-right dark space (52% wide, 42% high) clear of the unrolling scroll; Panel 3 upper-left sky (45% wide, 20% high), upper-center/right sky above the angels' heads (60% wide, 26% high), and lower-left rocky ground (60% wide, 18% high); Panel 4 upper-left corner (32% wide, 12% high), upper-right sky (64% wide, 34% high), and the full lower band (92% wide, 38% high) clear of Moses's face and raised eyebrow. Output: `chapters/ch003/clean-art/page-001.png` (2048 × 3072 px).

## QC checklist
- Diegetic newsprint headline `THE CODE OF THE WORLD` is crisp in Panel 1, and gold filigree spills naturally from Panel 1 into Panel 2.
- Moses looks wry, patient, and funny — never foolish — with ample calm space in Panel 4's upper-right and lower band for his thought bubble and the legal-Torah caption.
- Reading order in Panel 4 strictly places `Moses doesn’t say:` -> Moses's thought bubble -> the rabbis' legal-Torah rebuttal caption at the foot.
- Art: completely wordless clean-art layer (apart from explicitly listed diegetic scene elements), with all quiet-space reserves clear of faces, hands, and key props.
- Style: authentic fine-ink and hand-painted European watercolor finish matching the three original benchmark pages, with warm cream `#F8F1E2` margins (or true edge-to-edge bleed where full-bleed).
- Lettering: every listed line in `Text directives` is present, verbatim, correctly spelled, and in strict left-to-right, top-to-bottom reading order.
- Saved wordless clean art to `chapters/ch003/clean-art/page-001.png` at `2048 × 3072 px`, and lettered page to `chapters/ch003/finished-pages/page-001.png` after archiving superseded versions.
