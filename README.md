# *Unsong* — Graphic Novel Adaptation

Private, non-commercial graphic novel adaptation of Scott Alexander's *Unsong*, organized with story bibles, visual bibles, programmatic comic lettering, and reproducible release builds.

See [rights/PROJECT_RIGHTS.md](rights/PROJECT_RIGHTS.md) for the local workspace rights boundary and source-traceability policy.

## Repository Structure

```text
├── AGENTS.md                   # Workspace production workflow and archive rules
├── Makefile                    # Release, lettering, and hygiene targets
├── comic-plan.json / .md       # Book I: Genesis chapter plan (ch001–ch018)
├── config/                     # Project preferences (language, style, reading direction)
├── rights/                     # Rights boundary declaration
├── plans/                      # Books II–IV comic plans
├── story-bible/                # Characters, settings, plot beats, and book inventories
├── visual-bible/
│   ├── style.md                # Locked visual style guide (Monstress × Blacksad watercolor)
│   ├── covers/                 # Book I cover art
│   ├── seating/                # Multi-character interior blocking guides
│   ├── characters/             # Locked character reference cards
│   ├── settings/               # Locked setting reference cards
│   ├── reference-cards/        # Relative symlinks to canonical character & setting cards
│   └── typography/             # Custom UnsongComic font, lettering brief, and layout pipeline
├── chapters/
│   └── chNNN/                  # Story plans, scripts, storyboards, director briefs, clean art, finished pages
└── scripts/
    └── build_release.py        # Reproducible PDF, CBZ, and fixed-layout EPUB3 builder
```

### Untracked Local Assets (`.gitignore`)

The following directories and files stay on disk locally and are intentionally excluded from git:

- `Scott Alexander - Unsong.epub` and `source/` — third-party source novel text. Place your local EPUB at the repository root as `Scott Alexander - Unsong.epub` if re-extracting source chapters.
- `output/` — generated `.pdf`, `.cbz`, and `.epub` release binaries.
- `art_styles/` — third-party reference comic archives.
- `.agents/` — cloned upstream `novel-to-comic` skill repository.
- `**/archive/`, `visual-bible/tests/`, `visual-bible/typography/{finalists,page16-demos,tests}/` — superseded renders and exploratory tests preserved locally per `AGENTS.md` Rule 4.

## Prerequisites

- **Python 3.12+**
- **Pillow** (`pip install pillow`) — required for `scripts/build_release.py`
- **System fonts** (resolved automatically via `fc-match`):
  - `Liberation Serif` (Bold & Regular) or `DejaVu Serif`
  - `Noto Serif Hebrew` (Bold) for Interlude Hebrew letter dividers (`א`, `ב`, `ג`, …)
- **Optional (for programmatic re-lettering via `letter_page.py`)**:
  - `fonttools`, `numpy`, and `pillow`
  - System fonts resolved via `fc-match` (`Futura Book`, `Futura Book Oblique`, `Adobe Caslon Pro Regular` / `Bold`, with open-source fallbacks and `UNSONG_FONT_*` overrides) alongside the tracked `visual-bible/typography/fonts/custom/UnsongComic-*.ttf`

## Building Releases

Build all per-chapter comic books and per-book graphic novel volumes into `output/`:

```bash
make release
```

Or build targets individually:

```bash
make chapters                                                     # output/chapters/unsong-chNNN.{pdf,cbz,epub}
make books                                                        # output/books/unsong-book-1.{pdf,cbz,epub}
python3 scripts/build_release.py --chapters ch001 --books book-1  # specific targets
python3 scripts/build_release.py --books book-1 --formats pdf     # single format
python3 scripts/build_release.py --books book-1 --include-galleries  # append reference-card gallery
```

Book volumes omit the character/setting reference gallery by default so the reading copy stays spoiler-free.

## Programmatic Lettering

Chapters `ch001`–`ch005` (and `ch006/page-001.png`) carry baked-in lettering in `finished-pages/`. From `ch006` onward, clean artwork is stored in `chapters/chNNN/clean-art/` and lettered programmatically from JSON layouts in `visual-bible/typography/lettering/layouts/` using `visual-bible/typography/lettering/letter_page.py`.

All canonical `finished-pages/` are tracked so `make release` works out of the box. To regenerate `ch006` programmatic pages from `clean-art/` (automatically archiving previous renders into `chapters/ch006/archive/`):

```bash
make letter
```

## Adding a New Chapter

1. Follow the chapter entry in `comic-plan.json` (or `plans/bookN-comic-plan.json`).
2. Create `chapters/chNNN/` with `chapter-plan.md` / `page-story-plan.json`, `script.md` / `page-script.json`, `storyboard.json`, and `director-briefs/`.
3. Generate clean artwork into `chapters/chNNN/clean-art/page-NNN.png`, author layouts in `visual-bible/typography/lettering/layouts/chNNN-pNNN.json`, and render final pages into `chapters/chNNN/finished-pages/page-NNN.png`.
4. Run `make check` and `make release` to verify hygiene and rebuild outputs.
