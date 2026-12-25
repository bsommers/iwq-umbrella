---
status: COMPLETE — v0.2.1/v0.1.1 tagged; live Temporal, bilterm, HydraDB verified; Phase 4 upstream branches pushed; bilterm --iwq-lease reverted upstream (`09ab97e`) until receiver exists
next: None required; optionally implement bilterm receiver for `--iwq-lease` and re-apply `feat/iwq-lease` (`9bfc662`)
depends: [iwq, iwq-dispatcher]
---

# Checkpoint — IWQ System (`v0.2.1` + Live Temporal, `bilterm`, and HydraDB)

**Status:** COMPLETE — all three repos committed, tagged (`v0.2.1` on `iwq`, `v0.1.1` on `dispatcher`), and live-verified against `dboot-httpd`, `temporal-dev`, `iwq-bilterm-daemon`, and `iwq-hydradb`

- **Date**: 2026-12-25
- **Workspace**: `~/src/software_dev/idea_work_queue`
- **Active Host Services (systemd `--user`, enabled)**:
  - `dboot-httpd.service` — `http://127.0.0.1:8795` (`/health` HTTP 200 `ok: true`, `version: "0.2.0"`, `loopback_only: true`).
  - `temporal-dev.service` — `~/.local/bin/temporal` `v1.11.0` (Server `1.33.0`, UI `2.61.0`), gRPC `127.0.0.1:7233` (`default` namespace registered), Web UI `http://127.0.0.1:8233/` (HTTP 200), SQLite persistence at `~/.local/share/temporal/temporal-dev.db`.
  - `iwq-bilterm-daemon.service` — `~/.local/bin/bilterm --daemon --name iwq --host-ptys --http 127.0.0.1:8089` (`host_ptys: true`, bearer token `0600` at `$XDG_RUNTIME_DIR/bilterm/bilterm-http.token`). Note: port `8088` is occupied by host `nginx`, and pre-existing user `bilterm` daemons `main` (39 sessions) and `default` were left untouched.
  - `iwq-hydradb` (Docker, `ghcr.io/hydra-db/hydradb:latest`) — `http://127.0.0.1:8443` (`GRAPH_ID=default`, `GRAPH_CELL_ID=cell-0`, Bolt `127.0.0.1:7687`, metrics `127.0.0.1:9090`, auth token at `/run/secrets/auth-token`).
- **Temporal Python SDK Environment**:
  - `iwq/.venv` (gitignored, Python `3.13.7`) has editable `iwq[temporal]` with `temporalio==1.38.0`.
  - System `python3` remains strictly stdlib-only (`dependencies = []`, no `temporalio`).
- **Registry State**:
  - `~/.local/share/swe-skills/tool-registry.json`: `220` tools indexed (`219` available locally), enriched with capability metadata and `darkos` (`remote: github.com/bsommers/darkos`).
  - `~/.local/share/dboot/catalog.json`: `313` repos (`local_count=240` after `darkos` enrichment).

## Repositories, Branches & Synced SHAs

All three repositories are clean and synced with `origin/main`:

| Local Directory | GitHub Remote | Branch | Verified SHA | Sync | Status |
| --- | --- | --- | --- | --- | --- |
| `iwq-umbrella/` | `https://github.com/bsommers/iwq-umbrella` | `main` | `383c460` (+ this checkpoint commit) | synced | Architecture, `SPEC.md`, research, repo survey, schemas, OpenAPI `0.2.0`, `CONTRACTS.md`, `CHANGELOG.md`, `CHECKPOINT.md` |
| `iwq/` | `https://github.com/bsommers/iwq` | `main` | `d7b434b` (`v0.2.1`) | synced | `v0.2.1` + HydraDB `/v1/graphs/{graph_id}/query` API batches/auth CLI + lazy `_temporal_sdk_defs.py` (`temporalio==1.38.0`) |
| `dispatcher/` | `https://github.com/bsommers/iwq-dispatcher` | `main` | `53b96ef` (`v0.1.1`) | synced | `v0.1.1` + `--mode live-bilterm` soak test, `BILTERM_HTTP_URL` / `BILTERM_TOKEN_FILE` env defaults, loopback bypass |

## Done This Session (with evidence)

1. **Pushed local commits** to `origin/main` for `iwq` (`8aa4c83` -> `bd96de9`), `iwq-dispatcher` (`5759a31` -> `6fdcea9`), and `iwq-umbrella` (`5331df2` -> checkpoint).
2. **Provisioned Temporal**:
   - Installed Temporal CLI `1.11.0` to `~/.local/bin/temporal`.
   - Created & enabled `~/.config/systemd/user/temporal-dev.service` (`127.0.0.1:7233` gRPC, `127.0.0.1:8233` UI HTTP `200`).
   - Created `iwq/.venv` (`Python 3.13.7`) and installed `-e 'iwq[temporal]'` (`temporalio==1.38.0`).
   - Fixed `temporalio==1.38.0` local-class restriction by moving `IdeaWorkflow` and 6 `@activity.defn` stubs into lazy-imported `iwq/src/iwq/backends/_temporal_sdk_defs.py` and adding `rpc_timeout=timedelta(seconds=3)` + skip-on-error in `list_ideas()`.
   - Verified live worker end-to-end against `127.0.0.1:7233`: `doctor()` returned `ok: true, sdk_installed: true, reachable: true`; `IdeaWorkflow` ran through `EnrichIdea..VerifyGate` to `awaiting_approval` (`event_count: 6`), received `approve_ship` signal, and completed (`status: "completed", approved: true, event_count: 9`).
3. **Provisioned `iwq-bilterm-daemon.service`**:
   - Created & enabled `~/.config/systemd/user/iwq-bilterm-daemon.service` (`--daemon --name iwq --host-ptys --http 127.0.0.1:8089`).
   - Left existing `bilterm` daemons (`main`, `default`) and `nginx:8088` untouched; unauthenticated `/health` returns HTTP `401` as expected.
   - Added `BILTERM_HTTP_URL` and `BILTERM_TOKEN_FILE` env-var defaults to `dispatcher/src/iwq_dispatcher/substrates/bilterm.py` + unit test.
   - Verified live `BILTERM_HTTP_URL=http://127.0.0.1:8089` `BiltermHttpClient().is_available()` -> `True` (`host_ptys: True`, `panes: 1`).

## Baseline Verification Results

- `iwq/scripts/verify.sh` (stdlib `python3`) — exit 0: `smoke: PASS`, `unit: PASS`, `integration: PASS`
- `python3 -W error::ResourceWarning -m unittest discover -s iwq/tests -t iwq -v` — exit 0: `Ran 47 tests in 5.502s — OK`
- Live Temporal (`iwq/.venv/bin/python` vs `127.0.0.1:7233`) — exit 0: `awaiting_approval` -> `approve_ship` -> `completed` (`event_count: 9`)
- Live HydraDB (`iwq-hydradb` `http://127.0.0.1:8443`, `graph=default`, `cell=cell-0`) — exit 0: `projected: true`, `hydradb_api_mode: "hydradb"`, `hydradb_batches: 8`, `nodes: 5`, `edges: 5`, `new_cursor: 3`; read-back query returned `gql_status: "00000"` (`status: "completed"`)
- `dispatcher/scripts/verify.sh` — exit 0: `smoke: PASS`, `unit: PASS`, `integration: PASS`
- `python3 -W error::ResourceWarning -m unittest discover -s dispatcher/tests -t dispatcher -v` — exit 0: `Ran 14 tests in 3.461s — OK`
- Live `BiltermHttpClient` (`BILTERM_HTTP_URL=http://127.0.0.1:8089`) — `is_available: True`, `host_ptys: True`, `panes: 1`
- `python3 -W error::ResourceWarning dispatcher/scripts/soak_test.py --jobs 10 --concurrency 4 --mode mock-bilterm --json` — exit 0: `ok: true, completed: 10, bilterm_rpc_calls: 10, resource_warnings: 0`
- `BILTERM_HTTP_URL=http://127.0.0.1:8089 BILTERM_TOKEN_FILE=/run/user/1000/bilterm/bilterm-http.token python3 -W error::ResourceWarning dispatcher/scripts/soak_test.py --jobs 10 --concurrency 4 --mode live-bilterm --json` — exit 0: `ok: true, completed: 10, bilterm_rpc_calls: 10, lineage_nodes: 32, lineage_edges: 66, resource_warnings: 0, elapsed_sec: 0.6947`
- `iwq-umbrella/scripts/verify.sh` — exit 0: `smoke: PASS`, `unit: PASS`

## Known Quirks & Dead Ends

- **`temporal.download` User-Agent**: Python `urllib.request` received HTTP `403`; `curl -fsSL` downloaded the archive cleanly.
- **`temporalio==1.38.0` local classes**: `@workflow.run` rejects classes defined inside function scope — always keep workflow/activity definitions at module scope (`_temporal_sdk_defs.py`).
- **Port `8088` conflict**: `nginx` binds `0.0.0.0:8088` and `[::]:8088`; use `BILTERM_HTTP_URL=http://127.0.0.1:8089` for `iwq-bilterm-daemon.service`.
- **`dboot-catalog update --gh` resets `darkos`**: scans `~/src` only; re-apply `darkos` (`local_present: true`, `local_path: ~/darkos`, `remote: github.com/bsommers/darkos`) and capability metadata afterward.

## Next Steps (Optional Follow-Ups)

1. Phase 4 edits committed & pushed (`origin/main`):
   - `~/src/tools/repo-index` (`main`, synced): `c1171fa` — `--extra-root` + non-`~/src` seed path discovery + `local_path` in `src/repo_index/dboot_catalog.py` (`9 tests OK`).
   - `~/src/dboot` (`main`, synced): `9962f6e` (rebased onto `5212114`) — added `iwq`, `iwq-http`, `iwq-httpd` to `templates/mcp-mesh.example.json`, plus systemd/launchd templates (`7 tests OK`).
2. Phase 4 edits pushed on feature branches:
   - `~/src/swe-skills-2` (`feat/preparing-full-releases`, synced): `fac0c1c` — added `remote`/`capabilities` for `darkos`, `bilterm`, `cvm`, `mad`, `mads`, and curated entries for `aibterm`, `iwq-umbrella`, `iwq`, `iwq-dispatcher` (`docs/CHECKPOINT.md` left uncommitted).
   - `~/darkos` (`feat/make-and-bootstrap`, synced): `bb560d3` — added `src/darkos/make/iwq_hook.py`, `--iwq-lease` + `IWQ_*` env heartbeats in `make_cmd.py`/`flow.py`, `test/test_iwq_hook.py` (`2 tests OK`; `.tracker/` and `docs/CHECKPOINT.md` left uncommitted).
3. `~/src/ai/bilterm` (`main`, behind 119, dirty docs left untouched):
   - The `--iwq-lease` + `IWQ_*` diff in `src/cli/mod.rs` and `src/cli/dispatch_cmd.rs` was already committed on `feat/iwq-lease` (`9bfc662`) and intentionally reverted on `origin/main` (`09ab97e`: `revert: leave --iwq-lease out until a receiver reads it`). Left local working copy untouched.
4. Sub-repo checkpoints (`iwq/docs/CHECKPOINT.md`, `dispatcher/docs/CHECKPOINT.md`) refreshed to `v0.2.1` / `v0.1.1`.
