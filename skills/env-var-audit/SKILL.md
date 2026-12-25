---
name: env-var-audit
version: 1.0.0
display_name_en: "Env Var Audit"
displayName: "环境变量对照核查器"
description: "Audit environment variable usage across a codebase. Scans Python, JavaScript, TypeScript, Go, Ruby, PHP, Java, shell and C# sources for env lookups, then compares them with .env.example and optional .env files to list variables used in code but missing from the template, template keys never referenced, empty values and drift between template and real env."
description_en: "Compare env vars referenced in code with .env.example and .env, listing gaps in both directions."
examples_en:
- "Which environment variables are used in code but missing from .env.example?"
- "Audit my .env.example against the actual code"
- "Why does the app fail on a fresh machine? Check env vars"
triggers:
- env audit
- environment variables
- dotenv example
- missing env var
- config drift
slug: env-var-audit
summary: "对照代码引用的环境变量与 .env.example / .env：找出未写入模板的、模板里没人用的、空值与缺失项。"
tags: [deployment, configuration, dotenv, audit]
license: MIT
---

# Env Var Audit

Compares three sources of truth for configuration: environment variables actually read in code, keys documented in `.env.example` (or `.env.sample`, `.env.template`), and an optional real `.env` file. It recognizes common lookup patterns in Python (`os.environ[...]`, `os.environ.get`, `os.getenv`), Node (`process.env.NAME`), Go (`os.Getenv`), Ruby (`ENV[...]`), C# and shell-style references. Every missing key comes with up to five usage locations so you can decide whether the code or the template is wrong.

## When to use

- A fresh checkout or CI job fails with an empty configuration value.
- You added `os.getenv("NEW_FLAG")` in code but forgot to document it in `.env.example`.
- You want to remove stale keys from the template after a refactor.

## Usage

```bash
# audit the current project (auto-finds .env.example)
python3 scripts/env_audit.py --root .

# explicit files and JSON output
python3 scripts/env_audit.py --root . --example config/.env.example --env .env --json
```

## Output

Plain output groups findings into: used in code but missing from the template, in the template but never referenced, template keys with empty values, keys missing from `.env`, and extra keys present only in `.env`. `--json` returns the same structure.

## Exit codes

| code | meaning |
|---|---|
| 0 | every code-referenced variable is documented and present |
| 1 | undocumented or missing variables found |
| 2 | bad path or arguments |

## Limits

String-built names and dynamically assembled keys are not detected, and lookups inside vendored or generated directories are skipped along with build folders.

## 中文速览

把代码里实际读取的环境变量、`.env.example` 模板与真实 `.env` 三方对照，列出代码用了但模板没有的、模板有但没人用的、空值和缺失项。只读扫描，不修改任何文件。
