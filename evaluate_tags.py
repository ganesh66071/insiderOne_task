import re
import pandas as pd

def evaluate_tags(skills_path="skill-list.csv", jds_path="job-descriptions-tagged.csv", output_path="labeled_job_descriptions.csv"):
    allowed_skills = set(pd.read_csv(skills_path)["skill"].str.strip())
    jds_df = pd.read_csv(jds_path)
    sorted_skills = sorted(allowed_skills, key=len, reverse=True)

    def extract_skills(text):
        found, temp = [], text
        for sk in sorted_skills:
            pattern = r"(?<![A-Za-z0-9])" + re.escape(sk) + r"(?![A-Za-z0-9])"
            if re.search(pattern, temp):
                found.append(sk)
                temp = re.sub(pattern, " ", temp)
        return set(found)

    rows = []
    for _, row in jds_df.iterrows():
        desc = row["description"]
        m_tags = [t.strip() for t in str(row["model_tags"]).split(";") if t.strip()]
        req_text, nice_text = "", ""
        for s in desc.split(". "):
            s = s.strip()
            if any(s.startswith(p) for p in ["We need someone who knows", "You will use", "You must be comfortable with", "Required:"]):
                req_text = s
            elif any(p in s for p in ["is a plus, not a must", "Nice to have:", "Bonus if you have used"]):
                nice_text = s

        req_skills = extract_skills(req_text)
        nice_skills = extract_skills(nice_text)
        valid_skills = req_skills | nice_skills

        right = [t for t in m_tags if t in allowed_skills and t in valid_skills]
        wrong = [t for t in m_tags if t not in right]
        missing = sorted(req_skills - set(right))

        rows.append({
            "jd_id": row["jd_id"],
            "title": row["title"],
            "company": row["company"],
            "required_skills_gt": "; ".join(sorted(req_skills)),
            "nice_to_have_gt": "; ".join(sorted(nice_skills)),
            "model_tags": "; ".join(m_tags),
            "right_tags": "; ".join(right),
            "wrong_tags": "; ".join(wrong),
            "missing_required_skills": "; ".join(missing),
            "n_model_tags": len(m_tags),
            "n_right": len(right),
            "n_wrong": len(wrong),
            "n_required_gt": len(req_skills),
            "n_missing": len(missing),
        })

    out_df = pd.DataFrame(rows)
    out_df.to_csv(output_path, index=False)
    print(f"Precision: {out_df['n_right'].sum()}/{out_df['n_model_tags'].sum()} ({out_df['n_right'].sum()/out_df['n_model_tags'].sum():.2%})")
    print(f"Miss Rate: {out_df['n_missing'].sum()}/{out_df['n_required_gt'].sum()} ({out_df['n_missing'].sum()/out_df['n_required_gt'].sum():.2%})")
    return out_df

if __name__ == "__main__":
    evaluate_tags()
