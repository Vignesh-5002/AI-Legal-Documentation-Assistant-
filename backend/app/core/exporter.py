import io
import re
from docx import Document as DocxDocument
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable

class DocumentExporter:
    """
    Document Export Engine supporting PDF and DOCX formats.
    """

    @staticmethod
    def export_to_docx(title: str, content: str) -> io.BytesIO:
        doc = DocxDocument()

        # Document margins
        for section in doc.sections:
            section.top_margin = Inches(1.0)
            section.bottom_margin = Inches(1.0)
            section.left_margin = Inches(1.0)
            section.right_margin = Inches(1.0)

        # Header Title
        title_p = doc.add_paragraph()
        title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        title_run = title_p.add_run(title.upper())
        title_run.font.name = 'Times New Roman'
        title_run.font.size = Pt(16)
        title_run.font.bold = True
        title_run.font.color.rgb = RGBColor(30, 41, 59)

        doc.add_paragraph() # Spacer

        # Content parsing line by line
        lines = content.split("\n")
        for line in lines:
            line_str = line.strip()
            if not line_str:
                doc.add_paragraph()
                continue

            # Detect headings / numbered sections
            if re.match(r'^(SECTION|\d+\.|\b[A-Z\s]{4,}\b)', line_str) and len(line_str) < 80:
                p = doc.add_paragraph()
                run = p.add_run(line_str)
                run.font.name = 'Times New Roman'
                run.font.size = Pt(12)
                run.font.bold = True
                run.font.color.rgb = RGBColor(15, 23, 42)
                p.paragraph_format.space_before = Pt(6)
                p.paragraph_format.space_after = Pt(3)
            else:
                p = doc.add_paragraph()
                run = p.add_run(line_str)
                run.font.name = 'Times New Roman'
                run.font.size = Pt(11)
                p.paragraph_format.line_spacing = 1.15
                p.paragraph_format.space_after = Pt(4)

        buf = io.BytesIO()
        doc.save(buf)
        buf.seek(0)
        return buf

    @staticmethod
    def export_to_pdf(title: str, content: str) -> io.BytesIO:
        buf = io.BytesIO()
        pdf = SimpleDocTemplate(
            buf,
            pagesize=letter,
            rightMargin=54,
            leftMargin=54,
            topMargin=54,
            bottomMargin=54
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'LegalTitle',
            parent=styles['Heading1'],
            fontName='Helvetica-Bold',
            fontSize=15,
            leading=18,
            alignment=1, # Center
            textColor=colors.HexColor("#0f172a"),
            spaceAfter=12
        )
        heading_style = ParagraphStyle(
            'LegalHeading',
            parent=styles['Heading2'],
            fontName='Helvetica-Bold',
            fontSize=11,
            leading=14,
            textColor=colors.HexColor("#1e293b"),
            spaceBefore=8,
            spaceAfter=4
        )
        body_style = ParagraphStyle(
            'LegalBody',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=10,
            leading=13,
            textColor=colors.HexColor("#334155"),
            spaceAfter=4
        )

        story = [
            Paragraph(title.upper(), title_style),
            HRFlowable(width="100%", thickness=1, color=colors.HexColor("#cbd5e1"), spaceAfter=14)
        ]

        for line in content.split("\n"):
            line_str = line.strip()
            if not line_str:
                story.append(Spacer(1, 6))
                continue

            clean_text = line_str.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

            if re.match(r'^(SECTION|\d+\.|\b[A-Z\s]{4,}\b)', line_str) and len(line_str) < 80:
                story.append(Paragraph(clean_text, heading_style))
            else:
                story.append(Paragraph(clean_text, body_style))

        pdf.build(story)
        buf.seek(0)
        return buf

document_exporter = DocumentExporter()
