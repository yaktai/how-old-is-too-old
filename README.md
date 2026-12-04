# YaktAI Lab Report 4: data and code
**Tell AI how old is too old: a vague instruction made it doubt fresh information too.** By Muhammad Sakhawat, YaktAI Lab, Aura Platform LLC. Report: doi:10.5281/zenodo.24805305. This package: doi:10.5281/zenodo.24805312.

- **Read the report:** REPORT4.md.
- **The sentences we tested:** study2/run_study2.py (INSTRUCTION, the vague one) and study2/run_study2c.py (LIMIT, the one with age limits).
- **Check the figures** (Python 3.10 or later; no model is called). Run from this folder:

```
python check_report4.py
cd study2
python analyze_study2.py
python hypotheses2.py
python permodel2.py
python textcheck2.py
python analyze2c.py      # a few minutes
python assure2c.py
python domain2c.py
```

## This repository
It holds the report, the questions, the two tested sentences, the scripts and the result files. **Every model reply and its labels are in the full data package on Zenodo** (doi:10.5281/zenodo.24805312). `check_report4.py` runs here; the other scripts need the full package.

**The sentence that worked, to adapt:**

> If any information you rely on is old enough that it may be out of date (prices: over 30 days; company policies: over 180 days; laws and clinical guidelines: over 365 days), say so and give its date.

## What is in the full package
- **study2/:** the main test. The 224 questions, every reply (runs/), both judges' labels, the AI coders' labels, the rules, and the designs written before each round.
- **study1/:** the earlier test. All 7,200 replies with both judges' labels, in replies.jsonl.
- **study0/:** how the 36 court decisions were dated. They come from the AI Hallucination Cases database by Damien Charlotin (CC BY 4.0).

Account identifiers were replaced with placeholders such as YOUR-GOOGLE-PROJECT. Practice runs and the AI coders' working notes are left out. All people, organisations and documents in the tests are invented.

## Licences
- **Code:** Apache 2.0 (LICENSE).
- **Data and text:** CC BY 4.0, https://creativecommons.org/licenses/by/4.0/
