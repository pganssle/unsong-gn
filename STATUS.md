# Project status

Last updated: 2026-12-26. Update this file whenever a page, chapter, or decision changes state.

Read this first, then `docs/review-checklist.md`, `visual-bible/style.md`, `comic-plan.md`, and `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`.

## Who decides what

| Decision | Who |
|---|---|
| Finished pages, finished chapters, and the look of the book | The project owner. Only the owner creates `chapters/chNNN/APPROVED`, and no chapter has one yet. |
| Staging: rooms, seats, cameras | Two reviewers, once both agree. The owner delegated this on 2026-12-25. |
| Lettering fixes and repeat reviews of the lettering | The team. No need to ask each time. |
| Scripts | **Undecided.** The owner hasn't said whether they want to see scripts first. Don't move past the script stage of a new chapter until they do. |
| Uploading or publishing anything | The project owner. See `rights/PROJECT_RIGHTS.md`. |

## Where each chapter stands

| Comic chapter | State |
|---|---|
| ch001 | 6 finished pages with baked-in lettering. Waiting for the owner's approval. |
| ch002-ch005 | 14, 13, 6, and 13 finished pages. Most have baked-in lettering in an older style. |
| ch006 | 17 lettered pages exist, though most of the art will be redone. See below. |
| ch007 | The script has been reviewed, and nothing after it has been released. `visual-bible/seating/ch007-bedroom.md` is a provisional floor plan that nobody has agreed on. |
| ch008-ch018 | Planned in `comic-plan.md`. |

## Chapter 6 in detail

Pages 2-17 were painted over 3D views, which made them come out flatter and more cartoonish than the earlier chapters while letting the rooms take over from the people. The owner rejected that look.

Under the current approach, people come first: painting style comes directly from the three benchmark pages, and 3D views only keep the rooms and character positions consistent. See `docs/review-checklist.md` for the full rules.

| Page | State |
|---|---|
| 1 | Keep. It is one of the three style pages. |
| 3 | New art is in `clean-art/`, and the owner is reported to like it. Still to fix: the stair landing and banister in panel 4 do not make sense, panel 1 has two doormats, panel 4 has a hallway where there should be a wall and the front door, and the banner in panel 2 is too small and has a fringe. `finished-pages/page-003.png` still shows the old art, and its lettering layout is for the old art too. |
| 10 | A people-first test is in `visual-bible/tests/ch006-page-010-people-first/`. Claude and Codex both asked for fixes to the room, the table, the chair and the panel heights. |
| 2 | The brief and script have been rewritten with six panels and the people first. It has not been painted yet, and its old lettering layout is archived. |
| 14 | A test has been painted. The style and the kitchen are right, though the people are too small and Ana is in the wrong seat in panel 4. The current file in `clean-art/` is still the older, flat one. |
| 4, 11 | The briefs have been rewritten with the people first, and are being reviewed. Page 11's script and panels also follow the owner's notes, as passed on by Gemini. Its old lettering layout is archived. |
| 5-9, 12, 13, 15-17 | Old, flat art. Compare each page with its earlier version before repainting, and do not start until the owner approves the approach. |

Once the art is settled, a few lettering fixes are still queued for `ch006`:

- Pages 5 (panel 2), 8 (panel 3), and 9 (panel 4) have balloons in the wrong reading order.
- Pages 4, 5, 6, 8, 12, 16, and 17 have some tails that run into hair or a face, or don't clearly point at the speaker. See the tail rule in `docs/review-checklist.md`.
- Page 16, panel 1: the third balloon should sit lower.

## Smaller jobs for later

- Replace the baked-in lettering in ch001-ch005 with the programmatic lettering system.
- Remove the square brackets around telepathy in the ch002 and ch003 scripts, while keeping Nixon's `"[expletive deleted]"`.
- Polish ch002 page 13, and redraw ch003 page 13, panel 3 so it reads in the right order.
- Give verse its own lettering style.
- Check ch005 pages 6-13 against the floor plans, and recheck the `qc-report.json` files because some of them are older than the current pages.

## Questions for the project owner

1. Should scripts go to them before the storyboard starts?
2. Is the look of ch006 page 3 right for the rest of the chapter?
3. The five questions under "Decisions needed" in `comic-plan.md`, including whether 6 pages is enough for ch001.
