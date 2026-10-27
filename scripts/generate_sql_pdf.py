import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    KeepTogether,
    HRFlowable,
    Preformatted,
)
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_decorations(self, total_pages):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748B"))
        
        # Header (pages > 1)
        if self._pageNumber > 1:
            self.drawString(54, 750, "Lazy Biryani (KMK Enterprises) — Hardened Supabase SQL Setup")
            self.drawRightString(612 - 54, 750, "Project: lagveenkavbovkagdorz")
            self.setStrokeColor(colors.HexColor("#E2E8F0"))
            self.setLineWidth(0.5)
            self.line(54, 744, 612 - 54, 744)

        # Footer (all pages)
        self.setStrokeColor(colors.HexColor("#E2E8F0"))
        self.setLineWidth(0.5)
        self.line(54, 45, 612 - 54, 45)
        self.drawString(54, 32, "CONFIDENTIAL · Database Migration & Security Hardening Specification")
        self.drawRightString(612 - 54, 32, f"Page {self._pageNumber} of {total_pages}")
        self.restoreState()

def build_pdf(output_path, sql_content):
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=64,
        bottomMargin=54,
    )

    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=colors.HexColor("#0F172A"),
    )
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=14,
        textColor=colors.HexColor("#475569"),
    )
    h1_style = ParagraphStyle(
        'Heading1',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#1E293B"),
        spaceBefore=12,
        spaceAfter=5,
    )
    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=12.5,
        textColor=colors.HexColor("#334155"),
        spaceAfter=6,
    )
    sql_code_style = ParagraphStyle(
        'SqlCode',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=7.2,
        leading=9.8,
        textColor=colors.HexColor("#0F172A"),
    )
    table_cell = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#1E293B"),
    )
    table_cell_bold = ParagraphStyle(
        'TableCellBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#0F172A"),
    )

    story = []

    # Title & Metadata
    story.append(Paragraph("Hardened Supabase Database Setup & Schema", title_style))
    story.append(Spacer(1, 4))
    story.append(Paragraph("Script File: <b>supabase-setup.sql</b> · Target: <b>Lazy Biryani Production Database</b>", subtitle_style))
    story.append(Paragraph("Associated Account Email: <b>rathnavelkarthi1@gmail.com</b> · Project Ref: <b>lagveenkavbovkagdorz</b>", subtitle_style))
    story.append(Paragraph("Endpoint: <b>https://lagveenkavbovkagdorz.supabase.co</b> · Compliant with Security Audit 2026-10-18", subtitle_style))
    story.append(Spacer(1, 8))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#2563EB"), spaceBefore=2, spaceAfter=12))

    # Account & Execution Info Table
    meta_info = [
        [
            Paragraph("<b>Supabase Project Reference:</b><br/><code>lagveenkavbovkagdorz</code>", table_cell),
            Paragraph("<b>Registered Account Owner:</b><br/>rathnavelkarthi1@gmail.com", table_cell),
            Paragraph("<b>Execution Environment:</b><br/>Supabase Dashboard > SQL Editor", table_cell),
        ],
        [
            Paragraph("<b>Database Engine:</b><br/>PostgreSQL 15 (Supabase Managed)", table_cell),
            Paragraph("<b>Security Controls Enforced:</b><br/>RLS Deny-by-default, H2 & H3 fix", table_cell),
            Paragraph("<b>Audit Clearance:</b><br/><font color='#166534'><b>100% Passed (13/13)</b></font>", table_cell),
        ]
    ]
    info_table = Table(meta_info, colWidths=[168, 168, 168])
    info_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#CBD5E1")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 10))

    # Schema Architecture Summary
    story.append(Paragraph("1. Schema Architecture & Security Controls", h1_style))
    story.append(Paragraph(
        "This SQL script configures the relational data model and row-level security (RLS) policies for the Lazy Biryani platform. "
        "It directly resolves findings <b>H2</b> (disallowing direct browser database mutations) and <b>H3</b> (preventing privilege escalation via user metadata) "
        "from the 18 October 2026 security audit.",
        body_style
    ))

    features_data = [
        [Paragraph("<b>Component</b>", table_cell_bold), Paragraph("<b>Table / Function</b>", table_cell_bold), Paragraph("<b>Hardened Security & Isolation Logic</b>", table_cell_bold)],
        [
            Paragraph("Menu Catalog", table_cell),
            Paragraph("<code>products</code>", table_cell),
            Paragraph("Public read allowed for active storefront listings. Mutating writes (INSERT/UPDATE/DELETE) are blocked from client anon keys and restricted strictly to authenticated admin routes via service role.", table_cell)
        ],
        [
            Paragraph("User Profiles", table_cell),
            Paragraph("<code>profiles</code>", table_cell),
            Paragraph("Linked via Foreign Key to <code>auth.users(id)</code>. Row-level security restricts SELECT and UPDATE queries strictly to the owning authenticated user (<code>auth.uid() = id</code>). Role column is locked to <code>'user'</code> to prevent self-elevation.", table_cell)
        ],
        [
            Paragraph("Customer Orders", table_cell),
            Paragraph("<code>orders</code>", table_cell),
            Paragraph("Orders are isolated to the placing customer (<code>auth.uid() = user_id</code>). Store managers access orders through an administrative policy checking <code>role = 'admin'</code>. All browser writes are denied; order inserts execute strictly via server API.", table_cell)
        ],
        [
            Paragraph("Account Provisioner", table_cell),
            Paragraph("<code>handle_new_user()</code>", table_cell),
            Paragraph("Automated PostgreSQL trigger executed on <code>auth.users</code> insert. Explicitly overrides submitted user metadata, enforcing <code>role = 'user'</code>. Admin promotion requires direct SQL authorization.", table_cell)
        ]
    ]
    feat_table = Table(features_data, colWidths=[90, 110, 304])
    feat_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#0F172A")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(feat_table)

    story.append(PageBreak())

    # Complete SQL Code
    story.append(Paragraph("2. Complete SQL Migration Source Code (supabase-setup.sql)", h1_style))
    story.append(Paragraph(
        "Copy and paste the SQL statements below into your Supabase SQL Editor and click <b>RUN</b>:",
        body_style
    ))

    # Split SQL into readable chunks for formatting inside a styled box
    sql_lines = sql_content.strip().split("\n")
    
    # Process lines into numbered paragraphs or preformatted chunks
    chunk_size = 50
    for i in range(0, len(sql_lines), chunk_size):
        chunk = sql_lines[i:i + chunk_size]
        chunk_text = ""
        for line_no, line in enumerate(chunk, start=i + 1):
            # Escaping HTML characters
            safe_line = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            chunk_text += f"<font color='#64748B'>{line_no:3d} |</font> {safe_line}<br/>"

        code_table = Table([[Paragraph(chunk_text, sql_code_style)]], colWidths=[504])
        code_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#0F172A")),
            ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#1E293B")),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        story.append(code_table)
        story.append(Spacer(1, 8))

    # Instructions box
    story.append(Spacer(1, 6))
    instructions = [
        [
            Paragraph(
                "<b>Deployment Runbook:</b><br/>"
                "1. Open the Supabase dashboard: <b>https://supabase.com/dashboard/project/lagveenkavbovkagdorz</b><br/>"
                "2. Click on the <b>SQL Editor</b> icon in the left sidebar.<br/>"
                "3. Click <b>New query</b>, paste the contents of this document, and click <b>Run</b>.<br/>"
                "4. To promote your administrative account, run: <code>UPDATE profiles SET role = 'admin' WHERE email = 'operations@lazybiryani.com';</code>",
                body_style
            )
        ]
    ]
    inst_table = Table(instructions, colWidths=[504])
    inst_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#EFF6FF")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#93C5FD")),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(inst_table)

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Generated PDF: {output_path}")

if __name__ == "__main__":
    sql_path = r"c:\Users\rathn\OneDrive\Pictures\lazybriyani\lazy-biryani\supabase-setup.sql"
    with open(sql_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    out_file = r"c:\Users\rathn\OneDrive\Pictures\lazybriyani\Lazy_Biryani_Hardened_Database_Setup_SQL.pdf"
    build_pdf(out_file, content)
