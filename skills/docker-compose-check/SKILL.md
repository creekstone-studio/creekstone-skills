---
name: docker-compose-check
version: 1.0.0
display_name_en: "Docker Compose Check"
displayName: "Compose 配置静态检查器"
description: "Check a Docker Compose file before you bring services up. Detects missing image/build, undefined depends_on targets and dependency cycles, duplicate host port bindings, undeclared named volumes or networks, privileged or host-network services and hard-coded secret-like environment values. Uses a small indentation parser with no YAML dependency."
description_en: "Static Compose file audit for dependency cycles, port collisions, undeclared volumes and secrets."
examples_en:
- "Check my docker-compose.yml before running docker compose up"
- "Are there port conflicts or dependency cycles in this compose file?"
- "Find undeclared volumes and hard-coded secrets in compose.yaml"
triggers:
- docker compose check
- compose file lint
- port conflict compose
- validate compose yaml
slug: compose-file-audit
summary: "静态检查 docker-compose.yml：悬空依赖、depends_on 环、宿主端口冲突、未声明卷与硬编码密钥。"
tags: [docker, compose, devops, security]
license: MIT
---

# Docker Compose Check

A read-only, offline checker for Docker Compose files that needs no Docker daemon and no YAML package. It parses the indentation structure of `services`, `volumes` and `networks` and applies eight rules: `C000` no services, `C001` neither `image` nor `build`, `C002` undefined `depends_on`, `C003` `depends_on` cycle, `C004` host port bound by multiple services, `C005` undeclared named volume or network, `C006` privileged or host-network service, `C007` hard-coded secret-shaped environment value, and `C008` obsolete top-level `version`.

## When to use

- Before `docker compose up`, especially after editing ports or service dependencies.
- When reviewing an inherited compose file for obvious security and portability problems.
- In CI when you want a quick structural check without installing Compose itself.

## Usage

```bash
# check the default compose file
python3 scripts/compose_check.py docker-compose.yml

# fail on warnings too and emit JSON
python3 scripts/compose_check.py compose.yaml --strict --json
```

## Exit codes

| code | meaning |
|---|---|
| 0 | no errors (warnings allowed unless `--strict`) |
| 1 | at least one error, or a warning under `--strict` |
| 2 | file not found |

## Limits

The indentation parser intentionally covers common Compose syntax, not the full YAML specification: anchors, merge keys, flow-style nested mappings and interpolation expressions are not expanded. Environment values using `${VAR}` are not treated as hard-coded secrets, and declared external volumes/networks are only checked by name.

## 中文速览

离线静态检查 Compose 文件：缺 image/build、depends_on 悬空或成环、宿主端口冲突、未声明命名卷/网络、privileged/host 网络、环境变量硬编码密钥与过时 version 字段；不依赖 PyYAML 与 Docker，退出码 1 可接入 CI。
