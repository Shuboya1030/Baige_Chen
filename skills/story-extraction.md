# Skill 3: Story Extraction

> "Turn raw conversations into structured career narratives."

## When to Use
- Have audio recordings or transcripts of candidate interviews
- Need to extract resume-worthy content from unstructured conversations

## Trigger Phrases
- "transcribe interview", "extract resume content", "what did they work on", "parse interview notes"

## Inputs
| Input | Example |
|-------|---------|
| Audio recordings | .m4a, .mp3, .wav files |
| Candidate first-draft CV | .docx (optional but recommended) |
| Market keywords (from Skill 1) | Must-Have / Nice-to-Have lists |
| Template blueprint (from Skill 2) | Section structure + writing patterns |

## Steps

### 1. Transcribe Audio
- **Tool**: OpenAI Whisper
- **Command**: `whisper audio.m4a --language zh --model medium --output_format txt`
- **Windows fix**: Set `PYTHONIOENCODING=utf-8` to avoid encoding errors
- **Performance**: CPU runs at ~3-5x real-time; run multiple files in parallel
- **Dependencies**: ffmpeg must be installed and on PATH

### 2. Extract Structured Info from Transcripts
For each project/experience mentioned, capture:

| Field | What to Look For |
|-------|-----------------|
| Project name | Any named product, app, tool, or initiative |
| Timeline | When it happened (dates, duration) |
| Role | Their specific title or function |
| Team size | Solo? Team of 4? Cross-functional? |
| What they built | Product, feature, system, analysis |
| Tools used | Languages, frameworks, platforms, APIs |
| Outcomes | Users served, % improvement, revenue, awards |
| Collaboration | Who they worked with (engineering, design, stakeholders) |

### 3. Read First-Draft CV
- Extract additional details not mentioned in conversation
- Note existing metrics and claims (verify against transcript)
- Flag any inconsistencies between transcript and CV

### 4. Build Project Inventory

| Project | Role | Team | Tools | Key Outcomes | Missing Data |
|---------|------|------|-------|-------------|--------------|
| ... | ... | ... | ... | ... | ... |

### 5. Run Gap Analysis
Compare project inventory against market requirements:
- **Strong matches**: Already demonstrated, just needs proper framing
- **Weak matches**: Demonstrated but not emphasized — needs keyword injection
- **Missing**: Not in candidate's experience — skip or find adjacent framing
- **Missing numbers**: Create `[X]` placeholder list for candidate to fill

## Output
- Transcribed text files (.txt)
- Project inventory table
- Gap analysis report
- Placeholder list (questions to ask candidate)

## Handoff to Skill 4
- Project inventory → raw content for each resume section
- Gap analysis → which keywords to embed and emphasize
- Placeholder list → review checkpoints during iterative writing
