.PHONY: help versions clean test check all html pdf epub epub-build epub-check-fast epub-check epub-fast preview verify-lock FORCE

-include book-config.mk

BOOK ?= book/en-US/book.adoc
BOOK_DIR ?= $(dir $(BOOK))
OUT ?= dist
THEME ?= $(CURDIR)/editorial/themes/book-theme.yml
BUNDLE_GEMFILE ?= $(CURDIR)/Gemfile
TITLE ?= Book as Code — A Practical Guide
AUTHOR ?= Book as Code contributors
BOOK_LANG ?= en
PAGE_FORMAT ?= A5
FEATURES ?= diagrams,math
TABLE_MAX_COLUMNS ?= 3
RUN := bundle exec
PREPARE := python3 editorial/prepare.py
TABLE_VALIDATOR := $(RUN) ruby editorial/validate_tables.rb
EPUBCHECK ?= java -cp '/opt/epubcheck/5.4.0/epubcheck.jar:/opt/epubcheck/5.4.0/lib/*' com.adobe.epubcheck.tool.Checker
EPUBVERI ?= /opt/epubveri/0.52.0/epubveri
DIAGRAM_FLAGS := $(if $(findstring diagrams,$(FEATURES)),-r asciidoctor-diagram,)
MATH_FLAGS := $(if $(findstring math,$(FEATURES)),-r asciidoctor-mathematical,)
BASE_FLAGS := --failure-level WARN $(DIAGRAM_FLAGS) $(MATH_FLAGS)
HTML_FLAGS := $(BASE_FLAGS) $(if $(findstring math,$(FEATURES)),-a mathematical-format=svg,)
EPUB_FLAGS := $(BASE_FLAGS) $(if $(findstring math,$(FEATURES)),-a mathematical-format=png,)
EPUB_INPUTS := $(OUT)/.epub-inputs.sha256
BOOK_ATTRS := -a title="$(TITLE)" -a author="$(AUTHOR)" -a lang=$(BOOK_LANG) -a pdf-page-size=$(PAGE_FORMAT) -a editorial-features=$(FEATURES)
ENTRY := $(notdir $(BOOK))
BOOK_INPUTS := $(shell find "$(BOOK_DIR)" -type f 2>/dev/null)
CHECK_INPUTS := $(BOOK_INPUTS) editorial/prepare.py editorial/check_assets.py editorial/validate_tables.rb

help:
	@echo 'make [BOOK=book/en-US/book.adoc] [OUT=dist] <target>'
	@echo 'targets: versions clean test check all html pdf epub epub-check-fast epub-check preview init-book context-check'
versions:
	ruby --version
	bundle --version
	$(RUN) asciidoctor --version
	$(RUN) asciidoctor-pdf --version
	$(RUN) asciidoctor-epub3 --version
	$(EPUBCHECK) --version
	$(EPUBVERI) --version
verify-lock:
	cmp Gemfile.lock "$(BUNDLE_GEMFILE).lock"
$(OUT)/.stage-check/$(notdir $(BOOK)): FORCE $(CHECK_INPUTS)
	rm -rf $(OUT)/.stage-check
	$(PREPARE) $(BOOK_DIR) $(OUT)/.stage-check html
check: $(OUT)/.stage-check/$(notdir $(BOOK))
	python3 editorial/check_assets.py --document $(OUT)/.stage-check/$(notdir $(BOOK))
	$(TABLE_VALIDATOR) --max-columns $(TABLE_MAX_COLUMNS) --document $(OUT)/.stage-check/$(notdir $(BOOK)) --base-dir $(OUT)/.stage-check
	$(RUN) asciidoctor $(HTML_FLAGS) $(BOOK_ATTRS) -a imagesoutdir=$(CURDIR)/$(OUT)/.stage-check -o /dev/null $(OUT)/.stage-check/$(notdir $(BOOK))
html: $(BOOK_INPUTS) editorial/prepare.py editorial/check_local_refs.py
	rm -rf $(OUT)/.stage-html && mkdir -p $(OUT) $(OUT)/styles
	cp editorial/styles/book.css $(OUT)/styles/book.css
	$(PREPARE) $(BOOK_DIR) $(OUT)/.stage-html html
	mkdir -p $(OUT)/.stage-html/styles $(OUT)/.stage-html/assets
	cp $(OUT)/styles/book.css $(OUT)/.stage-html/styles/book.css
	cd $(OUT)/.stage-html && $(RUN) asciidoctor $(HTML_FLAGS) $(BOOK_ATTRS) -a imagesdir=assets -a stylesheet=styles/book.css -a imagesoutdir=assets -D . -o book.html $(ENTRY)
	cp -R $(OUT)/.stage-html/. $(OUT)/
	mv $(OUT)/.stage-html/book.html $(OUT)/book.html
	python3 editorial/check_local_refs.py --document $(OUT)/book.html
pdf: $(BOOK_INPUTS) editorial/prepare.py
	rm -rf $(OUT)/.stage-pdf && mkdir -p $(OUT)/.stage-pdf
	$(PREPARE) $(BOOK_DIR) $(OUT)/.stage-pdf pdf
	$(RUN) asciidoctor-pdf $(HTML_FLAGS) $(BOOK_ATTRS) -a imagesoutdir=$(CURDIR)/$(OUT)/.stage-pdf -a pdf-theme=$(THEME) -D $(OUT)/.stage-pdf -o book.pdf $(OUT)/.stage-pdf/$(ENTRY)
	pdfinfo $(OUT)/.stage-pdf/book.pdf >/dev/null
	mv $(OUT)/.stage-pdf/book.pdf $(OUT)/book.pdf
$(EPUB_INPUTS): FORCE $(BOOK_INPUTS) Gemfile Gemfile.lock Makefile editorial/epub_inputs.py
	python3 editorial/epub_inputs.py --root . --book "$(BOOK)" --title "$(TITLE)" --author "$(AUTHOR)" --book-lang "$(BOOK_LANG)" --features "$(FEATURES)" --page-format "$(PAGE_FORMAT)" --output $@
epub-build: $(OUT)/book.epub
$(OUT)/book.epub: $(EPUB_INPUTS) $(BOOK_INPUTS) editorial/prepare.py editorial/style_epub.py
	rm -rf $(OUT)/.stage-epub $(OUT)/.book.epub
	mkdir -p $(OUT)/.stage-epub/assets
	$(PREPARE) $(BOOK_DIR) $(OUT)/.stage-epub epub
	cd $(OUT)/.stage-epub && $(RUN) asciidoctor-epub3 $(EPUB_FLAGS) $(BOOK_ATTRS) -a imagesdir=assets -a imagesoutdir=assets -D . -o book.epub $(ENTRY)
	cp $(OUT)/.stage-epub/book.epub $(OUT)/.book.epub
	python3 editorial/style_epub.py $(OUT)/.book.epub
	unzip -tq $(OUT)/.book.epub
	$(EPUBCHECK) $(OUT)/.book.epub
	mv $(OUT)/.book.epub $@
epub-check-fast: epub-build
	$(EPUBVERI) --format json -i $(OUT)/book.epub
epub-check: epub-build
	$(EPUBCHECK) $(OUT)/book.epub
epub-fast: epub-build epub-check-fast
epub: epub-build epub-check
all: html pdf epub
init-book:
	python3 editorial/init_book.py --source . --destination "$(INIT_DIR)" $(if $(INIT_NON_INTERACTIVE),--non-interactive,) $(if $(DRY_RUN),--dry-run,) $(if $(INIT_TITLE),--title "$(INIT_TITLE)",) $(if $(INIT_AUTHOR),--author "$(INIT_AUTHOR)",) $(if $(INIT_LANG),--language "$(INIT_LANG)",) $(if $(INIT_MANUSCRIPT),--manuscript "$(INIT_MANUSCRIPT)",) $(if $(INIT_CONTENT_LICENSE),--content-license "$(INIT_CONTENT_LICENSE)",) $(if $(INIT_EDITORIAL_CONTEXT),--editorial-context "$(INIT_EDITORIAL_CONTEXT)",) $(if $(INIT_AGENT_CONTEXT),--agent-context "$(INIT_AGENT_CONTEXT)",)
context-check:
	python3 editorial/context_check.py --root . --commands
preview: html
	python3 -m http.server 8000 --bind 0.0.0.0 --directory $(OUT)
test: verify-lock
	python3 -m unittest discover -s editorial/tests -p 'test_*.py'
	$(MAKE) check BOOK=editorial/tests/fixture.adoc OUT=dist/tests
	$(MAKE) html pdf epub BOOK=editorial/tests/fixture.adoc OUT=dist/tests
	python3 editorial/tests/check_outputs.py dist/tests/book.html dist/tests/book.pdf dist/tests/book.epub
	python3 editorial/tests/check_math_outputs.py dist/tests/book.html dist/tests/book.pdf dist/tests/book.epub
clean:
	python3 editorial/clean.py --output "$(OUT)"
FORCE:
