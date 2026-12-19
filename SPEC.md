# Master Two-Part Detailed Build Specification — Idea Work Queue (IWQ)

- **Version**: `0.2.0`
- **Umbrella Repository**: `https://github.com/bsommers/iwq-umbrella` (local: `iwq-umbrella/`)
- **Part 1 Repository**: `https://github.com/bsommers/iwq` (local: `iwq/`)
- **Part 2 Repository**: `https://github.com/bsommers/iwq-dispatcher` (local: `dispatcher/`)
- **Status**: `v0.2.0` canonical specification and runnable stdlib baseline

---

## 1. System Goal & Scope

The **Idea Work Queue (IWQ)** system turns raw software ideas (prose specs, feature requests, or structured briefs) into verified software repositories built by autonomous coding agents running in isolated sandboxes, virtual machines, or remote Linux build hosts (`om1`).

The architecture splits cleanly into two decoupled, contract-bound subsystems:

1. **Part 1 (`iwq`) — Durable Idea Work Queue**: Accepts, deduplicates, prioritizes, leases, heartbeats, checkpoints, and records outcomes for software project ideas using an ACID **SQLite WAL** store with `BEGIN IMMEDIATE` transactions and monotonic `lease_epoch` fencing tokens, exposed via stdlib-only intake surfaces: CLI (`iwq` including `add`, `capture`, `ingest`, `tui`, `gui`), standalone `iwq-tui` (`curses`) and `iwq-gui` (`tkinter`), loopback HTTP + embedded Web UI (`/` + SSE `/v1/events/stream` on `127.0.0.1:8796`), and Model Context Protocol (`iwq-mcp` stdio and HTTP `/mcp`). Includes a pluggable `QueueBackend` contract for optional **Temporal** durable workflow execution (Phase 2) and **HydraDB** read-side idea-lineage graph projection (Phase 3).
2. **Part 2 (`dispatcher`) — Autonomous Worker Spawner & Orchestrator**: Claims leased items from `iwq`, queries the **Local Tool Registry** (`dboot-mcp` at `http://127.0.0.1:8795/mcp` with fallback to `~/.local/share/dboot/catalog.json` and `~/.local/share/swe-skills/tool-registry.json`) to resolve available local/remote execution substrates, generates deterministic `bilterm` TOML playbooks or drives `bilterm` HTTP RPC (`127.0.0.1:8088`), launches isolated workers (`darkos`, `cvm`, `mad`/`mads`, `prov-vm` / `*-devvm`, or `om1` remote SSH/flock builds), renews `lease_epoch` heartbeats, and commits final `complete`/`fail` transitions.

---

## 2. Part 1 Detailed Build Specification (`iwq`)

### 2.1 Storage Engine & Durability Invariants

- **Canonical Store (`v0.1.0`)**: Single-file SQLite database (`$IWQ_DB` or `~/.local/share/iwq/iwq.db`) configured with:
  - `PRAGMA journal_mode=WAL;`
  - `PRAGMA synchronous=NORMAL;`
  - `PRAGMA foreign_keys=ON;`
  - `busy_timeout=5000` (ms)
- **Why SQLite WAL + `BEGIN IMMEDIATE` first**: Proven locally in `mads` (`~/src/meso/mads`), requires zero external daemon, provides single-writer `SELECT FOR UPDATE` exclusion via `BEGIN IMMEDIATE`, and guarantees ACID crash durability on local workstations (`docs/RESEARCH_DURABLE_QUEUE.md`, `docs/adr/001-sqlite-wal-plus-temporal-adapter.md`).
- **Schema (`ideas` & `idea_events`)**:
  - `ideas` holds `idea_id` (PK), `idempotency_key` (UNIQUE SHA-256), `title`, `spec_markdown`, `priority` (`0..100`, default `50`), `status`, `target_profile`, `repo_target`, `tags_json`, `capabilities_json`, `attempt`, `max_attempts` (default `3`), `lease_owner`, `lease_epoch` (monotonic integer fencing token), `lease_expires_at`, `result_json`, `error_detail`, `created_at`, `updated_at`.
  - `idea_events` is an append-only audit log (`event_id`, `idea_id`, `event_type`, `actor`, `lease_epoch`, `payload_json`, `created_at`).

### 2.2 State Machine & Fencing Rules

Allowed `status` values:
`pending | leased | planning | building | verifying | awaiting_approval | completed | failed | dead_letter | cancelled`.

State transitions:
- `enqueue`: Inserts a `pending` row. If `idempotency_key` already exists, returns the existing row with `deduplicated=true` and writes no duplicate row.
- `claim(worker_id, ttl_sec=300, profiles=None)`: Executes inside `BEGIN IMMEDIATE`, selects the highest `priority DESC, created_at ASC` row with `status = 'pending'` (filtered by `target_profile` when `profiles` is given), increments `attempt = attempt + 1`, increments `lease_epoch = lease_epoch + 1`, sets `status = 'leased'`, `lease_owner = worker_id`, and `lease_expires_at = now + ttl_sec`.
- `heartbeat(idea_id, worker_id, lease_epoch, ttl_sec=300, status=None)`: Verifies `lease_owner == worker_id` and `lease_epoch == current_epoch` while item is in an active lease state (`leased | planning | building | verifying | awaiting_approval`). On mismatch, raises `FencingError` (`409 Conflict` over HTTP). Extends `lease_expires_at` and optionally transitions `status` across active phases (`planning`, `building`, `verifying`, `awaiting_approval`).
- `complete(idea_id, worker_id, lease_epoch, result=None)`: Verifies fencing (`lease_owner` + `lease_epoch`), transitions to `completed`, stores `result_json`, clears `lease_expires_at`, and appends `completed` event.
- `fail(idea_id, worker_id, lease_epoch, error, retryable=True)`: Verifies fencing. If `retryable` and `attempt < max_attempts`, clears `lease_owner`/`lease_expires_at` and returns to `pending`; otherwise sets `dead_letter` (when exhausted) or `failed` (when `not retryable`).
- `reap_expired()`: Scans active lease rows (`leased | planning | building | verifying`) with `lease_expires_at <= now_utc` inside `BEGIN IMMEDIATE`; requeues (`attempt < max_attempts`) or moves to `dead_letter`.
- `cancel(idea_id, reason='')`: Moves non-terminal items to `cancelled` and clears active lease fields.

### 2.3 `QueueBackend` & Phase 2/3 Adapters

- `QueueBackend` defines the Python `Protocol`/`ABC` implemented by `SQLiteQueueBackend` (`v0.1.0`) and `TemporalQueueBackend` (Phase 2 adapter contract).
- **Temporal Adapter Contract (Phase 2)**:
  - Models each `idea_id` as an `IdeaWorkflow` with activities `EnrichIdea`, `SpecGate`, `ProvisionWorkspace`, `DispatchWorker`, `VerifyGate`, and `ShipApproval`.
  - Uses Temporal activity heartbeats (`heartbeat_timeout`), pause/resume/cancel Signals, state Queries, and Saga compensations (releasing VM/container leases on failure).
  - Requires `temporalio` Python SDK + Temporal server (`temporal server start-dev` or PostgreSQL-backed Temporal cluster). Because `temporal` is absent on the baseline host, `TemporalQueueBackend` raises a crisp `NotConfiguredError` when invoked without configuration.
- **HydraDB Lineage Projection (Phase 3)**:
  - Read-side asynchronous subscriber over `idea_events` projecting idea -> repository -> dependency -> capability graphs into HydraDB (`graph-node` / OpenCypher / Bolt). Never on the transactional enqueue/claim path (`docs/adr/003-hydradb-lineage-separation.md`).

### 2.4 Part 1 Surface Contracts (`iwq`, `iwq-httpd`, `iwq-mcp`, `iwq-tui`, `iwq-gui`)

All Part 1 surfaces are **stdlib-only** (zero external runtime dependencies) and share `IntakeClient`, operating seamlessly against either local SQLite (`--db PATH` / `$IWQ_DB`) or a running `iwq-httpd` daemon (`--url http://127.0.0.1:8796`).

- **CLI (`bin/iwq`)**:
  - Core queue commands: `init`, `enqueue`, `list`, `show`, `claim`, `heartbeat`, `complete`, `fail`, `cancel`, `reap-expired`, `events`, `doctor`, `serve` — accepting `--db PATH` (`IWQ_DB`) and `--json`.
  - Rapid & batch intake commands (`v0.2.0`): `add` (quick title/spec intake), `capture` (`$VISUAL`/`$EDITOR` Markdown handoff via `0600` temp file with `shlex.split` + `argv` execution, no `shell=True`), `ingest` (idempotent Markdown file or folder ingestion with YAML-style `---` frontmatter parsing and `--watch` polling), `tui`, and `gui`, supporting `--url` to target `iwq-httpd`.
- **Terminal & Desktop UIs (`bin/iwq-tui`, `bin/iwq-gui`)**:
  - `bin/iwq-tui` (`iwq tui`): zero-dependency `curses` TUI backed by headless `TuiController` with status presets (`all`, `pending`, `leased`, `completed`, `dead_letter`), search (`/`), quick-add (`n`), `$EDITOR` capture (`e`), cancel (`c`), reap (`R`), and `--db`/`--url`.
  - `bin/iwq-gui` (`iwq gui`): native `tkinter`/`ttk` desktop GUI backed by headless `GuiViewModel` with idea list, capture form, spec/audit event inspector, cancel/reap actions, Web UI launcher, and `--db`/`--url`.
- **Loopback HTTP + Web UI + SSE (`bin/iwq-httpd`, default `127.0.0.1:8796`)**:
  - Rejects non-loopback bind hosts (`validate_loopback_bind`), rejects non-loopback `Host` headers (`403`), and rejects `Sec-Fetch-Site` `cross-site`/`same-site` browser requests (`403`).
  - Serves embedded zero-dependency Web Frontend at `GET /`, `GET /ui/app.css`, and `GET /ui/app.js` with `Content-Security-Policy: default-src 'self'`, `X-Content-Type-Options: nosniff`, and `Cache-Control: no-store`.
  - Streams live audit events via `GET /v1/events/stream` (`text/event-stream`) with query parameters `since`, `max_events`, and `timeout`.
  - Exposes REST/MCP endpoints: `GET /health` (`/healthz`), `GET/POST /v1/ideas`, `GET /v1/ideas/<id>`, `GET /v1/ideas/<id>/events`, `POST /v1/ideas/claim`, `POST /v1/ideas/<id>/{heartbeat,complete,fail,cancel}`, `POST /v1/reap`, and `POST /mcp`.
  - Full OpenAPI 3.1 contract in `contracts/iwq-openapi.yaml`.
- **MCP (`bin/iwq-mcp` stdio & `POST /mcp`)**: Exposes JSON-RPC 2.0 tools `iwq_enqueue`, `iwq_list`, `iwq_show`, `iwq_claim`, `iwq_heartbeat`, `iwq_complete`, `iwq_fail`, `iwq_reap_expired`, `iwq_events`, and `iwq_cancel`.

---

## 3. Part 2 Detailed Build Specification (`dispatcher`)

### 3.1 Registry-First Tool Resolution

Part 2 never hardcodes local checkout paths or assumes static binaries. Instead, `ToolRegistryClient` resolves capabilities in strict priority order:

1. **Live Registry MCP**: `POST http://127.0.0.1:8795/mcp` (`dboot-mcp` `tools/call` `catalog_search`, 2s timeout).
2. **Local Catalog Caches**: `~/.local/share/dboot/catalog.json` and `~/.local/share/swe-skills/tool-registry.json`.
3. **Host PATH Discovery**: `shutil.which(...)` for canonical binaries (`bilterm`, `cvm`, `darkos`, `prov-vm`, `buildwatch`, `coordinator`, `mad`, `mads`).

Resolved paths are sanitized against shell metacharacters and verified on disk before constructing command `argv` lists.

### 3.2 Supported Dispatch Profiles & Substrates

| Profile | Primary Substrate(s) | Typical Use Case | Execution Shape |
| --- | --- | --- | --- |
| `auto` | Selected from `capabilities_required`, `tags`, and registry availability | Default unattended intake | Picks `darkos-cvm` if `darkos`+`cvm` available, else `bilterm-claude` / `mad-routed` |
| `darkos-cvm` | `darkos` + `cvm` (`+ bilterm` pane wrapper) | Full spec-to-ship autonomous repo creation | `darkos make --from <spec> --into <workspace> --name <slug> --executor cvm --llm-cli <claude\|agy>` |
| `bilterm-claude` | `bilterm` + `cvm` (`--agent claude`) | Interactive/observable Claude Code session in TUI/GUI pane | Spawns `bilterm` pane via TOML playbook or `127.0.0.1:8088/rpc`, runs `cvm` inside pane |
| `bilterm-agy` | `bilterm` + `cvm` (`--agent agy`) | Heavy architecture/docs/batch session via Antigravity | Spawns `bilterm` pane, runs `cvm --agent agy` |
| `mad-routed` | `mad` + `mads` (`+ bilterm`) | Subscription quota balancing across `claude` and `agy` | Routes via `mad` with `.active_context/` pruning and `.opengsd_handoff.md` baton |
| `devvm` | `prov-vm` (`win-devvm`, `lin-devvm`, `fedora-vms`, `freebsd-kvm`) + `bilterm :ssh-tmux` | Cross-OS builds (Windows MSVC, FreeBSD, Fedora, `game-dev` Godot) | `prov-vm provision\|start\|wait\|exec` inside `bilterm` SSH/tmux pane |
| `om1-remote` | `om1` Arch/Omarchy Linux build host + `buildwatch` / `bilterm :ssh-tmux` / `cvm` | Heavy Linux/KVM/Docker offloading off the primary workstation | Dispatches via `ssh om1` / `buildwatch` flock verify / `prov-vm` on `om1` |

### 3.3 `bilterm` Control Plane & Playbook Synthesis

For every dispatched job, `dispatcher` can synthesize a deterministic `bilterm` TOML playbook (`[[steps]]`):
- Creates split layout (`:vsplit`, `:split`), enables agent bus (`:agent enable on`), assigns pane names (`:agent name <pane> <worker_id>`), sets OSC 133 command markers (`\u001b]133;C\u0007` / `\u001b]133;D;0\u0007`), and executes the worker command.
- When `bilterm` daemon HTTP (`127.0.0.1:8088`) is active, `BiltermHttpClient` authenticates using the Bearer token at `$XDG_RUNTIME_DIR/bilterm/bilterm-http.token` and sends JSON-RPC 2.0 `POST /rpc` (`workspace.status`, `pane.exec`, `playbook.run`, `wm.command`).
- Otherwise falls back cleanly to `bilterm run <playbook.toml>` or `--dry-run` plan emission.

### 3.4 Worker Supervision, Heartbeats & Circuit Breakers

- **Lease Renewal Loop**: Background heartbeat thread renews `iwq` lease every `ttl_sec / 3` seconds with the held `lease_epoch`, transitioning `leased -> planning -> building -> verifying`.
- **Safe Process Execution**: Strictly forbids `shell=True`. Uses explicit `argv` lists, regex-sanitized workspace slugs (`^[a-z0-9][a-z0-9-]{0,62}$`), and `0600` spec files.
- **Circuit Breaker**: Daemon mode (`iwq-dispatch daemon`) tracks consecutive failures across workers and halts dispatching after `> 3` consecutive non-convergent failures, logging diagnostics without burning subscriptions or queue retries.
- **Telemetry**: Best-effort `.tracker/` event emission compatible with `gantt-swarm-tracker` (`127.0.0.1:4780`).

---

## 4. Security & Trust Boundaries

1. **Loopback-Only Bindings**: `iwq-httpd` (`127.0.0.1:8796`) and ecosystem services (`8795`, `8088`, `9800`, `8792`, `4780`) bind only to loopback and validate `Host` / `Sec-Fetch-Site` headers.
2. **Untrusted Spec Isolation**: Prose specs inside `IdeaItem.spec_markdown` are treated as untrusted input — never interpolated into shell strings, never passed to `shell=True`, and executed inside `cvm` / `*-devvm` sandboxes during `--execute` runs.
3. **Credential Hygiene**: Bearer tokens (`$XDG_RUNTIME_DIR/bilterm/bilterm-http.token`, `~/.config/cvm/daemon_token`) are read from `0600` runtime paths and never logged or serialized into `DispatchPlan` / `IdeaEvent` outputs.
4. **Portable Paths**: Committed docs, schemas, and configs use `~` or `$HOME`, never machine-specific absolute home paths.

---

## 5. Verification Gates

Each repository maintains an executable `scripts/verify.sh` supporting `--quick` and emitting `target/verify/summary.tsv` and `target/verify/report.md`:

- `iwq-umbrella`: `./scripts/verify.sh` validates repository layout, Draft 2020-12 JSON Schemas, OpenAPI 3.1 contract consistency, internal Markdown links, and zero placeholder/absolute-path leaks.
- `iwq`: `./scripts/verify.sh` validates CLI smoke tests, SQLite WAL `BEGIN IMMEDIATE` concurrency and `lease_epoch` fencing tests, MCP tool calls, Temporal `NotConfiguredError` boundary, and live ephemeral `iwq-httpd` REST/MCP integration tests.
- `dispatcher`: `./scripts/verify.sh` validates CLI smoke tests, `dboot-mcp` + JSON fallback registry resolution, `bilterm` TOML playbook generation, all substrate `argv` builders (including `om1-remote` and `devvm`), circuit breaker behavior, and end-to-end `iwq` queue integration.
