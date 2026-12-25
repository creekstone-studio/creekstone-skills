---
name: near-duplicate-code-scan
version: 1.0.0
display_name_en: "Near-Duplicate Function Scanner"
displayName: "近似重复函数扫描"
description: "Near-duplicate code detection for Python functions. Use when hunting duplicate logic during a refactor, auditing copy-pasted implementations, or reducing maintenance cost without missing functions whose identifiers were renamed. Normalizes AST token streams into structural and literal fingerprints, scores pairs with 3-gram Jaccard and sequence similarity, and reports pairs above a configurable threshold. Read-only, offline and standard library only."
description_en: "Offline AST fingerprint scanner for renamed near-duplicate Python functions."
examples_en:
- "Find near-duplicate Python functions whose variables were renamed"
- "Detect copy-pasted logic before a refactor"
- "Score structural similarity between functions in a package"
triggers:
- duplicate
- near duplicate
- copy paste detection
- dry
- refactor audit
slug: near-duplicate-code-scan
summary: "用 AST 指纹检测仅变量名或常量不同的近似重复函数。"
tags: [duplicates, refactor, python, ast]
license: MIT
---

# Near-Duplicate Function Scanner

Exact text diff misses the most common form of duplication: two functions with the same structure but different variable names or constants. This tool builds two fingerprints from each function's AST — a structural stream that collapses identifiers and constants, and a literal stream that keeps them — then combines them into a 0..1 similarity score.

## Scoring

- `0.75 * structural_similarity + 0.25 * literal_similarity`
- Similarity uses the maximum of 3-gram Jaccard and `SequenceMatcher` scaled by 0.85.
- Pairs whose lengths differ by more than 50% are skipped for speed.
- `similarity >= 0.98` is labeled `identical_structure`; otherwise `near_duplicate`.

The default threshold of `0.82` targets renamed near-duplicates while keeping false positives low. Raising it toward `0.99` restricts matches to near-literal copies.

## When to use

- Before consolidating duplicated business logic into a shared helper.
- During a code review to see whether a new function already exists under another name.
- As a periodic maintainability audit.

## Usage

```bash
python3 scripts/near_dup.py --root src
python3 scripts/near_dup.py --root src --threshold 0.9 --json
```

## Exit codes

| code | meaning |
|---|---|
| 0 | no pair meets the threshold |
| 1 | at least one duplicate pair found |
| 2 | invalid threshold or missing root directory |

## Limits

Only Python functions with at least 8 AST tokens are compared, and syntax-error files are skipped. Similarity measures shape, not semantic equivalence: two unrelated functions with the same control-flow skeleton can score highly, so always inspect reported pairs.

## 中文速览

离线近似重复函数扫描器：为每个 Python 函数生成结构指纹与字面指纹，按 3-gram Jaccard 与序列相似度加权打分，可检出「仅变量名/常量不同」的复制粘贴实现；`--threshold` 可调，退出码 1 表示发现重复对。
