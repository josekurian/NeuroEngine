from __future__ import annotations

from datetime import date
from pathlib import Path
import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "architecture" / "NeuroEngine-Architecture-Package.docx"

SECTIONS = [
    ("Platform Overview", ROOT / "docs" / "architecture" / "platform-overview.md"),
    ("Agents and MCP Architecture", ROOT / "docs" / "architecture" / "agents-and-mcp.md"),
    ("Clinical Service Workspaces", ROOT / "docs" / "architecture" / "clinical-service-workspaces.md"),
    ("Enterprise Hospital Expansion", ROOT / "docs" / "architecture" / "enterprise-hospital-expansion.md"),
    ("Agent Topology", ROOT / "docs" / "architecture" / "agent-topology.md"),
    ("Clinical Services Runtime Blueprint", ROOT / "docs" / "architecture" / "clinical-services-runtime-blueprint.md"),
    ("Platform Interfaces", ROOT / "docs" / "api" / "platform-interfaces.md"),
    ("Clinical Service Interface Matrix", ROOT / "docs" / "api" / "clinical-service-interface-matrix.md"),
    ("HIPAA and FHIR Foundation", ROOT / "docs" / "compliance" / "hipaa-fhir-foundation.md"),
    ("Kubernetes Topology", ROOT / "docs" / "deployment" / "kubernetes-topology.md"),
]


def set_page(doc: Document) -> None:
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.49)
    section.footer_distance = Inches(0.49)


def set_run_font(run, size: float, bold: bool = False, color: RGBColor | None = None) -> None:
    run.font.name = "Arial"
    run._element.rPr.rFonts.set(qn("w:ascii"), "Arial")
    run._element.rPr.rFonts.set(qn("w:hAnsi"), "Arial")
    run.font.size = Pt(size)
    run.bold = bold
    if color is not None:
        run.font.color.rgb = color


def style_paragraph(paragraph, after: float = 8, before: float = 0, line: float = 1.15) -> None:
    paragraph.paragraph_format.space_before = Pt(before)
    paragraph.paragraph_format.space_after = Pt(after)
    paragraph.paragraph_format.line_spacing = line


def add_title(doc: Document) -> None:
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    style_paragraph(paragraph, after=3)
    run = paragraph.add_run("NeuroEngine Architecture Package")
    set_run_font(run, size=26, color=RGBColor(0, 0, 0))

    subtitle = doc.add_paragraph()
    style_paragraph(subtitle, after=12)
    run = subtitle.add_run(
        f"Enterprise neurological AI platform architecture package generated on {date.today().isoformat()}"
    )
    set_run_font(run, size=11, color=RGBColor(85, 85, 85))


def add_heading(doc: Document, text: str, level: int) -> None:
    paragraph = doc.add_paragraph()
    style_paragraph(paragraph, after=6, before=18 if level == 1 else 12)
    run = paragraph.add_run(text)
    if level == 1:
        set_run_font(run, size=20, color=RGBColor(0, 0, 0))
    elif level == 2:
        set_run_font(run, size=16, color=RGBColor(0, 0, 0))
    else:
        set_run_font(run, size=14, color=RGBColor(67, 67, 67))


def clean_inline(text: str) -> str:
    return text.replace("`", "").strip()


def add_bullet(doc: Document, text: str) -> None:
    paragraph = doc.add_paragraph(style="List Bullet")
    style_paragraph(paragraph, after=4)
    run = paragraph.add_run(clean_inline(text))
    set_run_font(run, size=11, color=RGBColor(0, 0, 0))


def add_number(doc: Document, text: str) -> None:
    paragraph = doc.add_paragraph(style="List Number")
    style_paragraph(paragraph, after=4)
    run = paragraph.add_run(clean_inline(text))
    set_run_font(run, size=11, color=RGBColor(0, 0, 0))


def add_body(doc: Document, text: str) -> None:
    paragraph = doc.add_paragraph()
    style_paragraph(paragraph, after=8)
    run = paragraph.add_run(clean_inline(text))
    set_run_font(run, size=11, color=RGBColor(0, 0, 0))


def set_cell_text(cell, text: str, bold: bool = False) -> None:
    cell.text = ""
    paragraph = cell.paragraphs[0]
    style_paragraph(paragraph, after=0)
    run = paragraph.add_run(text)
    set_run_font(run, size=10.5, bold=bold, color=RGBColor(0, 0, 0))


def set_table_borders(table) -> None:
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        elem = OxmlElement(f"w:{edge}")
        elem.set(qn("w:val"), "single")
        elem.set(qn("w:sz"), "4")
        elem.set(qn("w:space"), "0")
        elem.set(qn("w:color"), "DADCE0")
        borders.append(elem)
    tbl_pr.append(borders)


def add_markdown_table(doc: Document, rows: list[list[str]]) -> None:
    if not rows:
        return
    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
    table.autofit = True
    set_table_borders(table)
    for row_index, row in enumerate(rows):
        for col_index, value in enumerate(row):
            set_cell_text(table.cell(row_index, col_index), value, bold=row_index == 0)


def parse_markdown(doc: Document, path: Path, section_title: str) -> None:
    pending_table: list[list[str]] = []
    first_heading_skipped = False
    for raw_line in path.read_text().splitlines():
        line = raw_line.strip()

        if line.startswith("|") and line.endswith("|"):
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            if set(cells) == {"---"} or all(cell.startswith("---") for cell in cells):
                continue
            pending_table.append(cells)
            continue

        if pending_table:
            add_markdown_table(doc, pending_table)
            pending_table = []

        if not line:
            continue
        if line.startswith("# "):
            heading_text = clean_inline(line[2:])
            if not first_heading_skipped and heading_text.lower() == section_title.lower():
                first_heading_skipped = True
                continue
            first_heading_skipped = True
            add_heading(doc, heading_text, level=1)
        elif line.startswith("## "):
            add_heading(doc, clean_inline(line[3:]), level=2)
        elif line.startswith("### "):
            add_heading(doc, clean_inline(line[4:]), level=3)
        elif line.startswith("- "):
            add_bullet(doc, line[2:].strip())
        elif re.match(r"^\d+\.\s+", line):
            add_number(doc, re.sub(r"^\d+\.\s+", "", line))
        else:
            add_body(doc, line)

    if pending_table:
        add_markdown_table(doc, pending_table)


def add_section_break(doc: Document) -> None:
    doc.add_section(WD_SECTION.NEW_PAGE)


def build_document() -> Path:
    doc = Document()
    set_page(doc)
    add_title(doc)

    for index, (section_title, section_path) in enumerate(SECTIONS):
        add_heading(doc, section_title, level=1)
        parse_markdown(doc, section_path, section_title)
        if index != len(SECTIONS) - 1:
            add_section_break(doc)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUTPUT)
    return OUTPUT


if __name__ == "__main__":
    path = build_document()
    print(path)
