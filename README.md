# Book as Code Template

An open-source foundation for writing, validating, and publishing books as versioned code.

This repository contains a configurable AsciiDoc book build with HTML, PDF, and EPUB outputs, provider-neutral editorial context, reusable skills, safe initialization, fixtures, and a self-documenting example manuscript.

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
make context-check
```

Configuration uses Make variables: `BOOK`, `OUT`, `TITLE`, `AUTHOR`, `BOOK_LANG`, `PAGE_FORMAT`, `THEME`, `FEATURES`, and `TABLE_MAX_COLUMNS`. For example: `make BOOK=book/en-US/book.adoc TITLE='A New Book' BOOK_LANG=en PAGE_FORMAT=A4 all`.

`FEATURES` selects optional `diagrams` and `math` extensions; semantic blocks are native AsciiDoc and always available. `TABLE_MAX_COLUMNS` defaults to 3 to keep printed tables readable; widen it only with an editorial review.

`make clean` removes only the configured repository-local `OUT` directory. It refuses repository roots, home directories, and paths outside the repository.

Create a new book outside the template repository with `make init-book INIT_DIR=../my-book INIT_NON_INTERACTIVE=1 INIT_TITLE='My Book' INIT_AUTHOR='An Author'`. Use `DRY_RUN=1` to inspect the plan. Initialization refuses existing destinations, keeps the content license explicitly unselected by default, and transitions the generated repository to book-authoring instructions.

See [PROJECT.adoc](PROJECT.adoc), [the architecture](docs/architecture.adoc), [the extraction inventory](docs/extraction-inventory.adoc), [the traceability matrix](docs/traceability.adoc), and [the roadmap](ROADMAP.md).

Agent compatibility is documented in [docs/agent-compatibility.adoc](docs/agent-compatibility.adoc). Structural context checks are implemented; named-client runtime compatibility and behavioral evaluation remain pending.

## License status

Apache-2.0 applies to original infrastructure after the approved decision recorded on 2026-12-16. Third-party dependencies/assets and the example manuscript have independent licensing boundaries; the example manuscript's license remains unselected. No reference-repository manuscript, research corpus, proprietary asset, or Opossum visual identity is included here.
