---
status: IN PROGRESS — local v0.2.1/Phase 2/2b/3 complete; awaiting push & Phase 4 confirmation
next: `cd ~/src/software_dev/idea_work_queue/iwq-umbrella && ./scripts/verify.sh`
depends: [iwq, iwq-dispatcher]
---

# Checkpoint — IWQ System (`v0.2.1` + Phase 2 / 2b / 3 Local Complete)

**Status:** IN PROGRESS — local commits verified; awaiting confirmation to push and proceed with live external services / Phase 4 upstream PRs

- **Date**: 2026-12-19
- **Workspace**: `~/src/software_dev/idea_work_queue`
- **Active Host Services**:
  - `dboot-httpd.service` running on `http://127.0.0.1:8795` (`/health` HTTP 200 `ok: true`, `version: "0.2.0"`, `loopback_only: true`).
  - No background subagents or `iwq-httpd` daemon left running.
- **Registry State**:
  - `~/.local/share/swe-skills/tool-registry.json`: `220` tools indexed (`219` available locally), enriched with capability metadata and `darkos` (`remote: github.com/bsommers/darkos`).
  - `~/.local/share/dboot/catalog.json`: `313` repos (`local_count=240` after `darkos` enrichment).

## Goal

Build a two-part durable Idea Work Queue (`iwq` + `iwq-dispatcher`) with an umbrella repo (`iwq-umbrella`), multi-surface idea intake (`CLI`, `MCP`, `HTTP/SSE API`, `Web Frontend`, `interactive TUI`, `native GUI`), Phase 2 Temporal adapter, Phase 2b dispatcher soak/RPC wiring, Phase 3 read-side HydraDB lineage projection, public GitHub remotes under `bsommers`, full documentation, and local tool registry + `dboot-mcp` integration.

## Repositories, Branches & Verified SHAs

All three repositories are clean on branch `main` (local commits for `iwq v0.2.1`, `dispatcher v0.1.1`, and `iwq-umbrella` docs sync are **not yet pushed**):

| Local Directory | GitHub Remote | Branch | Verified SHA | Sync | Status |
| --- | --- | --- | --- | --- | --- |
| `iwq-umbrella/` | `https://github.com/bsommers/iwq-umbrella` | `main` | `d0f9f93` (+ this checkpoint commit) | ahead 1 (local) | Architecture, `SPEC.md`, research, repo survey, schemas, OpenAPI `0.2.0`, updated `CONTRACTS.md` / `CHANGELOG.md` / `CHECKPOINT.md` |
| `iwq/` | `https://github.com/bsommers/iwq` | `main` | `8aa4c83` | ahead 1 (local) | `v0.2.1`: deterministic SQLite close, loopback proxy bypass, YAML block lists, Phase 2 `TemporalQueueBackend` transports/signals, Phase 3 read-side HydraDB `lineage` + CLI |
| `dispatcher/` | `https://github.com/bsommers/iwq-dispatcher` | `main` | `5759a31` | ahead 1 (local) | `v0.1.1`: loopback proxy bypass, `HTTPError` cleanup, `BiltermHttpClient` `playbook.run` RPC dispatch, Phase 2b `scripts/soak_test.py` |

## Done This Session (with evidence)

1. **v0.2.x Polish (`iwq/`)**:
   - Converted `IdeaStore._connect` (`src/iwq/store.py`) to `@contextmanager` closing SQLite connections in `finally`; wrapped test `_expire_lease` helpers in `contextlib.closing`.
   - Added `_urlopen_loopback_safe` and explicit `HTTPError.close()` in `src/iwq/intake.py`.
   - Upgraded `parse_idea_markdown` (`src/iwq/intake.py`) to parse YAML block lists (`tags`, `caps`, `capabilities_required`, quoted items, inline comments).
2. **Phase 2 (`iwq/`)**:
   - Implemented `TemporalTransport` protocol, thread-safe `InMemoryTemporalTransport` (signals `approve_ship`, `pause_execution`, `resume_execution`, `cancel_idea`, state queries, Saga compensations), and lazy-imported `TemporalSdkTransport` (`build_idea_workflow_classes`, `create_temporal_worker`) in `src/iwq/backends/temporal_backend.py` keeping `dependencies = []`.
3. **Phase 3 (`iwq/`)**:
   - Implemented strictly read-side HydraDB lineage projection (`src/iwq/lineage.py`, ADR-003): `LineageGraph`, `build_lineage_graph`, OpenCypher escaping/validation (`to_opencypher_statements`), local GraphRAG queries (`query_idea_lineage`, `query_by_repo`, `query_by_capability`), and `HydraDBProjector` with atomic cursor persistence and loopback-safe HTTP push.
   - Wired `iwq lineage export`, `iwq lineage project`, and `iwq lineage query` into `src/iwq/cli.py`.
4. **Phase 2b (`dispatcher/`)**:
   - Added `src/iwq_dispatcher/http_util.py` (`urlopen_loopback_safe`) and explicit `HTTPError.close()` across `iwq_client.py`, `registry.py`, and `substrates/bilterm.py` so loopback verification passes inside sandboxed proxy environments.
   - Added `BiltermHttpClient.is_available()` and wired `bilterm-rpc` (`playbook.run`) dispatch into `DispatcherEngine._execute_plan` with fallback to `bilterm run <playbook.toml>` CLI.
   - Added executable `scripts/soak_test.py` (`--mode dry-run|mock-bilterm`, dedup, fencing, lineage, and `ResourceWarning` checks).
5. **Docs & Contract Sync (`iwq-umbrella/`)**:
   - Updated `docs/CONTRACTS.md`, `docs/CHANGELOG.md`, `iwq/docs/CHANGELOG.md`, `dispatcher/docs/CHANGELOG.md`, and this checkpoint.

## Baseline Verification Results (All Sandboxed, Zero `ResourceWarning`s)

- `iwq/scripts/verify.sh` — exit 0: `smoke: PASS`, `unit: PASS`, `integration: PASS`
- `python3 -W error::ResourceWarning -m unittest discover -s iwq/tests -t iwq -v` — exit 0: `Ran 45 tests in 4.955s — OK`
- `iwq/bin/iwq lineage` CLI smoke test (`export`, `query --idea/--repo/--cap`, `project --dry-run` / incremental) — exit 0: `nodes: 4, edges: 3, statements: 7`
- `dispatcher/scripts/verify.sh` — exit 0: `smoke: PASS`, `unit: PASS`, `integration: PASS`
- `python3 -W error::ResourceWarning -m unittest discover -s dispatcher/tests -t dispatcher -v` — exit 0: `Ran 13 tests in 3.419s — OK`
- `python3 -W error::ResourceWarning dispatcher/scripts/soak_test.py --jobs 10 --concurrency 4 --mode mock-bilterm --json` — exit 0: `{"ok": true, "mode": "mock-bilterm", "jobs": 10, "concurrency": 4, "completed": 10, "dedup_verified": true, "fencing_verified": true, "bilterm_rpc_calls": 10, "lineage_nodes": 32, "lineage_edges": 66, "resource_warnings": 0, "elapsed_sec": 0.6355}`
- `iwq-umbrella/scripts/verify.sh` — exit 0: `smoke: PASS`, `unit: PASS`

## User Decisions (Verbatim & Locked)

- Multi-surface intake confirmation: `1 - confirm ; 2 - yes both`
  1. Build all intake surfaces inside `iwq/` using Python 3.11+ stdlib + vanilla browser JS/CSS (`dependencies = []`, zero npm/pip deps).
  2. `iwq ingest <path>` supports both one-shot `.md` file/directory ingestion and `--watch` polling (`--interval`, `--max-cycles`).
- Routing & autonomy directives: `/adaptive-model-routing`, `/orchestrating-subagents`, `/supervising-autonomous-sessions`, `continue in subagent driven`.
- Publishing & infra: public GitHub remotes under `bsommers`, utilize `om1` Linux build system / VMs as needed, record upstream tooling recommendations in `docs/UPSTREAM_RECOMMENDATIONS.md`.

## Known Quirks & Dead Ends

- **`dboot-catalog update --gh` resets `darkos`**: scans `~/src` only; always re-apply `darkos` (`local_present: true`, `local_path: ~/darkos`, `remote: github.com/bsommers/darkos`) and capability metadata afterward.
- **Host vs sandbox loopback**: `iwq` and `dispatcher` Python clients now bypass `HTTP_PROXY` for `127.0.0.1`/`localhost`/`::1`; raw `curl http://127.0.0.1:8795/health` inside the sandbox still requires host network access.
- **Subagent `send_message`**: child `send_message` calls to parent may time out waiting on permission prompts; idle-completion summaries deliver cleanly.
- **Missing host runtimes**: `temporal` / `temporal-server`, `temporalio` Python SDK, `hydradb` / `graph-node`, and `bilterm-daemon` are not installed/running on this host; live external integration tests require provisioning them first.

## Authorizations

- Prior session authorized creating public GitHub repos and pushing `v0.1.0`/`v0.2.0` to `bsommers/{iwq-umbrella,iwq,iwq-dispatcher}`.
- Local commits `8aa4c83` (`iwq`), `5759a31` (`dispatcher`), and this `iwq-umbrella` checkpoint commit are **NOT pushed**. Confirm before running `git push`, tagging releases, or modifying upstream repos (`repo-index`, `swe-skills-2`, `dboot`, `darkos`, `bilterm`).

## Next Steps (exact commands, in order)

1. `cd ~/src/software_dev/idea_work_queue/iwq-umbrella && ./scripts/verify.sh`
2. `cd ~/src/software_dev/idea_work_queue/iwq && python3 -W error::ResourceWarning -m unittest discover -s tests -t . -v`
3. `cd ~/src/software_dev/idea_work_queue/dispatcher && python3 -W error::ResourceWarning scripts/soak_test.py --jobs 10 --concurrency 4 --mode mock-bilterm --json`
4. Push local commits (after user confirmation): `git -C iwq push && git -C dispatcher push && git -C iwq-umbrella push`
5. Optional live runs:
   - Phase 2 live Temporal: install `iwq[temporal]` + run `temporal server start-dev` and exercise `TemporalSdkTransport`.
   - Phase 2b live soak: run `iwq-dispatch` against live `bilterm-daemon` + `darkos make` in isolated `cvm` sandbox or `om1`.
   - Phase 3 live HydraDB: point `iwq lineage project --hydradb-url http://127.0.0.1:<port>` at a running `graph-node` instance.
   - Phase 4: apply `docs/UPSTREAM_RECOMMENDATIONS.md` changes in `repo-index`, `swe-skills-2`, `dboot`, `bilterm`, and `darkos`.
