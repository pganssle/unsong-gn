# Workspace workflow and agent guidelines

This workspace adapts *Unsong* (by Scott Alexander) into a private, non-commercial graphic novel using the `novel-to-comic` workflow from `github.com/lhfer/codex-novel-to-comic-studio` at commit `7c64ef9`, installed locally under `.agents/skills/codex-novel-to-comic-studio/`.

Read `STATUS.md` first at the start of a session to see where each chapter stands, what is finalized, and what is queued next.

## Paths: skill vs. workspace

The upstream skill scripts and role guides are in `.agents/skills/codex-novel-to-comic-studio/`. Run validators with `python3 .agents/skills/codex-novel-to-comic-studio/TOOLS/<script>.py ...` using workspace-relative paths, and leave the cloned skill repo unmodified so it is easy to update.

Project state and outputs are at the workspace root:

- `STATUS.md` (live chapter-by-chapter state and open queue)
- `config/user-preferences.json`
- `rights/PROJECT_RIGHTS.md`
- `story-bible/`, `comic-plan.json`, `comic-plan.md`, `plans/`
- `visual-bible/` (`style.md`, `covers/`, `seating/`, `staging/`, `characters/`, `settings/`, `reference-cards/`, `typography/`)
- `chapters/chNNN/` (`chapter-plan.md`, `script.md`, `storyboard.json`, `director-briefs/`, `clean-art/`, `finished-pages/`)
- `scripts/build_release.py` and `Makefile`
- `output/` (gitignored release builds)

## Splitting work by capability

One person or agent can run the entire workflow sequentially, or you can split it by capability depending on the machine and tools available:

- Writing and storyboarding: draft chapter plans, scripts (faithful to Scott Alexander's prose — preserve verbatim arguments, jokes, and recurring refrains, adding pages when text-heavy interludes need room; apply show-don't-tell strictly to visible action, outfits, and scenery that the art already depicts), storyboards, and director briefs. Keep story, script, storyboard, and director-brief checks serial.
- 3D staging (Blender): build reusable 3D rooms and adult-proportioned (`~6.7` heads excluding hair) camera views in `visual-bible/staging/` for recurring interiors and ensemble scenes.
- Illustration: generate wordless `2048 × 3072` clean art into `chapters/chNNN/clean-art/page-NNN.png`, anchored directly to the original style benchmark pages rather than chaining newly generated pages as style refs. As of 2026-12-28, Codex does not reliably reproduce the exact house art style from scratch whereas Nano Banana does, so use Nano Banana for first drafts and full-page recompositions; Codex *may* be used for surgical edits on existing art when it preserves the original style and palette. Parallel page generation is safe once director briefs pass `check_director_briefs.py` and each worker owns a disjoint page. Keep the literal `Image2 prompt` heading in `page-NNN-director-brief.md` because `check_director_briefs.py` expects it verbatim.
- Programmatic lettering and independent review: measure text fit with `visual-bible/typography/lettering/plan_page.py`, render final lettered pages into `chapters/chNNN/finished-pages/page-NNN.png` via `letter_page.py`, and check them against `docs/review-checklist.md`. Assign one owner per page so concurrent lettering runs do not overwrite each other.

## Review gates and approvals

- Scripts: do not block on human review unless explicitly asked (check `STATUS.md` for any open hold on new chapters); run an internal canon, fidelity, and cold-reader check verifying that Scott's arguments, jokes, extended metaphors, comedic back-and-forths, and recurring refrains are preserved verbatim (adding pages rather than abridging text), that every punchline and reference makes sense to a reader who has never read *Unsong*, and that show-don't-tell is applied strictly to literal visible art.
- 3D staging: staging can move to illustration once two independent checks, or one thorough self-check against the floor plan and camera tightness, agree on geometry and clearance.
- Finished pages and chapters: the human project owner approves finished pages and chapters. `chapters/chNNN/APPROVED` is created only by the user.

## Archiving old renders

Whenever a character or setting reference card, clean-art page, layout, or finished comic page is redrawn or replaced, archive the old version first instead of deleting or overwriting it. Move superseded reference cards to `visual-bible/archive/reference-cards/` and superseded chapter files to `chapters/chNNN/archive/` before writing the new file.

## Language, paths, and hygiene

Follow `config/user-preferences.json` for `target_language`, `reading_direction`, `page_size_px` (`2048 × 3072`), and `forbid_text_in_finished_pages: true`. Never commit absolute paths or absolute symlinks, and verify with `make check`.
