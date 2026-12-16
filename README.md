# Book as Code Template

An open-source foundation for writing, validating, and publishing books as versioned code.

This repository contains the first editorial engine: a configurable AsciiDoc book build with HTML, PDF, and EPUB outputs, fixtures, and a self-documenting example manuscript.

The current implementation is intentionally not a complete template initializer, research system, agent skill pack, or release pipeline.

## Principles

- Book as Code
- Reproducible Publishing
- Context as Code
- AI-Ready by Design
- Human Editorial Authority
- Quality by Automation

## Quick start

Run inside the Debian 13 Dev Container:

```text
make help
make versions
make test
make check
make all
```

Configuration uses Make variables: `BOOK`, `OUT`, `TITLE`, `AUTHOR`, `BOOK_LANG`, `PAGE_FORMAT`, `THEME`, `FEATURES`, and `TABLE_MAX_COLUMNS`. For example: `make BOOK=book/en-US/book.adoc TITLE='A New Book' BOOK_LANG=en PAGE_FORMAT=A4 all`.

`FEATURES` selects optional `diagrams` and `math` extensions; semantic blocks are native AsciiDoc and always available. `TABLE_MAX_COLUMNS` defaults to 3 to keep printed tables readable; widen it only with an editorial review.

`make clean` removes only the configured repository-local `OUT` directory. It refuses repository roots, home directories, and paths outside the repository.

See [PROJECT.adoc](PROJECT.adoc), [the architecture](docs/architecture.adoc), [the extraction inventory](docs/extraction-inventory.adoc), [the traceability matrix](docs/traceability.adoc), and [the roadmap](ROADMAP.md).

## License status

Apache-2.0 applies to original infrastructure after the approved decision recorded on 2026-12-16. Third-party dependencies/assets and the example manuscript have independent licensing boundaries; the example manuscript's license remains unselected. No reference-repository manuscript, research corpus, proprietary asset, or Opossum visual identity is included here.
