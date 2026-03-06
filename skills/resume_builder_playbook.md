# Resume Builder Playbook

A repeatable 4-skill pipeline for building data-driven, market-aligned resumes.

---

## Inputs Required

| Input | Format | Required? |
|-------|--------|-----------|
| Target role keywords | Text (e.g., "AI Product Manager") | Yes |
| Target country/region | Text (e.g., "United States") | Yes |
| Reference resume template | .docx | Yes |
| Candidate interview recordings | Audio (.m4a, .mp3, .wav) | Yes (or text transcript) |
| Candidate first-draft CV | .docx or .md | Recommended |
| Target job count to scrape | Number (default: 100) | Optional |

---

## Skill 1: Market Intelligence

> Goal: Know what the market wants before you write a single word.

### Steps

1. **Scrape job postings**
   - Use LinkedIn Guest API (`/jobs-guest/jobs/api/seeMoreJobPostings/search`)
   - Parameters: `keywords`, `location`, `sortBy=DD` (most recent)
   - Fetch ~100 job IDs, then fetch full JD for each

2. **Extract structured skills with LLM**
   - Send each JD to GPT-4o-mini with extraction prompt
   - Output per job: HardSkills[], SoftSkills[], Tools[], WorkType, ExperienceYears

3. **Aggregate and rank**
   - Count frequency of each skill/tool across all jobs
   - Categorize into: Must-Have (>30%), Nice-to-Have (15-30%), Differentiator (<15%)

4. **Generate reports**
   - HTML dashboard with bar charts (skills, tools, locations, companies)
   - Markdown summary with ranked tables + resume optimization recommendations

### Output → `market_summary.md` + `report.html`

### Handoff to Skill 2
- Must-Have keywords list → used to evaluate template alignment
- Nice-to-Have keywords list → used for gap analysis in Skill 3

---

## Skill 2: Template Analysis

> Goal: Reverse-engineer what a winning resume looks like.

### Steps

1. **Parse template structure**
   - Extract all sections and their ordering (Summary, Education, Experience, Skills)
   - Note which sections come first (priority)

2. **Identify writing patterns**
   - Achievements vs. Responsibilities split? Or combined?
   - Action verb style (Led, Shipped, Drove, etc.)
   - Quantification pattern (every bullet has a number?)
   - How many bullets per experience?
   - How many experiences total?

3. **Document layout rules**
   - Font, size, margins, spacing
   - Visual hierarchy (headers, dividers, bold usage)
   - How contact info is formatted
   - Summary length and tone

4. **Cross-reference with market data (from Skill 1)**
   - Does the template naturally embed high-frequency keywords?
   - Does the structure support ATS parsing?

### Output → Structural blueprint (section order, bullet format, layout specs)

### Handoff to Skill 3
- Blueprint defines the target format for final resume
- Writing patterns guide how to frame candidate's experiences

---

## Skill 3: Story Extraction

> Goal: Turn raw conversations into structured career narratives.

### Steps

1. **Transcribe audio**
   - Tool: OpenAI Whisper (`--model medium --language zh/en`)
   - Fix encoding issues (PYTHONIOENCODING=utf-8 on Windows)
   - Run multiple files in parallel if independent

2. **Extract structured info from transcripts**
   - For each project/experience, capture:
     - Project name and timeline
     - Role and team size
     - What they built / did
     - Tools and technologies used
     - Quantifiable outcomes (users, %, time saved)
     - Collaboration details (cross-functional? solo?)

3. **Read first-draft CV** (if available)
   - Extract any additional details not mentioned in conversation
   - Note existing metrics and claims

4. **Build project inventory table**

   | Project | Role | Team | Tools | Key Outcomes | Gaps |
   |---------|------|------|-------|-------------|------|
   | ... | ... | ... | ... | ... | ... |

5. **Run gap analysis**
   - Compare project inventory against Must-Have keywords (from Skill 1)
   - Identify:
     - Strong matches (already demonstrated)
     - Weak matches (demonstrated but not emphasized)
     - Missing (not in candidate's experience — skip or reframe)
   - Flag missing numbers → create placeholder list for candidate to fill

### Output → Project inventory + gap analysis + placeholder list

### Handoff to Skill 4
- Project inventory → raw content for each section
- Gap analysis → which keywords to embed and emphasize
- Placeholder list → questions to ask during iterative review

---

## Skill 4: Resume Generation

> Goal: Assemble, frame, and format for maximum impact.

### Steps

1. **Prioritize experiences**
   - Rank by relevance to target role (most relevant first)
   - Decide how many to include (typically 4-5 for 1 page)
   - Allocate space: top experiences get more bullets, bottom ones get compressed

2. **Write section by section (iterative)**
   - Order: Experiences (one at a time) → Skills → Education → Summary (last)
   - For each experience:
     - Reframe in target-role language (e.g., PM lifecycle: requirements → roadmap → build → launch → measure)
     - Start every bullet with strong action verb
     - Embed Must-Have keywords naturally (bold them)
     - Include quantified outcomes where available
     - Use [X] placeholders for unknown numbers
   - After each section: **pause for review** before moving on
   - Summary is written last because it distills all experiences above

3. **Review checklist before export**
   - [ ] Every experience has Achievements + Responsibilities
   - [ ] Must-Have keywords from market data appear in resume
   - [ ] Numbers/metrics in most bullets
   - [ ] No fabricated data (placeholders used instead)
   - [ ] Strong action verbs (Led, Launched, Shipped, Drove, Defined, Built)
   - [ ] Consistent formatting across all sections
   - [ ] Reads well for both ATS (keywords) and humans (narrative)

4. **Export to Word**
   - Use python-docx for precise formatting control
   - Target: 1 page (narrow margins, 9-10pt font, tight spacing)
   - Bold market-aligned keywords within bullets
   - Visual hierarchy: section headers in accent color, dividers between sections
   - If over 1 page: compress bottom experiences first
   - If under 1 page: expand top experiences with more detail

### Output → `[Name]_Resume_[Role].docx` + `resume_final.md`

---

## Quick Reference: The Pipeline

```
┌─────────────────────┐
│  Skill 1: Market    │  Scrape jobs → Extract skills → Rank keywords
│  Intelligence       │  Output: keyword priority list + dashboard
└────────┬────────────┘
         │ must-have / nice-to-have keywords
         ▼
┌─────────────────────┐
│  Skill 2: Template  │  Parse structure → Identify patterns → Layout rules
│  Analysis           │  Output: structural blueprint
└────────┬────────────┘
         │ target format + writing style
         ▼
┌─────────────────────┐
│  Skill 3: Story     │  Transcribe → Extract info → Gap analysis
│  Extraction         │  Output: project inventory + gaps + placeholders
└────────┬────────────┘
         │ content + what to emphasize
         ▼
┌─────────────────────┐
│  Skill 4: Resume    │  Prioritize → Write iteratively → Export
│  Generation         │  Output: final 1-page resume (.docx + .md)
└─────────────────────┘
```

---

## Tools Used

| Tool | Purpose |
|------|---------|
| LinkedIn Guest API | Scrape job postings (no auth needed) |
| OpenAI GPT-4o-mini | Extract structured skills from JDs |
| OpenAI Whisper | Audio → text transcription |
| python-docx | Programmatic Word document generation |
| BeautifulSoup | HTML parsing for LinkedIn scraping |
| Chart.js | Interactive HTML visualizations |
| ffmpeg | Audio format processing |

---

## Reuse Instructions

To run this pipeline for a new candidate:

1. Create a new directory: `repos/[Candidate_Name]/`
2. Place inputs: template CV, candidate CV draft, audio recordings
3. Run `scrape_aipm_jobs.py` (update keywords/location as needed)
4. Run `enrich_aipm_jobs.py` (needs OPENAI_API_KEY env var)
5. Run Whisper on audio files
6. Follow Skill 2-4 manually with Claude, referencing this playbook
7. Run `export_resume.py` (customize content in the script)
