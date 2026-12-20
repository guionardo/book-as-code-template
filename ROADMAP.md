# Roadmap

The milestones are deliberately incremental. Milestones 1–4 were accelerated into the Editorial Engine implementation; each remaining milestone leaves a usable, reviewable repository state.

1. **Editorial Engine** — Debian 13 Dev Container, locked dependencies, configurable AsciiDoc entry point, HTML/PDF/EPUB generation, generic styles/blocks, diagrams, math, table validation, fixtures, CI, and atomic outputs.
2. **AI-Ready Authoring** — provider-neutral contexts, thin adapters, eight reusable skills, deterministic context checks, and safe `make init-book` workflow. Implemented in this milestone; client runtime qualification remains limited.
3. **Release Qualification** — complete EPUB environment fingerprint qualification, publication-source exclusion, destructive-path validation, dependency/provenance audit, human visual review, clean downstream qualification, and only then repository-template settings.

CI remains free of automatic artifact uploads. A separately approved preview workflow may upload artifacts only when explicitly requested.
