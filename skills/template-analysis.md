# Skill 2: Template Analysis

> "Reverse-engineer what a winning resume looks like."

## When to Use
- Have a reference CV / template to follow
- Need to understand the structural pattern before writing

## Trigger Phrases
- "analyze resume template", "parse CV template", "what's the resume format"

## Inputs
| Input | Example |
|-------|---------|
| Reference resume template | .docx file |
| Market keywords (from Skill 1) | Must-Have / Nice-to-Have lists |

## Steps

### 1. Parse Template Structure
- Extract all text with paragraph styles using python-docx
- Map the section ordering:
  - Name → Contact → Summary → Education → Experience → Skills (or variations)
- Note which sections come first (indicates priority)

### 2. Identify Writing Patterns
- **Section format**: Achievements vs. Responsibilities split? Or combined bullets?
- **Action verbs**: What verbs start each bullet? (Led, Shipped, Drove, Built, etc.)
- **Quantification**: Does every bullet have a number? What types? (%, users, time, revenue)
- **Bullet count**: How many bullets per experience?
- **Experience count**: How many total experiences shown?
- **Summary style**: Length, tone, what's included

### 3. Document Layout Rules
- Font family and sizes (name, headers, body, contact)
- Margins (top, bottom, left, right)
- Line spacing and paragraph spacing
- Visual hierarchy (header styling, dividers, bold usage)
- Contact info format (single line with separators?)
- Page count target (usually 1 page)

### 4. Cross-Reference with Market Data
- Does the template naturally embed high-frequency keywords?
- Does the structure support ATS (Applicant Tracking System) parsing?
- Are the right sections prioritized for the target role?

## Output
- Structural blueprint documenting:
  - Section order
  - Bullet format (Achievements/Responsibilities split)
  - Writing style (verb types, quantification pattern)
  - Layout specs (font, margins, spacing)

## Handoff to Skill 3
- Blueprint defines the target format for final resume
- Writing patterns guide how to frame candidate's experiences
- Layout specs feed into Skill 4's export step
