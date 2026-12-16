# Repository instructions

This is an English-language, open-source book-as-code template. Keep the repository provider-neutral and preserve human editorial authority.

- Read `PROJECT.adoc` and the relevant document under `docs/` before changing project policy.
- Keep canonical manuscript content in AsciiDoc; use Markdown for operational guidance when appropriate.
- Do not copy the reference repository's manuscript, research corpus, proprietary assets, or Opossum branding.
- Do not add a dependency or component whose license and provenance are unresolved.
- Distinguish verified facts, proposals, hypotheses, and pending decisions.
- Changes affecting editorial policy, licensing, publication, or external uploads require explicit human approval.
- Keep CI artifact uploads disabled by default; preview uploads must be explicitly requested.
- Validate documentation with `git diff --check` and the checks named by the changed document.
- Propose changes through a pull request; do not merge or publish releases automatically.

The root file is the canonical shared instruction. Provider-specific adapters must link to it rather than duplicate policy.
