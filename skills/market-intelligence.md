# Skill 1: Market Intelligence

> "Know what the market wants before you write a single word."

## When to Use
- Starting a resume project for any target role
- Need data-backed keyword priorities instead of guessing

## Trigger Phrases
- "scrape jobs", "market research for resume", "job market analysis", "what skills are in demand"

## Inputs
| Input | Example |
|-------|---------|
| Target role keywords | "AI Product Manager" |
| Target location | "United States" |
| Job count | 100 (default) |
| OpenAI API key | env var `OPENAI_API_KEY` |

## Steps

### 1. Scrape Job Postings
- Use LinkedIn Guest API (no auth needed):
  - List endpoint: `https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?keywords=...&location=...&sortBy=DD&start=...`
  - Detail endpoint: `https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/{job_id}`
- Parse HTML with BeautifulSoup
- Handle rate limiting (HTTP 429) with exponential backoff
- Extract: JobTitle, CompanyName, Location, JobDescription, SeniorityLevel, EmploymentType

### 2. Extract Structured Skills with LLM
- Send each JD to GPT-4o-mini with structured extraction prompt
- Output per job:
  ```json
  {
    "HardSkills": [],
    "SoftSkills": [],
    "Tools": [],
    "WorkType": "Remote | Hybrid | In-Office | Unknown",
    "ExperienceYears": "5+",
    "KeyResponsibilities": []
  }
  ```

### 3. Aggregate and Rank
- Count frequency of each skill/tool across all jobs
- Categorize:
  - **Must-Have**: appears in >30% of JDs
  - **Nice-to-Have**: appears in 15–30% of JDs
  - **Differentiator**: appears in <15% of JDs

### 4. Generate Reports
- **HTML dashboard** (Chart.js): bar charts for skills, tools, locations, companies; pie charts for work type, seniority
- **Markdown summary**: ranked tables + resume optimization recommendations

## Outputs
- `aipm_jobs.csv` — raw job data
- `aipm_skills.csv` — extracted skills per job
- `aipm_report.html` — interactive dashboard
- `aipm_market_summary.md` — keyword priority list

## Tool
- `tools/scrape_aipm_jobs.py` — scraping
- `tools/enrich_aipm_jobs.py` — enrichment + report generation

## Handoff to Skill 2
- Must-Have keywords list → used to evaluate template alignment
- Nice-to-Have keywords list → used for gap analysis in Skill 3
