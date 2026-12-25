---
name: trust-boundary-audit
version: 1.0.0
display_name_en: "Trust Boundary Inventory"
displayName: "信任边界与攻击面清单"
description: "Security audit and trust boundary inventory for local source code and configuration. Use when preparing a threat model, reviewing a security-sensitive change, or enumerating entrypoints and untrusted input flows before an OWASP-style review. Statically scans Python, JavaScript, Java, Go, shell and config files for HTTP routes, untrusted sources, dangerous sinks, outbound network calls and permissive debug/CORS settings, then emits a structured boundary map and checklist. Offline, read-only and standard library only."
description_en: "Offline security audit inventory of entrypoints, untrusted sources and dangerous sinks."
examples_en:
- "Map trust boundaries and dangerous sinks in this repository"
- "Prepare an OWASP-style security audit inventory from source code"
- "Find permissive debug or CORS settings alongside eval and shell calls"
triggers:
- security audit
- trust boundary
- attack surface
- owasp
- threat model
slug: trust-boundary-audit
summary: "静态枚举 HTTP 入口、不可信输入源与危险出口。"
tags: [security, audit, owasp, static-analysis]
license: MIT
---

# Trust Boundary Inventory

A static inventory for security review. It does not replace a threat model or a dynamic scanner; it gives you a deterministic map of where untrusted data can enter a program and where dangerous operations live, so an auditor can prioritize the real boundaries.

## What is mapped

| group | examples |
|---|---|
| `entrypoints` | Flask/FastAPI/Express route decorators, `http.HandleFunc`, `express()` |
| `sources` | `input()`, `sys.argv`, `os.environ`, `request.form/json/args`, `req.body`, `process.env` |
| `sinks` | `eval`, `exec`, `subprocess(..., shell=True)`, `pickle.load`, `yaml.load`, `innerHTML`, `child_process.exec` |
| `outbound_network` | `requests.get`, `fetch`, `urlopen`, `http.Get`, `axios` |
| `permissive_configs` | `DEBUG = True`, wildcard `ALLOWED_HOSTS`, `CORS_ORIGIN_ALLOW_ALL`, `USER root`, `chmod 777`, `0.0.0.0/0` |

`B001` is raised for dangerous sinks, `B002` for permissive configs, and `B003` when untrusted sources exist without a declared HTTP entrypoint. The `boundaries` array lists files containing both sources and sinks for manual trace review. Emails and token prefixes are redacted from snippets.

## When to use

- Starting a security audit or threat-modeling session.
- Reviewing a change that adds HTTP routes, environment parsing or subprocess calls.
- Building a checklist before exposing a service to the network.

## Usage

```bash
python3 scripts/trust_boundary.py --root .
python3 scripts/trust_boundary.py --root src --json
```

## Exit codes

| code | meaning |
|---|---|
| 0 | no sinks, permissive configs or boundary findings |
| 1 | at least one security finding |
| 2 | `--root` is not a directory |

## Limits

This is line-oriented static matching, not data-flow analysis: a `B001` finding means a source and a sink appear in the same file, not that an exploitable path is proven. Review the listed lines to confirm reachability and sanitization.

## 中文速览

离线安全审计与信任边界清单：静态枚举 HTTP 入口、不可信输入源、危险 sink、外联调用与过宽配置，标记同源 source→sink 文件并输出审计清单；片段自动脱敏，`--json` 便于接入报告，退出码 1 表示存在高危项。
