# Showcase — Undefined variable, unused variable and mixed placeholder styles

Checks prompt placeholders against the declared variable list.

```bash
python3 scripts/prompt_template_check.py prompt.txt --vars vars.json
```

```text
<demo>/prompt.txt: 4 variable(s) [document_text, issue_count, typo_field, user_name], ~63 tokens
  [P004] LOW    same variable used with different placeholder syntaxes (styles: dollar, double)
  [P001] HIGH   placeholder used but not in the declared variable list (placeholder typo_field missing from declared variables)
  [P004] LOW    same variable used with different placeholder syntaxes (styles: dollar, double)
  [P002] LOW    declared variable is never used in the template (declared variable tone never used)
  [P003] MEDIUM malformed or unbalanced placeholder braces (bad name)
  [P007] LOW    positional empty placeholder {} has no name (1 positional placeholder(s))
templates: 1  findings: 6
```
