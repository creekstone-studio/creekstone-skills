---
name: bom-revision-impact
version: 1.0.0
display_name_en: "BOM Revision Impact"
displayName: "BOM 版次变更影响核对器"
description: "Bill of materials revision diff for manufacturing engineers and planners. Use when you need to compare an old and a new BOM CSV and list added, removed and quantity-changed components, together with every parent affected through where-used relationships. Runs offline with only the Python standard library and prints direct changes plus the affected parent list as text or JSON."
description_en: "Diff two BOM revisions and report changed components with where-used impact."
examples_en:
- "Compare these two BOM revisions"
- "What changed between BOM revision A and B?"
- "List all parents affected by these BOM changes"
triggers:
- bom diff
- bill of materials change
- bom revision impact
- where used analysis
- component change
slug: bom-revision-impact
summary: "对比两版 BOM，列出新增、删除、用量变更的物料及受影响的上层父件。"
tags: [manufacturing, bom, plm, supply-chain, csv]
license: MIT
---

# BOM Revision Impact

Loads parent, component and quantity lines from both revisions, summing duplicate lines. It reports per parent which components were added, removed or had their quantity changed, then walks the where-used graph upward so every higher-level assembly affected by a changed component is listed once.

## When to use

- Engineering change review before releasing a new BOM revision.
- Estimating which assemblies need re-planning after a component change.
- Checking a supplier BOM export for unintended edits.

## Usage

```bash
python3 scripts/bom_impact.py old_bom.csv new_bom.csv
python3 scripts/bom_impact.py old_bom.csv new_bom.csv --json
python3 scripts/bom_impact.py revA.csv revB.csv
```

## Output

`changes` lists added, removed and qty_changed per parent; `where_used_affected` lists every parent touched directly or transitively; counts summarise the diff.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

Compares quantities only, not units of measure, revisions or effectivity dates. It assumes the CSV contains a single-level or multi-level BOM without phantom-assembly rules.

## 中文速览

对比两版 BOM，列出新增、删除、用量变更的物料及受影响的上层父件。
