# Independent Opus judge: lettering verdict, round 1 (2026-12-25)

The judge saw the brief, both finalists, the stress test and the fonts, but no earlier reviews or messages. It judged `finalists/finalist-A-unsong-comic-v4-hires.png` (SHA-256 starts 5de54d31a08c). This is its report, lightly reformatted. Claude's own checks are at the end.

## Verdict on Finalist A: NEEDS_FIX
The typeface is close. The page isn't publishable as it stands.

## A or B: A, about 70% sure
Anime Ace sets 31% wider at equal cap height, so it needs bigger balloons or smaller type. B is the better-drawn font, but it reads as manga or superhero. A is quieter and suits the painted, European-looking art. If faults 5 and 6 won't be fixed, confidence drops to roughly even.

## Faults, worst first
1. **Old caption frames show behind all five new boxes (must fix).** On the Erica Lowry box the old frame stops about 50 px short of the new right edge and pokes out above and below. Letter onto clean art, or make each new box fully cover the old one. Use one 4 px border.
2. **Type is too small for print (must fix).** See Size. The stress test uses 30 px and the page uses 26 px, so the test flatters the page.
3. **The art is only 832 px wide, enlarged (must fix for print; not a lettering fault).** That is about 125 ppi at 6.67 inches. Get higher-resolution art. Keep the lettering as a separate vector layer, or at 600+ ppi, in 100% black overprinting.
4. **Aaron's balloon has a bad break (should fix).** Line 3 ends "DELAYED IN", with "PALO ALTO" below. Use two joined balloons: STUFF HAPPENED / AT WORK TODAY. Then: ALSO, THE CALTRAIN / WAS DELAYED IN PALO ALTO / FOR LIKE TEN MINUTES, / FOR KABBALISTIC REASONS.
5. **Font alignment errors (should fix, before lettering the book).** The dots of . , ! ? stop at -3 units, but straight letters reach about -54. Lower the dots by about 50. C, G, S and O are shorter than H (C 94%, O 97%). Scale them to 102-103%, keeping stroke weight.
6. **Apostrophes (must fix; easy).** WOULDN'T uses a straight apostrophe, telepathy a curly one. Convert all to ’. Loosen the I’ kern from -58 to about -25.
7. **The crossbar I depends on hand-typing (should fix).** "It", "If" or "Israel" typed normally gets the wrong I. Add a contextual-alternates rule, or convert the text by script.
8. **Aaron's telepathy and Uriel share almost the same container (should fix).** Always use the ornate scalloped frame and thought bubbles for telepathy. Keep Uriel square-cornered with a pointed tail. Test both on one real page.
9. **Caption padding is uneven (should fix).** Two-line boxes have about 43 px above and below, but 25-28 px at the sides. Size each box to its text, about 25 px all round.
10. **A caption break spoils the joke (should fix).** Use: Love of my life / and partner in Biblical / whale pun telepathy.
11. **Balloon tails are short and mismatched (should fix).** Curve both, and extend them to 50-60% of the distance to the mouth.
12. **Font finish (optional).** Enlarged, the strokes look mechanical. Don't use the font for titles or sound effects without redrawing. Alternates for E, S, L, N and T would help.
13. **Dash (optional).** The stress test uses a long dash; the brief requires `--`. Pick one.

## Leave alone
Stroke weight (12.7% of cap height); bold italic; square brackets; equal dialogue size, centring and leading in both balloons; Futura on parchment, left-aligned; Ana's telepathy frame, the best lettering on the page; Uriel's small capitals.

## Size
| | Now | Print (2048 px wide) |
|---|---|---|
| Dialogue | 26 px, 6.1 pt | 30-31 px, about 7-7.3 pt |
| Narration | about 28 px, 6.5 pt | 31 px |
| Telepathy | 31 px, 7.3 pt | 34-35 px |

Print: too small now. The targets are a judgement, not a measured standard. Screen: fine on a large tablet or zoomed in. If whole-page desktop reading matters most, use about 34 px. One master at 30-31 px serves both reasonably.

## Not checked or unsure
No scripture in the stress test. Aaron's ornate cream frame and the bold italic aren't shown on a real page. No physical print, and no published pages to compare. Test a long speech before locking the size. The font's H is 66% as wide as tall, below the brief's 72-82%; it reads well, so change the rule.

## Claude's checks of the main claims
- 1, 6 and 10: confirmed by eye. The frames were seen on the three boxes that were enlarged.
- 3: confirmed. A sampled area of the art is identical to the 832 px page enlarged.
- 5: confirmed. Dots stop at -3, H reaches -56, C is about 94% as tall as H.
- 4: this break was Claude's suggestion, and the judge is right that it splits "in Palo Alto".
