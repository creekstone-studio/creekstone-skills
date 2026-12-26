---
name: pull-request-template-audit
version: 1.0.0
display_name_en: "Pull Request Template Audit"
displayName: "PR 模板填写审计器"
description: "Pull request description auditor for reviewers and repository maintainers. Use when you need to audit a pull request description against a template for short or empty text, missing issue references, unchecked checklist items, absent test evidence and draft markers. Reads a Markdown description file offline with the Python standard library and reports findings as text or JSON."
description_en: "Audit pull request descriptions for linked issues, unchecked boxes, test evidence and draft markers."
examples_en:
- "Audit this pull request description before requesting review"
- "Check why the PR template checklist is incomplete"
- "Pull request hygiene check for our repo"
triggers:
- pull request template
- pr description check
- pr checklist unchecked
- pull request review
- test evidence missing
slug: pull-request-template-audit
summary: "检查 PR 描述是否填完整：字数、关联 issue、未勾选项、测试证据、草稿标记、变更摘要与回滚说明。"
tags: [pull-request, github, review, markdown, workflow]
license: MIT
---

# Pull Request Template Audit

Strips HTML comments, counts real characters, looks for issue or ticket references, parses Markdown checkboxes that are still unchecked, inspects headings for a test evidence section and searches for draft markers and rollback notes.

## When to use

- Enforcing PR template completeness in a review workflow.
- Before requesting review on a large change.
- Training new contributors on what the template expects.

## Usage

```bash
python3 scripts/pr_template_audit.py pr.md
python3 scripts/pr_template_audit.py pr.md --title "Draft: fix retry loop"
python3 scripts/pr_template_audit.py pr.md --json
```

## Output

`summary` gives character count, headings, checkbox counts; `findings` lists rule, severity and message in priority order.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

Judges structure and presence of sections only; it cannot tell whether the linked issue is right or whether test evidence is adequate.

## 中文速览

检查 PR 描述是否填完整：字数、关联 issue、未勾选项、测试证据、草稿标记、变更摘要与回滚说明。
