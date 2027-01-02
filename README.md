# *Unsong* graphic novel adaptation

This is an unofficial, non-commercial derivative work adapting Scott Alexander's novel [*Unsong*](https://unsongbook.com/). All rights to the original story, text, and characters belong to Scott Alexander; see [rights/PROJECT_RIGHTS.md](rights/PROJECT_RIGHTS.md) for the rights and distribution policy.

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
├── review/                     # Review tool: page, caption editor and lettering engine (see DESIGN.md)
├── chapters/
│   └── chNNN/                  # Plans, scripts, storyboards, director briefs, clean art, finished pages
└── scripts/
    ├── build_release.py        # PDF, CBZ, and fixed-layout EPUB3 builder
    ├── publish_release.py      # Versioned GitHub releases
    ├── build_site.py           # Index site and RSS feeds
    ├── web_reader.py           # Pages for reading the comic in a browser
    ├── review_server.py        # Local server for the review tool
    └── release_manifest.py     # Reads and writes releases.json
```

### Optional local dependencies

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

## Publishing

Each GitHub release is one update. It holds the chapters that changed plus every volume that contains them. That means the book and, once two or more books have released chapters, an omnibus of everything. Files are versioned separately, so one release might hold `unsong-ch001-v2.epub` and `unsong-book-1-v7.epub`.

```bash
make publish-plan                                    # what would be released
make publish-prepare NOTES="Redrew chapter 1, page 3"  # build it and record it in releases.json
git add releases.json site && git commit && git push      # on main
make publish                                         # upload it and refresh the index site
```

- Pages come from the current commit, so uncommitted art is never released.
- Chapters without an `APPROVED` file are skipped. Add `PUBLISH_FLAGS=--include-drafts` to release them, marked as drafts. A draft starts at v0, and approving it releases it as the next version.
- Add `CHAPTERS="ch001 ch003"` to release only some of the changed chapters. The others go into the books as they were last released.
- After changing how files are rendered, increase `RENDER_VERSION` in `scripts/publish_release.py` to re-release everything.

`publish-prepare` also saves copies of the book covers for the site in `site/covers/`. The index site lists the current version of everything and exposes three RSS feeds (`pages.xml`, `chapters.xml`, and `books.xml`), along with a page-by-page web reader showing the latest released pages. Web images are generated at deploy time, so nothing extra needs to be committed. Run `make site` to build a local preview in `output/site/`.

Every pull request from a branch in this repository gets a preview of the site at `preview/pr-N/`, built as if the pull request were merged and released, along with a PR comment and a "Site preview" status check linking to it and to the review tool. Download files are omitted from previews because they are only built on release. Previews are public and are removed on the next deployment after the pull request closes.

To enable deployment, set the Pages source to "GitHub Actions" under Settings → Pages (once per repository).

## Reviewing changes

Because GitHub cannot display comic pages side by side with inline image annotations, each pull request preview includes a review page (linked as "Review the changes" in the preview comment). There you can:

- compare each changed page with the previous version side by side, with a swipe divider, or overlaid
- draw marks on a page and attach comments
- edit lettering directly (text, balloons, tails, rotation, and joined balloons)
- approve pages or request changes

Your review is saved locally in browser storage. To submit it, click "Share", copy the generated Markdown, and post it as a pull request comment. The comment is human- and LLM-readable and ends with a collapsed JSON block containing the structured review data. The review tool reads posted review comments from the pull request so anyone can overlay your marks and edits on the pages; nothing is ever posted automatically.

Lettering edits in a review are suggestions until applied. Use `scripts/review_file.py` to apply them from a posted comment (`python3 scripts/review_file.py --help`), then run `make letter` to re-render the finished pages.

### Running locally

```bash
make review                              # uncommitted work, compared with origin/main
make review BASE=main HEAD=my-branch     # any two branches, tags, or commits
make review PR=24                        # a pull request (requires the GitHub CLI, gh)
```

Open the URL printed by the server. Click "Compare…" to switch revisions without restarting. By default this compares from the merge base, matching pull request diffs; add `DIRECT=1` to compare the two revisions directly.

When comparing uncommitted work, the lettering editor can save directly to the layout file and re-render the finished page, archiving the replaced PNG under `chapters/chNNN/archive/`. Locally, the editor uses your system fonts so line widths match the finished page; on GitHub Pages it falls back to open fonts unless you load local font files in the browser.

Local review requires `pillow`, `numpy`, `fonttools`, and [Rust](https://rustup.rs/) to compile the WebAssembly lettering engine on first run. Without Rust, everything except the lettering editor still works.

### Using the review tool in another project

The review tool is a static site with no backend, so it works on any GitHub Pages deployment. To use it for another comic, copy `review/`, `scripts/`, and `.github/workflows/`, then:

1. Update the repository and site URLs at the top of `scripts/release_manifest.py`.
2. Store finished pages at `chapters/<chapter>/finished-pages/page-NNN.png`, or update the paths at the top of `scripts/review_data.py`.
3. Set the Pages source to "GitHub Actions" under Settings → Pages.

Page comparison and commenting work with any PNGs; the lettering editor only works on pages using this project's layout format. See `review/DESIGN.md` for architecture and data-format details.

## Programmatic lettering and checks

Chapters `ch001`-`ch005` and `ch006/page-001.png` still have baked-in lettering in `finished-pages/`. From `ch006` onward, and for any earlier pages that get redrawn, wordless artwork goes in `chapters/chNNN/clean-art/page-NNN.png` and is lettered from a single canonical layout file (`visual-bible/typography/lettering/layouts/chNNN-pNNN.json`) into `chapters/chNNN/finished-pages/page-NNN.png`.

To regenerate all programmatic pages (automatically archiving replaced renders into `chapters/chNNN/archive/`):

```bash
make letter
```

To edit the words, type, bubbles and tails of a page by hand in the browser:

```bash
make editor
```

It saves to the layout file, so run `make letter` afterwards. When you change a line's words, the layout keeps the script's version in `stands_for`, and `letter_page.py` prints a note about it instead of refusing the page. Restart the editor after updating the repository.

To run the test suite (requires [uv](https://docs.astral.sh/uv/), Node.js, Rust, and Chromium; tests with missing dependencies are skipped):

```bash
make test
make test TESTS=tests/test_releases.py
```

CI runs the suite on pull requests and treats skipped tests as failures.

To check for absolute paths, broken or absolute symlinks, and director-brief errors:

```bash
make check
```
