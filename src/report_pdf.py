from __future__ import annotations

import argparse
import re
from pathlib import Path

from pypdf import PdfReader
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


ROOT = Path(__file__).resolve().parents[1]


def clean_inline(text: str) -> str:
    text = text.replace("*", "")
    return re.sub(r"`([^`]+)`", r"<font name='Courier'>\1</font>", text)


def footer(canvas, document) -> None:
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#555555"))
    canvas.drawCentredString(A4[0] / 2, 10 * mm, f"Page {document.page}")
    canvas.restoreState()


def build_pdf(source_path: Path, output_path: Path) -> int:
    styles = getSampleStyleSheet()
    title = ParagraphStyle(
        "ReportTitle", parent=styles["Title"], fontName="Helvetica-Bold",
        fontSize=15, leading=18, alignment=TA_CENTER, spaceAfter=7,
        textColor=colors.HexColor("#1f2937"),
    )
    heading = ParagraphStyle(
        "ReportHeading", parent=styles["Heading2"], fontName="Helvetica-Bold",
        fontSize=10.5, leading=12.5, spaceBefore=5, spaceAfter=2,
        textColor=colors.HexColor("#1f4e79"),
    )
    body = ParagraphStyle(
        "ReportBody", parent=styles["BodyText"], fontName="Helvetica",
        fontSize=8.7, leading=10.7, spaceAfter=4.0,
    )
    notice = ParagraphStyle(
        "Notice", parent=body, fontName="Helvetica-Bold", fontSize=8.4,
        leading=10.3, borderColor=colors.HexColor("#b45309"), borderWidth=0.6,
        borderPadding=4, backColor=colors.HexColor("#fff7ed"), spaceAfter=6,
    )

    lines = source_path.read_text(encoding="utf-8").splitlines()
    story = []
    index = 0
    paragraph_number = 0
    while index < len(lines):
        line = lines[index].strip()
        if not line:
            index += 1
            continue
        if line == "<!-- PAGE_BREAK -->":
            story.append(PageBreak())
            index += 1
            continue
        if line.startswith("# "):
            story.append(Paragraph(clean_inline(line[2:]), title))
            index += 1
            continue
        if line.startswith("## "):
            story.append(Paragraph(clean_inline(line[3:]), heading))
            index += 1
            continue
        if line.startswith("|"):
            table_lines = []
            while index < len(lines) and lines[index].strip().startswith("|"):
                table_lines.append(lines[index].strip())
                index += 1
            rows = []
            for table_line in table_lines:
                cells = [cell.strip() for cell in table_line.strip("|").split("|")]
                if all(set(cell) <= {"-", ":"} for cell in cells):
                    continue
                rows.append([Paragraph(clean_inline(cell), body) for cell in cells])
            table = Table(rows, colWidths=[25 * mm, 27 * mm, 22 * mm, 25 * mm, 25 * mm, 31 * mm], repeatRows=1)
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dbeafe")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#94a3b8")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 3),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ("TOPPADDING", (0, 0), (-1, -1), 2),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
            ]))
            story.extend([table, Spacer(1, 3)])
            continue

        paragraph_lines = [line]
        index += 1
        while index < len(lines) and lines[index].strip() and not lines[index].lstrip().startswith(("#", "|")):
            paragraph_lines.append(lines[index].strip())
            index += 1
        paragraph_text = " ".join(paragraph_lines)
        paragraph_number += 1
        is_draft_notice = paragraph_text.startswith("**Draft status")
        story.append(Paragraph(clean_inline(paragraph_text), notice if is_draft_notice else body))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    document = SimpleDocTemplate(
        str(output_path), pagesize=A4, leftMargin=16 * mm, rightMargin=16 * mm,
        topMargin=13 * mm, bottomMargin=16 * mm,
        title="Detecting Scientific Disagreements from Abstracts",
        author="Student submission draft",
    )
    document.build(story, onFirstPage=footer, onLaterPages=footer)
    page_count = len(PdfReader(output_path).pages)
    if page_count > 2:
        output_path.unlink(missing_ok=True)
        raise ValueError(f"report rendered to {page_count} pages; the assignment limit is two")
    print(f"Wrote {output_path} ({page_count} pages)")
    return page_count


def main() -> None:
    parser = argparse.ArgumentParser(description="Render the editable Markdown report to PDF.")
    parser.add_argument("--source", type=Path, default=ROOT / "report" / "report_draft.md")
    parser.add_argument("--output", type=Path, default=ROOT / "output" / "pdf" / "report_draft.pdf")
    args = parser.parse_args()
    build_pdf(args.source, args.output)


if __name__ == "__main__":
    main()

