# AI Resume Builder Pipeline

A data-driven, 4-skill pipeline for building market-aligned resumes. Scrapes real job postings, analyzes market demand, extracts candidate stories from interviews, and generates polished 1-page resumes.

## Pipeline Overview

```
Market Intelligence → Template Analysis → Story Extraction → Resume Generation
(what they want)      (how it looks)      (what you have)    (bridge the gap)
```

## Folder Structure

```
├── skills/                          # Reusable skill definitions + playbook
│   ├── resume_builder_playbook.md   # End-to-end pipeline orchestration
│   ├── market-intelligence.md       # Skill 1: Scrape & analyze job market
│   ├── template-analysis.md         # Skill 2: Reverse-engineer CV templates
│   ├── story-extraction.md          # Skill 3: Transcribe & extract from interviews
│   └── resume-generation.md         # Skill 4: Write & export final resume
├── deliverables/
│   ├── MarketAnalysis/              # Job market data & reports
│   │   ├── aipm_report.html         # Interactive dashboard (Chart.js)
│   │   ├── aipm_market_summary.md   # Keyword rankings & recommendations
│   │   ├── aipm_jobs.csv            # 100 scraped AIPM job postings
│   │   └── aipm_skills.csv          # Extracted skills per job
│   └── Students/
│       └── Baige/                   # Individual student deliverables
│           ├── Baige_Chen_Resume_AIPM.docx
│           └── resume_final.md
├── tools/                           # Reusable Python scripts
│   ├── scrape_aipm_jobs.py          # LinkedIn job scraper
│   ├── enrich_aipm_jobs.py          # OpenAI skill extraction + report generation
│   └── export_resume.py             # Markdown → formatted Word export
└── raw/                             # Source materials (transcripts, draft CVs)
```

## Quick Start

### Prerequisites
- Python 3.10+
- ffmpeg (for audio transcription)

### Install Dependencies
```bash
pip install requests beautifulsoup4 openai openai-whisper python-docx
```

### 1. Scrape Job Market
```bash
# Update keywords/location in scrape_aipm_jobs.py, then:
OPENAI_API_KEY="sk-..." python tools/scrape_aipm_jobs.py
```

### 2. Enrich with AI (if scraping and enrichment are separate)
```bash
OPENAI_API_KEY="sk-..." python tools/enrich_aipm_jobs.py
```

### 3. Transcribe Interview Audio
```bash
whisper audio.m4a --language zh --model medium --output_format txt
```

### 4. Export Resume to Word
```bash
# Customize content in export_resume.py, then:
python tools/export_resume.py
```

## Tools & Technologies

| Tool | Purpose |
|------|---------|
| LinkedIn Guest API | Scrape public job postings (no auth) |
| OpenAI GPT-4o-mini | Extract structured skills from JDs |
| OpenAI Whisper | Audio → text transcription |
| python-docx | Programmatic Word document generation |
| BeautifulSoup | HTML parsing |
| Chart.js | Interactive HTML visualizations |
| ffmpeg | Audio format processing |

## Skills Documentation

See the `skills/` folder for detailed documentation on each skill, including inputs, steps, outputs, and handoff points. Start with `skills/resume_builder_playbook.md` for the full pipeline overview.

## License

MIT
