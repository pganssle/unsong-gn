PYTHON ?= python3
FORMATS ?= pdf,cbz,epub

.PHONY: help release chapters books letter check clean

help:
	@echo "Targets:"
	@echo "  make release   Build all per-chapter releases and per-book volumes into output/"
	@echo "  make chapters  Build per-chapter PDF/CBZ/EPUB releases into output/chapters/"
	@echo "  make books     Build per-book PDF/CBZ/EPUB volumes into output/books/"
	@echo "  make letter    Regenerate programmatic lettering pages from clean-art/ + layouts/"
	@echo "  make check     Run repository hygiene checks (absolute paths, symlinks, briefs)"
	@echo "  make clean     Remove generated output/ artifacts"

release:
	$(PYTHON) scripts/build_release.py --all --formats $(FORMATS)

chapters:
	$(PYTHON) scripts/build_release.py --chapters --formats $(FORMATS)

books:
	$(PYTHON) scripts/build_release.py --books --formats $(FORMATS)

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
		if [ ! -e "$$link" ]; then \
			echo "ERROR: Broken symlink: $$link -> $$target" >&2; exit 1; \
		fi; \
	done
	@if [ -f .agents/skills/codex-novel-to-comic-studio/TOOLS/check_director_briefs.py ]; then \
		for ch in chapters/ch00*; do \
			[ -d "$$ch/director-briefs" ] || continue; \
			$(PYTHON) .agents/skills/codex-novel-to-comic-studio/TOOLS/check_director_briefs.py "$$ch/director-briefs"; \
		done; \
	fi
	@echo "All repository checks passed."

clean:
	rm -rf output
