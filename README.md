# iwq-umbrella

Mother/umbrella repository for the **Idea Work Queue (IWQ)** ecosystem: the canonical Two-Part System Architecture, Detailed Build Specification, ecosystem repository survey, durable-queue research, ADRs, cross-repo JSON Schemas (Draft 2020-12), OpenAPI 3.1 contract, and stdlib verification harness.

- **Status**: `v0.1.0` specification baseline (contract-verified; sibling implementations tracked separately)
- **License**: Apache-2.0
- **Repository**: `https://github.com/bsommers/iwq-umbrella` (public)

## Sibling Repository Map

| Local Path | GitHub Repository | Part | Responsibility | Default Port |
| --- | --- | --- | --- | --- |
| `../iwq-umbrella` | `https://github.com/bsommers/iwq-umbrella` | Umbrella | Master `SPEC.md`, ADRs, research, JSON Schemas, OpenAPI 3.1 contract, cross-repo verification | None |
| `../iwq` | `https://github.com/bsommers/iwq` | Part 1 | Durable SQLite WAL idea queue core, CLI, `iwq-httpd`, `iwq-mcp` Streamable HTTP/stdio server | `127.0.0.1:8796` |
| `../dispatcher` | `https://github.com/bsommers/iwq-dispatcher` | Part 2 | Autonomous worker & dispatcher routing leased items to `darkos`, `cvm`, `bilterm`, `prov-vm`, and `mad` | Client (no daemon port required in v1) |

## Architecture Summary

1. **Part 1 (`iwq`)** owns durable state using single-file **SQLite WAL** with `BEGIN IMMEDIATE` atomic claims, monotonic `lease_epoch` fencing tokens, and an append-only `idea_events` ledger (modeling the proven `mads` pattern).
2. **Part 2 (`dispatcher`)** polls or receives work from `iwq-httpd` (`127.0.0.1:8796`), constructs a validated `DispatchPlan`, launches isolated execution across `darkos`, `cvm`, `bilterm`, `*-devvm` (`prov-vm`), or `mad`, renews heartbeats with `lease_epoch`, and reports verification outcomes back to `iwq`.
3. **Ecosystem Control Plane & Observability** integrates with live host services: `dboot-httpd` (`127.0.0.1:8795`), `bilterm` (`127.0.0.1:8088`), `cvm` daemon (`127.0.0.1:9800`), `buildwatch` (`127.0.0.1:8792`), and `gantt-swarm-tracker` (`127.0.0.1:4780`).
4. **Upgrade Path**: Optional **Temporal** durable-workflow adapter in Phase 2 (when `temporal` CLI/server is installed for long-running Saga compensations); optional **HydraDB** lineage/GraphRAG sink in Phase 3 (read-side projection only, never an ACID work queue).

## Quickstart

```bash
# Run full layout, schema, OpenAPI, and documentation link verification
./scripts/verify.sh

# Run fast smoke + schema checks only
./scripts/verify.sh --quick

# Inspect emitted reports
cat target/verify/summary.tsv
cat target/verify/report.md
```

Requirements: Python 3.11+ standard library only (zero third-party dependencies).

## Documentation Index

- [SPEC.md](SPEC.md) — Master Two-Part Detailed Build Specification
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — System topology, Mermaid diagrams, port map
- [docs/RESEARCH_DURABLE_QUEUE.md](docs/RESEARCH_DURABLE_QUEUE.md) — Durable queue technology evaluation matrix
- [docs/REPO_SURVEY.md](docs/REPO_SURVEY.md) — Surveyed host tools, paths, remotes, and integration seams
- [docs/CONTRACTS.md](docs/CONTRACTS.md) — HTTP, MCP, CLI, and `bilterm` playbook contracts
- [docs/GETTING_STARTED.md](docs/GETTING_STARTED.md) — Three-repo setup and local end-to-end walkthrough
- [docs/UPSTREAM_RECOMMENDATIONS.md](docs/UPSTREAM_RECOMMENDATIONS.md) — Upstream improvement recommendations (`repo-index`, `swe-skills-2`, `dboot`, `bilterm`/`darkos`)
- [docs/CHECKPOINT.md](docs/CHECKPOINT.md) — Session baseline checkpoint & resumption commands
- [docs/CHANGELOG.md](docs/CHANGELOG.md) — Version history
- [AGENTS.md](AGENTS.md) — Agent rules and change discipline

### Architecture Decision Records

- [ADR-001](docs/adr/001-sqlite-wal-plus-temporal-adapter.md) — SQLite WAL canonical v1 store with optional Phase 2 Temporal adapter
- [ADR-002](docs/adr/002-bilterm-cvm-darkos-dispatch-substrates.md) — Dispatch substrates across `bilterm`, `cvm`, `darkos`, `prov-vm`, and `mad`
- [ADR-003](docs/adr/003-hydradb-lineage-separation.md) — HydraDB restricted to Phase 3 lineage and GraphRAG projection

### Machine-Readable Schemas & API Contract

- [schemas/idea-item.schema.json](schemas/idea-item.schema.json) — `IdeaItem` (Draft 2020-12)
- [schemas/lease-claim.schema.json](schemas/lease-claim.schema.json) — `LeaseClaim` with `lease_epoch` fencing token
- [schemas/dispatch-plan.schema.json](schemas/dispatch-plan.schema.json) — `DispatchPlan`
- [schemas/idea-event.schema.json](schemas/idea-event.schema.json) — Append-only `IdeaEvent`
- [contracts/iwq-openapi.yaml](contracts/iwq-openapi.yaml) — OpenAPI 3.1 contract for `iwq-httpd` (`127.0.0.1:8796`)
