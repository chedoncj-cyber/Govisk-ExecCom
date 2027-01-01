"""
GovRisk ExecCom — PDF Export Tool
Generates a professional world regulatory intelligence PDF report.
Requires: reportlab (already in requirements.txt)
"""

from __future__ import annotations

import io
from datetime import datetime
from pathlib import Path


def docx_to_pdf_bytes(docx_path: Path) -> bytes:
    """Convert any GovRisk .docx report to a clean, professional PDF.

    Iterates the DOCX body in document order (paragraphs and tables), maps
    Word heading styles to ReportLab styles, and renders tables with branded
    header rows.  Returns the PDF as raw bytes so callers can stream it
    directly without touching the filesystem.
    """
    from docx import Document as _Doc
    from docx.oxml.ns import qn as _qn
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.platypus import (
        HRFlowable, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
    )

    NAVY   = colors.HexColor("#0a0f1e")
    BLUE   = colors.HexColor("#1a3c6e")
    ACCENT = colors.HexColor("#4a9eff")
    TEXT   = colors.HexColor("#1a202c")
    DIM    = colors.HexColor("#6b7fa8")
    LIGHT_BG = colors.HexColor("#f0f4fa")
    ROW_ALT  = colors.HexColor("#e8edf7")

    buf = io.BytesIO()
    doc_pdf = SimpleDocTemplate(
        buf, pagesize=A4,
        topMargin=2 * cm, bottomMargin=2 * cm,
        leftMargin=2.54 * cm, rightMargin=2.54 * cm,
        title="GovRisk ExecCom Report",
        author="GovRisk ExecCom Intelligence Portal",
    )

    base = getSampleStyleSheet()
    s_h1 = ParagraphStyle("gh1", parent=base["Normal"],
                          fontName="Helvetica-Bold", fontSize=16,
                          textColor=ACCENT, spaceAfter=10, spaceBefore=14)
    s_h2 = ParagraphStyle("gh2", parent=base["Normal"],
                          fontName="Helvetica-Bold", fontSize=13,
                          textColor=ACCENT, spaceAfter=8, spaceBefore=12)
    s_h3 = ParagraphStyle("gh3", parent=base["Normal"],
                          fontName="Helvetica-Bold", fontSize=11,
                          textColor=colors.HexColor("#0e7490"),
                          spaceAfter=6, spaceBefore=8)
    s_body = ParagraphStyle("gbody", parent=base["Normal"],
                            fontName="Helvetica", fontSize=9.5,
                            textColor=TEXT, leading=14, spaceAfter=5)
    s_cell = ParagraphStyle("gcell", parent=base["Normal"],
                            fontName="Helvetica", fontSize=8.5,
                            textColor=TEXT, leading=12)
    s_cell_hdr = ParagraphStyle("gcellhdr", parent=base["Normal"],
                                fontName="Helvetica-Bold", fontSize=8.5,
                                textColor=colors.white, leading=12)

    def _style_for_para(para_style_name: str):
        n = para_style_name or ""
        if "Heading 1" in n or n == "Title":
            return s_h1
        if "Heading 2" in n:
            return s_h2
        if "Heading 3" in n:
            return s_h3
        return s_body

    def _safe_text(raw: str) -> str:
        return (raw or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    def _para_html(para) -> str:
        parts = []
        for run in para.runs:
            t = _safe_text(run.text)
            if run.bold and run.italic:
                t = f"<b><i>{t}</i></b>"
            elif run.bold:
                t = f"<b>{t}</b>"
            elif run.italic:
                t = f"<i>{t}</i>"
            parts.append(t)
        return "".join(parts)

    story = []
    doc_in = _Doc(str(docx_path))

    # Iterate body elements in document order to preserve paragraph/table sequence
    for child in doc_in.element.body:
        tag = child.tag.split("}")[-1] if "}" in child.tag else child.tag

        if tag == "p":
            # Map to a python-docx Paragraph for style lookup
            from docx.text.paragraph import Paragraph as _DPara
            para = _DPara(child, doc_in)
            text = _para_html(para)
            if not text.strip():
                story.append(Spacer(1, 4))
                continue
            sname = para.style.name if para.style else "Normal"
            # Treat heading-style paragraphs that look like horizontal rules
            if text.strip().startswith("---") or text.strip().startswith("___"):
                story.append(HRFlowable(width="100%", thickness=0.5,
                                        color=colors.HexColor("#cbd5e1"), spaceAfter=6))
                continue
            story.append(Paragraph(text, _style_for_para(sname)))

        elif tag == "tbl":
            from docx.table import Table as _DTable
            tbl = _DTable(child, doc_in)
            rows_data = []
            for ri, row in enumerate(tbl.rows):
                row_cells = []
                for ci, cell in enumerate(row.cells):
                    cell_text = _safe_text(cell.text.strip())
                    style = s_cell_hdr if ri == 0 else s_cell
                    row_cells.append(Paragraph(cell_text, style))
                rows_data.append(row_cells)

            if not rows_data:
                continue

            ncols = max(len(r) for r in rows_data)
            col_w = (doc_pdf.width / ncols) if ncols else doc_pdf.width

            t = Table(rows_data, colWidths=[col_w] * ncols, repeatRows=1,
                      hAlign="LEFT")
            ts_cmds = [
                ("BACKGROUND",    (0, 0), (-1, 0),   BLUE),
                ("GRID",          (0, 0), (-1, -1),  0.4, colors.HexColor("#cbd5e1")),
                ("VALIGN",        (0, 0), (-1, -1),  "TOP"),
                ("TOPPADDING",    (0, 0), (-1, -1),  5),
                ("BOTTOMPADDING", (0, 0), (-1, -1),  5),
                ("LEFTPADDING",   (0, 0), (-1, -1),  7),
                ("RIGHTPADDING",  (0, 0), (-1, -1),  7),
            ]
            for i in range(1, len(rows_data)):
                bg = LIGHT_BG if i % 2 == 1 else ROW_ALT
                ts_cmds.append(("BACKGROUND", (0, i), (-1, i), bg))
            t.setStyle(TableStyle(ts_cmds))
            story.append(t)
            story.append(Spacer(1, 10))

    if not story:
        story.append(Paragraph("No content found in report.", s_body))

    # Footer rule
    story.append(Spacer(1, 0.6 * cm))
    story.append(HRFlowable(width="100%", thickness=0.5,
                            color=colors.HexColor("#cbd5e1"), spaceAfter=5))
    story.append(Paragraph(
        f"GovRisk ExecCom Intelligence Portal · "
        f"Generated {datetime.now().strftime('%d %b %Y %H:%M')} · "
        "Confidential — authorised recipients only.",
        ParagraphStyle("gfoot", parent=base["Normal"],
                       fontName="Helvetica", fontSize=7.5, textColor=DIM),
    ))

    doc_pdf.build(story)
    return buf.getvalue()


def generate_world_report_pdf(report_data: dict, tmp_dir: Path) -> Path:
    """Generate a GovRisk ExecCom World Report PDF.

    Args:
        report_data: dict with keys: date, fatf, regions, briefing
        tmp_dir: Path to write the PDF into

    Returns:
        Path to the generated PDF file.
    """
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import cm, mm
    from reportlab.platypus import (
        HRFlowable,
        PageBreak,
        Paragraph,
        SimpleDocTemplate,
        Spacer,
        Table,
        TableStyle,
    )

    # ── Colour palette ────────────────────────────────────────────────────────
    NAVY    = colors.HexColor("#0a0f1e")
    BLUE    = colors.HexColor("#1a3c6e")
    ACCENT  = colors.HexColor("#4a9eff")
    TEXT    = colors.HexColor("#c8d8f0")
    DIM     = colors.HexColor("#6b7fa8")
    RED     = colors.HexColor("#c0392b")
    AMBER   = colors.HexColor("#e67e22")
    GREEN_C = colors.HexColor("#27ae60")
    WHITE   = colors.white
    LIGHT_BG = colors.HexColor("#0d1529")
    ROW_ALT  = colors.HexColor("#111827")

    date_str    = report_data.get("date", datetime.now().strftime("%Y-%m-%d"))
    fatf_data   = report_data.get("fatf", {})
    regions     = report_data.get("regions", {})
    briefing    = report_data.get("briefing", {})

    pdf_path = tmp_dir / f"world_report_{date_str}.pdf"

    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        title=f"GovRisk ExecCom World Report — {date_str}",
        author="GovRisk ExecCom Intelligence Portal",
    )

    styles = getSampleStyleSheet()

    # ── Custom styles ─────────────────────────────────────────────────────────
    style_title = ParagraphStyle(
        "GovRiskTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=22,
        textColor=ACCENT,
        spaceAfter=4,
        alignment=TA_LEFT,
    )
    style_subtitle = ParagraphStyle(
        "GovRiskSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=11,
        textColor=DIM,
        spaceAfter=16,
        alignment=TA_LEFT,
    )
    style_section = ParagraphStyle(
        "GovRiskSection",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=13,
        textColor=ACCENT,
        spaceBefore=18,
        spaceAfter=8,
        alignment=TA_LEFT,
    )
    style_body = ParagraphStyle(
        "GovRiskBody",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        textColor=TEXT,
        leading=14,
        spaceAfter=4,
    )
    style_small = ParagraphStyle(
        "GovRiskSmall",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=7.5,
        textColor=DIM,
        leading=11,
    )
    style_cell = ParagraphStyle(
        "GovRiskCell",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.5,
        textColor=TEXT,
        leading=12,
    )
    style_cell_bold = ParagraphStyle(
        "GovRiskCellBold",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8.5,
        textColor=TEXT,
        leading=12,
    )

    def _risk_color(news_count: int, high_risk: int) -> colors.HexColor:
        if high_risk >= 2:
            return RED
        if high_risk >= 1 or news_count >= 5:
            return AMBER
        return GREEN_C

    def _risk_label(news_count: int, high_risk: int) -> str:
        if high_risk >= 2:
            return "HIGH"
        if high_risk >= 1 or news_count >= 5:
            return "MEDIUM"
        return "LOW"

    # ── Build story ───────────────────────────────────────────────────────────
    story = []

    # Title page header
    story.append(Spacer(1, 0.5 * cm))
    story.append(Paragraph("GovRisk ExecCom", style_title))
    story.append(Paragraph(f"World Regulatory Intelligence Report — {date_str}", style_subtitle))
    story.append(HRFlowable(width="100%", thickness=1, color=BLUE, spaceAfter=12))

    story.append(Paragraph(
        "Automated regulatory intelligence covering enforcement actions, sanctions, and compliance "
        "developments across six global regions. Data sourced via live regulatory feeds and FATF monitoring.",
        style_body,
    ))

    # ── FATF section ──────────────────────────────────────────────────────────
    story.append(Paragraph("FATF High-Risk Jurisdictions", style_section))

    blacklist = fatf_data.get("blacklist", [])
    greylist  = fatf_data.get("greylist", [])

    fatf_table_data = [
        [
            Paragraph("List", style_cell_bold),
            Paragraph("Count", style_cell_bold),
            Paragraph("Jurisdictions", style_cell_bold),
        ],
        [
            Paragraph("Blacklist (High-Risk)", style_cell),
            Paragraph(str(len(blacklist)), style_cell),
            Paragraph(", ".join(blacklist[:12]) + ("…" if len(blacklist) > 12 else ""), style_cell),
        ],
        [
            Paragraph("Grey List (Enhanced Monitoring)", style_cell),
            Paragraph(str(len(greylist)), style_cell),
            Paragraph(", ".join(greylist[:15]) + ("…" if len(greylist) > 15 else ""), style_cell),
        ],
    ]

    fatf_table = Table(
        fatf_table_data,
        colWidths=[4.5 * cm, 1.8 * cm, None],
        repeatRows=1,
    )
    fatf_table.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, 0),  BLUE),
        ("BACKGROUND",   (0, 1), (-1, 1),  LIGHT_BG),
        ("BACKGROUND",   (0, 2), (-1, 2),  ROW_ALT),
        ("TEXTCOLOR",    (0, 0), (-1, -1), TEXT),
        ("GRID",         (0, 0), (-1, -1), 0.3, colors.HexColor("#2a3550")),
        ("VALIGN",       (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING",   (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 5),
        ("LEFTPADDING",  (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(fatf_table)
    story.append(Spacer(1, 0.3 * cm))

    # ── Regional summary table ────────────────────────────────────────────────
    story.append(Paragraph("Regional Intelligence Summary", style_section))

    region_header = [
        Paragraph("Region", style_cell_bold),
        Paragraph("News Items", style_cell_bold),
        Paragraph("Risk Level", style_cell_bold),
        Paragraph("Enforcement", style_cell_bold),
    ]
    region_rows = [region_header]

    for idx, (slug, rdata) in enumerate(regions.items()):
        label        = rdata.get("label", slug)
        news_count   = rdata.get("news_count", 0)
        high_risk    = rdata.get("high_risk_count", 0)
        enforcement  = rdata.get("enforcement_count", 0)
        risk_lbl     = _risk_label(news_count, high_risk)
        risk_clr     = _risk_color(news_count, high_risk)
        risk_style = ParagraphStyle(
            f"risk_{slug}",
            parent=style_cell,
            textColor=risk_clr,
            fontName="Helvetica-Bold",
        )
        region_rows.append([
            Paragraph(label, style_cell),
            Paragraph(str(news_count), style_cell),
            Paragraph(risk_lbl, risk_style),
            Paragraph(str(enforcement), style_cell),
        ])

    region_table = Table(
        region_rows,
        colWidths=[4 * cm, 2.5 * cm, 3 * cm, 3 * cm],
        repeatRows=1,
    )
    # Build alternating row colours
    ts_cmds = [
        ("BACKGROUND",   (0, 0), (-1, 0),  BLUE),
        ("GRID",         (0, 0), (-1, -1), 0.3, colors.HexColor("#2a3550")),
        ("VALIGN",       (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING",   (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 5),
        ("LEFTPADDING",  (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]
    for i in range(1, len(region_rows)):
        bg = LIGHT_BG if i % 2 == 1 else ROW_ALT
        ts_cmds.append(("BACKGROUND", (0, i), (-1, i), bg))
    region_table.setStyle(TableStyle(ts_cmds))
    story.append(region_table)

    # ── Daily intelligence highlights ─────────────────────────────────────────
    story.append(Paragraph("Daily Intelligence Highlights", style_section))
    story.append(HRFlowable(width="100%", thickness=0.5, color=BLUE, spaceAfter=8))

    if briefing:
        # Try to extract top headlines from the briefing structure
        items = briefing.get("items") or briefing.get("news") or []
        if isinstance(briefing, dict) and not items:
            # Flatten any top-level lists
            for v in briefing.values():
                if isinstance(v, list) and v:
                    items = v[:8]
                    break

        if items:
            for item in items[:8]:
                if isinstance(item, dict):
                    headline = item.get("headline", item.get("title", ""))
                    detail   = item.get("detail", item.get("summary", ""))
                    severity = item.get("severity", "AMBER")
                    regulator = item.get("regulator", item.get("source", ""))
                    sev_color = RED if severity == "RED" else (AMBER if severity == "AMBER" else GREEN_C)
                    sev_style = ParagraphStyle(
                        f"sev_{id(item)}",
                        parent=style_body,
                        textColor=sev_color,
                        fontName="Helvetica-Bold",
                    )
                    if headline:
                        story.append(Paragraph(f"[{severity}] {headline}", sev_style))
                    if detail:
                        story.append(Paragraph(detail, style_small))
                    if regulator:
                        story.append(Paragraph(f"Source: {regulator}", style_small))
                    story.append(Spacer(1, 4))
        else:
            story.append(Paragraph("No briefing items available for this report date.", style_body))
    else:
        story.append(Paragraph("Daily briefing data not available. Run /api/daily-update to generate.", style_body))

    # ── Footer ─────────────────────────────────────────────────────────────────
    story.append(Spacer(1, 0.8 * cm))
    story.append(HRFlowable(width="100%", thickness=0.5, color=BLUE, spaceAfter=6))
    story.append(Paragraph(
        f"Generated by GovRisk ExecCom Intelligence Portal · {date_str} · "
        "Confidential — for authorised recipients only.",
        style_small,
    ))

    doc.build(story)
    return pdf_path
