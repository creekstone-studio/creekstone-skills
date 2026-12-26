#!/usr/bin/env python3
"""Compare a resume against a job description and report keyword gaps.

Tokenises both plain-text files, ranks the job description's keywords by
frequency and reports which are missing from the resume, plus contact
details and years of experience. Offline, rule-based, no LLM calls.
"""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

STOP = set("""a an the and or of to in on with by from as at is are be been being this that these those it its
for you your we our they their will would can could should shall may might must have has had do does did not no
but if then than so such into over under about across per via using use used work working works experience
experiences skills skill ability able knowledge understanding strong good excellent plus preferred required
requirements responsibilities role team teams job candidate candidates position positions company companies
years year new including include includes etc other others more most all any each every own same very just
also within without through between during before after above below up down out off again further once here
there when where why how what which who whom whose i me my mine he him his she her hers we us ours
looking seeking join apply application benefits salary remote hybrid office full time part""".split())
TOKEN_RE = re.compile(r"[A-Za-z][A-Za-z0-9+#./-]*")
YEARS_RE = re.compile(r"(\d{1,2})\+?\s*(?:years?|yrs?)\b", re.I)
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE_RE = re.compile(r"(?<!\d)(?:\+?\d[\d\s().-]{7,}\d)")
RULES = {
    "R001": ("HIGH", "keyword match rate below 40%"),
    "R002": ("MEDIUM", "job description keywords missing from resume"),
    "R003": ("LOW", "no email address on resume"),
    "R004": ("LOW", "no phone number on resume"),
    "R005": ("MEDIUM", "resume shows fewer years than the job asks for"),
    "R006": ("LOW", "resume has no measurable numbers in experience bullets"),
}


def norm_token(t):
    return t.lower().strip(".,;:()[]{}\"'")


def tokens(text):
    out = []
    for m in TOKEN_RE.finditer(text):
        raw = m.group(0)
        w = norm_token(raw)
        if len(w) < 2 or w in STOP or w.isdigit():
            continue
        out.append(w)
    return out


def top_keywords(jd_text, n):
    cnt = Counter(tokens(jd_text))
    return cnt.most_common(n)


def audit(resume, jd, top_n, min_rate):
    resume_l = resume.lower()
    resume_toks = set(tokens(resume))
    kws = top_keywords(jd, top_n)
    def present(w):
        return w in resume_toks or (w + "s") in resume_toks or (w.endswith("s") and w[:-1] in resume_toks)

    matched, missing = [], []
    for w, c in kws:
        (matched if present(w) else missing).append({"keyword": w, "jd_count": c})
    rate = round(len(matched) / len(kws), 2) if kws else 0.0
    findings = []
    def add(rule, detail=""):
        sev, msg = RULES[rule]
        findings.append({"rule": rule, "severity": sev, "message": msg, "detail": detail})
    if kws and rate < min_rate:
        add("R001", f"match rate {int(rate * 100)}% ({len(matched)}/{len(kws)} top keywords)")
    if missing:
        add("R002", ", ".join(x["keyword"] for x in missing[:15]))
    if not EMAIL_RE.search(resume):
        add("R003")
    if not PHONE_RE.search(resume):
        add("R004")
    jd_years = [int(x) for x in YEARS_RE.findall(jd)]
    res_years = [int(x) for x in YEARS_RE.findall(resume)]
    need = max(jd_years) if jd_years else None
    have = max(res_years) if res_years else None
    if need and (have is None or have < need):
        add("R005", f"job asks for {need} years, resume states {have if have is not None else 'none'}")
    if not re.search(r"\d+\s*%|\$\s*\d|\b\d{2,}\b", resume):
        add("R006")
    order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    findings.sort(key=lambda f: (order[f["severity"]], f["rule"]))
    return {"match_rate": rate, "keywords_total": len(kws), "matched": matched, "missing": missing,
            "jd_years_required": need, "resume_years": have,
            "contact": {"email": bool(EMAIL_RE.search(resume)), "phone": bool(PHONE_RE.search(resume))},
            "findings": findings}


def main():
    ap = argparse.ArgumentParser(description="Report resume keyword gaps against a job description.")
    ap.add_argument("resume", help="resume as plain text file")
    ap.add_argument("--jd", required=True, help="job description as plain text file")
    ap.add_argument("--top", type=int, default=25, help="number of JD keywords to score (default 25)")
    ap.add_argument("--min-rate", type=float, default=0.4, help="match rate below this is a finding (default 0.4)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        resume = Path(a.resume).read_text(encoding="utf-8", errors="replace")
        jd = Path(a.jd).read_text(encoding="utf-8", errors="replace")
    except OSError as e:
        print(f"error: cannot read input: {e}", file=sys.stderr)
        sys.exit(2)
    if not resume.strip() or not jd.strip():
        print("error: resume or job description is empty", file=sys.stderr)
        sys.exit(2)
    r = audit(resume, jd, a.top, a.min_rate)
    if a.json:
        print(json.dumps(r, indent=2))
    else:
        print(f"match rate: {int(r['match_rate'] * 100)}%  ({len(r['matched'])}/{r['keywords_total']} JD keywords found)")
        print("missing: " + (", ".join(x["keyword"] for x in r["missing"]) or "none"))
        print(f"years: resume={r['resume_years']}  job asks={r['jd_years_required']}")
        for f in r["findings"]:
            extra = f" ({f['detail']})" if f.get("detail") else ""
            print(f"[{f['rule']}] {f['severity']:<6} {f['message']}{extra}")
    sys.exit(1 if r["findings"] else 0)


if __name__ == "__main__":
    main()
