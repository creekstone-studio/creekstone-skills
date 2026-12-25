---
name: regex-explainer
version: 1.0.0
display_name_en: "Regex Explainer"
displayName: "正则表达式解释与回溯风险检查器"
description: "Explain a regular expression token by token, test sample strings against it and flag common ReDoS or correctness traps before you ship it. Breaks down groups, character classes, quantifiers, anchors, lookarounds and escapes in plain English, prints match ranges and capture groups, and warns about nested quantifiers and greedy wildcards."
description_en: "Explain regex syntax in plain English, test samples and flag backtracking risks offline."
examples_en:
- "Explain what this regular expression does"
- "Is this regex vulnerable to catastrophic backtracking?"
- "Test my regex against these sample strings"
triggers:
- regex explainer
- explain regular expression
- regex tester
- redos check
slug: regex-pattern-explainer
summary: "把正则拆成可读 token，测试样例行并提示灾难性回溯、贪婪通配符与未转义点号。"
tags: [regex, debugging, security, developer-tools]
license: MIT
---

# Regex Explainer

A read-only regex companion that compiles your pattern with Python's `re` engine, translates it into a plain-English token list and runs it against sample strings. It also checks for common hazards: nested quantifiers over a group (`(a+)+`), wide wildcards inside repeated groups, greedy `.*` where a lazy `.*?` may be intended, and unescaped literal dots. Use `--expect-match` or `--expect-no-match` to turn sample lines into a small assertion suite.

## When to use

- When inheriting a dense regular expression and needing to understand it quickly.
- Before accepting user-supplied regexes or putting a pattern on a hot request path.
- When verifying that a pattern accepts valid inputs and rejects invalid ones.

## Usage

```bash
# explain a pattern and show risks
python3 scripts/regex_explain.py '^\d{4}-\d{2}-\d{2}$'

# test samples and require every sample to match
python3 scripts/regex_explain.py '^user_[a-z0-9]{3,}$' --test user_abc user_42 --expect-match --json

# inspect a risky pattern
python3 scripts/regex_explain.py '^(a+)+$'
```

## Output

Plain mode prints each token with its meaning, then risk notes and per-sample `MATCH`/`NO MATCH` lines with captured values. `--json` returns `tokens`, `risks`, `tests` and `expectation_mismatches`.

## Exit codes

| code | meaning |
|---|---|
| 0 | valid regex and all expectations met (or no expectations given) |
| 1 | at least one sample violated `--expect-match` / `--expect-no-match` |
| 2 | invalid regular expression or bad arguments |

## Limits

Syntax follows Python's `re` dialect, not PCRE/JavaScript: lookbehind must be fixed-width and possessive quantifiers are unavailable. The backtracking heuristic catches common shapes, not every possible ReDoS input, so treat it as a warning system rather than a proof of safety.

## 中文速览

离线解释正则的每个 token（分组、字符类、量词、锚点、环视、转义），测试样例并输出匹配区间与捕获组，同时提示嵌套量词、贪婪 `.*` 与未转义点号等风险；`--expect-match`/`--expect-no-match` 可把样例变成断言，退出码 2 表示正则非法。
