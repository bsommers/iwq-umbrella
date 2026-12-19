# System Architecture — Idea Work Queue (IWQ)

## 1. High-Level Topology

```mermaid
flowchart LR
    User["Human / Agent / Trigger"] -->|"CLI add/capture/ingest · TUI · GUI · Web UI"| IWQ["Part 1: iwq (CLI + iwq-tui + iwq-gui + iwq-httpd :8796 + iwq-mcp)"]
    IWQ -->|"SSE /v1/events/stream"| WebUI["Embedded Web Frontend (/ + /ui/*)"]
    IWQ -->|"BEGIN IMMEDIATE WAL + lease_epoch"| DB[("SQLite WAL: iwq.db")]
    IWQ -.->|"Phase 2 Optional"| Temp["Temporal Server (IdeaWorkflow)"]
    IWQ -.->|"Phase 3 Optional"| Hydra["HydraDB (Lineage GraphRAG)"]

    Disp["Part 2: dispatcher (iwq-dispatch)"] -->|"claim / heartbeat / complete"| IWQ
    Disp -->|"POST /mcp (catalog_search)"| Dboot["dboot-mcp / dboot-httpd (:8795)"]
    Dboot --> Reg[("tool-registry.json + catalog.json")]

    Disp -->|"TOML playbook / POST /rpc :8088"| Bilterm["bilterm Mux / GUI"]
    Bilterm -->|"Pane PTY"| DarkOS["darkos make (--executor cvm)"]
    DarkOS --> CVM["cvm Sandbox (Docker / KVM / Podman)"]
    Bilterm -->|"Route & Baton"| MAD["mad + mads (.mads/store.db)"]
    Bilterm -->|":ssh-tmux / prov-vm"| VMs["*-devvm / om1 Linux Build Host"]

    Disp -.->|"Best-effort .tracker/ events"| Tracker["gantt-swarm-tracker (:4780)"]
    VMs -.->|"SSH flock status"| BW["buildwatch (:8792)"]
```

## 2. Host Port Allocation Map

All local services bind strictly to loopback (`127.0.0.1` / `localhost` / `::1`) unless explicitly proxied over an authenticated SSH tunnel.

| Service | Default Bind | Auth | Role in IWQ Ecosystem |
| --- | --- | --- | --- |
| `dboot-httpd` (`dboot-mcp`) | `127.0.0.1:8795` | None (Host/Sec-Fetch guarded) | Unified repository & tool registry MCP (`catalog_search`, `catalog_where`, `dfind`, `host_probe`) |
| `iwq-httpd` (`iwq-mcp`) | `127.0.0.1:8796` | None (Host/Sec-Fetch guarded) | Durable Idea Work Queue REST + Web UI (`/`) + SSE (`/v1/events/stream`) + Streamable HTTP MCP |
| `bilterm` HTTP daemon | `127.0.0.1:8088` | Bearer token (`$XDG_RUNTIME_DIR/bilterm/bilterm-http.token`) | Composite-pane terminal multiplexer JSON-RPC (`POST /rpc`) and SSE (`/events`) |
| `cvm` daemon | `127.0.0.1:9800` | Bearer token (`~/.config/cvm/daemon_token`) | Isolated sandbox lifecycle control plane |
| `buildwatch` | `127.0.0.1:8792` | CSRF + SSH config | Remote builder (`om1`) SSH & `flock` verification monitor |
| `gantt-swarm-tracker` | `127.0.0.1:4780` | None (loopback) | Live SSE Gantt timeline & token/cost telemetry dashboard |

## 3. End-to-End Dispatch Sequence

```mermaid
sequenceDiagram
    autonumber
    participant Submitter as Idea Submitter
    participant IWQ as iwq-httpd (:8796)
    participant Disp as iwq-dispatch
    participant Reg as dboot-mcp (:8795)
    participant Mux as bilterm (:8088 / CLI)
    participant Worker as darkos / cvm / om1 / devvm

    Submitter->>IWQ: POST /v1/ideas (title, spec_markdown, idempotency_key)
    IWQ-->>Submitter: 201 Created (idea_id, status=pending)

    Disp->>IWQ: POST /v1/ideas/claim (worker_id, ttl_sec=300)
    IWQ-->>Disp: IdeaItem + lease_epoch=1

    Disp->>Reg: POST /mcp catalog_search (capabilities_required)
    Reg-->>Disp: Resolved tool coordinates & availability

    Disp->>Mux: Render & dispatch TOML playbook / POST /rpc pane.exec
    Mux->>Worker: Spawn isolated build in cvm / prov-vm / om1
    loop Every ttl_sec / 3
        Disp->>IWQ: POST /v1/ideas/{id}/heartbeat (lease_epoch=1, status=building)
        IWQ-->>Disp: Extended lease_expires_at
    end

    Worker-->>Mux: Exit status + verified branch / artifacts
    Disp->>IWQ: POST /v1/ideas/{id}/complete (lease_epoch=1, result_summary)
    IWQ-->>Disp: status=completed
```

## 4. State Transitions & Recovery

```mermaid
stateDiagram-v2
    [*] --> pending: enqueue (idempotent)
    pending --> leased: claim (attempt++, lease_epoch++)
    leased --> planning: heartbeat(status=planning)
    planning --> building: heartbeat(status=building)
    building --> verifying: heartbeat(status=verifying)
    verifying --> awaiting_approval: heartbeat(status=awaiting_approval)
    verifying --> completed: complete(lease_epoch)
    awaiting_approval --> completed: complete(lease_epoch)

    leased --> pending: fail(retryable) or reap_expired [attempt < max_attempts]
    planning --> pending: fail(retryable) or reap_expired [attempt < max_attempts]
    building --> pending: fail(retryable) or reap_expired [attempt < max_attempts]
    verifying --> pending: fail(retryable) or reap_expired [attempt < max_attempts]

    leased --> dead_letter: reap_expired / fail [attempt >= max_attempts]
    building --> failed: fail(retryable=false)
    pending --> cancelled: cancel
    leased --> cancelled: cancel
```

### Recovery Guarantees

1. **Worker Crash / Hang**: If `dispatcher` dies without renewing its lease, `iwq reap-expired` detects `lease_expires_at <= now` and atomically requeues the item (or moves it to `dead_letter` once `attempt >= max_attempts`).
2. **Split-Brain Stale Worker**: A slow worker waking up after lease expiry holds an obsolete `lease_epoch`. Any `heartbeat`, `complete`, or `fail` with a stale `lease_epoch` is rejected with `FencingError` (`409 Conflict`).
3. **Duplicate Submissions**: Re-submitting identical `(title, spec_markdown, repo_target)` or `idempotency_key` returns the existing `idea_id` cleanly.
