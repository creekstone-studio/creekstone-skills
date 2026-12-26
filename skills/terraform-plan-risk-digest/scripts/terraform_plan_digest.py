#!/usr/bin/env python3
"""Summarise a Terraform plan JSON file into a read-only change-risk digest.

Usage:
  terraform plan -out tfplan && terraform show -json tfplan > plan.json
  python3 terraform_plan_digest.py plan.json [--json]
Exit codes: 0 = no risky change found, 1 = at least one risk finding, 2 = input error.
Input: Terraform plan JSON representation (format_version + resource_changes).
"""
import argparse
import json
import re
import sys

RISK_WEIGHT = {"HIGH": 3, "MEDIUM": 2, "LOW": 1}
STATEFUL = ("aws_db_instance", "aws_rds_cluster", "aws_dynamodb_table", "aws_s3_bucket",
            "aws_elasticache_cluster", "aws_redshift_cluster", "google_sql_database_instance",
            "google_bigquery_dataset", "azurerm_sql_database", "azurerm_postgresql_server",
            "azurerm_storage_account", "aws_efs_file_system", "aws_ebs_volume")
IAM_TYPES = ("aws_iam_", "google_project_iam", "google_service_account", "azurerm_role_",
             "aws_s3_bucket_policy", "aws_security_group_rule")


def walk_strings(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from walk_strings(v, f"{path}.{k}" if path else str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from walk_strings(v, f"{path}[{i}]")
    elif isinstance(obj, str):
        yield path, obj


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan_json")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        with open(a.plan_json, encoding="utf-8") as fh:
            plan = json.load(fh)
    except (OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if not isinstance(plan, dict) or "resource_changes" not in plan:
        print("error: not a Terraform plan JSON (missing resource_changes); run terraform show -json", file=sys.stderr)
        return 2
    changes = plan.get("resource_changes") or []
    if not isinstance(changes, list):
        print("error: resource_changes is not a list", file=sys.stderr)
        return 2

    findings, counts, by_type = [], {"create": 0, "update": 0, "delete": 0, "replace": 0, "no-op": 0, "read": 0}, {}
    for rc in changes:
        if not isinstance(rc, dict):
            continue
        addr = rc.get("address", "")
        typ = rc.get("type", "")
        mode = rc.get("mode", "managed")
        ch = rc.get("change") or {}
        actions = ch.get("actions") or []
        if actions in (["no-op"], ["read"]):
            counts[actions[0]] = counts.get(actions[0], 0) + 1
            continue
        if actions == ["delete"]:
            counts["delete"] += 1
            sev = "HIGH" if (typ in STATEFUL or mode == "managed") else "MEDIUM"
            findings.append({"code": "T001", "severity": sev, "address": addr, "message": "resource will be destroyed"})
        elif set(actions) == {"create", "delete"}:
            counts["replace"] += 1
            sev = "HIGH"
            code = "T007" if typ in STATEFUL else "T002"
            msg = "stateful resource will be replaced (data loss risk)" if typ in STATEFUL else "resource will be replaced (destroy then recreate)"
            findings.append({"code": code, "severity": sev, "address": addr, "message": msg})
        elif actions == ["create"]:
            counts["create"] += 1
        elif actions == ["update"]:
            counts["update"] += 1
        else:
            counts["update"] += 1

        after = ch.get("after") or {}
        if any(typ.startswith(p) or typ == p for p in IAM_TYPES):
            findings.append({"code": "T003", "severity": "MEDIUM", "address": addr,
                             "message": "IAM or security-group policy changes; review who gains access"})
        for path, val in walk_strings(after):
            if val in ("0.0.0.0/0", "::/0", "*") and any(k in path.lower() for k in ("cidr", "principal", "policy", "action", "resource")):
                findings.append({"code": "T004", "severity": "HIGH", "address": addr,
                                 "path": path, "message": f"wildcard/public value {val!r} in new configuration"})
                break
        if ch.get("after_sensitive") or isinstance(ch.get("after_unknown"), dict):
            sens = ch.get("after_sensitive") or {}
            if sens and any(v is True for v in (sens.values() if isinstance(sens, dict) else [])):
                findings.append({"code": "T006", "severity": "LOW", "address": addr,
                                 "message": "change touches sensitive attributes; avoid pasting plan output into tickets"})
        by_type[typ] = by_type.get(typ, 0) + 1

    order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    findings.sort(key=lambda f: (order.get(f["severity"], 3), f["address"], f["code"]))
    high = sum(1 for f in findings if f["severity"] == "HIGH")
    level = "HIGH" if high else ("MEDIUM" if any(f["severity"] == "MEDIUM" for f in findings) else ("LOW" if findings else "CLEAN"))
    score = sum(RISK_WEIGHT.get(f["severity"], 1) for f in findings)
    result = {"format_version": plan.get("format_version"), "counts": counts, "risk_level": level,
              "risk_score": score, "findings": findings,
              "top_resource_types": sorted(by_type.items(), key=lambda kv: (-kv[1], kv[0]))[:10],
              "flagged": bool(findings)}
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"changes: create {counts['create']}, update {counts['update']}, delete {counts['delete']}, replace {counts['replace']}  risk: {level} (score {score})")
        for f in findings:
            print(f"{f['severity']} {f['code']} {f['address']}: {f['message']}" + (f" [{f['path']}]" if f.get("path") else ""))
        if not findings:
            print("no risky changes detected")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
