# Changelog

All notable changes to `iwq-umbrella` are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.1] - 2026-12-19

### Changed
- Updated `docs/CONTRACTS.md` and `docs/CHECKPOINT.md` for `iwq v0.2.1` (SQLite connection closing, YAML block-list frontmatter parsing, Phase 2 `TemporalQueueBackend` transports/signals, Phase 3 read-side HydraDB `lineage` projection and CLI subcommands) and `iwq-dispatcher v0.1.1` (loopback proxy bypass, `BiltermHttpClient` `playbook.run` RPC wiring, and `scripts/soak_test.py` Phase 2b concurrent soak harness).

## [0.2.0] - 2026-12-19

### Added
- OpenAPI 3.1 contract (`contracts/iwq-openapi.yaml`) endpoints for the embedded Web Frontend (`GET /`, `GET /ui/app.css`, `GET /ui/app.js`) and Server-Sent Events stream (`GET /v1/events/stream` with `since`, `max_events`, and `timeout` query parameters).
- Unit contract test assertions in `tests/unit/test_schemas_and_contracts.py` covering `/`, `/ui/app.css`, `/ui/app.js`, and `/v1/events/stream`.
- `v0.2.0` intake surface specifications across `SPEC.md`, `docs/CONTRACTS.md`, `docs/ARCHITECTURE.md`, `docs/GETTING_STARTED.md`, and `docs/CHECKPOINT.md` for stdlib-only CLI (`add`, `capture`, `ingest`, `tui`, `gui`, `--url`), `bin/iwq-tui` (`curses`), `bin/iwq-gui` (`tkinter`), Web UI + SSE stream, and MCP tool `iwq_cancel`.

## [0.1.0] - 2026-12-19

### Added
- Master Two-Part Detailed Build Specification (`SPEC.md`) covering Part 1 (`iwq`) and Part 2 (`dispatcher`), end-to-end state machine, `lease_epoch` fencing tokens, security/trust boundaries, and acceptance gates.
- Architecture documentation (`docs/ARCHITECTURE.md`) with Mermaid system topology, lease/dispatch sequence, state-transition diagrams, and host port allocation map (`8795`, `8796`, `8088`, `9800`, `8792`, `4780`).
- Grounded durable-queue evaluation (`docs/RESEARCH_DURABLE_QUEUE.md`) comparing SQLite WAL + `BEGIN IMMEDIATE`, `mads`, Temporal, HydraDB, Redis, and Postgres.
- Verified ecosystem repository survey (`docs/REPO_SURVEY.md`) documenting host tools, exact local paths, GitHub remotes, capabilities, and integration seams.
- Human-readable contract guide (`docs/CONTRACTS.md`) covering HTTP REST, MCP, CLI, and `bilterm` TOML playbook surfaces.
- Three-repo setup and walkthrough guide (`docs/GETTING_STARTED.md`).
- Three Architecture Decision Records:
  - `docs/adr/001-sqlite-wal-plus-temporal-adapter.md`
  - `docs/adr/002-bilterm-cvm-darkos-dispatch-substrates.md`
  - `docs/adr/003-hydradb-lineage-separation.md`
- JSON Schema Draft 2020-12 definitions under `schemas/`: `idea-item.schema.json`, `lease-claim.schema.json`, `dispatch-plan.schema.json`, `idea-event.schema.json`.
- OpenAPI 3.1 contract `contracts/iwq-openapi.yaml` for `iwq-httpd` (`127.0.0.1:8796`).
- Pure Python stdlib verification suite under `tests/{smoke,unit,integration}/` and executable `scripts/verify.sh` supporting `--quick` and emitting `target/verify/summary.tsv` and `target/verify/report.md`.
- Repository governance files: `AGENTS.md`, `.gitignore`, `LICENSE` (Apache-2.0), and `README.md`.
