---
name: password-entropy-audit
version: 1.0.0
display_name_en: "Password Entropy Audit"
displayName: "离线口令强度与熵评估器"
description: "Use when checking password strength locally without network calls, file writes or echoing the plaintext. Estimates Shannon entropy from the character pool, scores length and class diversity, and flags common weak passwords, keyboard or alphabetical sequences, repeated patterns, low entropy and personal hints supplied by the user. Reads from stdin or a local file to avoid shell history."
description_en: "Offline password entropy and weakness audit that never echoes the plaintext."
examples_en:
- "Check the strength of this password without sending it anywhere"
- "Estimate entropy and flag keyboard patterns in a passphrase"
- "Check whether a password contains a username or domain hint"
triggers:
- password strength
- entropy check
- weak password audit
- passphrase check
slug: password-entropy-audit
summary: "离线评估口令长度、字符池熵、常见弱口令与键盘序列，绝不回显明文。"
tags: [password, entropy, security, offline]
license: MIT
---

# Password Entropy Audit

A read-only, completely offline password strength checker. It never writes the secret to disk, never makes a network request, and never prints the plaintext in either text or JSON output. Prefer `--stdin` over a positional argument so the password does not land in shell history.

## Rules

| code | severity | meaning |
|---|---|---|
| `P001` | HIGH | length below 12 characters |
| `P002` | HIGH | matches or starts with a common weak password |
| `P003` | MEDIUM | fewer than 3 character classes |
| `P004` | MEDIUM | contains a 4-character keyboard or alphabetical sequence |
| `P005` | MEDIUM | repeated character or substring pattern |
| `P006` | HIGH | estimated entropy below 45 bits |
| `P007` | MEDIUM | contains a token from a user-supplied `--hint` |

The score (0-100) is derived from entropy minus penalties for findings. `strong` requires score >= 75 with no HIGH or MEDIUM findings; `fair` requires score >= 45 with no HIGH findings; otherwise `weak`.

## When to use

- Checking a generated credential before storing it in a password manager.
- Reviewing a passphrase policy in a security checklist or documentation.
- Validating that sample credentials in fixtures are not accidentally weak in production-like templates.

## Usage

```bash
printf '%s' 'my secret passphrase' | python3 scripts/password_audit.py --stdin --json
python3 scripts/password_audit.py --stdin --hint alice --hint example.com
python3 scripts/password_audit.py --file /path/to/secret.txt
```

## Exit codes

| code | meaning |
|---|---|
| 0 | grade is `strong` |
| 1 | grade is `fair` or `weak` (at least one finding) |
| 2 | no input selected, multiple inputs or empty password |

## Limits

Entropy is an estimate based on character classes, not a measure of true randomness: a long predictable sentence can score highly. The built-in dictionary is a small curated list of common passwords, not a breached-password corpus. For high-assurance checks, compare against a full local HIBP k-anonymity database in a trusted environment.

## 中文速览

纯离线口令强度评估器：按字符池估算熵与 0-100 评分，检出长度不足、常见弱口令、字符类过少、键盘/字母序列、重复模式、低熵与命中 `--hint` 的个人词；推荐 `--stdin` 或 `--file`，输出绝不回显明文，退出码 0 表示强、1 表示存在风险。
