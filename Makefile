.PHONY: help versions clean test check all html pdf epub epub-build epub-check-fast epub-check epub-fast preview verify-lock FORCE

BOOK ?= book/en-US/book.adoc
BOOK_DIR ?= $(dir $(BOOK))
OUT ?= dist
THEME ?= $(CURDIR)/editorial/themes/book-theme.yml
BUNDLE_GEMFILE ?= $(CURDIR)/Gemfile
TITLE ?= Book as Code — A Practical Guide
AUTHOR ?= Book as Code contributors
BOOK_LANG ?= en
PAGE_FORMAT ?= A5
FEATURES ?= diagrams,math,blocks
RUN := bundle exec
PREPARE := python3 editorial/prepare.py
TABLE_VALIDATOR := $(RUN) ruby editorial/validate_tables.rb
EPUBCHECK := java -cp '/opt/epubcheck/5.4.0/epubcheck.jar:/opt/epubcheck/5.4.0/lib/*' com.adobe.epubcheck.tool.Checker
EPUBVERI := /opt/epubveri/0.52.0/epubveri
BASE_FLAGS := --failure-level WARN -r asciidoctor-diagram -r asciidoctor-mathematical
HTML_FLAGS := $(BASE_FLAGS) -a mathematical-format=svg
EPUB_FLAGS := $(BASE_FLAGS) -a mathematical-format=png
EPUB_INPUTS := $(OUT)/.epub-inputs.sha256
BOOK_ATTRS := -a title="$(TITLE)" -a author="$(AUTHOR)" -a lang=$(BOOK_LANG) -a pdf-page-size=$(PAGE_FORMAT) -a editorial-features=$(FEATURES)
ENTRY := $(notdir $(BOOK))

help:
	@echo 'make [BOOK=book/en-US/book.adoc] [OUT=dist] <target>'
	@echo 'targets: versions clean test check all html pdf epub epub-check-fast epub-check preview'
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
$(OUT)/.stage-check/$(notdir $(BOOK)): $(BOOK) editorial/prepare.py
	rm -rf $(OUT)/.stage-check
	$(PREPARE) $(BOOK_DIR) $(OUT)/.stage-check html
check: $(OUT)/.stage-check/$(notdir $(BOOK))
	python3 editorial/check_assets.py --document $(OUT)/.stage-check/$(notdir $(BOOK))
	$(TABLE_VALIDATOR) --document $(OUT)/.stage-check/$(notdir $(BOOK)) --base-dir $(OUT)/.stage-check
	$(RUN) asciidoctor $(HTML_FLAGS) $(BOOK_ATTRS) -a imagesoutdir=$(CURDIR)/$(OUT)/.stage-check -o /dev/null $(OUT)/.stage-check/$(notdir $(BOOK))
html: $(BOOK) editorial/prepare.py
	rm -rf $(OUT)/.stage-html && mkdir -p $(OUT) $(OUT)/styles
	cp editorial/styles/book.css $(OUT)/styles/book.css
	$(PREPARE) $(BOOK_DIR) $(OUT)/.stage-html html
	$(RUN) asciidoctor $(HTML_FLAGS) $(BOOK_ATTRS) -a stylesheet=../styles/book.css -a imagesoutdir=. -D $(OUT)/.stage-html -o book.html $(OUT)/.stage-html/$(ENTRY)
	mv $(OUT)/.stage-html/book.html $(OUT)/book.html
pdf: $(BOOK) editorial/prepare.py
	rm -rf $(OUT)/.stage-pdf && mkdir -p $(OUT)/.stage-pdf
	$(PREPARE) $(BOOK_DIR) $(OUT)/.stage-pdf pdf
	$(RUN) asciidoctor-pdf $(HTML_FLAGS) $(BOOK_ATTRS) -a imagesoutdir=$(CURDIR)/$(OUT)/.stage-pdf -a pdf-theme=$(THEME) -D $(OUT)/.stage-pdf -o book.pdf $(OUT)/.stage-pdf/$(ENTRY)
	pdfinfo $(OUT)/.stage-pdf/book.pdf >/dev/null
	mv $(OUT)/.stage-pdf/book.pdf $(OUT)/book.pdf
$(EPUB_INPUTS): FORCE $(BOOK) Gemfile Gemfile.lock editorial/epub_inputs.py
	python3 editorial/epub_inputs.py --root . --output $@
epub-build: $(OUT)/book.epub
$(OUT)/book.epub: $(EPUB_INPUTS) $(BOOK) editorial/prepare.py editorial/style_epub.py
	rm -rf $(OUT)/.stage-epub $(OUT)/.book.epub
	mkdir -p $(OUT)/.stage-epub/assets
	$(PREPARE) $(BOOK_DIR) $(OUT)/.stage-epub epub
	cd $(OUT)/.stage-epub && $(RUN) asciidoctor-epub3 $(EPUB_FLAGS) $(BOOK_ATTRS) -a imagesdir=assets -a imagesoutdir=assets -D . -o book.epub $(ENTRY)
	cp $(OUT)/.stage-epub/book.epub $(OUT)/.book.epub
	python3 editorial/style_epub.py $(OUT)/.book.epub
	unzip -tq $(OUT)/.book.epub
	mv $(OUT)/.book.epub $@
epub-check-fast: epub-build
	$(EPUBVERI) --format json -i $(OUT)/book.epub
epub-check: epub-build
	$(EPUBCHECK) $(OUT)/book.epub
epub-fast: epub-build epub-check-fast
epub: epub-build epub-check
all: html pdf epub
preview: html
	python3 -m http.server 8000 --bind 0.0.0.0 --directory $(OUT)
test: verify-lock
	python3 -m unittest discover -s editorial/tests -p 'test_*.py'
	$(MAKE) check BOOK=editorial/tests/fixture.adoc OUT=dist/tests
	$(MAKE) html pdf epub BOOK=editorial/tests/fixture.adoc OUT=dist/tests
	python3 editorial/tests/check_outputs.py dist/tests/book.html dist/tests/book.pdf dist/tests/book.epub
clean:
	rm -rf dist
FORCE:
