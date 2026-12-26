# *Unsong* graphic novel adaptation

This is an unofficial, non-commercial derivative work adapting Scott Alexander's novel [*Unsong*](https://unsongbook.com/). All rights to the original story, text, and characters belong to Scott Alexander; see [rights/PROJECT_RIGHTS.md](rights/PROJECT_RIGHTS.md) for the rights and distribution policy. Neither the source EPUB nor the extracted novel text is checked into git.

See [STATUS.md](STATUS.md) before editing or rendering anything — it tracks which chapters and pages are done, what still needs repainting or lettering fixes in `ch006`, and what is queued next.

## Repository layout

```text
├── AGENTS.md                   # Workflow rules, review gates, and archive policy
├── STATUS.md                   # Current chapter status, open fixes, and next steps
├── Makefile                    # Release, lettering, and check targets
├── comic-plan.json / .md       # Book I: Genesis chapter plan (ch001-ch018)
├── config/                     # Project preferences (2048 × 3072 screen edition, style, review gates)
├── docs/                       # Review checklists and production notes
├── rights/                     # Rights and distribution notice
├── plans/                      # Books II-IV comic plans
├── story-bible/                # Characters, settings, plot beats, and book inventories
├── visual-bible/
│   ├── style.md                # Style guide, benchmarks, and 3D guardrail rules
│   ├── covers/                 # Book I cover art
│   ├── seating/                # Multi-character interior floor plans and seating charts
│   ├── staging/                # Blender 3D rooms and adult-proportion reference rigs
│   ├── characters/             # Character reference cards
│   ├── settings/               # Setting reference cards
│   ├── reference-cards/        # Relative symlinks to canonical character and setting cards
│   └── typography/             # Custom UnsongComic font, lettering brief, and layout pipeline
├── chapters/
│   └── chNNN/                  # Plans, scripts, storyboards, director briefs, clean art, finished pages
└── scripts/
    └── build_release.py        # PDF, CBZ, and fixed-layout EPUB3 builder
```

### Ignored local files

The following files and directories are excluded via `.gitignore`:

- `Scott Alexander - Unsong.epub` and `source/` — the source novel and extracted chapter text.
- `output/` — generated `.pdf`, `.cbz`, and `.epub` releases.
- `art_styles/` — third-party reference comics.
- `.agents/` — the upstream `novel-to-comic` skill checkout (`github.com/lhfer/codex-novel-to-comic-studio`, commit `7c64ef9`).
- `**/archive/`, `visual-bible/tests/`, and `visual-bible/typography/{finalists,page16-demos,tests}/` — superseded renders and exploratory tests kept locally per `AGENTS.md`.

### Restoring optional local dependencies

You only need these on a fresh checkout if you want to run the director-brief validator or draft new chapters from the novel text.

To run the director-brief validator inside `make check`, clone the upstream skill repo at the pinned commit:

```bash
git clone https://github.com/lhfer/codex-novel-to-comic-studio.git .agents/skills/codex-novel-to-comic-studio
git -C .agents/skills/codex-novel-to-comic-studio checkout 7c64ef9
```

To extract `source/chapters/chNNN.txt` with matching chapter and line numbers, put a local copy of the EPUB at the repo root as `Scott Alexander - Unsong.epub` and run:

```bash
python3 .agents/skills/codex-novel-to-comic-studio/TOOLS/parse_source.py "Scott Alexander - Unsong.epub" --out source
```

## Prerequisites

Building releases requires Python 3.12+, `pillow` (`pip install pillow`), and system fonts resolved via `fc-match` for the chapter dividers: `Liberation Serif` (Bold and Regular) or `DejaVu Serif`, plus `Noto Serif Hebrew` (Bold) for the Interlude Hebrew letters (`א`, `ב`, `ג`, ...).

Running programmatic lettering (`letter_page.py` and `plan_page.py`) additionally requires:

- `fonttools`, `numpy`, and `pillow`
- The custom font checked in at `visual-bible/typography/fonts/custom/UnsongComic-{Regular,BoldItalic}.ttf`
- System fonts resolved automatically via `fc-match` (with open-source fallbacks if commercial families are not installed, or explicit overrides via `UNSONG_FONT_CAPTION`, `UNSONG_FONT_CAPTION_ITALIC`, `UNSONG_FONT_TELEPATHY`, and `UNSONG_FONT_URIEL`):
  - `Futura Book` and `Futura Book Oblique` (narration captions; falls back to `Jost` / `Liberation Sans` / `DejaVu Sans`)
  - `Adobe Caslon Pro Regular` (telepathy; falls back to `Libre Caslon Text` / `EB Garamond` / `Liberation Serif`)
  - `Adobe Caslon Pro Bold` (Archangel Uriel plaques; falls back to `Libre Caslon Text` / `EB Garamond` / `Liberation Serif`)
  - `Adobe Garamond Pro Regular` and `Adobe Garamond Pro Bold` (Scripture plaques)

## Building releases

Run `make release` to build all per-chapter comic books and per-book graphic novel volumes into `output/`. You can also build specific targets or formats:

```bash
make chapters                                                        # output/chapters/unsong-chNNN.{pdf,cbz,epub}
make books                                                           # output/books/unsong-book-1.{pdf,cbz,epub}
python3 scripts/build_release.py --chapters ch001 --books book-1     # specific targets
python3 scripts/build_release.py --books book-1 --formats pdf        # single format
python3 scripts/build_release.py --books book-1 --include-galleries  # append reference-card gallery
```

Book volumes omit the character and setting reference galleries by default so the reading copy doesn't spoil later chapters.

## Programmatic lettering and checks

Chapters `ch001`-`ch005` and `ch006/page-001.png` still have baked-in lettering in `finished-pages/`. From `ch006` onward, and for any earlier pages that get redrawn, wordless artwork goes in `chapters/chNNN/clean-art/page-NNN.png` and is lettered from a single canonical layout file (`visual-bible/typography/lettering/layouts/chNNN-pNNN.json`) into `chapters/chNNN/finished-pages/page-NNN.png`.

To regenerate all programmatic pages (automatically archiving replaced renders into `chapters/chNNN/archive/`):

```bash
make letter
```

To check for absolute paths, broken or absolute symlinks, and director-brief errors:

```bash
make check
```
