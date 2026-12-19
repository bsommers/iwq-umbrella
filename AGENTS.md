# AGENTS.md — iwq-umbrella

Repository guidance for AI coding agents working in `iwq-umbrella` (`https://github.com/bsommers/iwq-umbrella`).

## Scope & Role

`iwq-umbrella` is the **specification, architecture, schema, and contract source of truth** for the two-part Idea Work Queue system:

- Part 1: `../iwq` (`https://github.com/bsommers/iwq`) — Durable SQLite WAL queue core, CLI, `iwq-httpd` (`127.0.0.1:8796`), and `iwq-mcp`.
- Part 2: `../dispatcher` (`https://github.com/bsommers/iwq-dispatcher`) — Autonomous dispatcher routing leased work to `darkos`, `cvm`, `bilterm`, `prov-vm`, and `mad`.

Do **not** implement queue storage runtime or dispatcher execution logic inside `iwq-umbrella`. Keep this repository focused on specifications, ADRs, JSON Schemas, OpenAPI contracts, verification tests, and documentation.

## Non-Negotiable Constraints

1. **Zero invented facts**: Every repository path, remote URL, CLI flag, backend name, and port number in `docs/REPO_SURVEY.md`, `docs/RESEARCH_DURABLE_QUEUE.md`, and `SPEC.md` must come from verified observations only.
2. **Contract-first evolution**: Modify `schemas/*.schema.json` and `contracts/iwq-openapi.yaml` before changing sibling repos. Bump `schema_version` for incompatible changes.
3. **No unresolved markers**: Zero placeholder markers are allowed anywhere in committed docs, schemas, contracts, or tests.
4. **Stdlib-only verification**: Verification scripts and tests run on Python 3.11+ standard library with zero third-party package installs.
5. **Local verification first**: Run `./scripts/verify.sh` locally and verify 100% pass before committing or pushing.

## Repository Layout

- `SPEC.md` — Master Two-Part Detailed Build Specification
- `docs/ARCHITECTURE.md` — System topology, Mermaid diagrams, port map, failure recovery
- `docs/RESEARCH_DURABLE_QUEUE.md` — SQLite WAL vs Temporal vs HydraDB vs `mads` vs Redis/Postgres
- `docs/REPO_SURVEY.md` — Survey of verified host repos and integration seams
- `docs/CONTRACTS.md` — Human-readable HTTP, MCP, CLI, and `bilterm` playbook contract guide
- `docs/GETTING_STARTED.md` — End-to-end setup and local walkthrough across all three repos
- `docs/CHANGELOG.md` — Release history (Keep a Changelog format)
- `docs/adr/` — Architecture Decision Records (`001`–`003`)
- `schemas/` — JSON Schema Draft 2020-12 definitions (`idea-item`, `lease-claim`, `dispatch-plan`, `idea-event`)
- `contracts/iwq-openapi.yaml` — OpenAPI 3.1 contract for `iwq-httpd` (`127.0.0.1:8796`)
- `tests/{smoke,unit,integration}/` — Python `unittest` verification suites
- `scripts/verify.sh` — Verification runner emitting `target/verify/{summary.tsv,report.md}`

## Verification Commands

```bash
# Fast smoke + schema validation pass
./scripts/verify.sh --quick

# Full smoke + unit + integration + link/placeholder audit
./scripts/verify.sh
```

## Change Discipline

- When changing an enum value (`status`, `substrate`, `agent`, `event_type`, `cvm_backend`), update all matching files together: `schemas/*.schema.json`, `contracts/iwq-openapi.yaml`, `SPEC.md`, and `docs/CONTRACTS.md`.
- Keep `docs/CHANGELOG.md` updated in the same change set.
- Output verification results strictly from observed command runs in `target/verify/summary.tsv` and `target/verify/report.md`.
