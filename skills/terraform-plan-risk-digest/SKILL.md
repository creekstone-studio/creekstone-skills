---
name: terraform-plan-risk-digest
version: 1.0.0
display_name_en: "Terraform Plan Risk Digest"
displayName: "Terraform 计划变更风险摘要器"
description: "Terraform plan risk digest for platform and review engineers. Use when you need a deterministic risk summary of a terraform show -json file before approving an apply, highlighting destroys, replacements of stateful resources, IAM changes and public wildcard values. Parses the plan JSON offline with the Python standard library and returns a scored finding list as text or JSON."
description_en: "Summarise terraform show -json plans into destroy, replace and exposure risks."
examples_en:
- "Summarise the risk of this Terraform plan JSON"
- "Which resources will be destroyed if I apply?"
- "Check this plan for 0.0.0.0/0 exposure and IAM changes"
triggers:
- terraform plan review
- terraform risk
- plan json digest
- infrastructure change review
- destroy detect
slug: terraform-plan-risk-digest
summary: "把 terraform show -json 的计划解析成删除、替换、IAM 变更与公网暴露的风险摘要。"
tags: [terraform, infrastructure, devops, review, json]
license: MIT
---

# Terraform Plan Risk Digest

Reads `resource_changes` from a Terraform plan JSON and counts create, update, delete and replace actions. It raises findings for destroys, resource replacements and stateful resources being replaced or destroyed, IAM and security-group policy changes, wildcard values such as `0.0.0.0/0` or `*` in security-relevant attributes, and changes touching sensitive values. Findings carry severity, address and rule code.

## When to use

- Reviewing an infrastructure pull request produced by an AI agent or a teammate.
- Checking a plan without pasting the whole plan into chat.
- Gating risky plans in CI with a deterministic summary.

## Usage

```bash
terraform show -json tfplan > plan.json && python3 scripts/terraform_plan_digest.py plan.json
python3 scripts/terraform_plan_digest.py plan.json --json
python3 scripts/terraform_plan_digest.py plan.json --json | jq .risk_level
```

## Output

`counts` gives action totals, `risk_level` is CLEAN/LOW/MEDIUM/HIGH, `risk_score` weights findings, and `findings` lists code, severity, address and message.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

Static inspection of the plan JSON only; it does not evaluate policy-as-code, drift outside the plan, or provider-specific runtime behaviour. Wildcard detection is heuristic and may include or miss some attributes.

## 中文速览

把 terraform show -json 的计划解析成删除、替换、IAM 变更与公网暴露的风险摘要。
