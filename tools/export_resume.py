"""Export resume_final.md to a compact 1-page Word document."""

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
import re

doc = Document()

# ─── Page margins (narrow) ───
for section in doc.sections:
    section.top_margin = Inches(0.4)
    section.bottom_margin = Inches(0.4)
    section.left_margin = Inches(0.5)
    section.right_margin = Inches(0.5)

style = doc.styles['Normal']
style.font.name = 'Calibri'
style.font.size = Pt(9.5)
style.paragraph_format.space_before = Pt(0)
style.paragraph_format.space_after = Pt(1)
style.paragraph_format.line_spacing = 1.0

DARK = RGBColor(0x1a, 0x1a, 0x2e)
BLUE = RGBColor(0x0a, 0x66, 0xc2)

def add_text(paragraph, text, bold=False, size=None, color=None, font_name=None):
    run = paragraph.add_run(text)
    run.bold = bold
    if size: run.font.size = Pt(size)
    if color: run.font.color.rgb = color
    if font_name: run.font.name = font_name
    return run

def add_divider(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    # Add a bottom border
    pPr = p._p.get_or_add_pPr()
    pBdr = pPr.makeelement(qn('w:pBdr'), {})
    bottom = pBdr.makeelement(qn('w:bottom'), {
        qn('w:val'): 'single', qn('w:sz'): '4', qn('w:space'): '1', qn('w:color'): '999999'
    })
    pBdr.append(bottom)
    pPr.append(pBdr)

def add_bullet(doc, text, indent=0.25):
    """Add a bullet point, with **bold** markdown parsed."""
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(indent)
    p.paragraph_format.first_line_indent = Inches(-0.15)
    p.paragraph_format.space_before = Pt(0.5)
    p.paragraph_format.space_after = Pt(0.5)
    p.paragraph_format.line_spacing = 1.0

    # Add bullet character
    add_text(p, "• ", size=9, color=DARK)

    # Parse **bold** segments
    parts = re.split(r'(\*\*.*?\*\*)', text)
    for part in parts:
        if part.startswith('**') and part.endswith('**'):
            add_text(p, part[2:-2], bold=True, size=9, color=DARK)
        else:
            add_text(p, part, size=9, color=DARK)

# ─── NAME ───
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(2)
add_text(p, "BAIGE CHEN", bold=True, size=16, color=DARK)

# ─── CONTACT ───
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(2)
add_text(p, "baigechen@hotmail.com | 908-205-2775 | Redmond, WA | linkedin.com/in/baige-chen", size=9, color=RGBColor(0x55, 0x55, 0x55))

# ─── SUMMARY ───
add_divider(doc)
p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(2)
p.paragraph_format.line_spacing = 1.05

summary_parts = [
    ("AI Product Manager with experience spanning ", False),
    ("product strategy", True),
    (", ", False),
    ("data analysis", True),
    (", and ", False),
    ("cross-functional leadership", True),
    (" across biotech, fintech, e-commerce, and consumer goods. Built and shipped AI-powered products end-to-end \u2014 from an ", False),
    ("agentic strategic analysis platform", True),
    (" serving 200+ users to an ", False),
    ("AI recommendation engine", True),
    (" ranked 1st out of 100 at a university AI Fair. Proven ability to define ", False),
    ("product roadmaps", True),
    (", drive ", False),
    ("stakeholder alignment", True),
    (", and deliver ", False),
    ("data-driven", True),
    (" solutions that reduce operational costs and accelerate time-to-market.", False),
]
for text, bold in summary_parts:
    add_text(p, text, bold=bold, size=9, color=DARK)

# ─── EDUCATION ───
add_divider(doc)
p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(3)
add_text(p, "EDUCATION", bold=True, size=11, color=BLUE)

p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(0.5)
add_text(p, "University of Washington, Foster School of Business", bold=True, size=9.5, color=DARK)
add_text(p, "  —  Seattle, WA", size=9, color=RGBColor(0x55, 0x55, 0x55))
p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(2)
p.paragraph_format.left_indent = Inches(0.15)
add_text(p, "M.S. in Information Systems (AI focused) | Expected Graduation: June 2026", size=9, color=DARK)

p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(0.5)
add_text(p, "Emory University, Emory College of Arts and Science", bold=True, size=9.5, color=DARK)
add_text(p, "  —  Atlanta, GA", size=9, color=RGBColor(0x55, 0x55, 0x55))
p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(2)
p.paragraph_format.left_indent = Inches(0.15)
add_text(p, "B.A. in Economics, Financial Economics Specialization | Aug 2019 – May 2023 | Minor in Mathematics | GPA: 3.90", size=9, color=DARK)

# ─── WORK EXPERIENCE ───
add_divider(doc)
p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(3)
add_text(p, "EXPERIENCE", bold=True, size=11, color=BLUE)

experiences = [
    {
        "title": "Product Management Intern",
        "company": "Danaher Corporation, Shanghai",
        "dates": "Dec 2025",
        "achievements": [
            "Launched an **agentic strategic analysis platform** that automated the aggregation of [X] fragmented news sources (regulatory, clinical trials, earnings, M&A) into a single prioritized briefing stream, reducing analyst report time from [X] hours to [Y] minutes.",
            "Delivered the product end-to-end as sole PM — from **stakeholder** needs discovery and **persona** definition to production deployment — serving **200+ users** across strategy, partners, and investors.",
        ],
        "responsibilities": [
            "Defined target personas, key decision moments (go/no-go, risk flags, watchlist changes), and **success metrics** aligned with stakeholder workflows in the biotech investment space.",
            "Designed the **data ingestion pipeline** architecture using **API-based sources** with a metadata schema (credibility scores, topic tags, event type, timestamp, language) and citation/provenance tracking for auditability.",
            "Implemented **human-in-the-loop summarization** with relevance ranking and analyst feedback loops, balancing automation speed with trust and accuracy requirements.",
            "Built the end-to-end automation workflow in **n8n** from source ingestion to end-user delivery, incorporating **ChatGPT** for content organization and **MCP** integrations for structured data access.",
        ]
    },
    {
        "title": "Founder & Product Lead",
        "company": "SipSense (AI-Powered Coffee Recommendation Platform)",
        "dates": "Jan 2026 – Present",
        "achievements": [
            "Led a **cross-functional team of 4** to ship a full-stack AI MVP converting coffee taste preferences into flavor profiles, delivering personalized blend recommendations with **Amazon purchase links** and local roaster discovery — acquired **[X] user signups**.",
            "Ranked **1st out of 100** exhibitions at the university AI Fair for product innovation and UX design.",
        ],
        "responsibilities": [
            "Designed an intuitive tap/select-only preference capture UX (minimal free-text input) and defined taste dimension scoring logic to reliably map user inputs to taste profiles to top 3–5 blend matches.",
            "Integrated **LLM prompt engineering** to interpret subjective flavor language (e.g., \"chocolatey,\" \"nutty\") into structured taste signals, leveraging language models for domains lacking quantitative benchmarks.",
            "Shipped a ZIP-code + radius roaster discovery feature using **Google Maps API**, resolving server-side API key restriction issues and documenting a repeatable integration playbook.",
            "Defined a **two-sided marketplace** workflow connecting coffee drinkers with local roasters through custom roast requests and roast pooling, with **row-level security (RLS)** boundaries to support safe data scaling.",
            "Generated all visual assets and **UI/UX design** iterations using **Gemini**, accelerating the design cycle without external design resources.",
        ]
    },
    {
        "title": "Product Manager",
        "company": "TransGlobal Holding Company, Cupertino, CA",
        "dates": "May 2023 – May 2024",
        "achievements": [
            "Transformed static portfolio reporting into an interactive analytics product, **reducing reporting effort by 60%** and **increasing analytics usage by 25%**.",
            "Enabled **300+ financial agents** with data-driven decision-support tools, strengthening client trust and supporting downstream sales growth.",
        ],
        "responsibilities": [
            "Gathered requirements through interviews and workflow analysis; defined **product roadmap** for interactive dashboards with market benchmarks and scenario modeling.",
            "Drove **product adoption cross-functionally** with external product teams, agents, and advisors, incorporating **user feedback** into iterative improvements.",
        ]
    },
    {
        "title": "Team Lead",
        "company": "[Hackathon Name] — Championship Winner, Atlanta, GA",
        "dates": "Nov 2022",
        "achievements": [
            "Led a **team of 4** to win **1st place** across Georgia Tech, GSU, and Emory; defined MVP for a real-time EMS dispatch coordination product with live tracking, ETA, and status timeline.",
        ],
        "responsibilities": [
            "Made **product tradeoffs** (low-lift GPS deployment over deep system integration); validated feasibility with **Python** visualizations; communicated vision to judges through problem framing and demo storytelling.",
        ]
    },
    {
        "title": "Product Manager Intern",
        "company": "Dalian Tianshan Industrial Co., Dalian, China",
        "dates": "Summer 2022",
        "achievements": [
            "Launched a new B2C health supplement end-to-end on Taobao, **cutting time-to-market by 15%**; identified emerging young consumer segment through **Python** analysis on e-commerce data.",
        ],
        "responsibilities": [
            "Owned full **product lifecycle** (sampling → regulatory → packaging → GTM); coordinated across R&D, manufacturing, supply chain, and marketing; built **Tableau** dashboards for launch readiness.",
        ]
    },
]

for exp in experiences:
    # Title line
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(1)
    add_text(p, exp["title"], bold=True, size=9.5, color=DARK)
    add_text(p, f", {exp['company']}", size=9.5, color=DARK)
    # Right-aligned date via tab
    add_text(p, f"  |  {exp['dates']}", size=9, color=RGBColor(0x55, 0x55, 0x55))

    for bullet in exp["achievements"]:
        add_bullet(doc, bullet)
    for bullet in exp["responsibilities"]:
        add_bullet(doc, bullet)

output = "C:/Users/shuyazong/repos/Baige_Chen/Baige_Chen_Resume_AIPM.docx"
doc.save(output)
print(f"Saved to {output}")
