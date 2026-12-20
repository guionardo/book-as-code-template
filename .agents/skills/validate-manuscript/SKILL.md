---
name: validate-manuscript
description: Run deterministic manuscript and cross-format checks and report their limits.
---

# Validate manuscript

## Required context

Read `AGENTS.md`, `docs/context/shared-editorial-procedures.adoc`, and the project build documentation.

## Procedure

Run structural checks, local-reference checks, table validation, format builds, and cross-format invariants. Record failures and environment details.

## Deliverables

Provide command output or a concise validation report with deferred human review items.

## Validation

Run `make test`, `make check`, and `make all`.

## Human approval

Passing automation does not prove semantic policy equivalence, agent compliance, visual quality, or publication readiness.
