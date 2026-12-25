---
name: dockerfile-lint
version: 1.0.0
display_name_en: "Dockerfile Lint"
displayName: "Dockerfile 静态检查器"
description: "Lint a Dockerfile for reproducibility and security anti-patterns before you build or publish an image. Detects floating :latest base images, missing or explicit root USER, unpinned curl/wget piping into a shell, apt-get installs without cleanup, whole-context COPY . ., secret-shaped ENV assignments, missing entrypoints and unnamed multi-stage build stages."
description_en: "Static Dockerfile linter for floating tags, root user, unsafe installs and secret-bearing ENV."
examples_en:
- "Check my Dockerfile for security issues before building"
- "Why is my container image not reproducible?"
- "Lint this Dockerfile and list every warning"
triggers:
- dockerfile lint
- dockerfile check
- container security check
- dockerfile best practices
slug: docker-lint-check
summary: "静态检查 Dockerfile 的反模式：未锁定基础镜像、root 运行、apt 未清理、管道装包与硬编码密钥。"
tags: [docker, devops, security, linter]
license: MIT
---

# Dockerfile Lint

A static, offline linter for Dockerfiles. It reads instructions in order and applies 11 rules covering reproducibility (floating tags, full-context copies), security (default root, `USER root`, `curl | sh`, secrets in `ENV`), layer hygiene (`apt-get install` without `--no-install-recommends` or cache cleanup) and operational readiness (`CMD`/`ENTRYPOINT`, `HEALTHCHECK`, `EXPOSE`, multi-stage `AS` aliases).

## When to use

- Before pushing an image to a registry or handing a Dockerfile to CI.
- When auditing inherited Dockerfiles for obvious root and secret leaks.
- When you want a quick, dependency-free check without installing hadolint or a Docker daemon.

## Usage

```bash
# lint the default Dockerfile
python3 scripts/dockerfile_lint.py Dockerfile

# machine-readable report, warnings fail too
python3 scripts/dockerfile_lint.py service/Dockerfile --strict --json
```

## Rules

Errors: `D000` no FROM, `D001` missing tag or `:latest`, `D002` missing USER or `USER root`, `D008` curl/wget piped into a shell, `D011` secret-shaped `ENV`, `D010` no CMD/ENTRYPOINT. Warnings: `D003` apt-get hygiene, `D004` `COPY . .`, `D006` unnamed build stage. Info: `D005` no HEALTHCHECK, `D007` no EXPOSE, `D009` remote ADD URL.

## Exit codes

| code | meaning |
|---|---|
| 0 | no errors (warnings allowed unless `--strict`) |
| 1 | at least one error, or a warning under `--strict` |
| 2 | unreadable file |

## Limits

Instruction parsing is line-oriented and does not evaluate shell expansion, build args, heredocs or multi-line continuations semantically. It complements, rather than replaces, a full image scanner and a runtime vulnerability audit.

## 中文速览

离线静态检查 Dockerfile：基础镜像未锁版本、默认/root 运行、`curl | sh`、`apt-get` 未清理、`COPY . .`、密钥写进 `ENV`、缺入口与多阶段别名；输出行号、规则码和严重级别，退出码 1 可阻断构建。
