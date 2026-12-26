# Independent judge, round 4: NEEDS_FIX (about 80% sure)

A new Opus judge that hadn't seen earlier verdicts. It reviewed five pages in `finalists/`: `proof-ch002-p07-clean-art-v10`, `proof-ch002-p13-aaron-telepathy-v8`, `proof-ch003-p07-uriel-v8`, `proof-ch003-p13-scripture-uriel-v8` and `proof-ch006-p08-voiceover-v2`, plus the custom fonts and boxes 1 and 2 of the v7 stress test. The files didn't change during the review.

## Must fix
1. **System: some tails join their balloon with a spur.** On ch006 p08 "Yes. Unsong" near (1405, 2530) and ch003 p07 "Father said" near (646, 500), a corner of the tail's base sticks out 7 px above the outline. 2 of 9 freely drawn balloons. Fix: both base points at least 12 px inside the balloon, one merged shape, and only that shape outlined.

## Should fix
2. **System: Uriel's word spaces are tight and uneven**, worst before T and Y (7 px against 11-15 px). Fix: no kerning across spaces, about 4 px more per space, and 3 px more before T and Y.
3. **ch003 p07 "Please?":** the tail ends in a cloud, 275 px from Sohu. Run it down the left of the plaque to near (310, 1780).
4. **ch003 p13 panel 3:** "I can help!" is left of and level with Uriel's second plaque, but comes after it. Older art, so fix it on a redraw. On new pages, never put a reply left of and level with the line before it.
5. **ch002 p07 "Aaron! I was"** is cramped (24 px at the sides, 21 px above and below). System minimum: 35 px at the sides, 24 px above and below.

## Optional
6. The speech font has no Ü, Ö, Ç, È, Å, Æ, ¿ or ¡. The existing scripts don't need them.
7. The crossbar rule fires inside abbreviations (A.I., H.I.V.) and not on lowercase input.
8. Commas and apostrophes are thin: about 73 units against 110 for letters. Try 90.
9. Small page points: "No. There's" (ch006 p08) is 9 px from the panel border; "I'll enjoy" (ch003 p13) sits 7 px high; "right?" is alone on a line (ch002 p13); loose gap before the closing quotation mark in verse 6 (ch003 p13); sung words could go up to 36 px; full stops after "Fluke" and "Stevensite Standard" aren't in the script.

## Keep
Speech font, captions, telepathy, Uriel's size and plaques, scripture, singing, voiceover, clean-up of older art, and all sizes. The voices look like one book.

## Screen size
Comfortable on a tablet about 6 inches wide. Tiring as a whole page on a 1080 px monitor, so offer fit-to-width. A phone needs zoom.

## Not checked
Bold Italic for stress in a real balloon on a real page; print; real devices. Wording was compared by eye. (The lettering tool checks wording itself on pages it letters.)
