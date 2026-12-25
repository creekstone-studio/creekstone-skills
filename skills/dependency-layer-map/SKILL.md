---
name: dependency-layer-map
version: 1.0.0
display_name_en: "Python Architecture Layer Map"
displayName: "Python 架构分层与依赖地图"
description: "Architecture and dependency layer map for Python codebases. Use when onboarding to an unfamiliar repository, planning a refactor, or checking whether module dependencies respect intended layering. Parses imports with the standard library AST, groups modules into entry, application, subpackage, core, shared and test layers, reports entrypoints, hubs, leaves and reverse layer violations, and optionally emits a Mermaid flowchart. Read-only and offline with no third-party imports."
description_en: "Offline architecture layer map for Python with entrypoints, hubs and Mermaid export."
examples_en:
- "Map the architecture layers and entrypoints of this Python repo"
- "Find reverse layer dependencies before a refactor"
- "Export a Mermaid dependency flowchart for a package"
triggers:
- architecture
- codebase map
- dependency map
- layer violation
- mermaid flowchart
slug: dependency-layer-map
summary: "生成模块分层、入口点、枢纽与跨层反向依赖地图。"
tags: [architecture, python, dependencies, refactor]
license: MIT
---

# Python Architecture Layer Map

An offline structural view of a Python package. Rather than drawing a noisy graph of every import, it assigns each module to an architectural layer and highlights the signals that matter: where execution starts, which modules are dependency hubs, and which lower-layer modules reach upward into higher layers.

## Layers

| layer | examples |
|---|---|
| `entry` | `main.py`, `app.py`, `server.py`, `scripts/`, `cli/` |
| `application` | top-level feature modules |
| `subpackage` | `pkg.sub.module` |
| `core` | `core/`, `domain/`, `engine/`, `models/` |
| `shared` | `utils/`, `helpers/`, `common/`, `lib/` |
| `test` | `tests/`, `test/` |

`__init__.py` files are treated as package markers, not standalone modules. An `A001` finding is reported when a module in a lower-ranked layer imports a module in a higher-ranked layer (for example `utils.helpers` importing `main`).

## When to use

- Building a mental model of an unfamiliar codebase before making changes.
- Checking architecture boundaries during a refactor or code review.
- Producing a Mermaid diagram for design documentation.

## Usage

```bash
python3 scripts/layer_map.py --root .
python3 scripts/layer_map.py --root . --mermaid
python3 scripts/layer_map.py --root . --json
```

## Exit codes

| code | meaning |
|---|---|
| 0 | no reverse layer dependencies |
| 1 | at least one `A001` reverse layer dependency |
| 2 | root missing or no Python files found |

## Limits

This is a static first-party import map: dynamic imports, third-party packages and runtime plugin loading are not resolved. Layer inference is heuristic and based on directory names; tune your package layout or read the JSON module list to verify assignments.

## 中文速览

离线 Python 架构分层地图：基于 AST 解析首方 import，划分入口/应用/子包/核心/共享/测试层，列出入口点、枢纽模块与叶模块，检出低层反向依赖 `A001`，支持 `--mermaid` 与 `--json`；退出码 1 表示存在分层违规。
