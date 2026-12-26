# Independent Opus judge: lettering verdict, round 2 (2026-12-25)

A new judge, which had not seen round 1. It judged `finalists/finalist-A-unsong-comic-v5-hires.png`, `finalists/unsong-v5-stress-test.png` and UnsongComic v5. This is its report, lightly reformatted. Figures are measured unless marked "judgement". Claude's own checks are at the end.

## Verdict: NEEDS_FIX, about 80% sure
One must-fix, in the scripture setting. Speech, captions and telepathy would pass today, with the should-fix items left open.

## Faults, worst first
1. **Must fix: scripture drop capital (stress test, box 6).** The red A's foot touches the "t" of "that", so it reads "Athat". The A ends 11 px above the second line's baseline. Lower it about 11 px onto line 2's baseline, and start line 2 at least 8 px right of its foot. Line 1 can stay closer.
2. **Should fix, before the batch: two captions are too tall ("ERICA LOWRY", "Bill Dodd").** They have 49 px above and below, but 24-27 px at the sides. Break to three lines: "ERICA LOWRY: our fearless / leader, and editor of the / *Stevensite Standard.*" and "Bill Dodd and Karen Happick / came through the door / arm in arm." Rule for the book: choose breaks that fill the inherited box, with vertical space no more than about 1.3x cap height.
3. **Should fix: uneven letter spacing in speech.** In WORRIED and WORK, O and R sit 0-1 px apart; the font specifies about 2 px. FOR is also tight. The likely cause is letters placed on whole pixels. Render speech at 4-8x and scale down, or use fractional positioning with hinting off.
4. **Should fix: speech size isn't locked.** The page matches 29 px on 34 px leading; the stress test uses 30 on 36. Choose one: 30/36 where balloons allow, otherwise 29/34 everywhere.
5. **Should fix before the page that needs it: missing characters.** No accented letters, nor # * @ + =. Add them to both cuts, and make the renderer stop on any missing character.
6. **Should fix: Aaron's telepathy against Uriel.** The fills and gold borders are almost identical. Judgement: the lettering, ornate frame and dots are enough if Aaron's real frame is as ornate as Ana's. Never use the plain stand-in. Proof one page with both voices.
7. **Optional.** "Love of my life" and "She was reading" have 41-47 px on the right against 23-24 px on the left. TT and TY are very tight in the font (10-15 units; most pairs are about 80), so add about 30. A Roman numeral I standing alone ("BOOK I"), and I in dotted initials, gets crossbars: type lowercase i there. Aaron's fourth line is pinched, but reads well by sense. Erica's tail points at the back of her hair, and Aaron's is a plain spike; neither stops the book.

## Keep
The custom font's rhythm, stems (13.4% of cap height) and Bold Italic; the crossbar rule; brackets, numbers, ?! and double dashes; the balloon fit; Futura Book on parchment (contrast about 14:1); Ana's telepathy. No legible old lettering or stray marks.

## Size
Screen: yes. On a 1080-high display the full page is readable but small; at 1440 it is comfortable. Print at 6.67 x 10 in: yes for speech (6.8 pt); narration and telepathy are at the lower limit, so test-print first and consider 5-8% larger. Re-set the type as vector or at 600 dpi or more.

## Not checked
Uriel, scripture and Aaron's telepathy on finished art; bold italic, long speeches, shouts and whispers on a real page; a physical print or a real tablet; the page's rendering code.

## Claude's checks
- 1: confirmed by eye. The A touches the "t".
- 5: confirmed. A search of the whole novel found these characters that the font lacks: @ ^ _ = + * # Á Í Ñ Ú Ë. Hebrew letters are missing too.
