#!/usr/bin/env python3
"""
Business proposal / report PDF generator.

Usage:
    python generate_pdf.py                          # uses sample data
    python generate_pdf.py data/my_proposal.json    # uses your JSON data
    python generate_pdf.py --help
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

ROOT = Path(__file__).resolve().parent
TEMPLATE_DIR = ROOT / "templates"
OUTPUT_DIR = ROOT / "output"


def latex_escape(text: str) -> str:
    """Escape special LaTeX characters in plain text."""
    if not isinstance(text, str):
        return text
    replacements = [
        ("\\", r"\textbackslash{}"),
        ("&", r"\&"),
        ("%", r"\%"),
        ("$", r"\$"),
        ("#", r"\#"),
        ("_", r"\_"),
        ("{", r"\{"),
        ("}", r"\}"),
        ("~", r"\textasciitilde{}"),
        ("^", r"\textasciicircum{}"),
    ]
    for old, new in replacements:
        text = text.replace(old, new)
    return text


def build_jinja_env() -> Environment:
    """Create a Jinja2 environment with LaTeX-friendly delimiters."""
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATE_DIR)),
        block_start_string=r"\BLOCK{",
        block_end_string="}",
        variable_start_string=r"\VAR{",
        variable_end_string="}",
        comment_start_string=r"\#{",
        comment_end_string="}",
        line_statement_prefix="%%",
        line_comment_prefix="%#",
        trim_blocks=True,
        autoescape=False,
    )
    env.filters["e"] = latex_escape
    env.filters["latex_escape"] = latex_escape
    return env


def escape_data(obj):
    """Recursively escape all string values in a data structure."""
    if isinstance(obj, str):
        return latex_escape(obj)
    if isinstance(obj, dict):
        return {k: escape_data(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [escape_data(item) for item in obj]
    return obj


def compile_latex(tex_path: Path, output_dir: Path) -> Path:
    """Compile a .tex file to PDF using pdflatex (run twice for TOC)."""
    for run_number in (1, 2):
        result = subprocess.run(
            [
                "pdflatex",
                "-interaction=nonstopmode",
                "-output-directory", str(output_dir),
                str(tex_path),
            ],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0 and run_number == 2:
            print("── pdflatex stdout ──")
            print(result.stdout[-3000:] if len(result.stdout) > 3000 else result.stdout)
            print("── pdflatex stderr ──")
            print(result.stderr[-2000:] if len(result.stderr) > 2000 else result.stderr)
            raise RuntimeError("pdflatex compilation failed. See output above.")

    pdf_name = tex_path.stem + ".pdf"
    return output_dir / pdf_name


def generate(data: dict, template_name: str = "proposal.tex") -> Path:
    """Render a LaTeX template with the given data and compile to PDF."""
    env = build_jinja_env()
    template = env.get_template(template_name)

    safe_data = escape_data(data)
    rendered = template.render(**safe_data)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    filename = data.get("output_filename", "proposal")
    if not filename.endswith(".tex"):
        filename += ".tex"

    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        tex_path = tmpdir / filename

        # Copy assets (logo, etc.) into the temp build directory
        assets_dir = ROOT / "assets"
        if assets_dir.exists():
            for f in assets_dir.iterdir():
                shutil.copy2(f, tmpdir / f.name)

        tex_path.write_text(rendered, encoding="utf-8")
        pdf_path = compile_latex(tex_path, tmpdir)

        final_pdf = OUTPUT_DIR / pdf_path.name
        shutil.copy2(pdf_path, final_pdf)

    print(f"✓ PDF generated: {final_pdf}")
    return final_pdf


SAMPLE_DATA = {
    "output_filename": "sample_proposal",

    # Company info
    "company_name": "Acme Consulting",
    "logo_path": "",
    "author_name": "Jane Smith",
    "author_title": "Senior Consultant",
    "author_email": "jane@acmeconsulting.com",
    "author_phone": "(555) 123-4567",

    # Client info
    "client_name": "John Doe",
    "client_company": "Doe Industries",

    # Document info
    "proposal_title": "Digital Transformation Strategy Proposal",
    "date": "March 14, 2026",

    # Content
    "executive_summary": (
        "Acme Consulting is pleased to present this proposal for a comprehensive "
        "digital transformation strategy for Doe Industries. Our approach combines "
        "proven methodologies with innovative solutions to modernize your operations, "
        "improve efficiency, and drive sustainable growth. We estimate a 30\\% increase "
        "in operational efficiency within the first 12 months of implementation."
    ),
    "project_background": (
        "Doe Industries has experienced significant growth over the past five years, "
        "and current systems are struggling to keep pace with demand. Legacy infrastructure "
        "is creating bottlenecks in production, communication, and customer service. "
        "This proposal outlines a phased approach to modernize these systems while "
        "minimizing disruption to day-to-day operations."
    ),
    "objectives": [
        "Audit existing IT infrastructure and identify improvement areas",
        "Design a scalable cloud-based architecture",
        "Migrate critical business applications to the new platform",
        "Train staff on new systems and workflows",
        "Establish KPIs and monitoring for ongoing optimization",
    ],

    # Phases / Scope of Work
    "phases": [
        {
            "name": "Phase 1: Discovery \\& Assessment",
            "description": (
                "A thorough audit of your current systems, workflows, and pain points. "
                "We will conduct stakeholder interviews, review documentation, and "
                "benchmark against industry standards."
            ),
            "deliverables": [
                "Current-state assessment report",
                "Stakeholder interview summaries",
                "Gap analysis document",
            ],
            "timeline_summary": "Audit, interviews, gap analysis",
            "duration": "3 weeks",
        },
        {
            "name": "Phase 2: Strategy \\& Design",
            "description": (
                "Based on discovery findings, we will design the target-state architecture "
                "and create a detailed implementation roadmap."
            ),
            "deliverables": [
                "Target-state architecture blueprint",
                "Technology recommendation report",
                "Implementation roadmap",
            ],
            "timeline_summary": "Architecture design and roadmap",
            "duration": "4 weeks",
        },
        {
            "name": "Phase 3: Implementation",
            "description": (
                "Execute the migration and deployment plan in iterative sprints, "
                "with regular check-ins and progress reports."
            ),
            "deliverables": [
                "Migrated applications and data",
                "Integration test results",
                "Deployment documentation",
            ],
            "timeline_summary": "Build, migrate, deploy",
            "duration": "8 weeks",
        },
        {
            "name": "Phase 4: Training \\& Handoff",
            "description": (
                "Comprehensive training sessions for your team, along with documentation "
                "and a 30-day post-launch support period."
            ),
            "deliverables": [
                "Training materials and sessions",
                "Operations runbook",
                "30-day support SLA",
            ],
            "timeline_summary": "Training and post-launch support",
            "duration": "3 weeks",
        },
    ],
    "total_duration": "18 weeks",

    # Pricing
    "pricing": [
        {"description": "Phase 1: Discovery \\& Assessment", "cost": "\\$12,000"},
        {"description": "Phase 2: Strategy \\& Design", "cost": "\\$18,000"},
        {"description": "Phase 3: Implementation", "cost": "\\$45,000"},
        {"description": "Phase 4: Training \\& Handoff", "cost": "\\$10,000"},
    ],
    "total_cost": "\\$85,000",
    "payment_terms": (
        "Payment is structured in four milestones, one per phase. "
        "Each milestone payment is due within 15 business days of phase completion approval. "
        "A 10\\% deposit is required to initiate the project."
    ),

    # Terms
    "terms_and_conditions": [
        "This proposal is valid for 30 days from the date of issue.",
        "All intellectual property created during the engagement will be transferred to the client upon final payment.",
        "Either party may terminate the agreement with 30 days written notice.",
        "Confidential information shared during the engagement will be protected under mutual NDA.",
        "Any scope changes will be documented in a change order with updated pricing and timeline.",
    ],

    # About
    "about_us": (
        "Acme Consulting is a boutique technology consultancy with over 15 years of experience "
        "helping mid-market companies navigate digital transformation. Our team of certified "
        "architects, developers, and project managers has delivered 200+ successful engagements "
        "across manufacturing, healthcare, and financial services."
    ),
}


def main():
    parser = argparse.ArgumentParser(
        description="Generate a professional PDF proposal from JSON data."
    )
    parser.add_argument(
        "data_file",
        nargs="?",
        default=None,
        help="Path to a JSON file with proposal data. If omitted, uses built-in sample data.",
    )
    parser.add_argument(
        "--template",
        default="proposal.tex",
        help="LaTeX template filename inside templates/ (default: proposal.tex)",
    )
    args = parser.parse_args()

    if args.data_file:
        data_path = Path(args.data_file)
        if not data_path.exists():
            print(f"Error: {data_path} not found.", file=sys.stderr)
            sys.exit(1)
        with open(data_path, encoding="utf-8") as f:
            data = json.load(f)
        print(f"Loaded data from {data_path}")
    else:
        data = SAMPLE_DATA
        print("Using built-in sample data (pass a JSON file for custom proposals)")

    generate(data, template_name=args.template)


if __name__ == "__main__":
    main()
