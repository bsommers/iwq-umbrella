# Checkpoint — IWQ System Baseline (`v0.2.0`)

- **Date**: 2026-12-19
- **Workspace**: `~/src/software_dev/idea_work_queue`
- **Active Host Services**:
  - `dboot-httpd.service` running on `http://127.0.0.1:8795` (`/health` HTTP 200 `ok: true`, `/mcp` Streamable HTTP `catalog_search` verified `FOUND` with `local_present: true` for `iwq`, `iwq-umbrella`, `iwq-dispatcher`, and `darkos`).
  - No background subagents or `iwq-httpd` daemon left running.
- **Registry State**:
  - `~/.local/share/swe-skills/tool-registry.json`: `220` tools indexed (`219` available locally), enriched with capability metadata and `darkos` (`remote: github.com/bsommers/darkos`).
  - `~/.local/share/dboot/catalog.json`: `313` repos (`local_count=240` after `darkos` enrichment: `local_present: true`, `local_path: ~/darkos`, `remote: github.com/bsommers/darkos`).

## Goal

Build a two-part durable Idea Work Queue (`iwq` + `iwq-dispatcher`) with an umbrella repo (`iwq-umbrella`), multi-surface idea intake (`CLI`, `MCP`, `HTTP/SSE API`, `Web Frontend`, `interactive TUI`, `native GUI`), public GitHub remotes under `bsommers`, full documentation, and local tool registry + `dboot-mcp` integration.

## Repositories, Branches & Verified SHAs

All three repositories are clean on branch `main`:

| Local Directory | GitHub Remote | Branch | Verified SHA | Status |
| --- | --- | --- | --- | --- |
| `iwq-umbrella/` | `https://github.com/bsommers/iwq-umbrella` | `main` | `0de7981` (+ this checkpoint commit) | Architecture, two-part `SPEC.md`, research, repo survey, schemas, OpenAPI `0.2.0` contract |
| `iwq/` | `https://github.com/bsommers/iwq` | `main` | `1c0160b` | `v0.2.0` complete: SQLite WAL durable queue, fencing epochs, stdlib intake (`add`/`capture`/`ingest`/`tui`/`gui`/`--url`), `bin/iwq-tui`, `bin/iwq-gui`, `iwq-httpd` (`:8796`, Web UI + SSE `/v1/events/stream`), `iwq-mcp` (incl. `iwq_cancel`), Temporal contract |
| `dispatcher/` | `https://github.com/bsommers/iwq-dispatcher` | `main` | `2844e42` | `v0.1.0` complete: worker dispatcher (`iwq-dispatch`), registry client, `bilterm` playbooks/RPC, `darkos`/`cvm`/`mad`/`devvm`/`om1` adapters |

## User Decisions (Verbatim & Locked)

- Multi-surface intake confirmation: `1 - confirm ; 2 - yes both`
  1. Build all intake surfaces inside `iwq/` using Python 3.11+ stdlib + vanilla browser JS/CSS (`dependencies = []`, zero npm/pip deps).
  2. `iwq ingest <path>` supports both one-shot `.md` file/directory ingestion and `--watch` polling (`--interval`, `--max-cycles`).
- Routing & autonomy directives: `/adaptive-model-routing`, `/orchestrating-subagents`, `/supervising-autonomous-sessions`, `continue in subagent driven`.
- Publishing & infra: public GitHub remotes under `bsommers`, utilize `om1` Linux build system / VMs as needed, record upstream tooling recommendations in `docs/UPSTREAM_RECOMMENDATIONS.md`.

## Architectural Decisions Locked

1. **SQLite WAL + `BEGIN IMMEDIATE` + monotonic `lease_epoch`** is canonical v1 queue storage (`ADR-001`).
2. **Temporal** is modeled behind `QueueBackend` (`TemporalQueueBackend` Phase 2 adapter) due to host absence and Temporal SQLite single-node caveats.
3. **HydraDB** is scoped strictly to Phase 3 read-side lineage/GraphRAG projection (`ADR-003`), never transactional queue locking.
4. **Part 2 Dispatcher** treats `bilterm` as the terminal/agent control plane, resolves tools via `dboot-mcp`, and supports `darkos`, `cvm`, `mad`/`mads`, `prov-vm` (`*-devvm`), and `om1` remote Linux build offloading (`ADR-002`).
5. **Part 1 `v0.2.0` Intake Surfaces** remain strictly stdlib-only via unified `IntakeClient` (`--db` or `--url`): CLI (`add`, `capture`, `ingest`), `bin/iwq-tui` (`curses`), `bin/iwq-gui` (`tkinter`), embedded Web UI (`/`, `/ui/app.css`, `/ui/app.js`, CSP `default-src 'self'`), SSE `/v1/events/stream`, and MCP `iwq_cancel`.

## Baseline Verification Results

- `iwq/scripts/verify.sh` — exit 0: `smoke: PASS`, `unit: PASS`, `integration: PASS`
- `iwq-umbrella/scripts/verify.sh` — exit 0: `smoke: PASS`, `unit: PASS`
- `dispatcher/scripts/verify.sh` (host loopback) — exit 0: `smoke: PASS`, `unit: PASS`, `integration: PASS`
- Direct `iwq` test runs: unit (`test_intake_and_frontmatter.py`, `test_tui_and_gui_controllers.py`, `test_mcp_and_backends.py`) `Ran 20 tests in 1.722s — OK`; integration + smoke (`test_http_lifecycle.py`, `test_cli_smoke.py`) `Ran 6 tests in 2.428s — OK`.

## Known Quirks & Dead Ends

- **`dboot-catalog update --gh` resets `darkos`**: it scans `~/src` only and sets `darkos` back to `local_present: false`. Always re-apply `darkos` (`local_present: true`, `local_path: ~/darkos`, `remote: github.com/bsommers/darkos`) and capability metadata for `iwq`, `iwq-umbrella`, `iwq-dispatcher`, `bilterm`, `cvm`, `mad`, `mads` afterward.
- **Sandbox network isolation**: sandboxed commands cannot reach host loopback `127.0.0.1:8795` and inherit `HTTP_PROXY`. `dispatcher/scripts/verify.sh`, `git push`, and registry/`dboot-mcp` calls require host network access; `iwq` loopback HTTP tests patch `NO_PROXY`/`no_proxy=127.0.0.1,localhost`.
- **SQLite `ResourceWarning`**: `iwq/src/iwq/store.py` emits `ResourceWarning: unclosed database` during unit tests (non-blocking cleanup candidate).
- **Frontmatter block lists**: `parse_idea_markdown` supports inline YAML lists (`tags: [a, b]`) and safely ignores block-list lines (enhancement candidate).
- **Subagent `send_message`**: child `send_message` calls to parent may time out waiting on permission prompts; idle-completion summaries still deliver results cleanly.

## Authorizations

- Prior session authorized creating public GitHub repos and pushing `v0.1.0`/`v0.2.0` to `bsommers/{iwq-umbrella,iwq,iwq-dispatcher}`.
- Re-confirm outward-facing pushes, new releases, or upstream PRs in the next session.

## Exact Next Commands (Fresh Session)

```bash
cd ~/src/software_dev/idea_work_queue/iwq-umbrella && ./scripts/verify.sh
cd ~/src/software_dev/idea_work_queue/iwq && ./scripts/verify.sh
cd ~/src/software_dev/idea_work_queue/dispatcher && ./scripts/verify.sh
curl -sS http://127.0.0.1:8795/health
```

## Next Engineering Phases

- **v0.2.x Polish (optional)**: Close SQLite connections cleanly in `iwq/src/iwq/store.py` (eliminate `ResourceWarning`), and add YAML block-list parsing to `parse_idea_markdown`.
- **Phase 2**: Implement live `temporalio` client/worker behind `TemporalQueueBackend` against `temporal server start-dev` or PostgreSQL-backed Temporal.
- **Phase 2b (Dispatcher)**: Add live `bilterm-daemon` + `darkos make` end-to-end soak test against an isolated `cvm` sandbox or `om1` builder.
- **Phase 3**: Implement asynchronous `idea_events` -> HydraDB (`graph-node`) lineage projection and GraphRAG query integration.
- **Phase 4**: Upstream the `repo-index`, `swe-skills-2`, and `dboot` mesh improvements documented in `docs/UPSTREAM_RECOMMENDATIONS.md`.
