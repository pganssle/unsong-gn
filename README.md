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
    ├── review_server.py        # Runs the review tool on this computer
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

`publish-prepare` also saves copies of the book covers for the site in `site/covers/`. The index site lists the current version of everything and has three RSS feeds: `pages.xml`, `chapters.xml` and `books.xml`. It also has a page-by-page web reader, which always shows the latest released pages. Its images are made when the site is deployed, so there is nothing extra to commit. `make site` previews the site in `output/site/`.

Every pull request from a branch in this repository gets a draft of the whole site at `preview/pr-N/`, as it would be if the pull request were merged and released, and a comment and a "Site preview" check that link to it. The comment also links to the review tool, described below. Downloads aren't included, because they're only built for a release. Drafts are public, and are removed at the next deployment after the pull request closes.

 To deploy it, set the source to "GitHub Actions" under Settings → Pages (once per repository).

## Reviewing changes

GitHub can't show a comic page next to the one it replaces with room for notes on the picture, so each pull request's preview has a page that can. Follow "Review the changes" in the preview comment. There you can:

- compare each changed page with the old one, side by side or on top of each other
- draw on a page and comment on what you marked
- edit the lettering: words, bubbles, tails, rotation and joined balloons
- approve a page or ask for changes

Your review is saved in your browser as you go, and only there. To hand it in, choose "Share", copy the text and post it as a comment on the pull request. The text is readable on its own, for people and for language models, and ends with the same review as data. The review tool finds the reviews in a pull request's comments, so anyone can open yours on top of the pages. Nothing is ever posted for you.

Lettering edits in a review are only suggestions until someone applies them. `scripts/review_file.py` does that from a posted comment (`python3 scripts/review_file.py --help`). Then `make letter` draws the pages again.

### On your own computer

```bash
make review                              # uncommitted work, compared with origin/main
make review BASE=main HEAD=my-branch     # any two branches, tags or commits
make review PR=24                        # a pull request (needs GitHub's gh program)
```

Then open the address it prints. "Compare…" switches to other versions without a restart. Like a pull request, this shows what changed since the two split. Add `DIRECT=1` to compare the two exactly as they are.

When you compare uncommitted work, the caption editor can also save to the layout file and draw the finished page again. The page it replaces goes to `chapters/chNNN/archive/`. The editor uses the fonts installed on your computer, so lines are as wide as in the finished page. On GitHub it uses open fonts in place of the commercial ones, unless you give it yours.

This needs `pillow`, `numpy` and `fonttools`, and [Rust](https://rustup.rs/) to compile the caption editor's engine the first time. Without Rust everything else works.

### In another project

The review tool is plain files with no server behind it, so it works on any GitHub Pages site. To use it for your own comic, copy `review/`, `scripts/` and the workflows in `.github/workflows/`, and then:

1. Change the repository and site addresses at the top of `scripts/release_manifest.py`.
2. Keep pages in `chapters/<chapter>/finished-pages/page-NNN.png`, or change the paths at the top of `scripts/review_data.py`.
3. Set the source to "GitHub Actions" under Settings → Pages.

Comparing and commenting work with any pictures. The caption editor only works on pages lettered with this project's layout files. `review/DESIGN.md` describes the parts and the data that connects them.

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

To run the tests, which need [uv](https://docs.astral.sh/uv/), Node.js, Rust and Chromium (tests that miss one of these are skipped):

```bash
make test
make test TESTS=tests/test_releases.py
```

Pull requests run them too, and there a skipped test counts as a failure.

To check for absolute paths, broken or absolute symlinks, and director-brief errors:

```bash
make check
```
