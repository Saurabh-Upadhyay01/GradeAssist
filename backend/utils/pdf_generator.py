import io
from datetime import datetime
from typing import Dict, Any
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, KeepTogether

def generate_evaluation_pdf_report(eval_dict: Dict[str, Any]) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    color_primary = colors.HexColor("#1E40AF")
    color_dark = colors.HexColor("#0F172A")
    color_gray = colors.HexColor("#475569")
    color_light_gray = colors.HexColor("#F8FAFC")
    color_border = colors.HexColor("#CBD5E1")

    style_brand = ParagraphStyle("Brand", fontName="Helvetica-Bold", fontSize=20, leading=24, textColor=color_primary)
    style_tagline = ParagraphStyle("Tagline", fontName="Helvetica", fontSize=9.5, leading=13, textColor=color_gray)
    style_heading = ParagraphStyle("Heading", fontName="Helvetica-Bold", fontSize=12, leading=16, textColor=color_primary, spaceBefore=12, spaceAfter=6)
    style_body = ParagraphStyle("Body", fontName="Helvetica", fontSize=9, leading=13, textColor=color_dark)
    style_body_bold = ParagraphStyle("BodyBold", parent=style_body, fontName="Helvetica-Bold")
    style_cell = ParagraphStyle("Cell", fontName="Helvetica", fontSize=8.5, leading=11, textColor=color_dark)
    style_cell_header = ParagraphStyle("CellHeader", fontName="Helvetica-Bold", fontSize=8.5, leading=11, textColor=colors.white)

    story = []

    # Brand Header
    header_data = [
        [Paragraph("<b>GradeAssist</b>", style_brand), Paragraph(f"<b>Date:</b> {datetime.utcnow().strftime('%b %d, %Y')}<br/><b>Status:</b> {eval_dict.get('teacher_status', 'pending_review').replace('_', ' ').title()}", style_tagline)],
        [Paragraph("AI-Powered Rubric-Based Grading & Feedback Co-Pilot", style_tagline), Paragraph(f"<b>ID:</b> {eval_dict.get('id', 'N/A')}", style_tagline)]
    ]
    t_header = Table(header_data, colWidths=[4.0 * inch, 3.0 * inch])
    t_header.setStyle(TableStyle([('VALIGN', (0,0), (-1,-1), 'TOP'), ('ALIGN', (1,0), (1,-1), 'RIGHT')]))
    story.append(t_header)
    story.append(HRFlowable(width="100%", thickness=1.5, color=color_primary, spaceBefore=4, spaceAfter=12))

    # Overview Metadata
    student_id = eval_dict.get("student_identifier", "Anonymous Student")
    asg_title = eval_dict.get("assignment_title", "Assignment")
    suggested = eval_dict.get("suggested_score", 0.0)
    max_s = eval_dict.get("max_score", 100.0)
    pct = eval_dict.get("percentage", 0.0)
    t_approved = eval_dict.get("teacher_approved_score")

    score_text = f"<b>Suggested:</b> {suggested:.1f} / {max_s:.1f} ({pct:.1f}%)"
    if t_approved is not None:
        score_text += f"<br/><font color='#15803D'><b>Teacher Approved:</b> {t_approved:.1f} / {max_s:.1f}</font>"

    meta_rows = [
        [Paragraph(f"<b>Student:</b> {student_id}", style_body), Paragraph(f"<b>Assignment:</b> {asg_title}", style_body)],
        [Paragraph(f"<b>Submission Type:</b> {eval_dict.get('assignment_type', 'written').title()}", style_body), Paragraph(score_text, style_body)],
        [Paragraph(f"<b>Model:</b> {eval_dict.get('model_used', 'Llama 3')}", style_body), Paragraph(f"<b>Review Status:</b> {eval_dict.get('teacher_status', 'pending_review').replace('_', ' ').title()}", style_body)]
    ]
    t_meta = Table(meta_rows, colWidths=[3.5 * inch, 3.5 * inch])
    t_meta.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), color_light_gray),
        ('BOX', (0,0), (-1,-1), 1, color_border),
        ('INNERGRID', (0,0), (-1,-1), 0.5, color_border),
        ('PADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t_meta)
    story.append(Spacer(1, 10))

    # Criteria Table
    story.append(Paragraph("Criterion-by-Criterion Evaluation", style_heading))
    crit_table_data = [[Paragraph("Criterion", style_cell_header), Paragraph("Marks", style_cell_header), Paragraph("Justification & Evidence", style_cell_header)]]
    
    for cs in eval_dict.get("criterion_scores", []):
        c_name = cs.get("criterion_name", "Criterion")
        max_m = cs.get("max_marks", 10.0)
        ai_m = cs.get("ai_suggested_marks", 0.0)
        t_m = cs.get("teacher_approved_marks")
        
        m_text = f"<b>{ai_m:.1f}</b> / {max_m:.1f}"
        if t_m is not None:
            m_text += f"<br/><font color='#15803D'>Approved: {t_m:.1f}</font>"

        desc = f"<b>Justification:</b> {cs.get('justification', '')}"
        if cs.get("evidence"):
            desc += f"<br/><b>Evidence:</b> <i>\"{cs.get('evidence')}\"</i>"

        crit_table_data.append([
            Paragraph(f"<b>{c_name}</b>", style_cell),
            Paragraph(m_text, style_cell),
            Paragraph(desc, style_cell)
        ])

    t_crit = Table(crit_table_data, colWidths=[1.8 * inch, 1.2 * inch, 4.0 * inch])
    t_crit.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), color_primary),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOX', (0,0), (-1,-1), 1, color_border),
        ('INNERGRID', (0,0), (-1,-1), 0.5, color_border),
        ('PADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(t_crit)
    story.append(Spacer(1, 10))

    # Qualitative Feedback
    story.append(Paragraph("Personalized Student Feedback", style_heading))
    story.append(Paragraph(eval_dict.get("ai_overall_feedback", "No feedback available."), style_body))
    story.append(Spacer(1, 6))

    if eval_dict.get("ai_strengths"):
        story.append(Paragraph("<b>Strengths:</b>", style_body_bold))
        for s in eval_dict["ai_strengths"]:
            story.append(Paragraph(f"• {s}", style_body))
        story.append(Spacer(1, 4))

    if eval_dict.get("ai_improvements"):
        story.append(Paragraph("<b>Areas for Improvement:</b>", style_body_bold))
        for imp in eval_dict["ai_improvements"]:
            story.append(Paragraph(f"• {imp}", style_body))
        story.append(Spacer(1, 4))

    if eval_dict.get("ai_recommendations"):
        story.append(Paragraph("<b>Actionable Recommendations:</b>", style_body_bold))
        for rec in eval_dict["ai_recommendations"]:
            story.append(Paragraph(f"• {rec}", style_body))
        story.append(Spacer(1, 8))

    # Quality and Integrity Audit Summary
    story.append(KeepTogether([
        Paragraph("Quality Assurance & Academic Integrity Screening", style_heading),
        Paragraph(f"<b>Consistency Audit:</b> Status is <i>{eval_dict.get('consistency_status', 'verified').title()}</i>. Score calculations and feedback tone verified.", style_body),
        Spacer(1, 3),
        Paragraph(f"<b>Integrity Preliminary Screening:</b> Status is <i>{eval_dict.get('integrity_status', 'clear').title()}</i>. (Note: Heuristic indicators represent advisory machine checks; human teacher retains final authority).", style_body),
        Spacer(1, 3),
        Paragraph(f"<b>Verifier Agent Audit:</b> Status is <i>{eval_dict.get('verification_status', 'verified').title()}</i>. Criteria coverage and grounding verified.", style_body),
        Spacer(1, 8)
    ]))

    # Teacher Notes if present
    if eval_dict.get("teacher_notes"):
        story.append(Paragraph("Teacher Notes & Annotations", style_heading))
        story.append(Paragraph(eval_dict["teacher_notes"], style_body))
        story.append(Spacer(1, 8))

    story.append(HRFlowable(width="100%", thickness=0.8, color=color_border, spaceBefore=8, spaceAfter=6))
    story.append(Paragraph("<i>Notice: GradeAssist is an AI co-pilot. Human teachers retain absolute final decision-making authority over all grades and academic evaluations.</i>", style_tagline))

    doc.build(story)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes
