# Reviewing a page

Check each page in this order. Look at it both at full size and scaled down, and zoom in on faces, hands, and props.

## 1. Story and acting

- The people are the subject of every panel, and the room only needs to be recognizable. A page that shows off its room has failed even if the room is accurate.
- Show the whole room about once per scene. Frame dialogue, comedy, and emotional beats close on faces, gestures, and important props, letting the background stay cropped or drop into a plain wash.
- Nothing in the foreground should block a character's entrance or main action.
- Expressions have to match the dialogue. Read the storyboard line, then look at the face.
- Compare the page against every earlier version of it, because an older draft may have had stronger framing worth keeping.
- Do not line people up along one side of a table facing the reader.

## 2. Style

Put the page beside the three benchmark pages that set the look of the book:

- `chapters/ch002/finished-pages/page-008.png`
- `chapters/ch005/finished-pages/page-006.png`
- `chapters/ch006/finished-pages/page-001.png`

Look for worn plaster, visible wood grain, light with a clear direction, muted color, fine ink lines, and adult faces. Never use a 3D view, or a page painted from one, as a style reference; always go back to the three pages above, because copying from page to page makes the style drift.

## 3. People

- Check each person against their reference card: hair length, clothes, shoes, glasses, and facial hair.
- Check recurring characters' faces, headgear, and accessories across consecutive pages so lookalikes do not swap faces and items (caps, glasses, patches) do not appear or vanish mid-scene.
- Adults are about `6.7` heads tall excluding hair. Seated adults need a full-length torso or they read as children.
- Count hands and fingers, verify who is holding what, and zoom into background crowds and secondary figures to catch diffusion artifacts, garbled faces, disembodied limbs, or nonsensical props.

## 4. Place

- Compare the page with the floor plan in `visual-bible/seating/` for seats, doors, windows, stairs, appliances, and props.
- 3D views show where things are, how big they are, and who sits next to whom; they do not set the style or the framing.
- Compare panels both within a page and across consecutive pages so fixtures, furniture, recurring room/control-room backgrounds, and landmark scales (such as fissures, buildings, or towering figures) do not shift between cuts.
- Check the time of day in every window.
- Scan for stray writing on appliances or clothes, and verify every Hebrew letter.

## 5. Words

- **Fidelity over brevity:** Preserve Scott Alexander's arguments, jokes, comedic back-and-forths, extended metaphors, and recurring refrains verbatim — do **not** abridge or paraphrase to hit an arbitrary word cap; add pages instead. Apply show-don't-tell strictly to literal visible action, outfits, and scenery that the art already shows.
- **Cold-reader check:** Read the page as someone who has never read *Unsong*. Verify every joke has its setup, every named reference has enough context to make sense, and every reaction shot has a clear visible cause.
- **Thoughts, acting, and SMS:** Do not put a character's internal question in a third-person narration box; use a first-person thought bubble (`"thought": true`) or leave it unspoken to facial acting. Render text messages with `"sms": true` (2017 iMessage bubble) rather than generic voiceover boxes.
- **Sizing & legibility:** Target **`32–34 pt`** (`lead ~38–42`, typically `33/39` or `34/40`) for normal narration captions on `2048 × 3072` pages, and **`38–42 pt`** for chapter-ending or major dramatic captions. Do **not** shrink narration captions down to `24–30 pt` just to cram a long paragraph into one box—instead, split long multi-sentence narration into two balanced caption boxes (using `"stands_for"` on the first and `""` on the continuation), lightly tighten non-essential filler words while preserving Scott's arguments, jokes, metaphors, and punchlines (recorded via `"stands_for"`), or reserve more quiet room in the art. Keep caption font sizes uniform across a page, and keep Uriel's plaques generously sized (typically `32–42 pt` with tight padding) so serif small-caps stay easy to read.
- Copy quotations from real people verbatim.
- Balloons must read in spoken order: top to bottom, then left to right.
- Keep each tail short and unobtrusive, pointing in the general direction of the speaker's head (stopping cleanly outside the head or shoulder outline). Use straight wedges (`bend: 0`) for short direct drops (< ~140 px), gentle outward curves (`|bend|` around `0.15–0.32`) for longer or sweeping tails, explicit `tail_from` rim anchors, and `tail_width` scaled to the balloon (~22–40 px). Never run a tail across hair, a face, or a chin.
- Adjacent balloons in a rapid exchange or same-speaker pair may sit close or kiss, and balloons may sit near panel borders when the composition reads better that way.
- When laying out a new page programmatically, overlay a 200 px coordinate grid on the clean art, reference the canonical layouts (`ch006-p003` for straight wedges and `ch006-p010` for curved/off-center tails), render a first pass, inspect the rendered PNG at high resolution, and refine before finalizing.
- Balloons must not cover faces, hands, or important props.
- Check the rest of the lettering rules in `visual-bible/typography/COMIC_TYPOGRAPHY_BRIEF.md`.

## 6. Files

- Plan the lettering before the art is painted so the page has quiet space for it.
- New art is `2048 × 3072` pixels, has no lettering, and goes in `chapters/chNNN/clean-art/`. Lettered pages go in `finished-pages/`.
- Archive the old file before replacing it; never delete an older version.
- Each lettered page has one layout file at `visual-bible/typography/lettering/layouts/chNNN-pNNN.json`, which has to be redone whenever the art changes.
- Give each file one owner at a time so concurrent edits do not overwrite each other.
