# Showcase — Resume with a low keyword match rate and short experience

Compares resume and job description keywords and reports missing terms.

```bash
python3 scripts/resume_gap.py resume.txt --jd jd.txt
```

```text
match rate: 25%  (4/16 JD keywords found)
missing: hiring, staff, platform, kubernetes, terraform, go, aws, kafka, ci, linux, monitoring, security
years: resume=5  job asks=8
[R001] HIGH   keyword match rate below 40% (match rate 25% (4/16 top keywords))
[R002] MEDIUM job description keywords missing from resume (hiring, staff, platform, kubernetes, terraform, go, aws, kafka, ci, linux, monitoring, security)
[R005] MEDIUM resume shows fewer years than the job asks for (job asks for 8 years, resume states 5)
```
