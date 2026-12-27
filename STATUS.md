# Project status

Last updated: 2026-12-27. Update this file whenever a page, chapter, or decision changes state.

Read this first, then `docs/review-checklist.md`, `visual-bible/style.md`, `comic-plan.md`, and `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`.

## Who decides what

| Decision | Who |
|---|---|
| Finished pages, finished chapters, and the look of the book | The project owner. Only the owner creates `chapters/chNNN/APPROVED`, and no chapter has one yet. |
| Staging: rooms, seats, cameras | Two reviewers, once both agree. The owner delegated this on 2026-12-25. |
| Lettering fixes and repeat reviews of the lettering | The team. No need to ask each time. |
| Scripts | The team. Gemini reported on 2026-12-26 that the owner doesn't want to review scripts. |
| Uploading or publishing anything | The project owner. See `rights/PROJECT_RIGHTS.md`. |

## Where each chapter stands

| Comic chapter | State |
|---|---|
| ch001 | 6 finished pages with baked-in lettering. Waiting for the owner's approval. |
| ch002-ch005 | 14, 13, 6, and 13 finished pages. Most have baked-in lettering in an older style. |
| ch006 | All 17 pages have people-first art and lettering, with some fixes open. See below. |
| ch007 | All 12 pages are painted and lettered, but not committed or approved. Claude's review (2026-12-27) asks for fixes before the owner sees them. The main one is that Ana's clothes change from page to page. |
| ch008 | All 12 pages are painted and lettered, but not committed or approved. Claude's review (2026-12-27) asks for a short list of fixes. |
| ch009-ch018 | Plan, script, storyboard and people-first briefs are written and pass the checks (2026-12-27): 16, 8, 8, 10, 11, 17, 12, 11, 10 and 14 pages, 117 in all. That's the end of Book I. Every image prompt now says what each person wears. Nothing is painted yet. |

## Chapter 6 in detail

Pages 2-17 were painted over 3D views, which made them come out flatter and more cartoonish than the earlier chapters while letting the rooms take over from the people. The owner rejected that look.

Under the current approach, people come first: painting style comes directly from the three benchmark pages, and 3D views only keep the rooms and character positions consistent. See `docs/review-checklist.md` for the full rules.

| Page | State |
|---|---|
| 1 | Keep. It is one of the three style pages. |
| 3 | People-first art is lettered and in place. Still to fix in the art: panel 1 has two doormats, panel 4 has a hallway where there should be a wall and the front door, and the banner in panel 2 is too small. |
| 10 | People-first art is lettered and in place. Still to fix in the art: Zoe's yud, the chair beside Ana in panel 3, and Ally's shirt, which should be the coral blouse. |
| 14, 16 | People-first art is lettered and in place. The people on page 14 are still a little small. |
| 2, 4-9, 11-13, 15, 17 | People-first art is lettered and in place (2026-12-26). Claude has reviewed it, and the fixes below are open. |

Open fixes from the review of 2026-12-26:

- Erica's T-shirt has lettering on pages 15 and 16, copied from the reference card. Fix the card first.
- Page 8, panel 3: plates and glasses should be soup bowls and mugs, because the pasta arrives on page 9.
- Page 13, panel 4: the big balloon covers Aaron's hand and hair and runs over the panel border.
- Page 17, panel 3: Aaron and Ana are kneeling, but they were standing on page 16.
- Page 2, panel 2 and page 17, panel 2: the tail touches the speaker's face.
- Smaller: Erica's jacket comes off on page 5, panel 3 and page 9, panel 1. Zoe's yud is missing on pages 5, 6 and 9. Bill's T-shirt is cream on page 6, panel 3.

The owner has not approved the chapter yet.

## Smaller jobs for later

- Replace the baked-in lettering in ch001-ch005 with the programmatic lettering system.
- Remove the square brackets around telepathy in the ch002 and ch003 scripts, while keeping Nixon's `"[expletive deleted]"`.
- Polish ch002 page 13, and redraw ch003 page 13, panel 3 so it reads in the right order.
- Give verse its own lettering style.
- Check ch005 pages 6-13 against the floor plans, and recheck the `qc-report.json` files because some of them are older than the current pages.

## Questions for the project owner

1. Should scripts go to them before the storyboard starts?
2. The five questions under "Decisions needed" in `comic-plan.md`, including whether 6 pages is enough for ch001.
