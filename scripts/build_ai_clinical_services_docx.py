from __future__ import annotations

from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_PARAGRAPH_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "api" / "AI-Clinical-Services.docx"

SERVICE_ROWS = [
    [
        "Service",
        "Route",
        "Tier",
        "Development",
        "Testing",
        "Monitoring",
    ],
    [
        "Neuro-Wellness AI",
        "/services/neuro-wellness",
        "hybrid",
        "Prompt/policy iteration; personalization; deployment toggles",
        "Patient journey replay; safety validation; regression baselines",
        "Engagement telemetry; policy exceptions; tenant usage",
    ],
    [
        "Seizure Intelligence",
        "/services/seizure-intelligence",
        "clinical",
        "Feature engineering; threshold management; escalation logic",
        "EEG replay; sensitivity regression; clinician-gated promotion",
        "Event throughput; drift alerts; escalation monitoring",
    ],
    [
        "Pediatric Biomarkers",
        "/services/pediatric-biomarkers",
        "hybrid",
        "Age-aware pipelines; trend scoring; clinician templates",
        "Fairness validation; longitudinal replay; signoff checks",
        "Data sparsity alerts; drift tracking; review queue health",
    ],
    [
        "Sleep Analytics",
        "/services/sleep-analytics",
        "hybrid",
        "Stage iteration; device routing; circadian tuning",
        "Study replay; cross-device regression; protocol validation",
        "Ingest health; latency/confidence; tenant alerts",
    ],
    [
        "Fatigue AI",
        "/services/fatigue-ai",
        "research",
        "Voice/wearable fusion; calibration; experimentation",
        "Fairness validation; messaging checks; benchmark replay",
        "High-risk alerts; confidence drift; engagement telemetry",
    ],
    [
        "Neuro Phenotyping",
        "/services/neuro-phenotyping",
        "hybrid",
        "Baseline modeling; segmentation; promotion controls",
        "Multi-visit replay; progression regression; stability validation",
        "Distribution drift; sparse records; model stability",
    ],
    [
        "Multimodal Intelligence",
        "/services/multimodal-intelligence",
        "hybrid",
        "Fusion pipeline iteration; embeddings; provider-agnostic inference",
        "Benchmark replay; compatibility checks; resilience validation",
        "Modality availability; latency/errors; downstream health",
    ],
]

BACKEND_BULLETS = [
    "Every service exposes /health, /service-info, /workspace, /capabilities, and lane-specific endpoints for development, testing, and monitoring.",
    "The API gateway exposes the service catalog, interface inventory, gateway route mappings, and lane summaries.",
    "Docker Compose runs each AI clinical service as an independent container for local development and integration.",
]


def set_page(doc: Document) -> None:
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)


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
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    style_paragraph(title, after=3)
    run = title.add_run("AI Clinical Services")
    set_run_font(run, size=26, color=RGBColor(0, 0, 0))

    subtitle = doc.add_paragraph()
    style_paragraph(subtitle, after=12)
    run = subtitle.add_run(
        f"NeuroEngine clinical service catalog and delivery lanes generated on {date.today().isoformat()}"
    )
    set_run_font(run, size=11, color=RGBColor(85, 85, 85))


def add_heading(doc: Document, text: str, level: int) -> None:
    paragraph = doc.add_paragraph()
    style_paragraph(paragraph, after=6 if level < 3 else 4, before=20 if level == 1 else 18 if level == 2 else 16)
    run = paragraph.add_run(text)
    if level == 1:
        set_run_font(run, size=20, color=RGBColor(0, 0, 0))
    elif level == 2:
        set_run_font(run, size=16, color=RGBColor(0, 0, 0))
    else:
        set_run_font(run, size=14, color=RGBColor(67, 67, 67))


def add_body(doc: Document, text: str) -> None:
    paragraph = doc.add_paragraph()
    style_paragraph(paragraph, after=8)
    run = paragraph.add_run(text)
    set_run_font(run, size=11, color=RGBColor(0, 0, 0))


def add_bullet(doc: Document, text: str) -> None:
    paragraph = doc.add_paragraph(style="List Bullet")
    style_paragraph(paragraph, after=4)
    run = paragraph.add_run(text)
    set_run_font(run, size=11, color=RGBColor(0, 0, 0))


def _set_cell_margins(cell, top: int = 80, start: int = 120, bottom: int = 80, end: int = 120) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for key, value in {"top": top, "start": start, "bottom": bottom, "end": end}.items():
        node = tc_mar.find(qn(f"w:{key}"))
        if node is None:
            node = OxmlElement(f"w:{key}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def _set_cell_width(cell, width_dxa: int) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_w = tc_pr.first_child_found_in("w:tcW")
    if tc_w is None:
        tc_w = OxmlElement("w:tcW")
        tc_pr.append(tc_w)
    tc_w.set(qn("w:w"), str(width_dxa))
    tc_w.set(qn("w:type"), "dxa")


def set_table_borders(table) -> None:
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is not None:
        tbl_pr.remove(borders)
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        elem = OxmlElement(f"w:{edge}")
        elem.set(qn("w:val"), "single")
        elem.set(qn("w:sz"), "4")
        elem.set(qn("w:space"), "0")
        elem.set(qn("w:color"), "DADCE0")
        borders.append(elem)
    tbl_pr.append(borders)


def repeat_header_row(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = tr_pr.find(qn("w:tblHeader"))
    if tbl_header is None:
        tbl_header = OxmlElement("w:tblHeader")
        tr_pr.append(tbl_header)
    tbl_header.set(qn("w:val"), "true")


def add_service_table(doc: Document) -> None:
    table = doc.add_table(rows=len(SERVICE_ROWS), cols=len(SERVICE_ROWS[0]))
    table.autofit = False
    widths = [1450, 1700, 700, 1900, 1800, 1810]
    set_table_borders(table)
    repeat_header_row(table.rows[0])

    for row_index, row in enumerate(SERVICE_ROWS):
        for col_index, value in enumerate(row):
            cell = table.cell(row_index, col_index)
            _set_cell_width(cell, widths[col_index])
            _set_cell_margins(cell)
            paragraph = cell.paragraphs[0]
            paragraph.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT if col_index not in {2} else WD_PARAGRAPH_ALIGNMENT.CENTER
            style_paragraph(paragraph, after=0, line=1.1)
            run = paragraph.add_run(value)
            set_run_font(run, size=10.5, bold=row_index == 0, color=RGBColor(0, 0, 0))


def build_document() -> Path:
    doc = Document()
    set_page(doc)
    add_title(doc)

    add_heading(doc, "Current service list", level=1)
    add_body(
        doc,
        "NeuroEngine currently defines seven clinical AI services, each with a dedicated frontend workspace and isolated backend delivery lanes.",
    )
    add_service_table(doc)

    add_heading(doc, "Backend shape", level=1)
    for bullet in BACKEND_BULLETS:
        add_bullet(doc, bullet)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUTPUT)
    return OUTPUT


if __name__ == "__main__":
    path = build_document()
    print(path)
