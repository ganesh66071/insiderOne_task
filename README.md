# Job Description Skill-Tagging Audit

An evaluation rubric, quantitative audit, failure pattern analysis, and remediation plan assessing the accuracy of an automated job-description skill-tagging model across **50 synthetic job descriptions** against a canonical taxonomy of **54 allowed skills**.

---

## Repository Contents

* **`writeup.pdf`** — One-page executive summary covering the evaluation rules, aggregate precision/miss metrics, three core failure patterns (with `jd_id` examples), and the highest-leverage engineering fix.
* **`labeled_job_descriptions.csv`** — Row-by-row ground-truth labels and audit judgments for all 50 job descriptions (`JD001`–`JD050`), detailing required skills, nice-to-have skills, `right_tags`, `wrong_tags`, and `missing_required_skills`.
* **`evaluate_tags.py`** — Reproducible Python script that parses the job descriptions against the canonical skill taxonomy, classifies every model tag, and outputs `labeled_job_descriptions.csv` along with summary metrics.

---

## Summary of Evaluation Rules

Because student-to-role matching relies on exact canonical tag matching, the audit enforces three rules:

1. **Right vs. Wrong Tags (Precision):** A predicted tag is **Right** if and only if it matches an allowed skill in the canonical taxonomy *verbatim* and is explicitly mentioned in the job description (as either required or nice-to-have). Out-of-vocabulary tags or skills absent from the text are **Wrong**.
2. **Missed Skills (Miss Rate):** Only explicitly **required** skills count as **Missed** when absent from the model's Right tags. Optional ("nice-to-have") skills are neutral if omitted and counted as Right if accurately tagged.
3. **Synonyms & Variants:** Unnormalized aliases or spelling variants (e.g., `Node` vs. `Node.js`, `Excel` vs. `Microsoft Excel`) fail exact-match filtering; the unmapped variant is counted as **Wrong** and the uncaptured canonical requirement is counted as **Missed**.

---

## Key Audit Results ($N = 50$ Job Descriptions)

| Metric | Formula | Exact Counts | Rate |
| :--- | :--- | :---: | :---: |
| **Tag Precision (Right Tags)** | $\text{Right Tags} / \text{Total Model Tags}$ | $154 / 200$ | **77.0%** |
| **Tag Error Rate (Wrong Tags)** | $\text{Wrong Tags} / \text{Total Model Tags}$ | $46 / 200$ | **23.0%** |
| **Required Skill Recall** | $\text{Captured Required} / \text{Total Required}$ | $134 / 177$ | **75.7%** |
| **Required Skill Miss Rate** | $\text{Missed Required} / \text{Total Required}$ | $43 / 177$ | **24.3%** |

---

## Three Failure Patterns Identified

1. **Unnormalized Synonyms & Spelling Variants ($18$ Wrong tags; causes $18$ Missed skills):** Free-text aliases (`Node`, `Excel`, `API`) emitted instead of canonical strings (`Node.js`, `Microsoft Excel`, `REST APIs`). Examples: `JD003`, `JD020`, `JD023`.
2. **Hallucinated Out-of-Vocabulary Soft Skills ($16$ Wrong tags):** Generic soft skills (`Teamwork`, `Time Management`, `Communication`) inferred from boilerplate text despite zero soft skills existing in the canonical taxonomy. Examples: `JD001`, `JD008`, `JD023`.
3. **Company-Name & Domain Priors Overriding JD Text ($12$ Wrong tags + $25$ Complete Omissions):** Hallucinating domain-associated skills (`Machine Learning`, `Kubernetes`, `Blockchain`) from the employer's name while omitting stated requirements. Examples: `JD005`, `JD007`, `JD030`.

---

## Running the Audit Script

### Prerequisites
* Python 3.8+
* `pandas` (`pip install pandas`)
* Input files `skill-list.csv` and `job-descriptions-tagged.csv` placed in the working directory.

### Execution
```bash
python evaluate_tags.py
```

This prints aggregate precision and miss rates to the console and regenerates `labeled_job_descriptions.csv`.

---
