"""
LinkedIn AI Product Manager Job Scraper & Analyzer
- Scrapes ~100 AIPM jobs from LinkedIn (US, sorted by recency)
- Extracts skills using OpenAI GPT-4o-mini
- Generates interactive HTML visualization
- Outputs a Markdown market summary for resume optimization
"""

import requests
from bs4 import BeautifulSoup
import json
import csv
import time
import re
import os
from datetime import datetime, timezone

# ─── Configuration ───────────────────────────────────────────────────────────

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
OPENAI_MODEL = "gpt-4o-mini"

SEARCH_KEYWORDS = "AI Product Manager"
SEARCH_LOCATION = "United States"
TARGET_JOB_COUNT = 100

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
JOBS_CSV = os.path.join(OUTPUT_DIR, "aipm_jobs.csv")
SKILLS_CSV = os.path.join(OUTPUT_DIR, "aipm_skills.csv")
HTML_REPORT = os.path.join(OUTPUT_DIR, "aipm_report.html")
MD_REPORT = os.path.join(OUTPUT_DIR, "aipm_market_summary.md")

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

# ─── Step 1: Scrape Job IDs ─────────────────────────────────────────────────

def fetch_job_ids():
    """Fetch job IDs from LinkedIn guest API search results."""
    job_ids = []
    page = 0
    retries = 0
    max_retries = 10

    print(f"[1/5] Fetching job IDs for '{SEARCH_KEYWORDS}' in '{SEARCH_LOCATION}'...")

    while len(job_ids) < TARGET_JOB_COUNT and retries < max_retries:
        url = (
            f"https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search"
            f"?keywords={requests.utils.quote(SEARCH_KEYWORDS)}"
            f"&location={requests.utils.quote(SEARCH_LOCATION)}"
            f"&sortBy=DD"  # Sort by date (most recent)
            f"&start={page * 10}"
        )

        try:
            resp = requests.get(url, headers=HEADERS, timeout=15)

            if resp.status_code == 429:
                wait = 2 + retries * 2
                print(f"  Rate limited. Waiting {wait}s...")
                time.sleep(wait)
                retries += 1
                continue

            if resp.status_code != 200:
                print(f"  HTTP {resp.status_code} on page {page}. Retrying...")
                retries += 1
                time.sleep(1)
                continue

            soup = BeautifulSoup(resp.text, "html.parser")
            items = soup.find_all("li")

            if not items:
                print(f"  No more results at page {page}. Total IDs: {len(job_ids)}")
                break

            for item in items:
                urn = item.find("div", {"data-entity-urn": True})
                if urn:
                    job_id = urn["data-entity-urn"].split(":")[-1]
                    if job_id not in job_ids:
                        job_ids.append(job_id)

            retries = 0
            page += 1
            print(f"  Page {page}: {len(job_ids)} job IDs collected")
            time.sleep(0.5)

        except Exception as e:
            print(f"  Error on page {page}: {e}")
            retries += 1
            time.sleep(1)

    job_ids = job_ids[:TARGET_JOB_COUNT]
    print(f"  Collected {len(job_ids)} job IDs.\n")
    return job_ids


# ─── Step 2: Fetch Job Details ──────────────────────────────────────────────

def fetch_job_details(job_ids):
    """Fetch detailed info for each job ID."""
    jobs = []
    print(f"[2/5] Fetching details for {len(job_ids)} jobs...")

    for i, job_id in enumerate(job_ids):
        url = f"https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/{job_id}"
        retries = 0

        while retries < 5:
            try:
                resp = requests.get(url, headers=HEADERS, timeout=15)

                if resp.status_code == 429:
                    time.sleep(2 + retries * 2)
                    retries += 1
                    continue

                if resp.status_code != 200:
                    retries += 1
                    time.sleep(1)
                    continue

                soup = BeautifulSoup(resp.text, "html.parser")
                job = {"JobId": job_id}

                # Title
                try:
                    job["JobTitle"] = soup.find("h2", class_="top-card-layout__title").get_text(strip=True)
                except:
                    job["JobTitle"] = None

                # Company
                try:
                    tag = soup.find("a", class_="topcard__org-name-link")
                    job["CompanyName"] = tag.get_text(strip=True)
                    job["CompanyUrl"] = tag["href"].strip()
                except:
                    job["CompanyName"] = None
                    job["CompanyUrl"] = None

                # Location
                try:
                    job["Location"] = soup.find("span", class_="topcard__flavor topcard__flavor--bullet").get_text(strip=True)
                except:
                    job["Location"] = None

                # Time posted
                try:
                    job["TimePosted"] = soup.find("span", class_="posted-time-ago__text").get_text(strip=True)
                except:
                    job["TimePosted"] = None

                # Applicants
                try:
                    job["Applicants"] = soup.find("span", class_="num-applicants__caption").get_text(strip=True)
                except:
                    job["Applicants"] = None

                # Description
                try:
                    desc_div = soup.find("div", class_="show-more-less-html__markup")
                    job["JobDescription"] = desc_div.get_text(separator=' ', strip=True)
                except:
                    job["JobDescription"] = None

                # Job criteria (seniority, type, function, industry)
                try:
                    criteria = soup.find("ul", class_="description__job-criteria-list")
                    criteria_items = criteria.find_all("li")
                    labels = ["SeniorityLevel", "EmploymentType", "JobFunction", "Industries"]
                    for idx, label in enumerate(labels):
                        try:
                            job[label] = criteria_items[idx].find("span", class_="description__job-criteria-text").get_text(strip=True)
                        except:
                            job[label] = None
                except:
                    for label in ["SeniorityLevel", "EmploymentType", "JobFunction", "Industries"]:
                        job[label] = None

                job["ExtractionDatetime"] = datetime.now(timezone.utc).isoformat()
                jobs.append(job)
                break

            except Exception as e:
                retries += 1
                time.sleep(1)

        if (i + 1) % 10 == 0:
            print(f"  {i + 1}/{len(job_ids)} jobs fetched")
        time.sleep(0.4)

    print(f"  Fetched {len(jobs)} job details.\n")
    return jobs


# ─── Step 3: Extract Skills with OpenAI ─────────────────────────────────────

def extract_skills_openai(jobs):
    """Use OpenAI to extract structured skills from job descriptions."""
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
                "JobId": job["JobId"],
                "HardSkills": [], "SoftSkills": [], "Tools": [],
                "WorkType": "Unknown", "ExperienceYears": "Unknown",
                "KeyResponsibilities": []
            })
            continue

        # Truncate very long descriptions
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
                resp = requests.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers=headers,
                    json=payload,
                    timeout=30
                )

                if resp.status_code == 429:
                    time.sleep(5 + retries * 5)
                    retries += 1
                    continue

                if resp.status_code != 200:
                    print(f"  OpenAI error {resp.status_code} for job {job['JobId']}: {resp.text[:200]}")
                    retries += 1
                    time.sleep(2)
                    continue

                content = resp.json()["choices"][0]["message"]["content"]
                # Clean potential markdown wrapping
                content = content.strip()
                if content.startswith("```"):
                    content = re.sub(r'^```(?:json)?\s*', '', content)
                    content = re.sub(r'\s*```$', '', content)

                parsed = json.loads(content)
                parsed["JobId"] = job["JobId"]
                enriched.append(parsed)
                break

            except json.JSONDecodeError:
                print(f"  JSON parse error for job {job['JobId']}, retrying...")
                retries += 1
                time.sleep(1)
            except Exception as e:
                print(f"  Error for job {job['JobId']}: {e}")
                retries += 1
                time.sleep(2)

        if retries >= 3:
            enriched.append({
                "JobId": job["JobId"],
                "HardSkills": [], "SoftSkills": [], "Tools": [],
                "WorkType": "Unknown", "ExperienceYears": "Unknown",
                "KeyResponsibilities": []
            })

        if (i + 1) % 10 == 0:
            print(f"  {i + 1}/{len(jobs)} jobs enriched")
        time.sleep(0.3)

    print(f"  Enriched {len(enriched)} jobs.\n")
    return enriched


# ─── Step 4: Save Data ──────────────────────────────────────────────────────

def save_data(jobs, enriched):
    """Save raw jobs and enriched skills to CSV."""
    print("[4/5] Saving data...")

    # Save jobs CSV
    if jobs:
        keys = jobs[0].keys()
        with open(JOBS_CSV, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(jobs)
        print(f"  Saved {len(jobs)} jobs to {JOBS_CSV}")

    # Save skills CSV
    if enriched:
        with open(SKILLS_CSV, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=[
                "JobId", "HardSkills", "SoftSkills", "Tools",
                "WorkType", "ExperienceYears", "KeyResponsibilities"
            ])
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
        print(f"  Saved skills to {SKILLS_CSV}")
    print()


# ─── Step 5: Generate Visualization & Report ────────────────────────────────

def count_items(enriched, field):
    """Count frequency of items in a list field across all jobs."""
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
                # Normalize case
                key = item.title() if len(item) > 4 else item.upper()
                counts[key] = counts.get(key, 0) + 1
    # Sort by count descending
    return sorted(counts.items(), key=lambda x: -x[1])


def generate_html_report(jobs, enriched):
    """Generate interactive HTML report with charts."""
    print("[5/5] Generating HTML report...")

    hard_skills = count_items(enriched, "HardSkills")[:25]
    soft_skills = count_items(enriched, "SoftSkills")[:20]
    tools = count_items(enriched, "Tools")[:25]

    # Work type distribution
    work_types = {}
    for row in enriched:
        wt = row.get("WorkType", "Unknown")
        work_types[wt] = work_types.get(wt, 0) + 1

    # Seniority distribution
    seniority = {}
    for job in jobs:
        s = job.get("SeniorityLevel") or "Not Specified"
        seniority[s] = seniority.get(s, 0) + 1

    # Experience years distribution
    exp_years = {}
    for row in enriched:
        ey = row.get("ExperienceYears", "Unknown")
        exp_years[ey] = exp_years.get(ey, 0) + 1
    exp_sorted = sorted(exp_years.items(), key=lambda x: -x[1])

    # Location distribution (top 15)
    locations = {}
    for job in jobs:
        loc = job.get("Location")
        if loc:
            # Simplify to city/state
            parts = [p.strip() for p in loc.split(",")]
            loc_key = parts[0] if len(parts) == 1 else f"{parts[0]}, {parts[1]}" if len(parts) >= 2 else loc
            locations[loc_key] = locations.get(loc_key, 0) + 1
    loc_sorted = sorted(locations.items(), key=lambda x: -x[1])[:15]

    # Company distribution (top 15)
    companies = {}
    for job in jobs:
        c = job.get("CompanyName")
        if c:
            companies[c] = companies.get(c, 0) + 1
    comp_sorted = sorted(companies.items(), key=lambda x: -x[1])[:15]

    def make_bar_data(items, color):
        labels = [x[0] for x in items]
        values = [x[1] for x in items]
        return json.dumps(labels), json.dumps(values), color

    hs_labels, hs_values, _ = make_bar_data(hard_skills, "#4e79a7")
    ss_labels, ss_values, _ = make_bar_data(soft_skills, "#59a14f")
    t_labels, t_values, _ = make_bar_data(tools, "#e15759")
    loc_labels, loc_values, _ = make_bar_data(loc_sorted, "#f28e2b")
    comp_labels, comp_values, _ = make_bar_data(comp_sorted, "#76b7b2")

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

<div class="footer">
  Generated by LinkedIn AIPM Job Analyzer | Data sourced from LinkedIn public job postings
</div>

<script>
const barOpts = (horizontal=false) => ({{
  indexAxis: horizontal ? 'y' : 'x',
  responsive: true,
  maintainAspectRatio: false,
  plugins: {{ legend: {{ display: false }} }},
  scales: {{
    x: {{ ticks: {{ maxRotation: horizontal ? 0 : 45, font: {{ size: 11 }} }}, grid: {{ display: horizontal }} }},
    y: {{ ticks: {{ font: {{ size: 11 }} }}, grid: {{ display: !horizontal }} }}
  }}
}});

const pieOpts = {{
  responsive: true,
  maintainAspectRatio: false,
  plugins: {{ legend: {{ position: 'right', labels: {{ font: {{ size: 12 }} }} }} }}
}};

function makeBar(id, labels, data, color, horizontal=true) {{
  new Chart(document.getElementById(id), {{
    type: 'bar',
    data: {{ labels: labels, datasets: [{{ data: data, backgroundColor: color + 'cc', borderColor: color, borderWidth: 1, borderRadius: 4 }}] }},
    options: barOpts(horizontal)
  }});
}}

function makePie(id, labels, data, colors) {{
  new Chart(document.getElementById(id), {{
    type: 'doughnut',
    data: {{ labels: labels, datasets: [{{ data: data, backgroundColor: colors }}] }},
    options: pieOpts
  }});
}}

const pieColors = ['#4e79a7', '#f28e2b', '#e15759', '#76b7b2', '#59a14f', '#edc949', '#af7aa1', '#ff9da7', '#9c755f', '#bab0ab'];

makeBar('hardSkillsChart', {hs_labels}, {hs_values}, '#4e79a7');
makeBar('softSkillsChart', {ss_labels}, {ss_values}, '#59a14f');
makeBar('toolsChart', {t_labels}, {t_values}, '#e15759');
makeBar('locationChart', {loc_labels}, {loc_values}, '#f28e2b');
makeBar('companyChart', {comp_labels}, {comp_values}, '#76b7b2');
makePie('workTypeChart', {wt_labels}, {wt_values}, pieColors);
makePie('seniorityChart', {sen_labels}, {sen_values}, pieColors);
</script>
</body>
</html>"""

    with open(HTML_REPORT, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"  HTML report saved to {HTML_REPORT}")


def generate_markdown_report(jobs, enriched):
    """Generate Markdown market summary for resume optimization."""
    hard_skills = count_items(enriched, "HardSkills")
    soft_skills = count_items(enriched, "SoftSkills")
    tools = count_items(enriched, "Tools")

    total = len(enriched)

    def fmt_table(items, top_n=20):
        lines = []
        lines.append("| Rank | Skill / Tool | Mentions | % of Jobs |")
        lines.append("|------|-------------|----------|-----------|")
        for i, (name, count) in enumerate(items[:top_n], 1):
            pct = round(count / total * 100, 1) if total > 0 else 0
            lines.append(f"| {i} | {name} | {count} | {pct}% |")
        return "\n".join(lines)

    # Work type stats
    work_types = {}
    for row in enriched:
        wt = row.get("WorkType", "Unknown")
        work_types[wt] = work_types.get(wt, 0) + 1

    # Experience stats
    exp_years = {}
    for row in enriched:
        ey = row.get("ExperienceYears", "Unknown")
        exp_years[ey] = exp_years.get(ey, 0) + 1
    exp_sorted = sorted(exp_years.items(), key=lambda x: -x[1])

    md = f"""# AI Product Manager (AIPM) - US Job Market Summary

> Generated on {datetime.now().strftime('%Y-%m-%d')} | Based on {total} LinkedIn job postings in the United States

---

## Key Takeaways

Based on analysis of {total} recent AIPM job postings on LinkedIn (US market):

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

Based on the data above, an AIPM resume should:

### Must-Have Keywords (appear in >30% of JDs)
"""
    must_have_hard = [s for s in hard_skills if s[1] / total >= 0.3]
    must_have_soft = [s for s in soft_skills if s[1] / total >= 0.3]
    must_have_tools = [s for s in tools if s[1] / total >= 0.3]

    if must_have_hard:
        md += "\n**Hard Skills:**\n"
        for name, count in must_have_hard:
            md += f"- {name} ({round(count/total*100)}%)\n"

    if must_have_soft:
        md += "\n**Soft Skills:**\n"
        for name, count in must_have_soft:
            md += f"- {name} ({round(count/total*100)}%)\n"

    if must_have_tools:
        md += "\n**Tools & Tech:**\n"
        for name, count in must_have_tools:
            md += f"- {name} ({round(count/total*100)}%)\n"

    md += """
### Nice-to-Have Keywords (appear in 15-30% of JDs)
"""
    nice_hard = [s for s in hard_skills if 0.15 <= s[1] / total < 0.3]
    nice_soft = [s for s in soft_skills if 0.15 <= s[1] / total < 0.3]
    nice_tools = [s for s in tools if 0.15 <= s[1] / total < 0.3]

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
### Action Verbs to Use in Bullet Points
- Led, Defined, Launched, Drove, Architected, Scaled, Partnered, Evangelized
- Prioritized, Shipped, Optimized, Designed, Analyzed, Influenced, Mentored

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
    print(f"  Markdown report saved to {MD_REPORT}")


# ─── Main ────────────────────────────────────────────────────────────────────

def main():
    print("=" * 60)
    print("  LinkedIn AIPM Job Scraper & Analyzer")
    print("=" * 60)
    print()

    # Step 1: Get job IDs
    job_ids = fetch_job_ids()
    if not job_ids:
        print("No job IDs found. Exiting.")
        return

    # Step 2: Fetch details
    jobs = fetch_job_details(job_ids)
    if not jobs:
        print("No job details fetched. Exiting.")
        return

    # Step 3: Extract skills
    enriched = extract_skills_openai(jobs)

    # Step 4: Save data
    save_data(jobs, enriched)

    # Step 5: Generate reports
    generate_html_report(jobs, enriched)
    generate_markdown_report(jobs, enriched)

    print()
    print("=" * 60)
    print("  DONE!")
    print(f"  - Jobs CSV:       {JOBS_CSV}")
    print(f"  - Skills CSV:     {SKILLS_CSV}")
    print(f"  - HTML Report:    {HTML_REPORT}")
    print(f"  - Market Summary: {MD_REPORT}")
    print("=" * 60)


if __name__ == "__main__":
    main()
