PYTHON ?= python3
PORT ?= 8787
FORMATS ?= pdf,cbz,epub
TEST_PACKAGES := pytest pillow numpy fonttools hypothesis jsonschema markdown-it-py playwright
PYTEST = uv run $(addprefix --with ,$(TEST_PACKAGES)) python -m pytest $(PYTEST_FLAGS)

.PHONY: help release chapters books publish-plan publish-prepare publish site test test-browser letter editor review check clean

help:
	@echo "Targets:"
	@echo "  make release   Build all per-chapter releases and per-book volumes into output/"
	@echo "  make chapters  Build per-chapter PDF/CBZ/EPUB releases into output/chapters/"
	@echo "  make books     Build per-book PDF/CBZ/EPUB volumes into output/books/"
	@echo "  make publish-plan     Show which chapters and books the next GitHub release would contain"
	@echo "  make publish-prepare NOTES='...'  Build that release and record it in releases.json"
	@echo "  make publish          Upload the prepared release and refresh the index site"
	@echo "  make site      Preview the index site, web reader and RSS feeds in output/site/"
	@echo "  make test      Run the tests (TESTS=tests/test_releases.py for some of them)"
	@echo "  make letter    Regenerate programmatic lettering pages from clean-art/ + layouts/"
	@echo "  make editor    Edit words, bubbles and tails by hand in the browser (PORT=8787)"
	@echo "  make review    Review what changed since main (BASE=x HEAD=y for any two versions, or PR=24)"
	@echo "  make check     Run repository hygiene checks (absolute paths, symlinks, briefs)"
	@echo "  make clean     Remove generated output/ artifacts"

release:
	$(PYTHON) scripts/build_release.py --all --formats $(FORMATS)

chapters:
	$(PYTHON) scripts/build_release.py --chapters --formats $(FORMATS)

books:
	$(PYTHON) scripts/build_release.py --books --formats $(FORMATS)

publish-plan:
	$(PYTHON) scripts/publish_release.py plan $(CHAPTERS) $(PUBLISH_FLAGS)

publish-prepare: export RELEASE_NOTES = $(value NOTES)
publish-prepare:
	@test -n "$$RELEASE_NOTES" || { echo "Set NOTES='what changed'" >&2; exit 1; }
	$(PYTHON) scripts/publish_release.py prepare $(CHAPTERS) $(PUBLISH_FLAGS) --notes "$$RELEASE_NOTES"

publish:
	$(PYTHON) scripts/publish_release.py publish

site:
	$(PYTHON) scripts/build_site.py

test:
	$(PYTEST) $(or $(TESTS),tests --ignore=tests/browser)
	$(if $(TESTS),,$(MAKE) test-browser)

# Each file starts its own browser, which playwright only allows once in a process.
test-browser:
	@set -e; for file in tests/browser/test_*.py; do $(PYTEST) $$file; done

letter:
	@set -e; \
	for layout in visual-bible/typography/lettering/layouts/ch[0-9][0-9][0-9]-p[0-9][0-9][0-9].json; do \
		[ -f "$$layout" ] || continue; \
		base=$$(basename "$$layout" .json); \
		ch=$$(echo "$$base" | sed -E 's/^(ch[0-9]{3})-p([0-9]{3})$$/\1/'); \
		padded=$$(echo "$$base" | sed -E 's/^(ch[0-9]{3})-p([0-9]{3})$$/\2/'); \
		target="chapters/$${ch}/finished-pages/page-$${padded}.png"; \
		tmp="chapters/$${ch}/finished-pages/.page-$${padded}.new.png"; \
		rm -f "$$tmp"; \
		$(PYTHON) visual-bible/typography/lettering/letter_page.py "$$layout" "$$tmp"; \
		if [ -f "$$target" ]; then \
			mkdir -p "chapters/$${ch}/archive"; \
			ts=$$(date +%Y%m%d-%H%M%S); \
			mv "$$target" "chapters/$${ch}/archive/page-$${padded}-pre-reletter-$${ts}.png"; \
		fi; \
		mv "$$tmp" "$$target"; \
	done

editor:
	$(PYTHON) visual-bible/typography/lettering/editor.py --port $(PORT)

# HEAD alone is compared with origin/main. The port is only passed on if it was chosen, because
# the lettering editor has another default.
review:
	$(PYTHON) scripts/review_server.py $(if $(PR),--pull $(PR)) $(if $(DIRECT),--direct) \
		$(if $(filter-out file,$(origin PORT)),--port $(PORT)) \
		$(if $(BASE)$(HEAD),$(or $(BASE),origin/main) $(HEAD))

check:
	@echo "Checking tracked files for absolute paths..."
	@if git grep -nE '(/home/|/Users/|/tmp/|file:///)' -- ':!Makefile'; then \
		echo "ERROR: Found absolute paths in tracked files." >&2; \
		exit 1; \
	fi
	@echo "Checking reference-card symlinks..."
	@for link in visual-bible/reference-cards/*.png; do \
		[ -L "$$link" ] || continue; \
		target=$$(readlink "$$link"); \
		case "$$target" in \
			/*) echo "ERROR: Absolute symlink: $$link -> $$target" >&2; exit 1 ;; \
		esac; \
		if [ ! -e "$$link" ] && ! git -C visual-bible/reference-cards ls-files --error-unmatch -- "$$target" >/dev/null 2>&1; then \
			echo "ERROR: Broken symlink: $$link -> $$target" >&2; exit 1; \
		fi; \
	done
	@if [ ! -f .agents/skills/codex-novel-to-comic-studio/TOOLS/check_director_briefs.py ]; then \
		echo "Not checking director briefs, because the skill they come from isn't installed (see README.md)."; \
	else \
		for ch in chapters/ch0*; do \
			[ -d "$$ch/director-briefs" ] || continue; \
			$(PYTHON) .agents/skills/codex-novel-to-comic-studio/TOOLS/check_director_briefs.py "$$ch/director-briefs" || exit 1; \
		done; \
	fi
	@echo "All repository checks passed."

clean:
	rm -rf output
