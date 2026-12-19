# Getting Started — Idea Work Queue Ecosystem

## Prerequisites

- Python 3.11+ (standard library only; zero external dependencies required)
- Optional host ecosystem tools (auto-discovered via `dboot-mcp` or `PATH`): `dboot-httpd`, `bilterm`, `cvm`, `darkos`, `prov-vm`, `buildwatch`, `gantt-swarm-tracker`

## 1. Verify All Three Repositories Locally

```bash
cd ../iwq-umbrella && ./scripts/verify.sh
cd ../iwq && ./scripts/verify.sh
cd ../dispatcher && ./scripts/verify.sh
```

## 2. Start the Local Registry MCP Server (if not already running)

```bash
systemctl --user start dboot-httpd.service
curl -sS http://127.0.0.1:8795/health
```

## 3. Start `iwq-httpd` (Terminal 1)

```bash
cd ../iwq
./bin/iwq init --db /tmp/iwq-demo.db
./bin/iwq-httpd --db /tmp/iwq-demo.db --bind 127.0.0.1:8796
```

## 4. Capture Ideas (`add`, `capture`, `ingest`, TUI, GUI, Web UI)

All Part 1 intake surfaces use stdlib only and work against either `--db` or a live `iwq-httpd` via `--url`:

```bash
cd ../iwq

# Quick intake (or full enqueue with --spec)
./bin/iwq add --url http://127.0.0.1:8796 "CLI JSON Diff Utility" --profile darkos-cvm --priority 80

# Open $VISUAL/$EDITOR with YAML-style Markdown frontmatter template
./bin/iwq capture --url http://127.0.0.1:8796

# Ingest a Markdown file or folder (optionally --watch)
./bin/iwq ingest --url http://127.0.0.1:8796 ./examples/ideas/

# Interactive terminal UI (curses) or native desktop GUI (tkinter)
./bin/iwq-tui --url http://127.0.0.1:8796
./bin/iwq-gui --url http://127.0.0.1:8796

# Browser Web Frontend & live SSE event stream
xdg-open http://127.0.0.1:8796/
curl -N "http://127.0.0.1:8796/v1/events/stream?since=0&max_events=5&timeout=2"
```

## 5. Dispatch a Worker & Inspect Audit Trail (Terminal 2)

```bash
# Enqueue via canonical CLI if targeting SQLite directly
cd ../iwq
./bin/iwq enqueue --db /tmp/iwq-demo.db \
  --title "CLI JSON Diff Utility" \
  --spec - <<'EOF' --profile darkos-cvm --priority 80 --json
Build a zero-dependency Python CLI tool that compares two JSON files structurally and emits unified diff output.
EOF

# Inspect host tooling via live registry
cd ../dispatcher
./bin/iwq-dispatch doctor --iwq-url http://127.0.0.1:8796 --json

# Run a single dry-run dispatch cycle (claims, plans, renders bilterm playbook, heartbeats, completes)
./bin/iwq-dispatch once --iwq-url http://127.0.0.1:8796 --worker demo-w1 --dry-run --json

# Inspect audit trail
cd ../iwq
./bin/iwq list --db /tmp/iwq-demo.db --json
./bin/iwq events --db /tmp/iwq-demo.db --json
```
