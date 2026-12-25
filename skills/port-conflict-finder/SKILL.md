---
name: port-conflict-finder
version: 1.0.0
display_name_en: "Port Conflict Finder"
displayName: "项目端口冲突扫描器"
description: "Find duplicate port bindings across project configuration before starting services. Scans Compose port mappings, EXPOSE lines, localhost/0.0.0.0 URLs, PORT environment assignments, YAML port keys and listen directives, then reports every port declared on more than one line with its file and line number. Read-only and offline."
description_en: "Scan config files for port declarations and duplicate host-port bindings offline."
examples_en:
- "Do two services in my project bind the same port?"
- "Find duplicate port declarations across compose and .env"
- "List every port used in this repository"
triggers:
- port conflict
- find duplicate ports
- which port is in use
- check compose ports
slug: port-conflict-finder
summary: "扫描 Compose、Dockerfile、.env 与配置里的端口声明，找出同一端口被多处绑定的冲突。"
tags: [devops, ports, configuration, debugging]
license: MIT
---

# Port Conflict Finder

A lightweight port inventory for repository configuration files. It scans `.yml`, `.yaml`, `.json`, `.toml`, `.ini`, `.conf`, `.env`, `.sh`, `.py`, `.js`, `.ts` and `Dockerfile` files for six common port declaration forms: Compose `"8080:80"` mappings, `EXPOSE 8080`, URLs with an explicit port, `PORT=8080` style assignments, `port: 8080` keys and `listen 8080` directives. Any port appearing on more than one distinct file/line is reported as a conflict, with all locations listed.

## When to use

- When `docker compose up` or a local dev script fails with "address already in use".
- After adding a new service to a repository that already has several compose files.
- When documenting all ports a project expects before handing it to an ops team.

## Usage

```bash
# scan the current project
python3 scripts/port_finder.py --root .

# machine-readable report with all declarations
python3 scripts/port_finder.py --root . --json
```

## Output

Plain mode prints declaration and distinct port counts, then each conflict with file:line locations, or the full port list when clean. `--json` returns `declarations`, `distinct_ports`, `ports` and `conflicts`.

## Exit codes

| code | meaning |
|---|---|
| 0 | no duplicate port declarations |
| 1 | at least one port declared on multiple lines |
| 2 | `--root` is not a directory |

## Limits

This is a static text scan, not a runtime socket check: it cannot see ports bound at runtime by compiled binaries, Kubernetes manifests with templated values or `${PORT:-8080}` defaults, and it does not distinguish host ports from container-internal target ports on the right side of a Compose mapping.

## 中文速览

离线扫描 Compose 映射、`EXPOSE`、URL、`PORT=`、YAML `port:` 与 `listen` 六种端口声明形式，把同一端口在多处绑定的位置逐条列出；支持 `--json` 输出完整端口清单，发现重复声明返回 1。
