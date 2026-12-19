# Ecosystem Repository Survey (`~/src`, `~/darkos`, `github.com/bsommers`)

All coordinates, paths, remotes, and entrypoints below were directly observed in the host workspace, local registries (`~/.local/share/dboot/catalog.json` and `~/.local/share/swe-skills/tool-registry.json`), and `github.com/bsommers` / `github.com/bilterm`.

## 1. Core Execution, Orchestration & VM Substrates

| Tool | Local Path | GitHub Remote | Verified Capabilities & Interfaces | Role in IWQ System |
| --- | --- | --- | --- | --- |
| **`darkos`** | `~/darkos` | `https://github.com/bsommers/darkos` (private) | `darkos make "<spec>" --from FILE --into DIR --name SLUG --executor cvm --llm-cli {claude,agy}`, `darkos build`, `darkos steer`, `darkos watch`, `darkos approve`, `darkos boot --spec-to-ship`; Standard 17 role indirection | Primary autonomous spec-to-ship project builder invoked by `dispatcher` |
| **`cvm`** | `~/src/ai/projects/cvm` | `https://github.com/bsommers/cvm` | v1.2.0, 13 backends (`docker`, `podman`, `kvm`, `firecracker`, `cloud_hypervisor`, `apple_vz`, `seatbelt`, `virtualbox`, `vmware`, `hyperv`, `proxmox`, `bhyve`), COW `snapshot`/`branch`/`restore`, `--agent {claude,agy,codex,cursor}`, `--budget USD`, `cvm daemon start` (`127.0.0.1:9800`), `cvm serve-mcp` | Isolated sandbox substrate for zero-host-risk builds and parallel branches |
| **`bilterm`** | `~/src/ai/bilterm` | `https://github.com/bilterm/bilterm` & `https://github.com/bsommers/bilterm` | v3.10.0 Rust Ratatui composite-pane TUI + `--gui`, TOML playbooks (`bilterm run`), `:swarm load`, `:agent enable\|name\|send\|inbox\|wait\|broadcast`, `:ssh-tmux`, JSON-RPC 2.0 HTTP (`127.0.0.1:8088`, Bearer token `$XDG_RUNTIME_DIR/bilterm/bilterm-http.token`), 35+ MCP tools (`bilterm --mcp`) | Live operator cockpit & PTY/agent control plane spawned by `dispatcher` |
| **`aibterm`** | `~/src/tools/aibterm` | `https://github.com/bsommers/aibterm` | Daemon-owned PTY + `libghostty-vt` (`aibtermd`), layouts, checkpoints, mailbox, CLI/TUI/GUI/MCP, SSH remote (`127.0.0.1:7422`) | Alternative/complementary AI-aware terminal control plane |
| **`bilterm-discord-bridge`** | `~/src/ai/bilterm-discord-bridge` | `github.com/bsommers` ecosystem | Stdlib Python two-way Discord Bot bridge (`!list`, `!prompt`, `!approve`, `!interrupt`, `!last`) with allowlisted user/channel snowflakes | Remote human-in-the-loop approval & alert bridge for `bilterm` worker panes |
| **`mad`** | `~/src/inter/mad` | `https://github.com/bsommers/mad` | Deterministic subscription router across `claude` & `agy`, `.active_context/` pruning, `.global_dev_log.md`, `.opengsd_handoff.md` baton | Quota-aware multi-CLI router when running subscription logins |
| **`mads`** | `~/src/meso/mads` | `https://github.com/bsommers/mads` | Rust embedded SQLite WAL store (`mads-core` + `mads-cli`) with `BEGIN IMMEDIATE` claims/leases, versioned artifact handoffs, checkpoint/rollback | Reference pattern for `iwq` + repo-local `.mads/store.db` state inside built projects |
| **`win-devvm`** | `~/src/infra/win-devvm` | `https://github.com/bsommers/win-devvm` | Unattended Windows 11 (`libvirt` x64 / `parallels` ARM64) + Ubuntu/Fedora/FreeBSD/OpenBSD dev VMs (`./provision.sh`, `./vm.sh start\|ssh\|wait\|stop`) | Cross-OS Windows MSVC & BSD build/verification target |
| **`lin-devvm`** | `~/src/infra/lin-devvm` | `https://github.com/bsommers/lin-devvm` | Unattended Linux KVM/libvirt cloud-image dev VMs (`ubuntu`, `kubuntu`, `fedora`, `game-dev`, `ROLE=ai`, `checkpoint`/`rollback`, `devvm-agent-run`, validated on local & `om1` Arch/Omarchy host) | Dedicated isolated Linux VM workers & `om1` remote VM target |
| **`prov-vms`** | `~/src/infra/prov-vms` | `https://github.com/bsommers/prov-vms` | Unified fleet CLI `prov-vm` (`profiles`, `provision`, `start`, `stop`, `wait`, `ssh`, `exec`, `gui`, `push`, `pull`, `mount`, `sync`, `checkpoint`, `rollback`) over `win-devvm` and `lin-devvm`; profiles `freebsd-dev`, `fedora-dev`, `game-dev`, `win11-dev` | Single `dispatcher` entrypoint (`devvm` profile) for all VM targets |
| **`fedora-vms` / `freebsd-kvm`** | `~/src/infra/fedora-vms`, `~/src/vms/scripts` | `~/src` local tooling | `cr-fedora-latest.sh`, `run-fbsd.sh`, `run-kvm-freebsd15.2.sh` | Specialized Fedora RPM/SELinux & FreeBSD `kqueue` test guests |

## 2. Registry, Discovery, Fleet Monitoring & Supporting Tools

| Tool | Local Path | GitHub Remote | Role in IWQ System |
| --- | --- | --- | --- |
| **`dboot`** | `~/src/dboot` | `https://github.com/bsommers/dboot` | Canonical bootstrap & MCP mesh hub (`dboot-mcp`, `dboot-httpd` on `127.0.0.1:8795`, `mcp-mesh.json`, `systemd` user units, `playbooks/leader-2tier-swarm.toml`) |
| **`repo-index`** | `~/src/tools/repo-index` | `https://github.com/bsommers/repo-index` | Houses `dboot-catalog` (`~/.local/share/dboot/catalog.json` joining `~/src` clones + GitHub owners) |
| **`swe-skills-2`** | `~/src/swe-skills-2` | `https://github.com/bsommers/swe-skills-2` | `skills/using-local-tool-registry/scripts/tool-registry.py` managing `~/.local/share/swe-skills/tool-registry.json` |
| **`build-tooling`** | `~/src/tools/build-tooling` | `https://github.com/bsommers/build-tooling` | Host capability probe (`build-tooling probe`), cross-OS target index (`INDEX.md`), `hosts/<name>.txt` (including `om1` Linux build host), `where <tool>` |
| **`dfind`** | `~/src/dboot` / standalone | `https://github.com/bsommers/dfind` | Deterministic-first capability finder with optional `claude`/`agy`/`cursor` fallback |
| **`buildwatch`** | `~/src/tools/buildwatch` | `https://github.com/bsommers/buildwatch` | SSH fleet monitor & `flock` verify dispatch over `~/.config/buildwatch/hosts.toml` (`127.0.0.1:8792`) for remote builders like `om1` |
| **`gantt-swarm-tracker`** | `~/src/gantt-swarm-tracker` | `https://github.com/bsommers/gantt-swarm-tracker` | Live SSE Gantt + Claude token telemetry (`127.0.0.1:4780`, `.tracker/` protocol) |
| **`build-tracker`** | `~/src/tools/build-tracker` | `https://github.com/bsommers` ecosystem | Zero-dep Python stdlib live build Gantt (`track.py` with `O_EXCL`, `serve.py`) |
| **`coordinator`** | `~/src/tools/coordinator` | `https://github.com/bsommers/coordinator` | Non-LLM scanner indexing `~/src` planning & `CHECKPOINT.md` files |
| **`gha-vm-runners`** | `~/src/gha-vm-runners` | `https://github.com/bsommers` ecosystem | Local GitHub Actions workflow mirror (`local-ci.sh`) conserving remote CI minutes |
| **`forge` / `mcp-forge`** | `~/src/tools/forge` | `https://github.com/bsommers/mcp-forge` | Spec-driven FastMCP / service generator (`forge.orchestrator --spec <openapi.yaml>`) |
| **`game-factory`** | `~/src/fun/game-factory` | `https://github.com/bsommers/game-factory` | Game swarm tooling (Godot 4.7, Blender, `tools/remote/run-remote.mjs` targeting `game-dev` VM) |
| **`flowscope` / `synth` / `secure-code-review`** | `~/src/flowscope`, `~/src/synth`, `~/src/security/secure-code-review` | `https://github.com/bsommers/{synth,secure-code-review}` | SAST, SARIF benchmarking, and development-time security gates |
| **`github-manager` / `github-hygine` / `mydevcli`** | `~/src/tools/github-hygine`, `~/src/software_dev/mydevcli` | `https://github.com/bsommers/{github-manager,github-hygine,mydevcli}` | Repo/PR management, branch protection, and signed pattern packs |
| **`PostOffice` / `mcp-mqtt`** | `~/src/meso/PostOffice`, `~/src/ai/mcp-mqtt` | `https://github.com/bsommers/{PostOffice,mcp-mqtt}` | Multi-protocol MQTT/AMQP/Kafka message bus for future distributed queue bridging |
| **`andagy`** | `~/src/mobile/andagy` | `https://github.com/bsommers/andagy` | Mobile companion & LAN SSH control plane for Antigravity |

## 3. Remote Build Host Integration (`om1`)

`om1` (Arch/Omarchy Linux build host documented across `lin-devvm`, `build-tooling`, and `dboot` playbooks) provides an off-workstation Linux/KVM execution target:
- Heavy builds, Docker/KVM `cvm` runs, and `lin-devvm` guests can be offloaded to `om1` via `dispatcher`'s `om1-remote` profile using `ssh om1`, `buildwatch` (`~/.config/buildwatch/hosts.toml`), or `bilterm :ssh-tmux om1`.
- Private hostnames, IPs, and SSH credentials stay in user-local `~/.config/buildwatch/hosts.toml` and `~/.config/bilterm/config.toml` — never committed to git.
