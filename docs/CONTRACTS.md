# Cross-Repo Contracts Reference

This document summarizes the canonical interfaces shared between `iwq-umbrella`, `iwq`, and `dispatcher`. Machine-readable schemas live in `schemas/*.schema.json` and `contracts/iwq-openapi.yaml`.

## 1. `iwq` CLI Contract (`iwq`)

All commands accept `--db <path>` (defaults to `$IWQ_DB` or `~/.local/share/iwq/iwq.db`) and `--json` for structured JSON output.

| Command | Purpose | Key Flags |
| --- | --- | --- |
| `iwq init` | Initialize SQLite WAL schema idempotently | `--db` |
| `iwq enqueue` | Enqueue an idea (idempotent by `idempotency_key`) | `--title`, `--spec FILE\|-`, `--priority 0..100`, `--profile`, `--repo`, `--tags a,b`, `--caps x,y`, `--max-attempts 3`, `--idempotency-key` |
| `iwq list` | List ideas filtered by status | `--status`, `--limit` |
| `iwq show <id>` | Show single `IdeaItem` and optional audit events | `--events` |
| `iwq claim` | Atomically lease highest-priority `pending` idea | `--worker`, `--ttl 300`, `--profiles a,b` |
| `iwq heartbeat <id>` | Renew lease & optionally update active phase | `--worker`, `--epoch`, `--ttl`, `--status` |
| `iwq complete <id>` | Mark leased idea `completed` (fenced by `epoch`) | `--worker`, `--epoch`, `--result-json` |
| `iwq fail <id>` | Record failure; requeue or move to `dead_letter`/`failed` | `--worker`, `--epoch`, `--error`, `--retryable\|--no-retry` |
| `iwq cancel <id>` | Cancel non-terminal idea | `--reason` |
| `iwq reap-expired` | Requeue or dead-letter expired active leases | `--json` |
| `iwq events [<id>]` | Query append-only `idea_events` audit ledger | `--limit` |
| `iwq doctor` | Verify DB connectivity, WAL mode, and schema version | `--json` |
| `iwq serve` | Start loopback `iwq-httpd` server (`127.0.0.1:8796`) | `--bind 127.0.0.1:8796` |

## 2. `iwq-httpd` HTTP & MCP Contract (`127.0.0.1:8796`)

Security guards:
- Rejects non-loopback `--bind` hosts at startup.
- Rejects non-loopback `Host` headers (`403 Forbidden`).
- Rejects `Sec-Fetch-Site: cross-site` and `same-site` (`403 Forbidden`).

REST endpoints:
- `GET /health` -> `200 {"ok": true, "service": "iwq-httpd", "version": "0.1.0", "backend": "sqlite-wal"}`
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
`iwq_enqueue`, `iwq_list`, `iwq_show`, `iwq_claim`, `iwq_heartbeat`, `iwq_complete`, `iwq_fail`, `iwq_reap_expired`, `iwq_events`.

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

Generated playbooks follow `bilterm run <file.toml>` syntax (`[[steps]]` with `action = "colon"` for `:vsplit`, `:split`, `:agent enable on`, `:agent name <pane> <agent>` and `action = "feed_output"` with OSC 133 `C`/`D` sequences). Live daemon control uses `POST http://127.0.0.1:8088/rpc` with `Authorization: Bearer <token>` read from `$XDG_RUNTIME_DIR/bilterm/bilterm-http.token`.
