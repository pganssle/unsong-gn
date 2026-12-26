# Antigravity Adapter for `novel-to-comic`

This workspace uses the `novel-to-comic` skill installed at `.agents/skills/codex-novel-to-comic-studio/`. Follow that skill's workflow and quality gates with the Antigravity-specific overrides below (leaving the cloned skill repo unmodified so it can be updated cleanly via `git pull`).

## 1. Paths: Skill vs. Project Workspace

- **Skill scripts & role contracts** live under `.agents/skills/codex-novel-to-comic-studio/`:
  - Run validators and utilities via `python3 .agents/skills/codex-novel-to-comic-studio/TOOLS/<script>.py ...` (passing `.` or workspace-relative paths for project files).
  - Read role guides from `.agents/skills/codex-novel-to-comic-studio/SKILLS/*/SKILL.md`.
- **Project state and outputs** live at the **workspace root** (not inside `.agents/skills/`):
  - `config/user-preferences.json`
  - `rights/PROJECT_RIGHTS.md`
  - `source/`
  - `story-bible/`
  - `visual-bible/`
  - `comic-plan.json` / `comic-plan.md`
  - `chapters/`
  - `output/`
  - `logs/`

## 2. Image Generation (`image2` → `image-generator` Subagent)

- Whenever the skill or role guides refer to `image2` or `codex_image2`, use Antigravity's built-in **`image-generator` subagent** (`invoke_subagent` with `TypeName: "image-generator"`).
- Pass all locked reference image paths (style previews, character reference cards, setting/prop cards) and the exact target output path in the subagent prompt.
- **Parallel page generation**: Keep story, script, storyboard, and director-brief gates serial. Once `check_director_briefs.py` passes for a chapter, fan out `image-generator` subagents in parallel across disjoint pages, each owning only its assigned `chapters/chNN/finished-pages/page-NNN.png`.
- **Validator compatibility**: Keep the literal `Image2 prompt` heading in `page-NNN-director-brief.md` files so `.agents/skills/codex-novel-to-comic-studio/TOOLS/check_director_briefs.py` passes unmodified.

## 3. Language & Preferences

- Always follow `config/user-preferences.json` for `project.target_language`, `comic.reading_direction`, `visuals.style_family`, and `visuals.color_mode`.
- Ignore the stray "exact Chinese dialogue/captions/SFX" note in the upstream `SKILL.md` unless `project.target_language` is explicitly set to Chinese.

## 4. Never Delete Old Renders (Archive Rule)

- Whenever a character/setting reference card or finished comic page is redrawn or replaced, **never delete or overwrite it without archiving first**.
- Archive superseded reference cards to `visual-bible/archive/reference-cards/` and superseded chapter pages to `chapters/chNN/archive/` before writing the new version.

