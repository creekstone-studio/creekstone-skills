---
name: resume-keyword-gap-report
version: 1.0.0
display_name_en: "Resume Keyword Gap Report"
displayName: "简历关键词缺口报告"
description: "Resume keyword gap reporter for job seekers and recruiting coordinators. Use when you need to compare a resume against a job description and report the keyword match rate, missing job description keywords, years of experience gaps, missing contact details and absence of measurable results. Runs offline with the Python standard library using word frequency and returns text or JSON."
description_en: "Compare a resume with a job description and report missing keywords, match rate and experience gaps."
examples_en:
- "Compare my resume with this job description for missing keywords"
- "What keywords am I missing from the JD?"
- "Resume review against a job posting"
triggers:
- resume keywords
- ats keyword gap
- resume vs job description
- missing keywords
- resume review
slug: resume-keyword-gap-report
summary: "对比简历与 JD 的词频，输出匹配率、缺失关键词、年限差距、联系方式缺失与缺少量化数据。"
tags: [resume, recruiting, keywords, career, ats]
license: MIT
---

# Resume Keyword Gap Report

Tokenises both documents, removes stop words and plural endings, takes the most frequent job description terms and checks which appear in the resume. It reports the match rate, the missing term list, years requested versus stated and contact details found.

## When to use

- Tailoring a resume to a specific job posting.
- A recruiter doing a quick keyword screen.
- Checking a resume before an application deadline.

## Usage

```bash
python3 scripts/resume_gap.py resume.txt --jd jd.txt
python3 scripts/resume_gap.py resume.txt --jd jd.txt --top 30
python3 scripts/resume_gap.py resume.txt --jd jd.txt --json
```

## Output

`match_rate`, `keywords_total`, `matched` and `missing` lists with jd_count, `contact` flags, years values and `findings`.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

Bag-of-words matching only: synonyms, meaning and formatting quality are not evaluated, and the score is not a simulation of any commercial ATS.

## 中文速览

对比简历与 JD 的词频，输出匹配率、缺失关键词、年限差距、联系方式缺失与缺少量化数据。
