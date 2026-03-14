# Business PDF Generator

Generate professional, branded PDF reports and proposals from Markdown or structured JSON data.

## Quick Start

```bash
# activate the virtual environment
source venv/bin/activate

# convert a Markdown file to PDF
python md2pdf.py data/sample_report.md --open
```

The PDF appears in `output/` and opens in Preview.

## Prerequisites

| Tool | Install |
|------|---------|
| MacTeX | `brew install --cask mactex` |
| Pandoc | `brew install pandoc` |
| Python 3.10+ | `brew install python` |

After installing MacTeX, restart your terminal or run:

```bash
eval "$(/usr/libexec/path_helper)"
```

Then set up the Python environment:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

---

## Markdown to PDF

Write your document in Markdown. Add a YAML front matter block at the top for metadata, then write the body using standard Markdown.

### Minimal example

Create a file called `my_report.md`:

```markdown
---
title: "Quarterly Business Review"
author: "Your Name"
date: "March 2026"
---

# Summary

Revenue grew **18%** year-over-year driven by enterprise expansion.

# Key Metrics

| Metric          | Q4 2025 | Q1 2026 |
|-----------------|---------|---------|
| Revenue         | $3.5M   | $4.2M   |
| Gross Margin    | 58%     | 70%     |
```

Generate the PDF:

```bash
source venv/bin/activate
python md2pdf.py my_report.md
```

Output: `output/my_report.pdf`

### Front matter options

The YAML block between `---` fences controls the cover page and document settings. All fields are optional except `title`.

```yaml
---
# Cover page
title: "Document Title"              # required
subtitle: "Optional subtitle line"
author: "Your Name"
author-title: "Your Job Title"
company: "Your Company Name"
email: "you@company.com"
phone: "(555) 123-4567"
date: "March 14, 2026"
logo: "logo.png"                     # place the file in assets/

# Recipient (adds "Prepared for" block on cover)
recipient: "Client Name"

# Document options
toc: true                            # table of contents
numbersections: true                 # numbered section headers
confidential: true                   # "Confidential" in footer

# Advanced
toc-depth: 3                         # TOC depth (default 3)
papersize: letter                    # "letter" or "a4" (default a4)
---
```

### Command-line options

```
python md2pdf.py <input.md> [options]

Options:
  -o, --output PATH     Output PDF path (default: output/<filename>.pdf)
  --open                Open the PDF in Preview after generating
  --toc                 Add table of contents (also settable in front matter)
  --numbered            Number sections (also settable in front matter)
  -V KEY=VALUE          Set or override a template variable
```

Examples:

```bash
# basic conversion
python md2pdf.py report.md

# custom output location
python md2pdf.py report.md -o ~/Desktop/report.pdf

# generate, then open immediately
python md2pdf.py report.md --open

# override company name from the command line
python md2pdf.py report.md -V company="NewCo Inc."

# add TOC and numbering without editing the file
python md2pdf.py report.md --toc --numbered
```

### Supported Markdown features

Everything you'd expect from standard Markdown works:

- **Headers** (`#`, `##`, `###`) — rendered with branded colors and accent rules
- **Bold** and *italic*
- Tables — rendered with professional horizontal rules
- Bullet lists and numbered lists
- [Links](https://example.com) — styled in accent color
- Images — `![caption](image.png)`
- Code blocks — with syntax highlighting and an accent-colored left border
- Block quotes
- Horizontal rules (`---`) — for visual breaks
- Page breaks — insert `\newpage` on its own line

### Adding a company logo

1. Place your logo image (PNG or PDF) in the `assets/` folder
2. Set `logo: "logo.png"` in the front matter (filename only, no path needed)

The logo appears centered on the cover page. If no logo is set but `company` is provided, the company name is displayed in large text instead.

### Sample report

A full sample is included at `data/sample_report.md`. Generate it to see how everything looks:

```bash
python md2pdf.py data/sample_report.md --open
```

---

## Structured Proposals (JSON to PDF)

For templated proposals with pricing tables, deliverables, and signature blocks, use the JSON workflow.

```bash
source venv/bin/activate

# generate with built-in sample data
python generate_pdf.py

# generate from your own JSON
python generate_pdf.py data/sample_proposal.json
```

### JSON data structure

See `data/sample_proposal.json` for a complete example. The key fields:

```
company_name         Your company name
logo_path            Logo filename in assets/ (or empty string)
author_name          Your name
author_title         Your job title
author_email         Contact email
author_phone         Contact phone

client_name          Recipient's name
client_company       Recipient's company

proposal_title       Document title
date                 Document date

executive_summary    Opening paragraph
project_background   Context paragraph
objectives           List of objective strings

phases               List of phase objects, each with:
  name               Phase name
  description        Phase description
  deliverables       List of deliverable strings
  timeline_summary   Short summary for the timeline table
  duration           Duration string (e.g., "3 weeks")

total_duration       Total project duration
pricing              List of {description, cost} objects
total_cost           Total cost string
payment_terms        Payment terms paragraph

terms_and_conditions List of term strings
about_us             About your company paragraph
output_filename      PDF filename (without extension)
```

---

## Project Structure

```
├── md2pdf.py              # Markdown → PDF converter
├── generate_pdf.py        # JSON → PDF proposal generator
├── requirements.txt       # Python dependencies
├── templates/
│   ├── report.latex       # Pandoc template (Markdown workflow)
│   └── proposal.tex       # Jinja2 template (JSON workflow)
├── data/
│   ├── sample_report.md   # Sample Markdown report
│   └── sample_proposal.json  # Sample proposal data
├── assets/                # Logos and images
├── output/                # Generated PDFs
└── venv/                  # Python virtual environment
```

## Customizing the Branding

Both templates share the same color scheme, defined at the top of each template file:

| Color | Hex | Used for |
|-------|-----|----------|
| primary | `#1B3A5C` | Section headers, title text, links |
| accent | `#2E86C1` | Accent rules, code borders, URLs |
| darktext | `#2C3E50` | Body text emphasis |
| midgray | `#7F8C8D` | Headers, footers, fine print |

To change colors, edit the `\definecolor` lines in:
- `templates/report.latex` (Markdown workflow)
- `templates/proposal.tex` (JSON workflow)
