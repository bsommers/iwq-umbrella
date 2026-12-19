# ADR-001: SQLite WAL + Monotonic `lease_epoch` as Canonical Queue with Optional Temporal Adapter

- **Status**: Accepted
- **Date**: 2026-12-19

## Context

Part 1 (`iwq`) requires durable, crash-safe work queuing for software project ideas on a developer workstation and small build fleet (`om1`), with zero-friction local startup while keeping an upgrade path to multi-day distributed workflow execution.

Host inspection confirmed `sqlite3` and Python 3.11+ are installed, while `temporal` and `psql` are absent. Temporal's SQLite mode (`temporal server start-dev`) is explicitly scoped by Temporal to single-node local dev/testing and lacks seamless online schema upgrades across versions. Meanwhile, `mads` (`~/src/meso/mads`) demonstrated locally that SQLite WAL with `BEGIN IMMEDIATE` delivers clean atomic claim/lease semantics without running a separate database daemon.

## Decision

1. Make **SQLite WAL + `BEGIN IMMEDIATE`** (`iwq.db`) the canonical v1 storage and leasing engine in `iwq`, using a monotonic integer `lease_epoch` fencing token on every `claim` and validating `(lease_owner, lease_epoch)` on every `heartbeat`, `complete`, and `fail`.
2. Define a `QueueBackend` protocol (`SQLiteQueueBackend` default, `TemporalQueueBackend` Phase 2 adapter) so `iwq` can adopt Temporal (`IdeaWorkflow` + activities + Saga compensations) without changing CLI, HTTP, MCP, or `dispatcher` contracts.

## Consequences

- **Positive**: Zero external daemon required to run or test `iwq` locally; deterministic concurrency safety; clean split-brain rejection via `FencingError`.
- **Negative**: Single-writer SQLite throughput ceiling (negligible for software-project idea queues) and custom reaper sweep (`iwq reap-expired`) required until Temporal is enabled.
