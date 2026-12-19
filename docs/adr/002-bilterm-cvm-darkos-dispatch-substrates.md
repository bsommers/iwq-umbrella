# ADR-002: `bilterm` Control Plane and Pluggable `darkos` / `cvm` / `mad` / `*-devvm` / `om1` Dispatch Substrates

- **Status**: Accepted
- **Date**: 2026-12-19

## Context

Part 2 (`dispatcher`) spawns autonomous workers to turn queued ideas into built software repositories. The local ecosystem already provides rich specialized substrates:
- `bilterm` (`127.0.0.1:8088`, `--mcp`, TOML playbooks) for composite-pane TUI/GUI multiplexing and inter-agent mail
- `darkos` (`~/darkos`) for spec-to-ship pipelines
- `cvm` (`~/src/ai/projects/cvm`) for 13-backend container/hypervisor sandboxing
- `mad` + `mads` for subscription-quota routing across `claude` and `agy`
- `prov-vms` (`win-devvm`, `lin-devvm`, `fedora-vms`, `freebsd-kvm`) and `om1` (`buildwatch` / SSH) for multi-OS and off-box Linux VM builds

## Decision

1. Resolve tool availability dynamically at runtime through `dboot-mcp` (`127.0.0.1:8795/mcp`) with fallback to `~/.local/share/dboot/catalog.json`, `~/.local/share/swe-skills/tool-registry.json`, and `PATH`.
2. Use `bilterm` as the primary live terminal/agent control plane (generating deterministic TOML playbooks or calling `POST /rpc`) wrapping isolated execution inside `darkos`, `cvm`, `mad`/`mads`, `prov-vm`, or `om1-remote`.
3. Never invoke `shell=True`; construct explicit, sanitized `argv` arrays and support `--dry-run` plan verification on every command.

## Consequences

- **Positive**: Reuses proven local infrastructure, preserves human live observability inside `bilterm` and `gantt-swarm-tracker`, and enables safe local/CI testing via `--dry-run`.
- **Negative**: Requires adapter maintenance if upstream CLI flags in `darkos`, `cvm`, `prov-vm`, or `bilterm` evolve.
