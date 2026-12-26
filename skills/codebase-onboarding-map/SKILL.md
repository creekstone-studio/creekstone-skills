---
name: codebase-onboarding-map
version: 1.0.0
display_name_en: "Codebase Onboarding Map"
displayName: "新仓库上手地图生成器"
description: "Codebase onboarding map generator for engineers joining an unfamiliar repository. Use when you need to map a repository into a suggested reading order with languages, entry points, configuration files, docs, test locations and the most-imported local modules. Walks the file tree offline with the Python standard library and prints a guided plan as text or JSON."
description_en: "Map an unfamiliar codebase into a reading order with entry points, config, core modules and tests."
examples_en:
- "Generate an onboarding map for this repository"
- "What should I read first in this codebase?"
- "Codebase onboarding guide for a new teammate"
triggers:
- codebase onboarding
- onboarding map
- where to start reading code
- repository map
- new developer guide
slug: codebase-onboarding-map
summary: "为陌生仓库生成阅读顺序：文档、配置、入口文件、被引用最多的核心模块、测试位置与缺失项提醒。"
tags: [onboarding, repository, documentation, imports, cli]
license: MIT
---

# Codebase Onboarding Map

Counts files by language, detects common entry point names and manifests, finds docs and tests, then ranks local modules by how many other files import them. It assembles a step-by-step reading order and reports missing basics like README, entry point, tests or config.

## When to use

- First day on a new repository or an inherited service.
- Writing onboarding notes for a team wiki.
- Sanity-checking that a repository has the expected basic files.

## Usage

```bash
python3 scripts/onboarding_map.py .
python3 scripts/onboarding_map.py ~/code/app --json
python3 scripts/onboarding_map.py . --json
```

## Output

Languages, file count, entries, configs, docs, tests, core_modules with import counts, `reading_order` steps and `findings` F001 to F004.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

Import edges come from simple regex scanning of Python imports and JS relative imports; dynamic imports, path aliases and monorepos are not resolved.

## 中文速览

为陌生仓库生成阅读顺序：文档、配置、入口文件、被引用最多的核心模块、测试位置与缺失项提醒。
