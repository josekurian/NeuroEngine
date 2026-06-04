from pathlib import Path

from docx import Document


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "architecture" / "healthcare-data-preparation-insights-plan.md"
TARGET = ROOT / "docs" / "architecture" / "Healthcare-Data-Preparation-Insights-Plan.docx"


def build_docx() -> None:
    document = Document()
    for raw_line in SOURCE.read_text().splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("# "):
            document.add_heading(line[2:].strip(), level=1)
        elif line.startswith("## "):
            document.add_heading(line[3:].strip(), level=2)
        elif line.startswith("### "):
            document.add_heading(line[4:].strip(), level=3)
        elif line.startswith("- "):
            document.add_paragraph(line[2:].strip(), style="List Bullet")
        elif len(raw_line) > 3 and raw_line[0].isdigit() and raw_line[1:3] == ". ":
            document.add_paragraph(line[3:].strip(), style="List Number")
        else:
            document.add_paragraph(line)
    document.save(TARGET)


if __name__ == "__main__":
    build_docx()
