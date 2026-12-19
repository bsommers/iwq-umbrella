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

## 4. Enqueue an Idea & Dispatch a Worker (Terminal 2)

```bash
# Enqueue a new idea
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
```

## 5. Inspect Audit Trail

```bash
cd ../iwq
./bin/iwq list --db /tmp/iwq-demo.db --json
./bin/iwq events --db /tmp/iwq-demo.db --json
```
