# Visual Bible — Locked Style Specification (*Unsong*)

> **Status**: APPROVED (`visual-bible/STYLE_APPROVED`)

## Locked Style Family: **Monstress-First × Bright Blacksad Watercolor**

### Style Benchmarks (Always Pass as Visual References)
- **Interior / Ensemble / Character Acting Benchmark**: `visual-bible/style-bakeoff/hybrid-blacksad-monstress-v2/scene-2-unitarian-choir-v3.png`
- **Cosmic / Epic / Outdoor Benchmark**: `visual-bible/style-bakeoff/hybrid-blacksad-monstress-v2/scene-3-apollo8-omens.png`
- **Ornate Telepathy Frame Reference**: `visual-bible/style-bakeoff/scene-2-unitarian-choir/05-monstress-takeda.png` (Panel 2 ornate scalloped gold-filigree frame)

### Core Visual Rules
1. **Drawing, Composition & Camera Angles (Lean Heavily Into *Monstress* / Sana Takeda)**:
   - Refined, finely inked human faces and hair matching each character's locked canonical reference card (`visual-bible/characters/*/reference-card.png`), with expressive, grounded human acting.
   - **Fight the "Hollywood actor" attractiveness bias**: Ordinary human characters (especially Bay Area grad students, office drones, and Unitarians) should look like varied, relatable, real people with distinct noses, builds, and everyday features—reserve model-level handsomeness/beauty only where the novel explicitly specifies it (e.g., "devilishly handsome" Dylan Alvarez, or luminous angels like Pirindiel).
   - **Natural, cinematic camera blocking**: Prefer organic over-the-shoulder, three-quarter-from-behind, and environmental depth angles where characters face naturally into the scene rather than turning artificially toward the camera.
   - **Full-bleed immersive panels**: Anchor establishing panels and cosmic/climax splash panels should bleed edge-to-edge (no white outer margin boxing them in), contrasting with crisp-bordered middle panels.
   - **Ornate Magic & Celestial Geometry**: Reserve intricate Art Deco / filigree / astrolabe linework specifically for supernatural elements—celestial sigils inscribed *directly onto* the crystal sphere, angelic halos/wings, Kabbalistic light patterns, and telepathy frames.
2. **Color Palette & Medium (*Blacksad* / Juanjo Guarnido)**:
   - **Bright, fresh, colorful hand-painted European watercolor** on cold-press paper—NO dark muddy yellow-sepia gloom over the whole page.
   - Desaturated cool office grays/slate-blues for Countenance bureaucracy (`#6E757D`, `#B8B5AA`, `#3E4A56`) contrasted with vibrant cerulean skies (`#3B82B8`), deep indigo space (`#1A213F`), crimson omens (`#B52B2B`), warm golden lamplight (`#F2B738`), and radiant divine gold-cyan (`#F4C95D`, `#7FE3F0`).
3. **Contemporary Wardrobe (Strict Rule)**:
   - Modern characters wear authentic contemporary clothes (2017 Silicon Valley hoodies, jeans, knit cardigans, studded punk leather/denim jackets, crisp modern black UNSONG uniforms; 1968 lab coats and living-room clothes). **Never** dress modern characters in ornate Victorian/medieval fantasy brocade.
4. **Lettering, Captions & Telepathy Frames**:
   - **Narrator captions / asides**: Clean **warm parchment rectangular boxes** (Guarnido *Blacksad* style, `#F6ECD8` fill with crisp thin dark border).
   - **Telepathy (`[bracketed]` dialogue)**: **Ornate scalloped Art Deco gold-filigree floating frame** (matching *Monstress* Scene 2 Panel 2) connected to the thinker's head by **delicate floating thought-bubble dots**—NO speech bubble tail, NO magic wisp coming out of a book.
   - **Uriel's Angelic Voice (`U6` — LOCKED)**: **Chiseled Lapidary Small-Caps** (classic bold Roman serif with enlarged initial capitals and wide stone-carved letter-spacing, deep obsidian ink on pale ivory-gold with a double gilt rule frame; see `visual-bible/typography/font-samples-uriel-round2.png` Option U6). Only Uriel speaks in all-caps/small-caps; all human speech is crisp upright sentence case.
   - **Scripture / Book of Jezuboad (`B1` — LOCKED)**: **Classic Renaissance Bible** serif typography (Adobe Garamond style) on aged cream parchment with a rubricated crimson drop-cap initial (see `visual-bible/typography/font-samples-uriel-and-bible.png` Option B1).
   - **Spatial anchoring**: Any caption explaining a visual inset (such as the Sentinel-tattoo bare-ear inset) MUST be placed directly beneath that inset.
   - **Language & reading order**: Crisp, legible, typo-free English, left-to-right reading order. Never cover faces or key action silhouettes.

### Reusable Image-Generation Style Phrase
`Monstress-first cinematic graphic novel art with refined fine-ink character drawing, natural over-the-shoulder/environmental camera blocking, and full-bleed anchor panels, painted in Juanjo Guarnido's bright, fresh, colorful European hand-painted watercolor palette on cold-press paper (no dark yellow-sepia cast). Realistic contemporary clothing (no fantasy brocade). Clean warm parchment rectangular narration boxes. Intricate Art Deco filigree and celestial sigils reserved strictly for magic, inscribed crystal-sphere geometry, and ornate scalloped telepathy thought frames with thought-bubble dots.`


## Production & Lettering Pipeline Locks
- **Target Format**: **Screen / tablet** (2:3 vertical portrait pages, upscaled to `2048 × 3072 px` before programmatic lettering).
- **Unlettered Art Pipeline (Chapter 6+ & all future redraws)**: Generate **unlettered art layers** with deliberate quiet negative space for speech balloons, captions, and telepathy frames, then apply all lettering programmatically at `2048 × 3072 px` using the locked font suite.
- **Locked Voices**:
  - **Archangel Uriel (`U6`)**: `Adobe Caslon Pro Bold` / `Semibold` Title-Case Small-Caps in square double-gilt pale ivory plaques with pointed tails (`~16 px` word gaps @ 2048w).
  - **Scripture / Book of Jezuboad (`B1`)**: `Adobe Garamond Pro` Classic Renaissance Bible with rubricated crimson drop-cap.
  - **Telepathy**: Upright `Adobe Caslon Pro Regular` (no `[ ]` brackets) inside ornate scalloped Art Deco gold-filigree frames with floating thought-bubble dots.
  - **Human Dialogue, Voiceover & Narration** *(in Opus Judge Round 4 → Codex independent audit)*: Custom `UnsongComic` v6 (`Regular` + `Bold Italic`, automatic OpenType `calt` crossbar-`I`, square brackets `[` `]` retained for Nixon) + `Futura Std Book` / `Oblique` left-aligned ragged-right on `#F6ECD8` warm parchment + rectangular **Voiceover Dialogue Box** (`UnsongComic`, no tail, pale cool-white `#F2F7FB`) for off-scene/flashback spoken dialogue.

## Spatial Continuity & Camera Staging Rules (User-Locked)
- **Locked Floor Plan / Seating Chart per Ensemble Scene**: Before generating any multi-page group scene (e.g., the Chapter 6 Sunday-night dinner), lock one explicit top-down seating chart (exact table size, who sits beside/across from whom, no invented random strangers) and enforce it in every panel's director brief across the entire scene.
- **Anti-"Last Supper" Staging (Monstress Camera Philosophy)**: Never line characters up flatly on one side of a table facing the camera. Use realistic 360° arrangements with characters seated on **both** sides of the table, over-the-shoulder shots, foreground silhouettes seen from behind, and natural off-axis angles.
- **Scene-Continuity Reference**: Always pass the previous page of the same scene as a setting-continuity reference when generating clean art, and run `plan_page.py` first to verify text coverage before drawing.
- **Blender 3D Scene-Blocking Standard (User-Locked)**: For all/most future multi-panel scenes (especially recurring interiors like dining rooms, kitchens, common rooms, and ensemble group scenes), have Codex block out the fixed 3D room, furniture, and character positions in Blender (`.blend` + per-panel camera renders) BEFORE painting, so Nano Banana paints from mathematically consistent 3D camera angles with zero teleporting props, walls, or seats.
- **Direct Prompt vs. Storyboard Sketch**: Use Blender 3D camera blocking for multi-panel interior/ensemble scenes; direct prompt + scene-continuity reference works for standalone exterior/simple beats; always run `plan_page.py` first to verify text coverage before drawing.
