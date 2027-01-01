# Director Brief — ch003, Page 003

## Page purpose
Define kabbalah and the fractal shape of Adam Kadmon, then show how Biblical archetypes recur split or merged across Chinese and American history (Confucius/Mencius, Moses+Adam=Washington, Adams/Braintree).

Emotional turn: Pattern becomes worldview, playfully proven across civilizations.

## Source trace
- `source/chapters/ch007.txt:L40-L55`
- Story beats: info-203

## Reference lock
- Style guide: `visual-bible/style.md`
- Style benchmarks (painting style only; ignore any lettering in these pages):
  - `chapters/ch002/finished-pages/page-008.png`
  - `chapters/ch005/finished-pages/page-006.png`
  - `chapters/ch006/finished-pages/page-001.png`
  - `visual-bible/style-bakeoff/hybrid-blacksad-monstress-v2/scene-3-apollo8-omens.png` (cosmic/epic watercolor benchmark)
- No character reference required: no recurring main-cast characters appear on this interlude page.
- Historical/Biblical figures (uncarded): Confucius & Mencius, Moses, George Washington (both adult general and earnest boy with father), Adam & Eve.
- Setting set-012. Ornate explainer art: fine-ink European watercolor illuminated-manuscript and stained-glass style with gold leaf.
- Art output, unlettered (`2048 × 3072 px`): `chapters/ch003/clean-art/page-003.png`
- Finished page, after programmatic lettering: `chapters/ch003/finished-pages/page-003.png`

## Existing clean-art status
Existing native `2048 × 3072` wordless art in `chapters/ch003/clean-art/page-003.png` is KEPT under Option A1 (archive original and run `visual-bible/typography/lettering/art-fixes/match_paper.py` to normalize margins from `#F4E5CA` to house cream `#F8F1E2` before re-lettering; no redraw required unless re-generating from scratch).

## Page layout
Portrait 2:3 graphic novel page at native `2048 × 3072 px`, read left to right and top to bottom, with warm cream paper margins (`#F8F1E2`) unless a panel is explicitly full-bleed. Keep faces, key props, and quiet lettering reserves at least 5% inside every edge.

Wide top Adam Kadmon banner, two equal middle panels side by side (China and Red Sea/Delaware), and a wide bottom panel (cherry tree and Eden echo).

- Panel 1: full width, 30% of page height, from the top.
- Panel 2: middle-left, 48% of page width, 30% of page height, starting 32% down.
- Panel 3: middle-right, 48% of page width, 30% of page height, starting 32% down.
- Panel 4: full width, 30% of page height, starting 64% down.

## Panel directives
Light and colour: Deep starry cosmic indigo and gold leaf at top, misty ink-and-gold Chinese wash at middle-left, dramatic crimson-blue historical contrast at middle-right, and warm pastoral Colonial greens with faint golden Eden shimmer at bottom.

- Panel 1: wide, frontal angle. A fractal golden silhouette of Adam Kadmon against deep starry space whose luminous body resolves into nested vignettes—a domed temple, a glowing spiral galaxy, and a winding river of history.
- Panel 2: medium two-shot, eye-level angle. Ancient China in misty ink-and-gold wash: dignified bearded Confucius speaking beside his younger successor Mencius unrolling a scroll with brush in hand.
- Panel 3: split medium-wide, low three-quarter angle. Split painterly echo—Moses parting the Red Sea on the left, George Washington standing in the prow of a boat crossing the icy Delaware with soldiers on the right.
- Panel 4: wide, eye-level angle. Young George Washington standing beside a felled cherry tree holding a hatchet, looking earnestly up at his father, while a faint golden echo of Adam pointing toward Eve beneath the Tree of Knowledge shimmers behind them.

Continuity and physicality locks:
- Option A1 lock: Gebron & Eleazar (`L40`) and the fractal Adam Kadmon explanation (`L41`) live cleanly on Page 3 Panel 1 and are NOT duplicated on Page 5.
- Paper margins must match house cream `#F8F1E2` (fixing the `#F4E5CA` warm tan margin on the existing clean-art via `match_paper.py`).

## Text directives
These words are added after the art is painted using the programmatic 6-voice lettering pipeline (`visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md` and `visual-bible/typography/lettering/letter_page.py`). They are NOT painted into the clean art — do NOT pass them to the image generator.

- Panel 1, 1 (top-left), caption: `Gebron and Eleazar define kabbalah as “hidden unity made manifest through patterns of symbols”. Anyone who dismisses this as coincidence will soon find the coincidences adding up to an implausible level. The kabbalistic perspective is that nothing is a coincidence. We believe that the universe is fractal.`
- Panel 1, 2 (bottom-right), caption: `It has a general shape called Adam Kadmon, and each smaller part of it, from the Byzantine Empire to the female reproductive system, is a smaller self-similar copy of that whole. Sometimes the copies are distorted, like wildly different artists interpreting the same theme, but they are copies nevertheless.`
- Panel 2, 1 (top), caption: `Chinese history starts with a lawgiver named Confucius, and there is no M-sound-followed-by-two-S-sounds in his name. A sign that the structure has failed? No. Confucius gave the laws, but they did not achieve prominence until they were recorded and interpreted by his successor Mencius.`
- Panel 3, 1 (top), caption: `Other times two separate people in the Bible get merged into a single character. Consider Moses and Adam—merged into the person of George Washington.`
- Panel 3, 2 (bottom), caption: `It is Washington who leads the Americans to freedom, destroys the British army by crossing the Delaware, gets the Constitution, and serves as the first leader of the American people.`
- Panel 4, 1 (top-left), caption: `But it is also Washington who transgresses his father’s command not to touch a fruit tree. Adam tries to deflect blame (“It was the woman who bade me eat”) but Washington humbly accepts it (“I cannot tell a lie, Father, I cut down the cherry tree”). Thus Israel is born fallen, but America is born pure, a “shining city on a hill”.`
- Panel 4, 2 (bottom-right), caption: `Washington’s successor was named “Adams” and came from Massachusetts. Note that the Biblical Adam was created beside the Tree of Knowledge, and John Adams was born in Braintree.`

## Image2 prompt
Monstress-first cinematic graphic novel art with refined fine-ink character drawing, mature semi-realistic European faces, natural over-the-shoulder and environmental camera blocking, and full-bleed anchor panels where noted, painted in Juanjo Guarnido's bright, fresh, colorful hand-painted watercolor palette on cold-press paper with organic granulation and subtle watercolor texture, without a dark yellow-sepia cast. Portrait 2:3 comic page (`2048 × 3072 px`) with warm cream paper margins (`#F8F1E2`) and clean gutters. Layout: Wide top Adam Kadmon banner, two equal middle panels side by side (China and Red Sea/Delaware), and a wide bottom panel (cherry tree and Eden echo). Light and colour: Deep starry cosmic indigo and gold leaf at top, misty ink-and-gold Chinese wash at middle-left, dramatic crimson-blue historical contrast at middle-right, and warm pastoral Colonial greens with faint golden Eden shimmer at bottom. Panel 1 (full width, 30% of page height, from the top): A fractal golden silhouette of Adam Kadmon against deep starry space whose luminous body resolves into nested vignettes—a domed temple, a glowing spiral galaxy, and a winding river of history. Panel 2 (middle-left, 48% of page width, 30% of page height, starting 32% down): Ancient China in misty ink-and-gold wash: dignified bearded Confucius speaking beside his younger successor Mencius unrolling a scroll with brush in hand. Panel 3 (middle-right, 48% of page width, 30% of page height, starting 32% down): Split painterly echo—Moses parting the Red Sea on the left, George Washington standing in the prow of a boat crossing the icy Delaware with soldiers on the right. Panel 4 (full width, 30% of page height, starting 64% down): Young George Washington standing beside a felled cherry tree holding a hatchet, looking earnestly up at his father, while a faint golden echo of Adam pointing toward Eve beneath the Tree of Knowledge shimmers behind them. Character locks: No recurring main-cast character cards appear on this page; draw mature, finely inked semi-realistic European historical and Biblical figures. Continuity and physicality locks: Option A1 lock: Gebron & Eleazar (`L40`) and the fractal Adam Kadmon explanation (`L41`) live cleanly on Page 3 Panel 1 and are NOT duplicated on Page 5. Paper margins must match house cream `#F8F1E2` (fixing the `#F4E5CA` warm tan margin on the existing clean-art via `match_paper.py`). Filigree and gold leaf appear strictly on illuminated art, magic, and celestial machinery. Completely wordless painted artwork: omit all writing, scroll lettering, speech balloons, caption boxes, and sound effects. This is an unlettered clean-art layer with calm, uncluttered background reserves painted right up to the panel borders for downstream programmatic lettering. Where any style benchmark page contains lettering, copy ONLY its fine-ink and watercolor painting style. Reserve calm quiet space clear of faces, hands, and focal props in these zones: Panel 1 upper-left starry sky (48% wide, 35% high) and lower-right starry space (40% wide, 42% high); Panel 2 upper misty sky (92% wide, 32% high) above Confucius and Mencius; Panel 3 upper sky (92% wide, 25% high) and lower foreground water/shore (92% wide, 22% high); Panel 4 upper-left foliage/sky (56% wide, 30% high) and lower-right grass/shadow (36% wide, 32% high). Output: `chapters/ch003/clean-art/page-003.png` (2048 × 3072 px).

## QC checklist
- Existing `2048 × 3072` `clean-art/page-003.png` paper borders normalized to house cream `#F8F1E2` via `match_paper.py`.
- Gebron & Eleazar (`L40`), `from the Byzantine Empire to the female reproductive system` (`L41`), and `(“It was the woman who bade me eat”)` (`L48`) all appear verbatim on Page 3.
- Zero duplication of `L40–L41` on Page 5.
- Art: completely wordless clean-art layer (apart from explicitly listed diegetic scene elements), with all quiet-space reserves clear of faces, hands, and key props.
- Style: authentic fine-ink and hand-painted European watercolor finish matching the three original benchmark pages, with warm cream `#F8F1E2` margins (or true edge-to-edge bleed where full-bleed).
- Lettering: every listed line in `Text directives` is present, verbatim, correctly spelled, and in strict left-to-right, top-to-bottom reading order.
- Saved wordless clean art to `chapters/ch003/clean-art/page-003.png` at `2048 × 3072 px`, and lettered page to `chapters/ch003/finished-pages/page-003.png` after archiving superseded versions.
