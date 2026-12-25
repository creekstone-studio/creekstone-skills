---
name: ip-cidr-calc
version: 1.0.0
display_name_en: "IP CIDR Calc"
displayName: "CIDR 计算与重叠检测工具"
description: "Perform offline IPv4 and IPv6 CIDR arithmetic with only the Python standard library. Print network address, broadcast address, netmask and address count, check containment against a parent block, detect pairwise overlaps and intersections, split networks into equal subnets and collapse adjacent blocks into a summarized route list. Useful for firewall, VPC and allowlist reviews."
description_en: "Offline CIDR calculator for containment, overlap, subnet splitting and summarization."
examples_en:
- "Check if these CIDR blocks are contained in 10.0.0.0/8"
- "Find overlapping subnets in our VPC allowlist"
- "Summarize these routes and split 192.168.0.0/22 into /24 subnets"
triggers:
- cidr calculator
- subnet overlap
- ip range check
- network summarize
slug: ip-cidr-calc
summary: "离线计算 CIDR 网段属性、包含关系、两两重叠、子网拆分与网段合并。"
tags: [networking, cidr, ipv4, ipv6]
license: MIT
---

# IP CIDR Calc

A read-only, offline CIDR calculator built on `ipaddress` from the Python standard library. Given one or more CIDR blocks or plain IP addresses, it reports network address, broadcast address, netmask and total address count for each entry.

Optional analyses: `--contains PARENT` checks whether every input network fits inside a parent CIDR (`I001` when it does not); `--overlap` reports every overlapping pair and its intersection (`I002`); `--split N` divides each network into `2**N` equal subnets; `--summarize` collapses adjacent or overlapping blocks into minimal routes using `collapse_addresses`. IPv4 and IPv6 networks are handled independently.

## When to use

- Reviewing firewall rules, security groups or VPC route tables for overlaps.
- Verifying that child subnets stay inside an allocated parent range.
- Producing a compact route summary or a set of equal subnets for provisioning.

## Usage

```bash
python3 scripts/cidr_calc.py 10.0.1.0/24 10.0.0.0/16 --overlap --summarize
python3 scripts/cidr_calc.py 192.168.0.0/24 --contains 192.168.0.0/16 --split 2 --json
```

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings |
| 1 | containment or overlap findings |
| 2 | invalid CIDR or arguments |

## Limits

Input networks are normalized with `strict=False`, so host bits set in a CIDR are silently masked to the network base. No DNS resolution, live host probing or routing-table lookup is performed.

## 中文速览

基于标准库 `ipaddress` 的离线 CIDR 工具：输出网络地址/广播/掩码/地址数，支持 `--contains` 包含检查、`--overlap` 两两重叠与交集、`--split` 等分子网、`--summarize` 路由合并；退出码 1 表示存在越界或重叠。
