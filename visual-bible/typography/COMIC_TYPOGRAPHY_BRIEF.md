# Professional Comic Book Typography & Lettering Brief — *Unsong* Graphic Novel

**Purpose:** Publication-grade lettering specification and diagnostic audit for the *Unsong* graphic novel, grounded in authoritative comic lettering craft: Nate Piekos (*The Essential Guide to Comic Book Lettering* / Blambot *Comic Book Grammar & Tradition*), Todd Klein (*The DC Comics Guide to Coloring and Lettering Comics* / `kleinletters.com`), Richard Starkings & John "JG" Roshell (Comicraft / *Balloon Tales*), Rus Wooton (*Monstress*), Fonografiks (*Saga*), and Franco-Belgian *bande dessinée* (*Blacksad*).

---

## 1. Speech Balloon Lettering Craft

### 1.1 Line Shaping & Phrasing Breaks
- **Diamond / Lozenge Silhouette:** Speech text must be manually line-broken (soft returns, never blind auto-wrap) into a tapered **diamond or oval silhouette**—shorter top line, widest line(s) in the middle, shorter bottom line—so the text contour mirrors the curved interior of an oval balloon (Todd Klein; Nate Piekos).
- **No Widows or Orphans:** Never leave a single short word stranded alone on the first line (widow) or last line (orphan) of a balloon or caption (e.g., `"REASONS."` or `"ARM."` alone on a final line).
- **Respect Syntactic Phrasing:** Never split tightly bound grammatical units across a line break when avoidable (no stranding prepositions `AT/FOR/IN/OF/TO` or articles `A/AN/THE` from their nouns, no splitting proper names `PALO ALTO` or idioms `arm in arm`).
- **Word-Count Discipline:** Cap a single balloon at **~25 words** (ideally ≤ 4–5 lines). Split longer speeches into two linked balloons rather than shrinking the font. This is a guideline: a longer speech can stay in one balloon or box if it fits comfortably at the normal size. The user approved ch006 page 8 with 34 and 52 words unsplit.

### 1.2 Optical Balloon Padding, Fill Ratio & Unified Point Size
- **Uniform Optical Padding ("Air"):** Maintain a consistent cushion of white space around the entire text block equal to **at least 1.0–1.5× the cap height** between the outermost ink of any letter and the inner stroke of the balloon border. Target **60–72% interior width** and **55–68% interior height**.
- **Locked Unified Point Size:** Every normal-volume speech balloon across a page—and ideally across the entire book—**must use the exact same point size**. Never shrink one balloon by 1–2 pt to cram dialogue into a pre-drawn bubble (shrinking signals a whisper).

### 1.3 Stroke Weight, Proportions, Leading & Tracking
- **Stroke Weight (Stem-to-Cap Ratio):** Professional comic dialogue faces (*Anime Ace 2.0 BB*, *Digital Strip*, *Wild Words*) use a stroke thickness of **11–13.5% of cap height** (with subtle ~1.15–1.30:1 calligraphic modulation). Below ~9.5%, dialogue grays out next to comic inkwork.
- **Letterform Proportions:** Slightly condensed **72–82% width-to-height ratio** with a subtle **2°–5° forward slant**.
- **Leading:** **115–122%** of point size for all-caps comic dialogue.
- **Tracking & Kerning:** Keep global tracking near `0` (`-10` to `+10 / 1000 em`); rely on optical pair kerning.

### 1.4 Comic Punctuation & Grammar Conventions
- **Crossbar `I`:** Crossbar `I` **only** for standalone pronoun `I` and contractions (`I'M`, `I'LL`, `I'VE`, `I'D`). Plain barless `I` everywhere else (words, `IN/IT/IS`, Roman numerals, acronyms).
- **Emphasis:** True **Bold Italic** cut for emphasized dialogue words.
- **Ellipses:** Strictly three periods (`...`).
- **Double Dash (`--`):** Comic double-dash (no spaces) for abrupt interruptions/pivots; never semicolons in speech balloons.
- **Interrobang:** Always `?!` (never `!?`, never `!!`).

---

### 1.5 Placement rules (added after judging round 5)

`lettering/letter_page.py` checks the rules marked *(checked)*. Sizes are for a 2048 px page.

- **Sentence starts:** don't leave the first one to three words of a new sentence at the end of a line, unless the only alternative is a much worse shape. *(the tool prints a note)*
- **Panel borders:** keep every box at least 16 px from a panel line, or let it clearly cross the line. *(checked when the layout lists `panels`)*
- **Stacked plaques:** give them the same left and right edges.
- **Tails:** no longer than 260 px, and aimed at the speaker's head. *(checked)*
- **Balloon padding:** at least 35 px at the sides and 26 px above and below. *(checked)*
- **Replies:** never put a reply to the left of the line it answers and level with it.
- **Telepathy:** the dots lead toward the thinker, and every frame has them.
- **Punctuation:** follow the storyboard exactly. Don't add a full stop to a caption that has none.
- **Singing:** 36 px for Aaron and 40-42 px for the choir.

## 2. Narration / Caption Box Craft
- **Mixed-Case Modernist Sans (`Futura`) on Warm Parchment (`#F6ECD8`):** Pairs the modern Silicon Valley first-person narrator with the painted kabbalistic world while keeping crisp separation from Caslon Telepathy, U6 Caslon Uriel, and B1 Garamond Scripture.
- **Alignment:** Left-aligned ragged-right for multi-line prose narration (never forced block justification in narrow boxes); centered (or tight-cropped box) for 1-line nameplates (`ANA THURMOND`).
- **Padding & Leading:** `pad_x = 1.0–1.25×` cap height (`~10–13 px` at `832 × 1248 px`), `pad_y = 0.9–1.15×` cap height, leading **125–132%**.
- **Target Point Size & Long Narration:** On `2048 × 3072` pages, set standard narration captions at **`32–34 pt`** (`lead ~38–42`, typically `33/39` or `34/40`; set `"size"` and `"lead"` explicitly in new/revised layouts since `letter_page.py` retains `31/39` as a backward-compatible default for already-approved chapters). Use **`38–42 pt`** for chapter-ending or major dramatic beat captions. Never shrink captions down to `24–30 pt` to force a dense paragraph into one box; instead split multi-sentence narration across two balanced caption boxes (with `"stands_for"` on the first and `""` on the continuation) and/or lightly tighten redundant filler words (preserving every joke, argument, and punchline, recorded via `"stands_for"`) so the text sits comfortably at `32–34 pt`. Keep caption size uniform across a page.

### 2.1 Voiceover Box
Use this when a character's spoken words play over a scene that they aren't in, such as a memory, a video or an illustration.
- **Look:** rectangular box, no tail, pale cool white `#E8F0F7`, the same dark border as captions, set in the speech font (`UnsongComic`), left-aligned. The cool tint and the speech font keep it apart from Aaron's cream Futura narration.
- **Don't use it** when the speaker is nearby but out of view, such as someone shouting through a door. That is still a speech balloon, with its tail pointing to where the voice comes from.
- **In the script files:** `"type": "voiceover"` in `storyboard.json`, and `"style": "voiceover"` in `page-script.json`. Keep `off_panel` for a speaker who is nearby.

---

### 2.2 Sound Effects

Added on 2026-12-25 to match the effects already drawn on the older pages. The independent judge hasn't reviewed this style yet.

- **Letters:** the speech font in Bold Italic, thickened, with a dark ink outline. They are slightly uneven, grow along the word, and rise from left to right (7-10 degrees). Usual size 80-120 px on a 2048 px page.
- **Colour:** cream for ordinary sounds, such as a book or a door. Gold to orange for supernatural ones, such as a Name or a flaming sword.
- **Placement:** next to the source of the sound, never over a face, and at least 14 px from a balloon or caption. An effect may cross a panel line.
- **Wording:** exactly as in the storyboard's `sfx` list. `letter_page.py` won't save a page if one is missing. If the effect is already drawn in the art, list it under `elsewhere`.

## 3. Six-Voice Typographic Hierarchy for *Unsong*

**Current settings.** Pixels on a 2048 x 3072 page. `lettering/letter_page.py` applies them, except for scripture. Where older notes in this document differ, use these.

| Voice | Font | Size / line spacing | Container |
|---|---|---|---|
| Speech | `UnsongComic` Regular; Bold Italic for stress | 29 / 34 (singing 33 / 39) | White balloon with a curved tail |
| Narration | Futura Std Book; Oblique for titles | 32–34 / 38–42 (legacy default 31 / 39; closing beats 38–42) | Parchment box `#F6ECD8` |
| Voiceover | `UnsongComic` Regular | 29 / 34 | Cool white box `#E8F0F7`, no tail |
| Telepathy | Adobe Caslon Pro Regular | 34 / 40 | Gold frame: cream inside for Aaron, pale blue for Ana |
| Uriel | Adobe Caslon Pro Bold, small capitals | 42 / 50 (one line: 46) | Ivory plaque with a gold border; only his first plaque on a page has a tail, unless a later one could be mistaken for someone else's |
| Scripture | Adobe Garamond Pro | 32 / 37 | Printed on the book page, with a red first verse number and initial |

All lettering gets a 0.4 px softening and light paper grain, so that it doesn't look pasted onto the painting.

1. **Human Dialogue:** `UnsongComic` v3 (upgraded stroke mass + Bold Italic cut) **or** `Anime Ace 2.0 BB` — all-caps hand-lettered, pronoun-only crossbar `I`, centered diamond silhouette, unified point size.
2. **First-Person Narration (Aaron):** `Futura Std Book` (`12.5 px`) or `Futura Std Medium` (`12 px`) — mixed-case, *oblique* for publication titles (*Stevensite Standard*), warm parchment `#F6ECD8`, left-aligned ragged-right, 128% leading.
3. **Telepathy (Aaron ↔ Ana):** **Upright `Adobe Caslon Pro Regular`** (per user lock; no `[ ]` brackets) inside ornate scalloped Art Deco gold-filigree frame, centered diamond silhouette. *(Researcher note: `Adobe Caslon Pro Italic` also worth noting for judges, though user prefers upright Caslon.)*
4. **Archangel Uriel (LOCKED `U6`):** `Adobe Caslon Pro Bold` / `Semibold` Title-Case Small-Caps in pale ivory double-gilt plaques.
5. **Scripture / Book of Jezuboad (LOCKED `B1`):** `Adobe Garamond Pro` Classic Renaissance Bible with rubricated crimson drop-cap.
6. **Voiceover:** see section 2.1.

---

## 4. Concrete Fixes Applied in Finalist Pass (Page 16)
- **Unified dialogue point size** across both Erica's and Aaron's balloons.
- **True diamond shaping** in Erica's balloon (`AARON! I WAS` / `WORRIED YOU WOULDN'T` / `MAKE IT!`).
- **Zero preposition splits** in Aaron's balloon (`AT WORK` together, `FOR KABBALISTIC REASONS.` together) and zero border collisions.
- **Zero caption orphans** (`ignore everybody.`, `the door arm in arm.`), italic *Stevensite Standard* in Caption 1 (no trailing period, as in the storyboard), centered `ANA THURMOND`, generous `11 px` horizontal padding, and `128%` leading.
- **`UnsongComic` v3 upgrades:** `NIB_MAJOR=58.0, NIB_MINOR=45.0` (+21% stroke mass), `X_SCALE=1.18`, refined `PA`/`LA`/`N’T`/`I’M`/`I’LL`/`I’VE`/`BB` kerning, plus **`UnsongComic-BoldItalic.ttf`** emphasis cut.
