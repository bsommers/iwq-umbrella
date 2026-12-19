# ADR-003: Restrict HydraDB to Phase 3 Read-Side Lineage and GraphRAG Projections

- **Status**: Accepted
- **Date**: 2026-12-19

## Context

HydraDB was evaluated alongside SQLite WAL and Temporal for Part 1 (`iwq`). HydraDB is a distributed, object-store-native graph database written in Rust (`graph-node` + `graph-indexer` backed by S3/SlateDB and local cache) exposing OpenCypher, GraphBLAS, Neo4j Bolt, and HTTPS APIs for knowledge graphs, GraphRAG, and agent memory.

## Decision

Do **not** use HydraDB as the transactional lease/queue database for `iwq`. Restrict HydraDB integration to Phase 3 as an asynchronous read-side projection consuming `idea_events` and completed project manifests to answer cross-project semantic dependency and lineage queries.

## Consequences

- **Positive**: Keeps Part 1 (`iwq`) zero-dependency, offline-capable, and strictly ACID on enqueue/claim while preserving a clean path for cross-project GraphRAG memory in Phase 3.
- **Negative**: GraphRAG lineage queries across historical ideas are deferred until Phase 3.
