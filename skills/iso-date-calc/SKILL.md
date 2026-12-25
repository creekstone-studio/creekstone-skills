---
name: iso-date-calc
version: 1.0.0
display_name_en: "ISO Date Calc"
displayName: "ISO 8601 日期时间计算与时区换算器"
description: "Use when you need to parse ISO-8601 dates and timestamps or perform date arithmetic offline. Supports differences with exact seconds, hours and days, shifts by seconds, minutes, hours, days, weeks, months and years, and conversion to a fixed UTC offset. Reports weekday, ISO week and day of year, flags timezone-naive input and handles invalid dates strictly."
description_en: "ISO-8601 timestamp arithmetic, fixed-offset timezone conversion and date metadata."
examples_en:
- "How many hours are between two ISO timestamps"
- "Add 2 days to this UTC timestamp and convert it to +08:00"
- "Check the ISO week and weekday of a date"
triggers:
- date calculator
- iso 8601 parse
- timezone convert
- date difference
slug: iso-date-calc
summary: "解析 ISO 8601 时间戳，计算差值、加减天数与固定时区转换。"
tags: [date, time, iso8601, timezone]
license: MIT
---

# ISO Date Calc

A small, read-only ISO-8601 date and time utility built on `datetime` from the Python standard library. It accepts `YYYY-MM-DD`, `YYYY-MM-DDTHH:MM:SS`, fractional seconds, space-separated date-time and offsets written as `Z`, `+08:00` or `+0800`.

## Operations

- `--diff`: requires two timestamps and returns signed seconds, hours, days and an ISO duration string.
- `--add EXPR`: shifts a timestamp by `Ns`, `Nm`, `Nh`, `Nd`, `Nw`, `Nmo` or `Ny`, with negative values allowed. Month and year shifts clamp the day to the last valid day of the target month.
- `--tz OFFSET`: converts an aware timestamp (or treats a naive one as UTC first) to a fixed offset such as `+08:00`, `-05:00` or `Z`.

## Findings

| code | meaning |
|---|---|
| `D001` | INFO: no timezone offset supplied, naive timestamp assumed |
| `D002` | INFO: difference mixes an aware timestamp with a naive one (naive treated as UTC) |

Both are informational but produce exit code 1 so CI can require explicit timezone offsets.

## When to use

- Computing SLA durations and deployment windows from log timestamps.
- Converting a UTC release time to a team's fixed offset.
- Validating ISO-8601 strings in test fixtures or API payloads.

## Usage

```bash
python3 scripts/date_calc.py 2026-01-01T00:00:00Z 2026-01-03T12:00:00Z --diff --json
python3 scripts/date_calc.py 2026-12-25T10:00:00Z --add 2d --tz +08:00
```

## Exit codes

| code | meaning |
|---|---|
| 0 | valid input with no findings |
| 1 | valid input with an informational finding |
| 2 | invalid date, offset, expression or argument count |

## Limits

Only fixed UTC offsets are supported; IANA named zones and daylight-saving transitions are not resolved because the tool avoids external timezone databases. Mixed aware/naive comparisons assume UTC for the naive value and emit `D002`.

## 中文速览

离线 ISO 8601 日期时间工具：支持 `--diff` 计算差值、`--add` 按秒/分/时/天/周/月/年平移、`--tz` 转换固定时区偏移，并输出星期、ISO 周与年内第几天；检出无时区输入与混合比较，支持 `--json`，退出码 2 表示解析失败。
