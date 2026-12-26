---
name: prompt-template-variable-check
version: 1.0.0
display_name_en: "Prompt Template Variable Check"
displayName: "提示词模板变量核对器"
description: "Prompt template variable checker for teams shipping LLM prompts. Use when you need to lint prompt templates for placeholders such as double curly braces, single braces or dollar signs and check them against a provided variable list for undefined variables, unused variables, malformed braces and oversized prompts. Reads text templates offline with the Python standard library and reports findings as text or JSON."
description_en: "Lint prompt template placeholders against a variable list for undefined, unused or malformed variables."
examples_en:
- "Check this prompt template for undefined variables"
- "Lint prompt placeholders before deploying the prompt"
- "Find unused variables in our llm prompt files"
triggers:
- prompt template
- prompt variables
- placeholder check
- llm prompt lint
- template variable
slug: prompt-template-variable-check
summary: "扫描提示词模板占位符：核对传入变量是否齐全、有无未使用变量、未闭合或含空格的花括号与超长上下文估算。"
tags: [prompt, template, variables, llm, lint]
license: MIT
---

# Prompt Template Variable Check

Extracts placeholders written as double braces, single braces, dollar-brace or colon-name styles, counts each use and compares with the declared variable list when provided. It flags undefined variables, unused variables, malformed or space-containing placeholders, mixed placeholder styles for the same name, positional empty braces and prompts estimated beyond the token budget.

## When to use

- Before deploying a prompt template to production.
- Reviewing a prompt repository where one template grew over several edits.
- Catching renamed variables that no longer match the input dictionary.

## Usage

```bash
python3 scripts/prompt_template_check.py prompt.txt
python3 scripts/prompt_template_check.py prompts/system.md --vars vars.json
python3 scripts/prompt_template_check.py prompts/*.txt --vars vars.json --json
```

## Output

`templates` lists variables found with counts; `findings` lists rule P001 to P008, severity, target file and message with the variable name.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

Syntax-level checks only; it does not call an LLM, validate whether instructions are clear and uses a rough four-characters-per-token estimate.

## 中文速览

扫描提示词模板占位符：核对传入变量是否齐全、有无未使用变量、未闭合或含空格的花括号与超长上下文估算。
