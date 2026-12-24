import re
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

BASE_DIR = Path(__file__).resolve().parents[1]
REPORTS_DIR = BASE_DIR / "reports"


def format_inline(text):
    text = escape(text)
    text = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\*(.*?)\*", r"<i>\1</i>", text)
    return text


def generate_pdf_report(gauge_id: str):
    markdown_file = REPORTS_DIR / f"investigation_{gauge_id}.md"
    pdf_file = REPORTS_DIR / f"investigation_{gauge_id}.pdf"

    if not markdown_file.exists():
        return {
            "status": "error",
            "message": f"Report not found for gauge {gauge_id}",
        }

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="CustomTitle",
        parent=styles["Title"],
        fontSize=19,
        leading=24,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#12345A"),
        spaceAfter=20,
    ))

    styles.add(ParagraphStyle(
        name="SectionHeading",
        parent=styles["Heading2"],
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#176B87"),
        spaceBefore=14,
        spaceAfter=8,
    ))

    styles.add(ParagraphStyle(
        name="ReportBody",
        parent=styles["BodyText"],
        fontSize=9,
        leading=14,
        spaceAfter=5,
    ))

    story = []
    lines = markdown_file.read_text(encoding="utf-8").splitlines()

    table_rows = []

    def flush_table():
        nonlocal table_rows

        if not table_rows:
            return

        data = [
    [
        Paragraph(
            f'<font color="white"><b>{format_inline(cell)}</b></font>',
            styles["ReportBody"]
        ) if row_index == 0 else
        Paragraph(format_inline(cell), styles["ReportBody"])
        for cell in row
    ]
    for row_index, row in enumerate(table_rows)
]

        table = Table(data, repeatRows=1, hAlign="LEFT")

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#12345A")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#F1F5F9")]),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ]))

        story.append(table)
        story.append(Spacer(1, 10))
        table_rows = []

    for line in lines:
        line = line.strip()

        if line.startswith("|"):
            cells = [cell.strip() for cell in line.strip("|").split("|")]

            if all(re.fullmatch(r":?-+:?", cell) for cell in cells):
                continue

            table_rows.append(cells)
            continue

        flush_table()

        if not line:
            story.append(Spacer(1, 4))

        elif line.startswith("# "):
            story.append(Paragraph(
                format_inline(line[2:]),
                styles["CustomTitle"],
            ))

        elif line.startswith("## ") or line.startswith("### "):
            heading = line.lstrip("#").strip()
            story.append(Paragraph(
                format_inline(heading),
                styles["SectionHeading"],
            ))

        elif line.startswith("- ") or line.startswith("* "):
            story.append(Paragraph(
                f"&bull;&nbsp; {format_inline(line[2:])}",
                styles["ReportBody"],
            ))

        elif re.match(r"^\d+[\.\)]\s*", line):
            item = re.sub(r"^\d+[\.\)]\s*", "", line)
            story.append(Paragraph(
                format_inline(line[:len(line) - len(item)] + item),
                styles["ReportBody"],
            ))

        elif line.startswith(">"):
            story.append(Paragraph(
                format_inline(line.lstrip("> ")),
                styles["Italic"],
            ))

        elif line.startswith("---"):
            story.append(Spacer(1, 8))

        else:
            story.append(Paragraph(
                format_inline(line),
                styles["ReportBody"],
            ))

    flush_table()

    def add_page_number(canvas, document):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.grey)
        canvas.drawRightString(
            A4[0] - 20 * mm,
            12 * mm,
            f"Page {document.page}",
        )
        canvas.restoreState()

    document = SimpleDocTemplate(
        str(pdf_file),
        pagesize=A4,
	rightMargin=18 * mm,
	leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=20 * mm,
        title=f"Quality Investigation Report - {gauge_id}",
    )

    document.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number,
    )

    return {
        "status": "success",
        "gauge_id": gauge_id,
        "pdf_path": str(pdf_file),
    }