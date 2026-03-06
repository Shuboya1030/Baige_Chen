# Skill 4: Resume Generation

> "Assemble, frame, and format for maximum impact."

## When to Use
- All research and extraction is complete
- Ready to write and export the final resume

## Trigger Phrases
- "write resume", "generate CV", "build resume", "export resume to Word"

## Inputs
| Input | Source |
|-------|--------|
| Market keyword priorities | Skill 1 output |
| Structural blueprint | Skill 2 output |
| Project inventory + gap analysis | Skill 3 output |
| Placeholder list | Skill 3 output |

## Steps

### 1. Prioritize Experiences
- Rank by relevance to target role (most relevant = most space)
- Decide count: typically 4-5 for 1-page resume
- Space allocation:
  - Top 2-3 experiences: 2 achievements + 3-5 responsibilities each
  - Bottom 1-2 experiences: 1 achievement + 1-2 responsibilities each

### 2. Write Section by Section (Iterative)

**Order**: Experiences (one at a time) → Skills → Education → Summary (last)

**For each experience:**
- Reframe in target-role language (PM lifecycle):
  - Requirements gathering → Roadmap → Build → Launch → Measure → Iterate
- Start every bullet with a strong action verb:
  - Led, Launched, Shipped, Drove, Defined, Built, Designed, Integrated, Delivered, Owned
- Embed Must-Have keywords naturally and **bold** them
- Include quantified outcomes where available
- Use `[X]` placeholders for unknown numbers — never fabricate
- **Pause for review** after each section before moving on

**For Summary (written last):**
- 2-3 sentences distilling all experiences
- Hit the top 5-6 Must-Have keywords
- Include 1-2 headline metrics
- State the value proposition clearly

### 3. Review Checklist

- [ ] Every experience has Achievements + Responsibilities split
- [ ] Must-Have keywords from Skill 1 appear throughout resume
- [ ] Numbers/metrics in most bullets
- [ ] No fabricated data (placeholders used instead)
- [ ] Strong action verbs start every bullet
- [ ] Consistent formatting across all sections
- [ ] Reads well for both ATS (keywords) and humans (narrative)
- [ ] Title reframing makes sense (don't claim a title that's misleading)

### 4. Export to Word (.docx)

**Using python-docx for precise control:**

| Setting | Value |
|---------|-------|
| Margins | 0.4" top/bottom, 0.5" sides |
| Body font | Calibri 9-9.5pt |
| Name font | 16pt bold |
| Section headers | 11pt, accent color (e.g., LinkedIn blue #0a66c2) |
| Line spacing | 1.0 |
| Paragraph spacing | 0.5-2pt |
| Bullet style | "• " prefix with hanging indent |

**Fitting to 1 page:**
- If over: compress bottom experiences first, then reduce spacing
- If under: expand top experiences with more detail
- Never sacrifice readability for space

**Bold strategy:**
- Bold market-aligned keywords within bullet text
- Helps both ATS keyword matching and human visual scanning

## Output
- `resume_final.md` — full content in Markdown (editable)
- `[Name]_Resume_[Role].docx` — formatted 1-page Word document

## Tool
- `tools/export_resume.py` — customize the experiences dict and re-run for new candidates
