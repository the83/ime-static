# Convenience commands for the Industrial Music Electronics website.
# Run `make` (or `make help`) to see them all.

HUGO ?= hugo
HUGO_MIN_VERSION := 0.172.0
PORT ?= 1313
# Address the built site will live at. Override to preview on another host,
# e.g. `make build BASE_URL=https://example.github.io/ime-static/`.
BASE_URL ?=

.DEFAULT_GOAL := help
.PHONY: help setup serve build check clean new-product new-post

help: ## Show this list of commands
	@echo "Industrial Music Electronics website. Commands:"
	@echo
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*## "}; {printf "  make %-14s %s\n", $$1, $$2}'
	@echo
	@echo "See README.md for details."

setup: ## Check that Hugo is installed and new enough
	@command -v $(HUGO) >/dev/null 2>&1 || { \
	  echo "Hugo is not installed."; \
	  echo "  macOS:   brew install hugo"; \
	  echo "  Other:   https://gohugo.io/installation/"; \
	  exit 1; }
	@$(HUGO) version
	@v=$$($(HUGO) version | sed -E 's/^hugo v([0-9.]+).*/\1/'); \
	 if [ "$$(printf '%s\n%s\n' "$(HUGO_MIN_VERSION)" "$$v" | sort -V | head -1)" != "$(HUGO_MIN_VERSION)" ]; then \
	   echo "Hugo $$v is too old: version $(HUGO_MIN_VERSION) or newer is needed (brew upgrade hugo)."; exit 1; \
	 else echo "OK: Hugo $$v is installed."; fi

serve: setup ## Preview the site at http://localhost:1313 (reloads as you edit)
	$(HUGO) server --port $(PORT) --disableFastRender

build: setup ## Build the finished site into public/ (this folder is what gets published)
	$(HUGO) --gc --minify --cleanDestinationDir $(if $(BASE_URL),--baseURL "$(BASE_URL)")
	@echo
	@echo "Built into public/. To publish it, see docs/HOSTING.md."

check: build ## Build, then check every page for broken links and missing search/preview tags
	python3 scripts/check_links.py public
	python3 scripts/check_seo.py public

clean: ## Delete build output (public/ and Hugo's cache)
	rm -rf public resources/_gen .hugo_build.lock

new-product: setup ## Start a new product: make new-product NAME="Hertz Donut Mark IV"
	@test -n "$(NAME)" || { echo 'Give the product a name: make new-product NAME="Product Name"'; exit 1; }
	@slug=$$(echo "$(NAME)" | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z0-9]+/-/g; s/^-+|-+$$//g'); \
	 $(HUGO) new content "products/$$slug/index.md" && \
	 sed -i.bak -E "s|^title: .*|title: \"$(NAME)\"|" "content/products/$$slug/index.md" && rm -f "content/products/$$slug/index.md.bak" && \
	 echo && echo "Now edit content/products/$$slug/index.md and put the product's files in content/products/$$slug/"

new-post: setup ## Start a new news post: make new-post TITLE="Firmware 2.0 released"
	@test -n "$(TITLE)" || { echo 'Give the post a title: make new-post TITLE="Post title"'; exit 1; }
	@slug=$$(date +%Y-%m-%d)-$$(echo "$(TITLE)" | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z0-9]+/-/g; s/^-+|-+$$//g' | cut -c1-50 | sed -E 's/-+$$//'); \
	 $(HUGO) new content "news/$$slug/index.md" && \
	 sed -i.bak -E "s|^title: .*|title: \"$(TITLE)\"|" "content/news/$$slug/index.md" && rm -f "content/news/$$slug/index.md.bak" && \
	 echo && echo "Now edit content/news/$$slug/index.md"
