# *Unsong* graphic novel adaptation

## Copyright and derivative work notice

This repository is an unofficial, private, non-commercial derivative work adapting Scott Alexander's novel [*Unsong*](https://unsongbook.com/). All rights to the original story, text, and characters belong to Scott Alexander; see [rights/PROJECT_RIGHTS.md](rights/PROJECT_RIGHTS.md) for the workspace rights boundary. The source EPUB and extracted novel text are intentionally excluded from git.

## Current state

Read [STATUS.md](STATUS.md) before editing or rendering anything. It tracks which pages are final, which `ch006` pages need style-recovery repaints or lettering fixes, and where `ch007` stands.

## Repository layout

```text
├── AGENTS.md                   # Workflow rules, review gates, and archive policy
├── STATUS.md                   # Live chapter status, open fixes, and next steps
├── Makefile                    # Release, lettering, and hygiene targets
├── comic-plan.json / .md       # Book I: Genesis chapter plan (ch001-ch018)
├── config/                     # Project preferences (2048 × 3072 screen edition, style, review gates)
├── docs/                       # Review checklists and production notes
├── rights/                     # Rights boundary declaration
├── plans/                      # Books II-IV comic plans
├── story-bible/                # Characters, settings, plot beats, and book inventories
├── visual-bible/
│   ├── style.md                # Locked style guide, benchmarks, and 3D guardrail rules
│   ├── covers/                 # Book I cover art
│   ├── seating/                # Multi-character interior floor plans and seating charts
│   ├── staging/                # Tracked Blender 3D rooms and adult-proportion reference rigs
│   ├── characters/             # Locked character reference cards
│   ├── settings/               # Locked setting reference cards
│   ├── reference-cards/        # Relative symlinks to canonical character & setting cards
│   └── typography/             # Custom UnsongComic font, lettering brief, and layout pipeline
├── chapters/
│   └── chNNN/                  # Plans, scripts, storyboards, director briefs, clean art, finished pages
└── scripts/
    └── build_release.py        # Reproducible PDF, CBZ, and fixed-layout EPUB3 builder
```

### Untracked local files

Several directories and binaries stay on disk and out of git via `.gitignore`:

- `Scott Alexander - Unsong.epub` and `source/` hold the third-party source novel text.
- `output/` holds generated `.pdf`, `.cbz`, and `.epub` release files.
- `art_styles/` holds third-party reference comic archives.
- `.agents/` holds the cloned upstream `novel-to-comic` skill repo (`github.com/lhfer/codex-novel-to-comic-studio`, commit `7c64ef9`).
- `**/archive/`, `visual-bible/tests/`, and `visual-bible/typography/{finalists,page16-demos,tests}/` preserve superseded renders and exploratory tests locally per `AGENTS.md`.

### Restoring local-only dependencies

You only need these on a fresh checkout if you are running the director-brief validator or drafting new chapters from the novel text.

To enable the director-brief validator used by `make check`, clone the upstream skill repo and check out the pinned commit:

```bash
git clone https://github.com/lhfer/codex-novel-to-comic-studio.git .agents/skills/codex-novel-to-comic-studio
git -C .agents/skills/codex-novel-to-comic-studio checkout 7c64ef9
```

To extract `source/chapters/chNNN.txt` with matching chapter numbering and line numbers, put your local copy of the EPUB at the repo root as `Scott Alexander - Unsong.epub` and run the extractor:

```bash
python3 .agents/skills/codex-novel-to-comic-studio/TOOLS/parse_source.py "Scott Alexander - Unsong.epub" --out source
```

## Prerequisites

Building releases requires Python 3.12+, `pillow` (`pip install pillow`) for `scripts/build_release.py`, and system fonts resolved via `fc-match` for chapter dividers: `Liberation Serif` (Bold and Regular) or `DejaVu Serif`, plus `Noto Serif Hebrew` (Bold) for the Interlude Hebrew letter dividers (`א`, `ב`, `ג`, ...).

If you also want to run programmatic lettering with `letter_page.py` and `plan_page.py`, you'll need:

- `fonttools`, `numpy`, and `pillow`
- The tracked custom font at `visual-bible/typography/fonts/custom/UnsongComic-{Regular,BoldItalic}.ttf`
- System fonts resolved automatically via `fc-match` (with open-source fallbacks if commercial families are not installed, or explicit overrides via `UNSONG_FONT_CAPTION`, `UNSONG_FONT_CAPTION_ITALIC`, `UNSONG_FONT_TELEPATHY`, and `UNSONG_FONT_URIEL`):
  - `Futura Book` and `Futura Book Oblique` (narration captions; falls back to `Jost` / `Liberation Sans` / `DejaVu Sans`)
  - `Adobe Caslon Pro Regular` (telepathy; falls back to `Libre Caslon Text` / `EB Garamond` / `Liberation Serif`)
  - `Adobe Caslon Pro Bold` (Archangel Uriel plaques; falls back to `Libre Caslon Text` / `EB Garamond` / `Liberation Serif`)
  - `Adobe Garamond Pro Regular` and `Adobe Garamond Pro Bold` (Scripture plaques)

## Building releases

Run `make release` to build all per-chapter comic books and per-book graphic novel volumes into `output/`. You can also build individual targets or formats directly:

```bash
make chapters                                                        # output/chapters/unsong-chNNN.{pdf,cbz,epub}
make books                                                           # output/books/unsong-book-1.{pdf,cbz,epub}
python3 scripts/build_release.py --chapters ch001 --books book-1     # specific targets
python3 scripts/build_release.py --books book-1 --formats pdf        # single format
python3 scripts/build_release.py --books book-1 --include-galleries  # append reference-card gallery
```

Book volumes leave out the character and setting reference galleries by default because keeping them out avoids spoiling later chapters in the reading copy.

## Programmatic lettering and checks

Chapters `ch001`-`ch005` and `ch006/page-001.png` still have baked-in lettering in `finished-pages/`. From `ch006` onward, and for any earlier pages that get redrawn, wordless artwork goes in `chapters/chNNN/clean-art/page-NNN.png` and is lettered from a single canonical layout file at `visual-bible/typography/lettering/layouts/chNNN-pNNN.json` into `chapters/chNNN/finished-pages/page-NNN.png`.

To regenerate all programmatic pages, archiving replaced renders to `chapters/chNNN/archive/` automatically:

```bash
make letter
```

To verify that tracked files contain no absolute paths, that reference-card symlinks stay relative and valid, and that director briefs pass validation:

```bash
make check
```
