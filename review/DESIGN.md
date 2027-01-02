# Review tool architecture

The review tool compares two versions of the comic page by page. Reviewers can
annotate pages, comment on specific areas, edit lettering directly, and export
their review as Markdown + JSON. It is a static site: every pull request
preview includes one at `changes.html`, and the same app runs locally against
any two git revisions.

    review/engine/   Rust: measures and lays out the lettering. Compiled to WebAssembly.
    review/app/      The page: plain ES modules and CSS, with no bundler and no npm packages.
      index.html     Shell with the placeholders {{title}}, {{app}} and {{data}}
      css/
      js/*.js        The viewer: data, stage, comparing, markup, comments, sharing
      js/format.js   Reads and writes the review format
      js/engine.js   Wraps the WebAssembly module
      js/editor/     The caption editor
      fonts/         Openly licensed fonts, with their licenses
    review/format/   JSON Schema and examples of the review format
    scripts/review_data.py    Writes review.json for two commits
    scripts/review_app.py     Compiles the engine and puts the app together
    scripts/review_server.py  Runs the tool locally
    scripts/review_file.py    Reads a review and applies its layout edits (for people and agents)

Rules for all of it:

- Coordinates are **page pixels on a page 2048 px wide**, as in the layout files.
- Layouts, comments and pull request titles are untrusted. Put them on the page with
  `textContent` or `setAttribute`, never as HTML. The page has a strict CSP: no inline
  scripts and no `eval` (`wasm-unsafe-eval` is allowed). It connects only to itself,
  `api.github.com` and `raw.githubusercontent.com`.
- `letter_page.py` still makes the finished pages. The engine has to match it.

## App bundle and data format

`review-app/<key>/` holds one build of the app, where `<key>` is a content hash of its inputs:
`review/app/`, `review/engine/`, the custom fonts, the telepathy frames, and `review_app.py`.
Previews with identical sources share a build. Each bundle contains the files from `review/app/`
(except `index.html`), `engine.wasm`, `fonts/`, and `frames/{cream,blue}.webp` (chroma-keyed).

`changes.html` is `index.html` with the placeholders filled in. `{{app}}` and `{{data}}` are
relative URLs: of the app's folder, ending in `/`, and of `review.json`.

`review.json` (types in TypeScript notation; `?` means it can be left out):

    {
      format: "unsong-review-data/1",
      repository: "pganssle/unsong-gn",
      pull: {number, title, url, preview?} | null,      // preview: the address of its changes.html on the public site
      base: {commit, label}, head: {commit, label},     // commit is "" for the working tree
      imageBase: "../../",                              // image paths below are relative to this, from the data file
      site: "index.html" | null,                        // the draft site
      local: null | {refs: URL, save: URL | null, fonts: URL}, // only from the local server
      engineError?: string,                             // why the caption editor couldn't be built; then there is no engine.wasm
      older?: string[],                                 // web copies of pages in versions that were reviewed, as paths from imageBase
      pages: Page[]                                     // in reading order
    }
    Page = {
      id: "ch014/page-003",
      issue: "ch014", label: "Issue 14, page 3", title: "Issue 14: …",
      status: "changed" | "added" | "removed" | "moved" | "lettering",
      // moved: same image, other number. lettering: the layout or art changed, but the finished page didn't.
      before: Picture | null, after: Picture | null,
      movedFrom?: "Issue 14, page 2",
      layout: {path, before: boolean, after: boolean} | null,
      details: "review/ch014-page-003.json" | null,     // relative to the data file; fetched when needed
      reader: "read/ch014/3.html" | null
    }
    Picture = {blob, path, image, width, height, commit?, thumb?}
        // image is a WebP at most 1400 px wide, and width and height are its size; path is the PNG in the repository.
        // thumb: the same picture at most 160 px wide, for the page list. Only the newer side has one. Without it, the list shrinks the big ones.
        // commit: where to get the full-size PNG, if that isn't the base or head commit of this side.

The details file: `{layoutBefore: string|null, layoutAfter: string|null, artBefore: Picture|null,
artAfter: Picture|null, script: Panel[]|null, scriptBefore: Panel[]|null}`. The layouts are the
exact text of the files. `script` is the `panels` list in `storyboard.json` of the page that the
layout's `script` field names, which isn't always the page's own number. It comes from the same
commit as `layoutAfter`, and `scriptBefore` from the same one as `layoutBefore`. `artAfter` is the clean art.

A page that was removed keeps its id, unless another page has that number now. Then its id ends in
`-removed`, as in `ch014/page-003-removed`.

The full-size PNG of a picture is `https://raw.githubusercontent.com/<repository>/<commit>/<path>`.
With `local`, it is `<imageBase>full/<blob>.png`.

The local server's URLs in `local` (relative to the data file):

    GET refs  -> {current: {base, head, direct: boolean, pull: number | null},     // as the user named them
                  groups: [{label, options: [{ref, label, detail?, pull?: number}]}]}
        // Branches, recent commits, open pull requests, and "WORKTREE" for the uncommitted files.
        // To compare something else, open changes.html?base=REF&head=REF (&direct=1 compares the two
        // directly, not from where they split) or changes.html?pull=NUMBER.
    GET fonts -> {fonts: [{role, name, url}]}   // the fonts letter_page.py uses here, for engine.setFont(role, …)
    GET fonts/<role> -> the font file, with its PostScript name in X-Font-Name
    POST save {path, base, text, render?: boolean}      // JSON; text is the whole layout, from engine.applyChanges()
              -> {blob, rendered: boolean, messages: string[]} | {error: string}   // blob: base for the next save
        // Only when head is WORKTREE; otherwise local.save is null. 409 if the file isn't the one in base any more.
        // render also draws the finished page with letter_page.py, and archives the old one.

`changes.html?from=COMMIT&to=COMMIT` compares two versions of a pull request; a missing one is the base or the newest
version. `js/versions.js` does that in the browser: GitHub's API says which files those commits had, and `review.json` has
the rest. It lists the pages that differ, and the unchanged ones that have open comments or lettering edits. The pictures
come from `older`, or else full size from GitHub. The review stays the one of the whole pull request, and a comment shows
on whichever side has the picture it was made on. `deploy_site.py` makes the web copies for the last few versions that
people with write access reviewed.

Links: `changes.html#ch014/page-003`, with optional parameters after `?` in the fragment:
`#ch014/page-003?review=<review id>` finds that review in the pull request's comments, and
`#?comment=<GitHub comment id>` loads one directly.

## The engine

`js/engine.js` exports `loadEngine(appUrl) -> Promise<Engine>`. Calls are synchronous and
fast enough for every frame of a drag. Everything passes as JSON through plain
`extern "C"` exports; there is no wasm-bindgen.

Run cargo inside `review/engine/`, because rustup reads the pinned version from there. When `letter_page.py` changes,
`tests/test_review_engine.py` compares the two on every layout and says where the engine has to follow. When a font in
`review/app/fonts/` or a custom font changes, run `review/engine/tools/cap_heights.py`.

    engine.fontRoles() -> [{role, label, postscriptNames: string[], fallback: "fonts/….ttf", bundled: boolean}]
    engine.setFont(role, Uint8Array)
    engine.schema() -> {voices: [{name, label, …defaults}], fields: Field[]}
    engine.scene({layout, script, height}) -> Scene
        // layout is the parsed file; script is the panels list or null
    engine.evenBreaks({item, script, lines}) -> number[]
    engine.applyChanges(text, Change[]) -> string
        // Edits the file's text and leaves everything it doesn't change as it was

    Field = {name, label, help, type, voices: string[] | null, default, min?, max?, step?, options?, scope: "item"|"layout", fixed?: true}
        // type: number | degrees | flag | choice | text | lines | point | points | box | boxes | size | quad | shapes | script-place | script-page | breaks | indexes
        // fixed: applyChanges() refuses it. min and max are for controls; a layout may go beyond them.

    Scene = {
      items: ItemInfo[],          // same order as layout.items
      groups: [{items: number[], ops: Op[]}],   // what to paint, in order; joined balloons share a group
      problems: Note[], advisories: Note[]      // {text, items: number[]}; letter_page.py refuses pages with problems
    }
    ItemInfo = {
      name, voice, shape: "balloon"|"box"|"plaque"|"frame"|"effect"|"none",
      box: [x0, y0, x1, y1],      // outer_box()
      outline: string,            // SVG path for hit testing
      radii: [a, b] | null,       // of a balloon, without teeth or puffs
      widths: number[],           // of each line
      centre: [x, y], lines: string[], scriptWords: string[], breaks: number[] | null,
      size, lead, tracking, bend, least: [w, h], extent: [w, h],
      tails: [{tip, root, control, width, length}],   // length is the part outside the box, which letter_page.py limits
      error: string | null,       // e.g. the script changed; the item is still drawn as well as it can be
      suggestedBreaks: number[] | null,
      unsupported: string[]       // fields this engine doesn't know
    }
    Op = {op: "fill", d, colour, opacity?, blend?: "multiply"} | {op: "stroke", d, colour, width, dash?}   // round joins
       | {op: "gradient", d, from: [x, y], to: [x, y], stops: [[offset, colour]…], width?}   // width: also stroke it with the gradient
       | {op: "shadow", d, colour, opacity, blur}     // blur is the standard deviation in page pixels, as in CSS blur()
       | {op: "image", name: "frames/cream.webp", box, opacity?}
       | {op: "behind", d}     // last in its group: nothing of the group is painted inside d, because the art is in front there
       // d is an SVG path in page pixels. Text comes as glyph outlines.
       // An item or group that is the same as in the last scene is the same object (===). Don't change them.

    Change = {index, fields: {name: value | null}}        // null removes the field
           | {index, remove: true} | {insert: item, at: index}
           | {layout: {name: value | null}}               // panels, keep_clear, elsewhere
           // Indexes refer to the file before any of the changes. review/format/README.md says how the text
           // is changed, and layout-edit-cases.json has examples that every implementation has to pass.

## The stage

The viewer owns zooming and panning. It gives the editor and the markup tools a pane:

    Pane = {
      element: HTMLElement,
      svg: SVGGElement,               // an empty group of its own, in page pixels
      size: {width: 2048, height},
      toPage(event) -> [x, y],
      scale: number,                  // screen pixels per page pixel
      onView(callback) -> stop,       // zoom or pan changed; use it to keep handles the same size
      setPicture("finished" | "art" | null),
      suspendPan(boolean)
    }

`js/editor/index.js` exports:

    mountEditor({pane, panel, engine, page, details, draft, onChange, readOnly, local}) -> Editor
        // panel: element for the controls. draft: a LayoutEdit or null.
        // local: {fonts: URL} from the local server, or null. The editor gets the comic's own fonts from there.
        // onChange(LayoutEdit | null) after each committed change
    Editor = {destroy(), undo(), redo(), discard(), canUndo, canRedo, handleKey(event) -> boolean}

`js/editor/fonts.js` can also be used without the editor: `restoreFonts(engine, {url})` gives the engine the fonts that
this browser kept or that the local server has, and `standIns(engine)` lists the roles that still have a stand-in.

Keyboard: the viewer sends key events to the editor first while it is open.

## Reviews

`js/format.js` exports `newReview(data)`, `validate(value) -> {review, warnings}` (throws on bad input),
`toMarkdown(reviews | review, data, {link, panels}) -> string[]` (one string for each comment to post) and
`fromMarkdown(texts: string[], {onProblem}) -> Review[]`. `link` is the viewer's address, and `panels` has
what `panelsIn(layout, script)` returns for each version of a page, by page id: with it the text names panels. `fromMarkdown` never
throws; it leaves out what it can't read and tells `onProblem(message)`. Call it once for each GitHub user's
comments, because anyone can post a comment with the id of someone else's review.

For short reviews in a URL, `toLink(review, link) -> Promise<string | null>` makes `<link>#?load=<data>`, or null
if that would be too long, and `fromLink(url) -> Promise<Review | null>` reads it (null if there is no `load`;
it throws if the data is damaged).

    Review = {
      format: "unsong-review/1",
      id, author?, created, updated,           // id is a UUID; times are ISO 8601 in UTC
      repository, pull: number | null, base: commit, head: commit,
      summary: string,
      pages: {[page id]: PageReview},
      missing?: number[]                       // only from fromMarkdown: parts of the review that weren't found
    }
    PageReview = {
      verdict: "approved" | "changes" | null,
      blobs: {before: string|null, after: string|null},   // what the reviewer was looking at
      comments: Comment[],
      layout: LayoutEdit | null
    }
    Comment = {id, side: "before" | "after", text, created, resolved?: boolean, marks: Mark[],
               blob?: string | null}         // the picture on that side when the comment was written, if it differs from PageReview.blobs
    Mark = {type: "pin", at: [x, y]}
         | {type: "box" | "ellipse", box: [x0, y0, x1, y1]}
         | {type: "arrow" | "line", from: [x, y], to: [x, y]}
         | {type: "pen", points: [[x, y]…]}
         | {type: "text", at: [x, y], text, size?: [width, height]}   // the font is the largest that fits
         // all with colour: "red" | "yellow" | "green" | "blue" | "magenta" | "white"
    LayoutEdit = {path, base: string, changes: Change[],  // base is the git blob hash of the layout it edits
                  names?: {[index]: string}}               // what the changed items are, for people

A review is posted as an ordinary pull request comment: a list of the comments with
their pages and a link to the viewer, without the resolved ones, then the whole review as JSON in a collapsed block fenced as
`json unsong-review`. Pasting that into GitHub is the whole export, and the viewer finds
reviews by reading the pull request's comments. GitHub limits a comment to 65,536
characters, so a long review becomes several comments with the same id.

Exporting doesn't end a review: comments made afterwards join it, and the next export has the same id and
replaces the earlier one in the viewer. For a new round, "Start new review" appears once every part is
copied. It empties the review in the browser and gives the next one its own id. The old one can still be restored.

The viewer autosaves to localStorage under `unsong-review:<repository>:<pull number or base..head>`. `base` and
`head` are the labels here, so that a review of a branch survives a new commit on it.
