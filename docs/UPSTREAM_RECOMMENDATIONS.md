# Upstream Repository Improvement Recommendations

During the design, host survey, and verification of `iwq-umbrella`, `iwq`, and `iwq-dispatcher`, the following concrete gaps and improvements were identified in upstream ecosystem repositories. None of these repositories were modified laterally during this session; apply these updates inside each respective repo when ready.

## 1. `repo-index` (`~/src/tools/repo-index` — `dboot-catalog`)

- **Observed Gap**: `dboot_catalog.py` scans only `DEFAULT_SRC_ROOT = "~/src"` (`find_git_repos`). Repositories cloned outside `~/src`, specifically `~/darkos` (`github.com/bsommers/darkos`), appear in `~/.local/share/dboot/catalog.json` with `local_present: false` and `local_relpath: ""` even when present on disk.
- **Recommended Change**:
  1. Add support for `--extra-root` / `extra_roots` in `dboot_catalog.py` (or resolve `seed["path"]` such as `~/darkos` directly via `Path(os.path.expanduser(...))` when `.git` exists).
  2. Emit an explicit `local_path` field using portable `~/` notation when a repo lives outside `~/src`.

## 2. `swe-skills-2` (`~/src/swe-skills-2` — `tool-registry.py` & `tool-registry.seed.json`)

- **Observed Gap**:
  1. The curated `darkos` entry in `docs/tool-registry.seed.json` and `skills/using-local-tool-registry/scripts/tool-registry.py` omitted `"remote": "github.com/bsommers/darkos"` and `"capabilities"`.
  2. `aibterm`, `iwq-umbrella`, `iwq`, and `iwq-dispatcher` are not yet in `CURATED_TOOLS` / `tool-registry.seed.json`.
- **Recommended Change**:
  - Add `"remote": "github.com/bsommers/darkos"` and structured `"capabilities"` to `darkos`, `bilterm`, `cvm`, `mad`, and `mads`, and add curated entries for `aibterm`, `iwq-umbrella`, `iwq`, and `iwq-dispatcher`, then run `tool-registry.py update --write-seed`.

## 3. `dboot` (`~/src/dboot` — `templates/mcp-mesh.example.json` & systemd units)

- **Observed Gap**: `mcp-mesh.example.json` catalogs `dboot`, `bilterm`, and `cvm` on ports `8795`, `8088`, and `9800`, plus `buildwatch` (`8792`) and `gantt-swarm-tracker` (`4780`), but does not yet register `iwq-httpd` (`127.0.0.1:8796`) or `iwq-mcp`.
- **Recommended Change**:
  - Add `iwq` (`iwq-mcp --stdio`) and `iwq-http` (`http://127.0.0.1:8796/mcp`) to `templates/mcp-mesh.example.json`, plus systemd/launchd service unit templates (`iwq-httpd.service`, `iwq-dispatcher.service`).

## 4. `bilterm` (`~/src/ai/bilterm`) & `darkos` (`~/darkos`)

- **Observed Gap**: `darkos make` and `bilterm` panes track local run state and `.tracker/` events, but have no native `iwq` lease-heartbeat or completion hook when launched by an external queue.
- **Recommended Change**:
  - Add an optional `--iwq-lease <idea_id>:<worker>:<epoch>` or environment hook (`IWQ_URL`, `IWQ_IDEA_ID`, `IWQ_LEASE_EPOCH`) in `darkos` / `bilterm` agent wrappers so long-running `darkos make` stages emit phase heartbeats (`planning`, `building`, `verifying`, `awaiting_approval`) directly without polling wrappers.
