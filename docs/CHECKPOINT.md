# Checkpoint — IWQ System Baseline (`v0.1.0`)

- **Date**: 2026-12-19
- **Workspace**: `~/src/software_dev/idea_work_queue`
- **Active Host Services**:
  - `dboot-httpd.service` running on `http://127.0.0.1:8795` (`health`, `/mcp` Streamable HTTP)
- **Registry State**:
  - `~/.local/share/swe-skills/tool-registry.json` updated and enriched (`darkos` remote `github.com/bsommers/darkos`)
  - `~/.local/share/dboot/catalog.json` updated via `dboot-catalog update --gh` and enriched (`darkos` `local_present: true`, `local_path: ~/darkos`)

## Repositories & Remotes

| Local Directory | GitHub Remote | Role |
| --- | --- | --- |
| `iwq-umbrella/` | `https://github.com/bsommers/iwq-umbrella` | Architecture, two-part `SPEC.md`, research, repo survey, schemas, OpenAPI contract |
| `iwq/` | `https://github.com/bsommers/iwq` | Part 1: SQLite WAL durable queue, fencing epochs, CLI, `iwq-httpd` (`:8796`), `iwq-mcp`, Temporal contract |
| `dispatcher/` | `https://github.com/bsommers/iwq-dispatcher` | Part 2: Worker dispatcher (`iwq-dispatch`), registry client, `bilterm` playbooks/RPC, `darkos`/`cvm`/`mad`/`devvm`/`om1` adapters |

## Architectural Decisions Locked

1. **SQLite WAL + `BEGIN IMMEDIATE` + monotonic `lease_epoch`** is canonical v1 queue storage (`ADR-001`).
2. **Temporal** is modeled behind `QueueBackend` (`TemporalQueueBackend` Phase 2 adapter) due to host absence and Temporal SQLite single-node caveats.
3. **HydraDB** is scoped strictly to Phase 3 read-side lineage/GraphRAG projection (`ADR-003`), never transactional queue locking.
4. **Part 2 Dispatcher** treats `bilterm` as the terminal/agent control plane, resolves tools via `dboot-mcp`, and supports `darkos`, `cvm`, `mad`/`mads`, `prov-vm` (`*-devvm`), and `om1` remote Linux build offloading (`ADR-002`).

## Resumption Commands (After `/compact` or Fresh Session)

```bash
cd ~/src/software_dev/idea_work_queue/iwq-umbrella && ./scripts/verify.sh
cd ~/src/software_dev/idea_work_queue/iwq && ./scripts/verify.sh
cd ~/src/software_dev/idea_work_queue/dispatcher && ./scripts/verify.sh
curl -sS http://127.0.0.1:8795/health
```

## Next Engineering Phases

- **Phase 2**: Implement live `temporalio` client/worker behind `TemporalQueueBackend` against `temporal server start-dev` or PostgreSQL-backed Temporal.
- **Phase 3**: Implement asynchronous `idea_events` -> HydraDB (`graph-node`) lineage projection and GraphRAG query integration.
- **Phase 4**: Upstream the `repo-index`, `swe-skills-2`, and `dboot` mesh improvements documented in `docs/UPSTREAM_RECOMMENDATIONS.md`.
