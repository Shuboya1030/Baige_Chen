"""
Step 3-5 only: Read scraped jobs from CSV, enrich with OpenAI, generate reports.
"""

import requests
import json
import csv
import time
import re
import os
import sys
from datetime import datetime

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
JOBS_CSV = os.path.join(OUTPUT_DIR, "aipm_jobs.csv")
SKILLS_CSV = os.path.join(OUTPUT_DIR, "aipm_skills.csv")
HTML_REPORT = os.path.join(OUTPUT_DIR, "aipm_report.html")
MD_REPORT = os.path.join(OUTPUT_DIR, "aipm_market_summary.md")

OPENAI_API_KEY = os.environ["OPENAI_API_KEY"]
OPENAI_MODEL = "gpt-4o-mini"


def load_jobs():
    jobs = []
    with open(JOBS_CSV, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            jobs.append(row)
    print(f"Loaded {len(jobs)} jobs from CSV.")
    return jobs


def extract_skills_openai(jobs):
    print(f"[3/5] Extracting skills with OpenAI ({OPENAI_MODEL})...")
    enriched = []
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json"
    }

    system_prompt = """You are an expert at analyzing job descriptions for AI Product Manager roles.
Given a job description, extract the following as JSON:
{
  "HardSkills": ["list of technical/hard skills required"],
  "SoftSkills": ["list of soft/interpersonal skills required"],
  "Tools": ["list of specific tools, platforms, technologies, programming languages mentioned"],
  "WorkType": "Remote | Hybrid | In-Office | Unknown",
  "ExperienceYears": "extracted years of experience required, e.g. '5+' or 'Unknown'",
  "KeyResponsibilities": ["top 3-5 key responsibilities summarized in short phrases"]
}

Rules:
- Be specific: prefer "A/B Testing" over "testing", "SQL" over "databases"
- Normalize tool names: "AWS" not "Amazon Web Services", "Azure" not "Microsoft Azure"
- For HardSkills, include things like: data analysis, product strategy, ML/AI knowledge, roadmap planning, etc.
- For SoftSkills, include things like: leadership, communication, stakeholder management, etc.
- For Tools, include specific technologies: Python, SQL, Jira, Figma, Tableau, etc.
- Return ONLY valid JSON, no markdown formatting, no explanations."""

    for i, job in enumerate(jobs):
        if not job.get("JobDescription"):
            enriched.append({
                "JobId": job["JobId"], "HardSkills": [], "SoftSkills": [], "Tools": [],
                "WorkType": "Unknown", "ExperienceYears": "Unknown", "KeyResponsibilities": []
            })
            continue

        desc = job["JobDescription"][:4000]
        payload = {
            "model": OPENAI_MODEL,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Job Title: {job.get('JobTitle', 'N/A')}\n\nJob Description:\n{desc}"}
            ],
            "temperature": 0.1,
            "max_tokens": 800
        }

        retries = 0
        while retries < 3:
            try:
                resp = requests.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload, timeout=30)
                if resp.status_code == 429:
                    time.sleep(5 + retries * 5)
                    retries += 1
                    continue
                if resp.status_code != 200:
                    print(f"  OpenAI error {resp.status_code} for job {job['JobId']}: {resp.text[:200]}")
                    retries += 1
                    time.sleep(2)
                    continue

                content = resp.json()["choices"][0]["message"]["content"].strip()
                if content.startswith("```"):
                    content = re.sub(r'^```(?:json)?\s*', '', content)
                    content = re.sub(r'\s*```$', '', content)
                parsed = json.loads(content)
                parsed["JobId"] = job["JobId"]
                enriched.append(parsed)
                break
            except json.JSONDecodeError:
                retries += 1
                time.sleep(1)
            except Exception as e:
                print(f"  Error for job {job['JobId']}: {e}")
                retries += 1
                time.sleep(2)

        if retries >= 3:
            enriched.append({
                "JobId": job["JobId"], "HardSkills": [], "SoftSkills": [], "Tools": [],
                "WorkType": "Unknown", "ExperienceYears": "Unknown", "KeyResponsibilities": []
            })

        if (i + 1) % 10 == 0:
            print(f"  {i + 1}/{len(jobs)} jobs enriched")
        time.sleep(0.3)

    print(f"  Enriched {len(enriched)} jobs.\n")
    return enriched


def save_skills(enriched):
    print("[4/5] Saving skills data...")
    with open(SKILLS_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["JobId", "HardSkills", "SoftSkills", "Tools", "WorkType", "ExperienceYears", "KeyResponsibilities"])
        writer.writeheader()
        for row in enriched:
            writer.writerow({
                "JobId": row["JobId"],
                "HardSkills": json.dumps(row.get("HardSkills", []), ensure_ascii=False),
                "SoftSkills": json.dumps(row.get("SoftSkills", []), ensure_ascii=False),
                "Tools": json.dumps(row.get("Tools", []), ensure_ascii=False),
                "WorkType": row.get("WorkType", "Unknown"),
                "ExperienceYears": row.get("ExperienceYears", "Unknown"),
                "KeyResponsibilities": json.dumps(row.get("KeyResponsibilities", []), ensure_ascii=False),
            })
    print(f"  Saved to {SKILLS_CSV}\n")


def count_items(enriched, field):
    counts = {}
    for row in enriched:
        items = row.get(field, [])
        if isinstance(items, str):
            try:
                items = json.loads(items)
            except:
                items = []
        for item in items:
            item = item.strip()
            if item:
                key = item.title() if len(item) > 4 else item.upper()
                counts[key] = counts.get(key, 0) + 1
    return sorted(counts.items(), key=lambda x: -x[1])


def generate_html_report(jobs, enriched):
    print("[5a/5] Generating HTML report...")

    hard_skills = count_items(enriched, "HardSkills")[:25]
    soft_skills = count_items(enriched, "SoftSkills")[:20]
    tools = count_items(enriched, "Tools")[:25]

    work_types = {}
    for row in enriched:
        wt = row.get("WorkType", "Unknown")
        work_types[wt] = work_types.get(wt, 0) + 1

    seniority = {}
    for job in jobs:
        s = job.get("SeniorityLevel") or "Not Specified"
        seniority[s] = seniority.get(s, 0) + 1

    locations = {}
    for job in jobs:
        loc = job.get("Location")
        if loc:
            parts = [p.strip() for p in loc.split(",")]
            loc_key = parts[0] if len(parts) == 1 else f"{parts[0]}, {parts[1]}" if len(parts) >= 2 else loc
            locations[loc_key] = locations.get(loc_key, 0) + 1
    loc_sorted = sorted(locations.items(), key=lambda x: -x[1])[:15]

    companies = {}
    for job in jobs:
        c = job.get("CompanyName")
        if c:
            companies[c] = companies.get(c, 0) + 1
    comp_sorted = sorted(companies.items(), key=lambda x: -x[1])[:15]

    def make_bar_data(items):
        labels = [x[0] for x in items]
        values = [x[1] for x in items]
        return json.dumps(labels, ensure_ascii=False), json.dumps(values)

    hs_labels, hs_values = make_bar_data(hard_skills)
    ss_labels, ss_values = make_bar_data(soft_skills)
    t_labels, t_values = make_bar_data(tools)
    loc_labels, loc_values = make_bar_data(loc_sorted)
    comp_labels, comp_values = make_bar_data(comp_sorted)

    wt_labels = json.dumps(list(work_types.keys()))
    wt_values = json.dumps(list(work_types.values()))
    sen_labels = json.dumps(list(seniority.keys()))
    sen_values = json.dumps(list(seniority.values()))

    total_jobs = len(jobs)
    total_enriched = len([e for e in enriched if e.get("HardSkills")])
    total_unique_companies = len(set(j.get("CompanyName", "") for j in jobs if j.get("CompanyName")))

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AI Product Manager - US Job Market Analysis</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{ font-family: 'Segoe UI', system-ui, -apple-system, sans-serif; background: #f0f2f5; color: #1a1a2e; }}
  .header {{ background: linear-gradient(135deg, #0a66c2 0%, #004182 100%); color: white; padding: 40px 20px; text-align: center; }}
  .header h1 {{ font-size: 2.2em; margin-bottom: 8px; }}
  .header p {{ font-size: 1.1em; opacity: 0.9; }}
  .stats {{ display: flex; justify-content: center; gap: 40px; margin-top: 24px; flex-wrap: wrap; }}
  .stat {{ text-align: center; }}
  .stat .num {{ font-size: 2.5em; font-weight: 700; }}
  .stat .label {{ font-size: 0.9em; opacity: 0.8; margin-top: 4px; }}
  .container {{ max-width: 1200px; margin: 0 auto; padding: 24px; }}
  .grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 24px; margin-bottom: 24px; }}
  .card {{ background: white; border-radius: 12px; padding: 24px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }}
  .card.full {{ grid-column: 1 / -1; }}
  .card h2 {{ font-size: 1.3em; margin-bottom: 16px; color: #0a66c2; }}
  .chart-container {{ position: relative; width: 100%; }}
  .chart-container.bar {{ height: 500px; }}
  .chart-container.pie {{ height: 350px; }}
  .footer {{ text-align: center; padding: 24px; color: #666; font-size: 0.85em; }}
  @media (max-width: 768px) {{ .grid {{ grid-template-columns: 1fr; }} }}
</style>
</head>
<body>
<div class="header">
  <h1>AI Product Manager - US Job Market Analysis</h1>
  <p>LinkedIn Job Postings | Extracted {datetime.now().strftime('%Y-%m-%d')}</p>
  <div class="stats">
    <div class="stat"><div class="num">{total_jobs}</div><div class="label">Jobs Scraped</div></div>
    <div class="stat"><div class="num">{total_enriched}</div><div class="label">Jobs Analyzed</div></div>
    <div class="stat"><div class="num">{total_unique_companies}</div><div class="label">Unique Companies</div></div>
    <div class="stat"><div class="num">{len(hard_skills)}</div><div class="label">Unique Hard Skills</div></div>
    <div class="stat"><div class="num">{len(tools)}</div><div class="label">Unique Tools</div></div>
  </div>
</div>
<div class="container">
  <div class="grid">
    <div class="card full">
      <h2>Top Hard Skills (Technical Competencies)</h2>
      <div class="chart-container bar"><canvas id="hardSkillsChart"></canvas></div>
    </div>
    <div class="card full">
      <h2>Top Tools & Technologies</h2>
      <div class="chart-container bar"><canvas id="toolsChart"></canvas></div>
    </div>
    <div class="card full">
      <h2>Top Soft Skills</h2>
      <div class="chart-container bar"><canvas id="softSkillsChart"></canvas></div>
    </div>
    <div class="card">
      <h2>Work Type Distribution</h2>
      <div class="chart-container pie"><canvas id="workTypeChart"></canvas></div>
    </div>
    <div class="card">
      <h2>Seniority Level Distribution</h2>
      <div class="chart-container pie"><canvas id="seniorityChart"></canvas></div>
    </div>
    <div class="card full">
      <h2>Top Hiring Locations</h2>
      <div class="chart-container bar"><canvas id="locationChart"></canvas></div>
    </div>
    <div class="card full">
      <h2>Top Hiring Companies</h2>
      <div class="chart-container bar"><canvas id="companyChart"></canvas></div>
    </div>
  </div>
</div>
<div class="footer">Generated by LinkedIn AIPM Job Analyzer | Data sourced from LinkedIn public job postings</div>
<script>
const barOpts = (horizontal=false) => ({{
  indexAxis: horizontal ? 'y' : 'x',
  responsive: true, maintainAspectRatio: false,
  plugins: {{ legend: {{ display: false }} }},
  scales: {{
    x: {{ ticks: {{ maxRotation: horizontal ? 0 : 45, font: {{ size: 11 }} }}, grid: {{ display: horizontal }} }},
    y: {{ ticks: {{ font: {{ size: 11 }} }}, grid: {{ display: !horizontal }} }}
  }}
}});
const pieOpts = {{ responsive: true, maintainAspectRatio: false, plugins: {{ legend: {{ position: 'right', labels: {{ font: {{ size: 12 }} }} }} }} }};

function makeBar(id, labels, data, color, horizontal=true) {{
  new Chart(document.getElementById(id), {{
    type: 'bar',
    data: {{ labels, datasets: [{{ data, backgroundColor: color + 'cc', borderColor: color, borderWidth: 1, borderRadius: 4 }}] }},
    options: barOpts(horizontal)
  }});
}}
function makePie(id, labels, data, colors) {{
  new Chart(document.getElementById(id), {{
    type: 'doughnut',
    data: {{ labels, datasets: [{{ data, backgroundColor: colors }}] }},
    options: pieOpts
  }});
}}

const C = ['#4e79a7','#f28e2b','#e15759','#76b7b2','#59a14f','#edc949','#af7aa1','#ff9da7','#9c755f','#bab0ab'];
makeBar('hardSkillsChart', {hs_labels}, {hs_values}, '#4e79a7');
makeBar('softSkillsChart', {ss_labels}, {ss_values}, '#59a14f');
makeBar('toolsChart', {t_labels}, {t_values}, '#e15759');
makeBar('locationChart', {loc_labels}, {loc_values}, '#f28e2b');
makeBar('companyChart', {comp_labels}, {comp_values}, '#76b7b2');
makePie('workTypeChart', {wt_labels}, {wt_values}, C);
makePie('seniorityChart', {sen_labels}, {sen_values}, C);
</script>
</body>
</html>"""

    with open(HTML_REPORT, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"  Saved to {HTML_REPORT}")


def generate_markdown_report(jobs, enriched):
    print("[5b/5] Generating Markdown report...")
    hard_skills = count_items(enriched, "HardSkills")
    soft_skills = count_items(enriched, "SoftSkills")
    tools = count_items(enriched, "Tools")
    total = len(enriched)

    def fmt_table(items, top_n=20):
        lines = ["| Rank | Skill / Tool | Mentions | % of Jobs |", "|------|-------------|----------|-----------|"]
        for i, (name, count) in enumerate(items[:top_n], 1):
            pct = round(count / total * 100, 1) if total > 0 else 0
            lines.append(f"| {i} | {name} | {count} | {pct}% |")
        return "\n".join(lines)

    work_types = {}
    for row in enriched:
        wt = row.get("WorkType", "Unknown")
        work_types[wt] = work_types.get(wt, 0) + 1

    exp_years = {}
    for row in enriched:
        ey = row.get("ExperienceYears", "Unknown")
        exp_years[ey] = exp_years.get(ey, 0) + 1
    exp_sorted = sorted(exp_years.items(), key=lambda x: -x[1])

    md = f"""# AI Product Manager (AIPM) - US Job Market Summary

> Generated on {datetime.now().strftime('%Y-%m-%d')} | Based on {total} LinkedIn job postings in the United States

---

## Key Takeaways

1. **Most in-demand hard skills**: {', '.join(s[0] for s in hard_skills[:5])}
2. **Most in-demand soft skills**: {', '.join(s[0] for s in soft_skills[:5])}
3. **Most requested tools/tech**: {', '.join(s[0] for s in tools[:5])}

---

## Hard Skills (Technical Competencies)

{fmt_table(hard_skills, 20)}

---

## Soft Skills (Interpersonal & Leadership)

{fmt_table(soft_skills, 15)}

---

## Tools & Technologies

{fmt_table(tools, 20)}

---

## Work Type Distribution

| Work Type | Count | % |
|-----------|-------|---|
"""
    for wt, count in sorted(work_types.items(), key=lambda x: -x[1]):
        pct = round(count / total * 100, 1) if total > 0 else 0
        md += f"| {wt} | {count} | {pct}% |\n"

    md += f"""
---

## Experience Requirements

| Years Required | Count | % |
|---------------|-------|---|
"""
    for ey, count in exp_sorted[:10]:
        pct = round(count / total * 100, 1) if total > 0 else 0
        md += f"| {ey} | {count} | {pct}% |\n"

    md += """
---

## Resume Optimization Recommendations

### Must-Have Keywords (appear in >30% of JDs)
"""
    must_hard = [s for s in hard_skills if total > 0 and s[1] / total >= 0.3]
    must_soft = [s for s in soft_skills if total > 0 and s[1] / total >= 0.3]
    must_tools = [s for s in tools if total > 0 and s[1] / total >= 0.3]

    if must_hard:
        md += "\n**Hard Skills:**\n"
        for name, count in must_hard:
            md += f"- {name} ({round(count/total*100)}%)\n"
    if must_soft:
        md += "\n**Soft Skills:**\n"
        for name, count in must_soft:
            md += f"- {name} ({round(count/total*100)}%)\n"
    if must_tools:
        md += "\n**Tools & Tech:**\n"
        for name, count in must_tools:
            md += f"- {name} ({round(count/total*100)}%)\n"

    md += """
### Nice-to-Have Keywords (appear in 15-30% of JDs)
"""
    nice_hard = [s for s in hard_skills if total > 0 and 0.15 <= s[1] / total < 0.3]
    nice_soft = [s for s in soft_skills if total > 0 and 0.15 <= s[1] / total < 0.3]
    nice_tools = [s for s in tools if total > 0 and 0.15 <= s[1] / total < 0.3]

    if nice_hard:
        md += "\n**Hard Skills:**\n"
        for name, count in nice_hard:
            md += f"- {name} ({round(count/total*100)}%)\n"
    if nice_soft:
        md += "\n**Soft Skills:**\n"
        for name, count in nice_soft:
            md += f"- {name} ({round(count/total*100)}%)\n"
    if nice_tools:
        md += "\n**Tools & Tech:**\n"
        for name, count in nice_tools:
            md += f"- {name} ({round(count/total*100)}%)\n"

    md += """
### Action Verbs to Use
Led, Defined, Launched, Drove, Architected, Scaled, Partnered, Evangelized, Prioritized, Shipped, Optimized, Designed, Analyzed, Influenced, Mentored

### Quantify Results With
- User adoption rates, DAU/MAU growth
- Revenue impact, cost savings
- Model accuracy improvements, latency reduction
- Time-to-market, feature velocity
- NPS / CSAT improvements
- Team size managed, cross-functional teams coordinated
"""

    with open(MD_REPORT, "w", encoding="utf-8") as f:
        f.write(md)
    print(f"  Saved to {MD_REPORT}")


def main():
    jobs = load_jobs()
    enriched = extract_skills_openai(jobs)
    save_skills(enriched)
    generate_html_report(jobs, enriched)
    generate_markdown_report(jobs, enriched)
    print("\nDONE!")


if __name__ == "__main__":
    main()
