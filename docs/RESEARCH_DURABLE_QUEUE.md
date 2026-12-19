# Durable Queue Technology Research — SQLite WAL, Temporal, HydraDB, and `mads`

This document records the empirical research behind Part 1 (`iwq`) storage and workflow orchestration choices.

## 1. Host Baseline Findings

Checked on the target workstation prior to design lock:
- **Available on host**: `python3`, `sqlite3`, `duckdb`, `docker`, `podman`, `cargo`, `rustc`, `uv`, `node`, `bilterm`, `cvm`, `darkos`, `prov-vm`, `dboot`, `dboot-mcp`, `coordinator`, `buildwatch`.
- **Absent on host `PATH`**: `temporal`, `psql` (PostgreSQL).
- **Proven local store pattern**: `mads` (`~/src/meso/mads`) implements a Rust embedded SQLite WAL store using `BEGIN IMMEDIATE` transactions for `SELECT FOR UPDATE`-equivalent atomic claims/leases, append-only events, and versioned artifacts without running a separate database daemon.

## 2. Candidate Evaluation Matrix

| Candidate | Primary Model | Local / Offline Footprint | Atomic Lease + Fencing | Durable Long-Running Replay | Best Fit in IWQ |
| --- | --- | --- | --- | --- | --- |
| **SQLite WAL + `BEGIN IMMEDIATE`** | Embedded ACID relational DB | Zero daemon; 1 file (`iwq.db`) + `-wal`/`-shm` | Native via `BEGIN IMMEDIATE` + monotonic `lease_epoch` column | Explicit state machine + `reap_expired` + event log | **Canonical v1 Queue Store (`iwq`)** |
| **`mads`** (`~/src/meso/mads`) | Rust embedded SQLite WAL multi-agent store | Zero daemon; CLI + Rust crate | Built-in `claim` / lease / handoff artifacts | Event log + read-time rollback | **Workspace-local handoff bridge** (used inside target repos by `mad`/`dispatcher`) |
| **Temporal** | Durable execution engine (`Workflow` + `Activity` + `Signal`) | Heavy multi-service cluster, OR single-binary `temporal server start-dev` backed by SQLite | Built-in task queues, activity heartbeats, timeouts, retry policies | Deterministic event-sourced replay, Saga compensations, multi-day sleeps | **Phase 2 Optional Execution Backend** (`TemporalQueueBackend`) |
| **HydraDB** | Rust distributed object-store-native graph DB (`graph-node` + `graph-indexer`) | S3-compatible object store (SlateDB) + local cache + Bolt/HTTPS | Not designed as a transactional job queue | No workflow replay | **Phase 3 Read-Side Knowledge Graph / Lineage Sink** |
| **PostgreSQL (`SKIP LOCKED`) / Redis** | Client-server DB / in-memory store | Requires external server (`psql` currently absent) | `FOR UPDATE SKIP LOCKED` / Lua scripts | Requires external worker framework | Deferred unless multi-host shared queue exceeds single-host SQLite |

## 3. Deep Dive: Temporal with SQLite

### Capabilities
- **Deterministic Durable Execution**: Workflows survive process restarts, OS reboots, and multi-hour waits (`awaiting_approval` human gate, cross-VM provisioning) via event history replay.
- **Activity Heartbeats & Timeouts**: Built-in `StartToCloseTimeout` and `HeartbeatTimeout` replace custom reaper cron jobs when running on Temporal.
- **Saga Compensations**: If `DispatchWorker` fails after `ProvisionWorkspace` created a `cvm` branch or `prov-vm` guest, Temporal's workflow code deterministically invokes compensating cleanup activities.

### SQLite Mode Caveats (Critical Findings)
- `temporal server start-dev --db-filename ...` embeds SQLite so workflows survive local restarts without standing up PostgreSQL or Elasticsearch.
- **Limitations**: Temporal officially scopes SQLite persistence to local development, testing, and single-user/single-node deployments. SQLite serializes writes under concurrent multi-client transitions, lacks horizontal scalability, and visibility search attributes are constrained compared to PostgreSQL/Elasticsearch. Furthermore, Temporal server upgrades on SQLite visibility files frequently lack seamless online schema migrations and may require recreating the DB file.
- **Architectural Implication**: `iwq` MUST NOT couple its domain model exclusively to Temporal or require `temporal` on day one. Instead, `iwq` defines a clean `QueueBackend` abstraction where `SQLiteQueueBackend` is always available and `TemporalQueueBackend` plugs in cleanly when `temporalio` + a Temporal server (local `start-dev` or PostgreSQL-backed) are provisioned.

## 4. Deep Dive: HydraDB

### Capabilities
- **Architecture**: Distributed, object-store-native graph database written in Rust separating compute (`graph-node` query/mutation server and `graph-indexer` building immutable Compressed Sparse Column topology indexes) from durable S3/SlateDB object storage with local disk caching.
- **Interfaces**: Supports **OpenCypher**, **GraphBLAS** traversal, Neo4j-compatible **Bolt**, and HTTPS query APIs.
- **Target Workload**: Knowledge graphs, GraphRAG, and episodic AI agent memory across interconnected entities.

### Why HydraDB Is NOT the Queue Engine
- An idea work queue requires low-latency ACID compare-and-swap transitions (`pending -> leased`), strict monotonic `lease_epoch` fencing, and fast local queue scans on a single workstation — even offline.
- Running object-store-backed `graph-node` + `graph-indexer` for atomic lease claims adds infrastructure weight without solving single-row transactional locking.
- **Where HydraDB Shines (Phase 3)**: Projecting the append-only `idea_events` stream and resulting repo manifests into HydraDB lets future planning agents run GraphRAG queries such as *"which previously built projects used `cvm` + `bilterm`, failed gate X, or share library Y?"* (`docs/adr/003-hydradb-lineage-separation.md`).

## 5. Recommendation Summary

1. **v0.1 (`iwq`)**: Ship **SQLite WAL + `BEGIN IMMEDIATE`** (`std::sqlite3`) with monotonic `lease_epoch` fencing, idempotency keys, and append-only `idea_events`.
2. **v0.2 (`iwq` Temporal Adapter)**: Add `temporalio` worker/client behind `TemporalQueueBackend` for long-running multi-host Saga orchestration and durable human approval pauses.
3. **v0.3 (`iwq` HydraDB Sink)**: Stream completed `idea_events` and build artifacts asynchronously into HydraDB for cross-project GraphRAG lineage.
