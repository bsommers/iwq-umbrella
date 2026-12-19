# Cross-Repo Contracts Reference

This document summarizes the canonical interfaces shared between `iwq-umbrella`, `iwq`, and `dispatcher`. Machine-readable schemas live in `schemas/*.schema.json` and `contracts/iwq-openapi.yaml`.

## 1. `iwq` CLI & Intake Surfaces Contract (`iwq`, `iwq-tui`, `iwq-gui`)

All Part 1 intake surfaces use only the Python standard library. Queue commands accept `--db <path>` (defaults to `$IWQ_DB` or `~/.local/share/iwq/iwq.db`) and `--json`; intake surfaces (`add`, `capture`, `ingest`, `tui`, `gui`, `list`, `show`, `cancel`, `reap-expired`, `events`, `doctor`) also accept `--url <http://127.0.0.1:8796>` via `IntakeClient`.

| Command / Launcher | Purpose | Key Flags |
| --- | --- | --- |
| `iwq init` | Initialize SQLite WAL schema idempotently | `--db` |
| `iwq enqueue` | Enqueue an idea (idempotent by `idempotency_key`) | `--title`, `--spec FILE\|-`, `--priority 0..100`, `--profile`, `--repo`, `--tags a,b`, `--caps x,y`, `--max-attempts 3`, `--idempotency-key` |
| `iwq add` | Rapid single-command idea intake (`v0.2.0`) | `<title>` / `--title`, `--spec`, `--priority`, `--profile`, `--repo`, `--tags`, `--caps`, `--url` |
| `iwq capture` | Open `$VISUAL`/`$EDITOR` Markdown template with `---` frontmatter (`v0.2.0`) | `--title`, `--profile`, `--priority`, `--url` |
| `iwq ingest` | Ingest a `.md` file or folder of `*.md` files idempotently (`v0.2.0`) | `<path>`, `--watch`, `--interval`, `--url` |
| `iwq tui` / `bin/iwq-tui` | Launch zero-dependency `curses` interactive TUI (`v0.2.0`) | `--db`, `--url` |
| `iwq gui` / `bin/iwq-gui` | Launch native `tkinter`/`ttk` desktop GUI (`v0.2.0`) | `--db`, `--url` |
| `iwq list` | List ideas filtered by status | `--status`, `--limit`, `--url` |
| `iwq show <id>` | Show single `IdeaItem` and optional audit events | `--events`, `--url` |
| `iwq claim` | Atomically lease highest-priority `pending` idea | `--worker`, `--ttl 300`, `--profiles a,b` |
| `iwq heartbeat <id>` | Renew lease & optionally update active phase | `--worker`, `--epoch`, `--ttl`, `--status` |
| `iwq complete <id>` | Mark leased idea `completed` (fenced by `epoch`) | `--worker`, `--epoch`, `--result-json` |
| `iwq fail <id>` | Record failure; requeue or move to `dead_letter`/`failed` | `--worker`, `--epoch`, `--error`, `--retryable\|--no-retry` |
| `iwq cancel <id>` | Cancel non-terminal idea | `--reason`, `--url` |
| `iwq reap-expired` | Requeue or dead-letter expired active leases | `--url`, `--json` |
| `iwq events [<id>]` | Query append-only `idea_events` audit ledger | `--limit`, `--url` |
| `iwq doctor` | Verify DB connectivity, WAL mode, or HTTP daemon health | `--url`, `--json` |
| `iwq serve` | Start loopback `iwq-httpd` server (`127.0.0.1:8796`) | `--bind 127.0.0.1:8796` |
| `iwq lineage export` | Export read-side lineage graph to OpenCypher or JSON (`ADR-003`) | `--db`, `--out`, `--format cypher\|json`, `--json` |
| `iwq lineage project` | Incrementally project new `idea_events` to HydraDB HTTP (`POST /v1/cypher`) | `--db`, `--hydradb-url`, `--cursor`, `--dry-run`, `--json` |
| `iwq lineage query` | Local GraphRAG lineage query over `Idea`, `Repository`, or `Capability` | `--db`, `--idea\|--repo\|--cap`, `--json` |

`parse_idea_markdown` supports both inline YAML lists (`tags: [a, b]`) and block lists (`tags:\n  - a\n  - b`, including `caps:` / `capabilities_required:`, quoted items, and inline comments).

Phase 2 `TemporalQueueBackend` defines `TemporalTransport` with `InMemoryTemporalTransport` (for offline workflow, signal `approve_ship`/`pause_execution`/`resume_execution`/`cancel_idea`, state query, and Saga compensation tests) and lazy-imported `TemporalSdkTransport` (`build_idea_workflow_classes`, `create_temporal_worker`), preserving zero runtime dependencies (`dependencies = []`).

## 2. `iwq-httpd` HTTP & MCP Contract (`127.0.0.1:8796`)

Security guards:
- Rejects non-loopback `--bind` hosts at startup.
- Rejects non-loopback `Host` headers (`403 Forbidden`).
- Rejects `Sec-Fetch-Site: cross-site` and `same-site` (`403 Forbidden`).

Web Frontend & SSE endpoints:
- `GET /` -> `200 text/html; charset=utf-8` (embedded Web Frontend, `Content-Security-Policy: default-src 'self'`)
- `GET /ui/app.css` -> `200 text/css; charset=utf-8`
- `GET /ui/app.js` -> `200 application/javascript; charset=utf-8`
- `GET /v1/events/stream?since=0&max_events=0&timeout=0` -> `200 text/event-stream` (live `IdeaEvent` SSE frames + keepalives)

REST & MCP endpoints:
- `GET /health` -> `200 {"ok": true, "service": "iwq-httpd", "version": "...", "backend": "sqlite-wal", "loopback_only": true, "total_ideas": N, "pending_ideas": N}`
- `GET /v1/ideas?status=...&limit=...` -> `200 {"ideas": [...]}`
- `POST /v1/ideas` -> `201 Created` (`{"idea": {...}, "deduplicated": false}`) or `200 OK` (`"deduplicated": true`)
- `GET /v1/ideas/{idea_id}` -> `200 {"idea": {...}}` or `404`
- `GET /v1/ideas/{idea_id}/events?limit=...` -> `200 {"events": [...]}`
- `POST /v1/ideas/claim` -> `200 {"claimed": true|false, "idea": {...}|null, "lease_epoch": N}`
- `POST /v1/ideas/{idea_id}/heartbeat` -> `200 {"idea": {...}}` or `409` on `FencingError`
- `POST /v1/ideas/{idea_id}/complete` -> `200 {"idea": {...}}` or `409` on `FencingError`
- `POST /v1/ideas/{idea_id}/fail` -> `200 {"idea": {...}}` or `409` on `FencingError`
- `POST /v1/ideas/{idea_id}/cancel` -> `200 {"idea": {...}}`
- `POST /v1/reap` -> `200 {"requeued": [...], "dead_lettered": [...]}`
- `POST /mcp` -> JSON-RPC 2.0 (`initialize`, `tools/list`, `tools/call`)

MCP tools (`iwq-mcp` stdio and `POST /mcp`):
`iwq_enqueue`, `iwq_list`, `iwq_show`, `iwq_claim`, `iwq_heartbeat`, `iwq_complete`, `iwq_fail`, `iwq_reap_expired`, `iwq_events`, `iwq_cancel`.

## 3. `dispatcher` CLI Contract (`iwq-dispatch`)

| Command | Purpose | Key Flags |
| --- | --- | --- |
| `iwq-dispatch doctor` | Probe `iwq`, `dboot-mcp`, `bilterm`, `cvm`, `darkos`, `mad`, `mads`, `prov-vm`, `buildwatch`, `gantt-tracker` | `--iwq-url`, `--iwq-db`, `--json` |
| `iwq-dispatch plan <id>` | Resolve tools via registry & emit `DispatchPlan` | `--profile`, `--iwq-url`, `--iwq-db`, `--json` |
| `iwq-dispatch render-playbook` | Render deterministic `bilterm` TOML playbook for `<id>` | `--idea-id`, `--profile`, `--out` |
| `iwq-dispatch once` | Claim one item, dispatch (or `--dry-run`), heartbeat, complete/fail | `--worker`, `--dry-run`, `--execute`, `--profile`, `--ttl`, `--json` |
| `iwq-dispatch daemon` | Supervised worker pool with SIGINT/SIGTERM drain and `>3` failure circuit breaker | `--worker-prefix`, `--concurrency`, `--poll-sec`, `--max-jobs`, `--dry-run`, `--execute` |

## 4. `dboot-mcp` Registry Integration (`127.0.0.1:8795`)

`dispatcher` calls `POST http://127.0.0.1:8795/mcp` with:
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "catalog_search",
    "arguments": {"query": "darkos", "top": 5}
  }
}
```
If `dboot-httpd` is unreachable within 2 seconds, `dispatcher` falls back to `~/.local/share/dboot/catalog.json`, `~/.local/share/swe-skills/tool-registry.json`, and `shutil.which(...)`.

## 5. `bilterm` Playbook & HTTP RPC Contract (`127.0.0.1:8088`)

Generated playbooks follow `bilterm run <file.toml>` syntax (`[[steps]]` with `action = "colon"` for `:vsplit`, `:split`, `:agent enable on`, `:agent name <pane> <agent>` and `action = "feed_output"` with OSC 133 `C`/`D` sequences). Live daemon control uses `POST http://127.0.0.1:8088/rpc` with `Authorization: Bearer <token>` read from `$XDG_RUNTIME_DIR/bilterm/bilterm-http.token`. When `DispatcherEngine` receives a `bilterm_client` whose `is_available()` probe succeeds, `bilterm` jobs dispatch via `playbook.run` RPC (`transport: "bilterm-rpc"`) before falling back to `bilterm run <playbook.toml>`.

Loopback HTTP clients across `iwq` and `dispatcher` bypass inherited `HTTP_PROXY` for `127.0.0.1`, `localhost`, and `::1`. Concurrent end-to-end soak verification is available via `dispatcher/scripts/soak_test.py --jobs N --concurrency C --mode dry-run|mock-bilterm --json`.
