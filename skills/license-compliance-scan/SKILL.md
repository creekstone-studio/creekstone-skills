---
name: license-compliance-scan
version: 1.0.0
display_name_en: "License Compliance Scan"
displayName: "依赖许可证合规扫描器"
description: "Scan dependency licenses in a project before release and classify them against an allow/deny policy. Reads package.json files under node_modules, license fields in package-lock.json, and Python .dist-info/METADATA files, then groups findings into allowed, denied and unknown with a summary. Supports custom allow and deny lists and runs completely offline."
description_en: "Classify Node and Python dependency licenses against a customizable allow/deny policy."
examples_en:
- "Are there any GPL dependencies in my project?"
- "List all third-party licenses before we ship"
- "Check dependency license compliance offline"
triggers:
- license compliance
- check dependency licenses
- gpl dependency scan
- third party license audit
slug: license-compliance-scan
summary: "扫描 node_modules 与 Python dist-info 的依赖许可证，按允许/禁止清单分类并报出未知项。"
tags: [license, compliance, dependencies, security]
license: MIT
---

# License Compliance Scan

A read-only license inventory for mixed Node/Python projects. It discovers licenses from `node_modules/**/package.json`, `package-lock.json` `packages[*].license` and `*.dist-info/METADATA` (`License:` or `Classifier: License ::`), normalizes SPDX-like expressions and SPDX license expressions with `OR`, and sorts results into allowed, denied and unknown buckets. The default allow list covers MIT, ISC, BSD, Apache-2.0, MPL-2.0 and similar permissive licenses; the default deny list covers GPL, AGPL and SSPL.

## When to use

- Before a commercial release or customer handover when legal wants a license inventory.
- After adding a new dependency to catch copyleft or custom licenses early.
- When a lockfile declares licenses but `node_modules` is not installed.

## Usage

```bash
# scan the project root
python3 scripts/license_scan.py --root .

# add a corporate allow/deny rule and ignore unknown licenses
python3 scripts/license_scan.py --allow "CC-BY-4.0" --deny "BSL-1.1" --allow-unknown --json
```

## Output

Plain mode prints counts and lists denied and unknown entries. `--json` returns `summary`, `denied`, `unknown` and `allowed` arrays with ecosystem, name, version and normalized license.

## Exit codes

| code | meaning |
|---|---|
| 0 | no denied and no unknown licenses (unknown allowed with `--allow-unknown`) |
| 1 | at least one denied or unknown license |
| 2 | `--root` is not a directory |

## Limits

This is a metadata scan, not legal advice: it does not parse source file headers, dual-license terms, linked native libraries or transitive Python requirements that are not installed. Always review anything categorized as unknown by hand.

## 中文速览

离线扫描 `node_modules`、`package-lock.json` 与 Python `.dist-info/METADATA` 中的依赖许可证，按默认允许/禁止清单（支持 `--allow`/`--deny` 覆盖）分类，输出 allowed/denied/unknown 三段清单；命中禁止或未知许可证时退出码 1。
