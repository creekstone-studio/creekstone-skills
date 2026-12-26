# Showcase — Destroy, database replacement and 0.0.0.0/0 ingress in one plan

Reads terraform show -json output and scores destroy, replace, IAM and exposure risks.

```bash
python3 scripts/terraform_plan_digest.py plan.json
```

```text
changes: create 1, update 1, delete 1, replace 1  risk: HIGH (score 11)
HIGH T007 aws_db_instance.db: stateful resource will be replaced (data loss risk)
HIGH T001 aws_s3_bucket.data: resource will be destroyed
HIGH T004 aws_security_group.sg: wildcard/public value '0.0.0.0/0' in new configuration [ingress[0].cidr_blocks[0]]
MEDIUM T003 aws_iam_role.app: IAM or security-group policy changes; review who gains access
```
