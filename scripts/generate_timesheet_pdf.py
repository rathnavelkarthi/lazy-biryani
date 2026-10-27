import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    KeepTogether,
    HRFlowable,
)
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    """
    Two-pass canvas to dynamically compute and print 'Page X of Y'
    along with professional header and footer.
    """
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

    def draw_decorations(self, page_count):
        self.saveState()
        w, h = self._pagesize

        # Running Header (pages 2+)
        if self._pageNumber > 1:
            self.setFont("Helvetica-Bold", 8)
            self.setFillColor(colors.HexColor("#0F172A"))
            self.drawString(36, h - 26, "KMK ENTERPRISES  |  LAZY BIRYANI PLATFORM")
            self.setFont("Helvetica", 8)
            self.setFillColor(colors.HexColor("#64748B"))
            self.drawRightString(w - 36, h - 26, "70-HOUR ENGINEERING TIMESHEET & SCOPE REPORT")
            self.setStrokeColor(colors.HexColor("#CBD5E1"))
            self.setLineWidth(0.75)
            self.line(36, h - 30, w - 36, h - 30)

        # Running Footer (all pages)
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.75)
        self.line(36, 38, w - 36, 38)

        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748B"))
        self.drawString(36, 26, "CONFIDENTIAL  *  PREPARED FOR KMK ENTERPRISES  *  OCTOBER 2026")
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(w - 36, 26, page_str)
        self.restoreState()


def build_timesheet_pdf(output_paths):
    target_primary = output_paths[0]
    
    # Printable width: 612 - 72 = 540 pt
    doc = SimpleDocTemplate(
        target_primary,
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=38,
        bottomMargin=46,
    )

    styles = getSampleStyleSheet()

    # Custom color palette
    NAVY = colors.HexColor("#0F172A")
    SLATE = colors.HexColor("#334155")
    MUTED = colors.HexColor("#64748B")
    AMBER = colors.HexColor("#D97706")
    BG_LIGHT = colors.HexColor("#F8FAFC")
    BG_ACCENT = colors.HexColor("#FEF3C7")
    BG_GREEN = colors.HexColor("#ECFDF5")
    BORDER_COLOR = colors.HexColor("#CBD5E1")
    LINE_BORDER = colors.HexColor("#E2E8F0")
    GREEN = colors.HexColor("#059669")

    # Typography styles
    style_cover_badge = ParagraphStyle(
        "CoverBadge",
        fontName="Helvetica-Bold",
        fontSize=8.5,
        leading=11,
        textColor=AMBER,
        spaceAfter=2,
    )

    style_title = ParagraphStyle(
        "DocTitle",
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=22,
        textColor=NAVY,
        spaceAfter=3,
    )

    style_subtitle = ParagraphStyle(
        "DocSubtitle",
        fontName="Helvetica",
        fontSize=8.5,
        leading=12.5,
        textColor=MUTED,
        spaceAfter=8,
    )

    style_h1 = ParagraphStyle(
        "SectionH1",
        fontName="Helvetica-Bold",
        fontSize=10.5,
        leading=14,
        textColor=NAVY,
        spaceBefore=6,
        spaceAfter=3,
        keepWithNext=True,
    )

    style_body = ParagraphStyle(
        "BodyDark",
        fontName="Helvetica",
        fontSize=7.8,
        leading=11,
        textColor=SLATE,
    )

    style_table_header = ParagraphStyle(
        "TableHeader",
        fontName="Helvetica-Bold",
        fontSize=7.8,
        leading=10,
        textColor=colors.white,
    )

    style_table_cell = ParagraphStyle(
        "TableCell",
        fontName="Helvetica",
        fontSize=7.4,
        leading=10,
        textColor=SLATE,
    )

    style_table_cell_bold = ParagraphStyle(
        "TableCellBold",
        fontName="Helvetica-Bold",
        fontSize=7.4,
        leading=10,
        textColor=NAVY,
    )

    style_table_cell_amber = ParagraphStyle(
        "TableCellAmber",
        fontName="Helvetica-Bold",
        fontSize=7.5,
        leading=10,
        textColor=AMBER,
    )

    style_table_cell_green = ParagraphStyle(
        "TableCellGreen",
        fontName="Helvetica-Bold",
        fontSize=7.5,
        leading=10,
        textColor=GREEN,
    )

    style_table_cell_right = ParagraphStyle(
        "TableCellRight",
        fontName="Helvetica-Bold",
        fontSize=7.5,
        leading=10,
        textColor=NAVY,
        alignment=2,
    )

    style_subtotal_label = ParagraphStyle(
        "SubtotalLabel",
        fontName="Helvetica-Bold",
        fontSize=7.8,
        leading=10,
        textColor=NAVY,
    )

    style_subtotal_val = ParagraphStyle(
        "SubtotalVal",
        fontName="Helvetica-Bold",
        fontSize=8,
        leading=10,
        textColor=AMBER,
        alignment=2,
    )

    style_total_highlight = ParagraphStyle(
        "TotalHighlight",
        fontName="Helvetica-Bold",
        fontSize=8.5,
        leading=11,
        textColor=GREEN,
        alignment=2,
    )

    story = []

    # =============================================================
    # PAGE 1: EXECUTIVE SUMMARY, WORKSTREAM OVERVIEW & PHASE 1
    # =============================================================
    story.append(Paragraph("KMK ENTERPRISES  *  LAZY BIRYANI PLATFORM", style_cover_badge))
    story.append(Paragraph("Engineering Timesheet & Scope Delivery Report", style_title))
    story.append(Paragraph(
        "Comprehensive 70-Hour Itemized Activity Log covering UI/UX Research, Storefront Architecture, Supabase Database, HDFC SmartGateway Integration, Bank Compliance Testing, and Handover.",
        style_subtitle
    ))

    # Project Overview Table
    summary_data = [
        [
            Paragraph("Client Entity", style_table_cell_bold),
            Paragraph("KMK Enterprises (Lazy Biryani)", style_table_cell),
            Paragraph("Total Billed Hours", style_table_cell_bold),
            Paragraph("70.00 Hours (Itemized)", style_table_cell_amber),
        ],
        [
            Paragraph("Primary Tech Stack", style_table_cell_bold),
            Paragraph("Next.js 16, React 19, TypeScript, TailwindCSS", style_table_cell),
            Paragraph("Database / Auth", style_table_cell_bold),
            Paragraph("Supabase PostgreSQL + RLS + Triggers", style_table_cell),
        ],
        [
            Paragraph("Payment Gateway", style_table_cell_bold),
            Paragraph("HDFC SmartGateway (UPI, Cards, NetBanking)", style_table_cell),
            Paragraph("Hosting Environment", style_table_cell_bold),
            Paragraph("Hostinger VPS / Node.js Standalone SSR", style_table_cell),
        ],
        [
            Paragraph("Compliance Status", style_table_cell_bold),
            Paragraph("Bank Underwriting Cleared (40+ Test Cases)", style_table_cell_green),
            Paragraph("Engagement Date", style_table_cell_bold),
            Paragraph("October 2026", style_table_cell),
        ],
    ]

    t_summary = Table(summary_data, colWidths=[105, 165, 105, 165])
    t_summary.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), BG_LIGHT),
        ('BOX', (0, 0), (-1, -1), 1, BORDER_COLOR),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, LINE_BORDER),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_summary)
    story.append(Spacer(1, 8))

    # Workstream Overview Table
    story.append(Paragraph("1. High-Level Summary by Project Workstream", style_h1))
    
    workstream_data = [
        [
            Paragraph("Workstream / Milestone", style_table_header),
            Paragraph("Core Responsibilities & Deliverables", style_table_header),
            Paragraph("Hours", style_table_header),
            Paragraph("% Total", style_table_header),
        ],
        [
            Paragraph("Phase 1: Discovery & UI/UX Research", style_table_cell_bold),
            Paragraph("Competitive meal-kit teardown, persona journeys, design system, AI imagery pipeline", style_table_cell),
            Paragraph("8.0 hrs", style_table_cell_bold),
            Paragraph("11.4%", style_table_cell),
        ],
        [
            Paragraph("Phase 2: Storefront & Frontend Engineering", style_table_cell_bold),
            Paragraph("Next.js 16 app, landing sections, interactive menu, persistent cart, checkout & address", style_table_cell),
            Paragraph("18.5 hrs", style_table_cell_bold),
            Paragraph("26.4%", style_table_cell),
        ],
        [
            Paragraph("Phase 3: Backend Infrastructure & Auth", style_table_cell_bold),
            Paragraph("Supabase schema, RLS security policies, auth triggers, customer dashboard, admin portal", style_table_cell),
            Paragraph("13.5 hrs", style_table_cell_bold),
            Paragraph("19.3%", style_table_cell),
        ],
        [
            Paragraph("Phase 4: HDFC SmartGateway Payment Flow", style_table_cell_bold),
            Paragraph("Order checkout API, HMAC-SHA512 hashing, GET/POST callback engine, status inquiry route", style_table_cell),
            Paragraph("14.0 hrs", style_table_cell_bold),
            Paragraph("20.0%", style_table_cell),
        ],
        [
            Paragraph("Phase 5: Bank Compliance & Audit Evidence", style_table_cell_bold),
            Paragraph("Statutory merchant legal policies, 38+ simulated bank test cases, failed receipt fix, master logs", style_table_cell),
            Paragraph("9.0 hrs", style_table_cell_bold),
            Paragraph("12.9%", style_table_cell),
        ],
        [
            Paragraph("Phase 6: Cloud Deployment & Handover", style_table_cell_bold),
            Paragraph("Hostinger server.js runtime, hydration hardening, 6-page handover PDF, credential pack", style_table_cell),
            Paragraph("7.0 hrs", style_table_cell_bold),
            Paragraph("10.0%", style_table_cell),
        ],
        [
            Paragraph("<b>Total Project Effort</b>", style_subtotal_label),
            Paragraph("<b>Complete Full-Stack Delivery across all 6 Phases</b>", style_table_cell_bold),
            Paragraph("70.0 hrs", style_subtotal_val),
            Paragraph("100.0%", style_subtotal_val),
        ],
    ]

    t_workstream = Table(workstream_data, colWidths=[150, 260, 65, 65])
    t_workstream.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('BOX', (0, 0), (-1, -1), 1, BORDER_COLOR),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, LINE_BORDER),
        ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.white, BG_LIGHT]),
        ('BACKGROUND', (0, -1), (-1, -1), BG_ACCENT),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_workstream)
    story.append(Spacer(1, 8))

    # Phase 1 Table
    story.append(Paragraph("2. Phase 1: Discovery, UI/UX Research & Generative Assets (8.0 Hours)", style_h1))
    
    p1_data = [
        [
            Paragraph("ID", style_table_header),
            Paragraph("Task & Scope Breakdown", style_table_header),
            Paragraph("Detailed Technical Deliverables", style_table_header),
            Paragraph("Hours", style_table_header),
        ],
        [
            Paragraph("1.1", style_table_cell_bold),
            Paragraph("Market Research & Persona Workflows", style_table_cell_bold),
            Paragraph("Analyzed direct-to-consumer biryani meal-kit competitors and college hostel meal behaviors. Mapped high-conversion funnel: Landing &rarr; Spice Selection &rarr; Cart &rarr; Address &rarr; HDFC Gateway &rarr; Order Confirmation.", style_table_cell),
            Paragraph("2.5 hrs", style_table_cell_right),
        ],
        [
            Paragraph("1.2", style_table_cell_bold),
            Paragraph("Information Architecture & Wireframes", style_table_cell_bold),
            Paragraph("Designed page hierarchy, mobile-first layouts, responsive touch interactions, cart drawer navigation, and direct bank redirection flows to prevent checkout drop-offs.", style_table_cell),
            Paragraph("2.5 hrs", style_table_cell_right),
        ],
        [
            Paragraph("1.3", style_table_cell_bold),
            Paragraph("Visual Design System & Components", style_table_cell_bold),
            Paragraph("Crafted cohesive neo-brutalist styling: curated color tokens, typography scales, high-contrast borders, custom BrutalistButton, BrutalistCard, and Polaroid photo display frames.", style_table_cell),
            Paragraph("1.5 hrs", style_table_cell_right),
        ],
        [
            Paragraph("1.4", style_table_cell_bold),
            Paragraph("Generative Asset Creation Pipeline", style_table_cell_bold),
            Paragraph("Authored automated Node.js Gemini image generation script (generate-images.mjs). Produced bespoke photographic visuals for 4 biryani meal kits, hostel preparation steps, and student lifestyle proof.", style_table_cell),
            Paragraph("1.5 hrs", style_table_cell_right),
        ],
        [
            Paragraph("<b>Phase 1 Total Effort</b>", style_subtotal_label),
            Paragraph("", style_table_cell),
            Paragraph("<b>Discovery, UI/UX Research & Asset Delivery Complete</b>", style_table_cell_bold),
            Paragraph("8.0 hrs", style_subtotal_val),
        ],
    ]

    t_p1 = Table(p1_data, colWidths=[25, 145, 310, 60])
    t_p1.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('BOX', (0, 0), (-1, -1), 1, BORDER_COLOR),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, LINE_BORDER),
        ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.white, BG_LIGHT]),
        ('BACKGROUND', (0, -1), (-1, -1), BG_ACCENT),
        ('SPAN', (0, -1), (1, -1)),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_p1)

    # =============================================================
    # PAGE 2: PHASE 2 (STOREFRONT) & PHASE 3 (BACKEND/AUTH)
    # =============================================================
    story.append(PageBreak())

    story.append(Paragraph("3. Phase 2: Storefront & Frontend Engineering (18.5 Hours)", style_h1))
    
    p2_data = [
        [
            Paragraph("ID", style_table_header),
            Paragraph("Task & Scope Breakdown", style_table_header),
            Paragraph("Detailed Technical Deliverables", style_table_header),
            Paragraph("Hours", style_table_header),
        ],
        [
            Paragraph("2.1", style_table_cell_bold),
            Paragraph("Next.js 16 Setup & App Architecture", style_table_cell_bold),
            Paragraph("Initialized Next.js 16 App Router boilerplate, configured TypeScript strict mode, TailwindCSS utilities, Google Geist variable fonts, and responsive layout foundations.", style_table_cell),
            Paragraph("2.5 hrs", style_table_cell_right),
        ],
        [
            Paragraph("2.2", style_table_cell_bold),
            Paragraph("Interactive Landing Page Modules", style_table_cell_bold),
            Paragraph("Built Hero Section with CTA anchors, Social Proof badge strip, 3-step 'How It Works' cooking guide, Reality Check comparison table, dynamic customer reviews, and responsive footer.", style_table_cell),
            Paragraph("5.0 hrs", style_table_cell_right),
        ],
        [
            Paragraph("2.3", style_table_cell_bold),
            Paragraph("Product Catalog & Menu Page", style_table_cell_bold),
            Paragraph("Created dynamic meal-kit storefront (/menu) displaying kit contents, 1-to-5 flame spice indicators, original vs discounted pricing tags, and real-time out-of-stock badges.", style_table_cell),
            Paragraph("3.0 hrs", style_table_cell_right),
        ],
        [
            Paragraph("2.4", style_table_cell_bold),
            Paragraph("Persistent Cart State (CartContext)", style_table_cell_bold),
            Paragraph("Engineered React Context provider with local storage synchronization, quantity increments, live subtotal computation, free shipping threshold bar, and sliding checkout drawer (/cart).", style_table_cell),
            Paragraph("3.5 hrs", style_table_cell_right),
        ],
        [
            Paragraph("2.5", style_table_cell_bold),
            Paragraph("Checkout Workflow & Address Form", style_table_cell_bold),
            Paragraph("Implemented client-side validated shipping form (name, phone, PIN code, hostel block/room, landmark, notes), with standardized order ID generation (LB...) satisfying bank format guidelines.", style_table_cell),
            Paragraph("3.0 hrs", style_table_cell_right),
        ],
        [
            Paragraph("2.6", style_table_cell_bold),
            Paragraph("Customer Orders Dashboard", style_table_cell_bold),
            Paragraph("Developed customer order history portal (/orders) with chronological feed, live fulfillment badges (Pending, Preparing, Out for Delivery, Delivered), and gateway reference numbers.", style_table_cell),
            Paragraph("1.5 hrs", style_table_cell_right),
        ],
        [
            Paragraph("<b>Phase 2 Total Effort</b>", style_subtotal_label),
            Paragraph("", style_table_cell),
            Paragraph("<b>Storefront & Complete Frontend UI/UX Implemented</b>", style_table_cell_bold),
            Paragraph("18.5 hrs", style_subtotal_val),
        ],
    ]

    t_p2 = Table(p2_data, colWidths=[25, 145, 310, 60])
    t_p2.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('BOX', (0, 0), (-1, -1), 1, BORDER_COLOR),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, LINE_BORDER),
        ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.white, BG_LIGHT]),
        ('BACKGROUND', (0, -1), (-1, -1), BG_ACCENT),
        ('SPAN', (0, -1), (1, -1)),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_p2)
    story.append(Spacer(1, 8))

    # Phase 3 Table
    story.append(Paragraph("4. Phase 3: Backend Infrastructure, Database & Authentication (13.5 Hours)", style_h1))
    
    p3_data = [
        [
            Paragraph("ID", style_table_header),
            Paragraph("Task & Scope Breakdown", style_table_header),
            Paragraph("Detailed Technical Deliverables", style_table_header),
            Paragraph("Hours", style_table_header),
        ],
        [
            Paragraph("3.1", style_table_cell_bold),
            Paragraph("Supabase PostgreSQL Schema Setup", style_table_cell_bold),
            Paragraph("Architected database schemas in Supabase for products, profiles, and orders tables. Implemented foreign keys, constraints, JSONB item snapshots, and B-Tree indexes on gateway order keys.", style_table_cell),
            Paragraph("3.0 hrs", style_table_cell_right),
        ],
        [
            Paragraph("3.2", style_table_cell_bold),
            Paragraph("Row Level Security (RLS) Policies", style_table_cell_bold),
            Paragraph("Engineered granular RLS policies ensuring customers can only query/insert their own records (auth.uid() = user_id), while enabling administrative bypass via secure Service Role API routes.", style_table_cell),
            Paragraph("2.5 hrs", style_table_cell_right),
        ],
        [
            Paragraph("3.3", style_table_cell_bold),
            Paragraph("Database Triggers & Stored Procedures", style_table_cell_bold),
            Paragraph("Created PL/pgSQL stored function handle_new_user listening to AFTER INSERT on auth.users to automatically instantiate customer profiles with emails and default user roles.", style_table_cell),
            Paragraph("1.5 hrs", style_table_cell_right),
        ],
        [
            Paragraph("3.4", style_table_cell_bold),
            Paragraph("Authentication & Session Management", style_table_cell_bold),
            Paragraph("Implemented Supabase Auth integration (/login, /reset-password), email verification handlers, session persistence listeners, and instant demo login bypass for frictionless evaluation.", style_table_cell),
            Paragraph("3.5 hrs", style_table_cell_right),
        ],
        [
            Paragraph("3.5", style_table_cell_bold),
            Paragraph("Admin Backoffice & Catalog Manager", style_table_cell_bold),
            Paragraph("Developed administrative control panel (/admin) for live order tracking, status progression toggles, and catalog management API (/admin/products) for on-the-fly meal kit price updates.", style_table_cell),
            Paragraph("3.0 hrs", style_table_cell_right),
        ],
        [
            Paragraph("<b>Phase 3 Total Effort</b>", style_subtotal_label),
            Paragraph("", style_table_cell),
            Paragraph("<b>Cloud PostgreSQL, Security Policies & Auth Fully Active</b>", style_table_cell_bold),
            Paragraph("13.5 hrs", style_subtotal_val),
        ],
    ]

    t_p3 = Table(p3_data, colWidths=[25, 145, 310, 60])
    t_p3.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('BOX', (0, 0), (-1, -1), 1, BORDER_COLOR),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, LINE_BORDER),
        ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.white, BG_LIGHT]),
        ('BACKGROUND', (0, -1), (-1, -1), BG_ACCENT),
        ('SPAN', (0, -1), (1, -1)),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_p3)

    # =============================================================
    # PAGE 3: PHASE 4 (PAYMENTS) & PHASE 5 (COMPLIANCE)
    # =============================================================
    story.append(PageBreak())

    story.append(Paragraph("5. Phase 4: HDFC SmartGateway Payment Integration (14.0 Hours)", style_h1))
    
    p4_data = [
        [
            Paragraph("ID", style_table_header),
            Paragraph("Task & Scope Breakdown", style_table_header),
            Paragraph("Detailed Technical Deliverables", style_table_header),
            Paragraph("Hours", style_table_header),
        ],
        [
            Paragraph("4.1", style_table_cell_bold),
            Paragraph("Gateway Engine & HMAC-SHA512 Hashes", style_table_cell_bold),
            Paragraph("Engineered server-side SmartGateway core (smartgateway.ts): cryptographic checksum hashing using Response Keys, merchant ID validation, and dynamic switching between UAT sandbox and live URLs.", style_table_cell),
            Paragraph("2.5 hrs", style_table_cell_right),
        ],
        [
            Paragraph("4.2", style_table_cell_bold),
            Paragraph("Server Order Generation & Direct Flow", style_table_cell_bold),
            Paragraph("Built /api/payment/smartgateway/create-order API route formatting transaction amounts in paise, generating secure merchant transaction IDs, and initiating direct redirect to HDFC's checkout engine.", style_table_cell),
            Paragraph("3.0 hrs", style_table_cell_right),
        ],
        [
            Paragraph("4.3", style_table_cell_bold),
            Paragraph("Dual-Protocol Return URL Parser", style_table_cell_bold),
            Paragraph("Constructed flexible payment return controller (/payment/response) supporting both HTTP POST form payloads and GET URL query strings with automatic trailing-slash route normalization.", style_table_cell),
            Paragraph("3.0 hrs", style_table_cell_right),
        ],
        [
            Paragraph("4.4", style_table_cell_bold),
            Paragraph("Payment Verification & Webhooks", style_table_cell_bold),
            Paragraph("Developed /api/payment/smartgateway/verify-payment and webhook receiver. Validated bank checksum responses, prevented duplicate event replay, and updated order payment statuses in real time.", style_table_cell),
            Paragraph("2.5 hrs", style_table_cell_right),
        ],
        [
            Paragraph("4.5", style_table_cell_bold),
            Paragraph("Server-to-Server Order Status Inquiry", style_table_cell_bold),
            Paragraph("Built /api/payment/smartgateway/order-status inquiry route to actively query HDFC's gateway servers for abandoned sessions or delayed UPI payments, automatically reconciling pending transactions.", style_table_cell),
            Paragraph("3.0 hrs", style_table_cell_right),
        ],
        [
            Paragraph("<b>Phase 4 Total Effort</b>", style_subtotal_label),
            Paragraph("", style_table_cell),
            Paragraph("<b>End-to-End HDFC Payment Gateway Integration Completed</b>", style_table_cell_bold),
            Paragraph("14.0 hrs", style_subtotal_val),
        ],
    ]

    t_p4 = Table(p4_data, colWidths=[25, 145, 310, 60])
    t_p4.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('BOX', (0, 0), (-1, -1), 1, BORDER_COLOR),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, LINE_BORDER),
        ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.white, BG_LIGHT]),
        ('BACKGROUND', (0, -1), (-1, -1), BG_ACCENT),
        ('SPAN', (0, -1), (1, -1)),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_p4)
    story.append(Spacer(1, 8))

    # Phase 5 Table
    story.append(Paragraph("6. Phase 5: Bank Compliance, Simulation Testing & Underwriting Evidence (9.0 Hours)", style_h1))
    
    p5_data = [
        [
            Paragraph("ID", style_table_header),
            Paragraph("Task & Scope Breakdown", style_table_header),
            Paragraph("Detailed Technical Deliverables", style_table_header),
            Paragraph("Hours", style_table_header),
        ],
        [
            Paragraph("5.1", style_table_cell_bold),
            Paragraph("Statutory Merchant Policy Pages", style_table_cell_bold),
            Paragraph("Authored and published 4 legal policy pages compliant with Indian payment banking standards: Terms & Conditions (/terms), Privacy Policy (/privacy), Shipping Policy (/shipping), and Refund/Return Policy (/returns).", style_table_cell),
            Paragraph("2.5 hrs", style_table_cell_right),
        ],
        [
            Paragraph("5.2", style_table_cell_bold),
            Paragraph("Simulated Gateway Transaction Testing", style_table_cell_bold),
            Paragraph("Executed 38+ end-to-end simulated transaction cases in sandbox environment across UPI, Debit/Credit Cards, and NetBanking verifying CHARGED, AUTHORIZATION_FAILED, and ABANDONED states.", style_table_cell),
            Paragraph("3.0 hrs", style_table_cell_right),
        ],
        [
            Paragraph("5.3", style_table_cell_bold),
            Paragraph("Receipt Zero-Balance Bug Remediation", style_table_cell_bold),
            Paragraph("Fixed critical bank compliance defect where failed or cancelled transactions displayed charged amounts on receipt screens. Enforced correct zero-charge state rendering and failure messaging.", style_table_cell),
            Paragraph("1.5 hrs", style_table_cell_right),
        ],
        [
            Paragraph("5.4", style_table_cell_bold),
            Paragraph("Master Audit Evidence Compilation", style_table_cell_bold),
            Paragraph("Synthesized simulated transaction data into structured audit evidence (Order_Transactions_Master.csv / .xlsx) with timestamps, payment statuses, and product details for bank underwriting approval.", style_table_cell),
            Paragraph("2.0 hrs", style_table_cell_right),
        ],
        [
            Paragraph("<b>Phase 5 Total Effort</b>", style_subtotal_label),
            Paragraph("", style_table_cell),
            Paragraph("<b>Bank Compliance Audit Cleared & Master Evidence Delivered</b>", style_table_cell_bold),
            Paragraph("9.0 hrs", style_subtotal_val),
        ],
    ]

    t_p5 = Table(p5_data, colWidths=[25, 145, 310, 60])
    t_p5.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('BOX', (0, 0), (-1, -1), 1, BORDER_COLOR),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, LINE_BORDER),
        ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.white, BG_LIGHT]),
        ('BACKGROUND', (0, -1), (-1, -1), BG_ACCENT),
        ('SPAN', (0, -1), (1, -1)),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_p5)

    # =============================================================
    # PAGE 4: PHASE 6, RECONCILIATION, DELIVERABLES & SIGN-OFF
    # =============================================================
    story.append(PageBreak())

    story.append(Paragraph("7. Phase 6: Cloud Deployment, Hardening & Handover (7.0 Hours)", style_h1))
    
    p6_data = [
        [
            Paragraph("ID", style_table_header),
            Paragraph("Task & Scope Breakdown", style_table_header),
            Paragraph("Detailed Technical Deliverables", style_table_header),
            Paragraph("Hours", style_table_header),
        ],
        [
            Paragraph("6.1", style_table_cell_bold),
            Paragraph("Hostinger Node.js Standalone Setup", style_table_cell_bold),
            Paragraph("Configured Next.js standalone SSR build, implemented custom server.js entry point, resolved Hostinger static CSS file paths, and disabled external image optimization for stable serverless execution.", style_table_cell),
            Paragraph("2.5 hrs", style_table_cell_right),
        ],
        [
            Paragraph("6.2", style_table_cell_bold),
            Paragraph("Hydration Hardening & Bug Fixes", style_table_cell_bold),
            Paragraph("Fixed browser extension hydration mismatches, handled React 19 mounted state timing on cart drawer, and resolved admin order view auto-reload edge cases.", style_table_cell),
            Paragraph("1.5 hrs", style_table_cell_right),
        ],
        [
            Paragraph("6.3", style_table_cell_bold),
            Paragraph("Automated PDF Technical Report", style_table_cell_bold),
            Paragraph("Developed Python ReportLab PDF compilation script (generate_client_report_pdf.py) and generated the 6-page comprehensive Client Handover and Operations Manual.", style_table_cell),
            Paragraph("2.0 hrs", style_table_cell_right),
        ],
        [
            Paragraph("6.4", style_table_cell_bold),
            Paragraph("Client Handover & Production Config", style_table_cell_bold),
            Paragraph("Organized production environment keys (.env.local), Supabase database ownership transfer checklist, and provided merchant operations runbook for kitchen order management.", style_table_cell),
            Paragraph("1.0 hr", style_table_cell_right),
        ],
        [
            Paragraph("<b>Phase 6 Total Effort</b>", style_subtotal_label),
            Paragraph("", style_table_cell),
            Paragraph("<b>Production Server Live & Complete Client Handover Finalized</b>", style_table_cell_bold),
            Paragraph("7.0 hrs", style_subtotal_val),
        ],
    ]

    t_p6 = Table(p6_data, colWidths=[25, 145, 310, 60])
    t_p6.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('BOX', (0, 0), (-1, -1), 1, BORDER_COLOR),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, LINE_BORDER),
        ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.white, BG_LIGHT]),
        ('BACKGROUND', (0, -1), (-1, -1), BG_ACCENT),
        ('SPAN', (0, -1), (1, -1)),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_p6)
    story.append(Spacer(1, 10))

    # Mathematical Verification & Hours Summary
    story.append(Paragraph("8. Mathematical Effort Reconciliation & Handover Checklist", style_h1))
    
    reconcile_data = [
        [
            Paragraph("Phase 1: Discovery & UI/UX Research", style_table_cell_bold),
            Paragraph("8.00 hrs", style_table_cell_right),
            Paragraph("Phase 4: HDFC Payment Flow", style_table_cell_bold),
            Paragraph("14.00 hrs", style_table_cell_right),
        ],
        [
            Paragraph("Phase 2: Storefront & Frontend", style_table_cell_bold),
            Paragraph("18.50 hrs", style_table_cell_right),
            Paragraph("Phase 5: Bank Compliance & Audit", style_table_cell_bold),
            Paragraph("9.00 hrs", style_table_cell_right),
        ],
        [
            Paragraph("Phase 3: Supabase Backend & Auth", style_table_cell_bold),
            Paragraph("13.50 hrs", style_table_cell_right),
            Paragraph("Phase 6: Cloud Deployment & Handover", style_table_cell_bold),
            Paragraph("7.00 hrs", style_table_cell_right),
        ],
        [
            Paragraph("<b>Subtotal (Phases 1 to 3)</b>", style_subtotal_label),
            Paragraph("<b>40.00 hrs</b>", style_subtotal_val),
            Paragraph("<b>Subtotal (Phases 4 to 6)</b>", style_subtotal_label),
            Paragraph("<b>30.00 hrs</b>", style_subtotal_val),
        ],
        [
            Paragraph("<b>TOTAL CUMULATIVE PROJECT BILLED EFFORT:</b>", style_table_cell_bold),
            Paragraph("", style_table_cell),
            Paragraph("<b>VERIFIED EXACT SUM:</b>", style_subtotal_label),
            Paragraph("<b>70.00 Hours (100.0%)</b>", style_total_highlight),
        ],
    ]

    t_reconcile = Table(reconcile_data, colWidths=[155, 105, 150, 130])
    t_reconcile.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 2), BG_LIGHT),
        ('BACKGROUND', (0, 3), (-1, 3), BG_ACCENT),
        ('BACKGROUND', (0, 4), (-1, 4), BG_GREEN),
        ('SPAN', (0, 4), (1, 4)),
        ('BOX', (0, 0), (-1, -1), 1, BORDER_COLOR),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, LINE_BORDER),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_reconcile)
    story.append(Spacer(1, 10))

    # Formal Acceptance Sign-Off Block
    story.append(Paragraph("9. Formal Project Delivery Acceptance", style_h1))
    story.append(Paragraph(
        "By signing below, the Client representative confirms that all technical modules, database schemas, payment gateway flows, compliance pages, and deliverables totaling 70.0 hours of engineering effort have been demonstrated, verified, and accepted in satisfactory working condition.",
        style_body
    ))
    story.append(Spacer(1, 6))

    signoff_data = [
        [
            Paragraph("Prepared & Delivered By", style_table_header),
            Paragraph("Accepted & Received By", style_table_header),
        ],
        [
            Paragraph(
                "<b>Lead Full-Stack Engineer</b><br/><br/>"
                "Signature: _____________________________________<br/><br/>"
                "Name: Rathnavel Karthi<br/>"
                "Role: Lead Full-Stack Engineer / Solution Architect<br/>"
                "Date: October 2026",
                style_table_cell
            ),
            Paragraph(
                "<b>Client Representative / Authorized Signatory</b><br/><br/>"
                "Signature: _____________________________________<br/><br/>"
                "Name: __________________________________________<br/>"
                "Title / Company: KMK Enterprises (Lazy Biryani)<br/>"
                "Date: __________________________________________",
                style_table_cell
            ),
        ],
    ]

    t_signoff = Table(signoff_data, colWidths=[270, 270])
    t_signoff.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('BOX', (0, 0), (-1, -1), 1, BORDER_COLOR),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, LINE_BORDER),
        ('BACKGROUND', (0, 1), (-1, 1), colors.white),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(t_signoff)

    # Build the document
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Generated primary PDF: {target_primary}")

    # Copy to additional destinations if requested
    for extra_path in output_paths[1:]:
        import shutil
        shutil.copyfile(target_primary, extra_path)
        print(f"Copied to: {extra_path}")

if __name__ == '__main__':
    outputs = [
        r"c:\Users\rathn\OneDrive\Pictures\lazybriyani\Lazy_Biryani_70_Hours_Project_Timesheet_Report.pdf",
        r"c:\Users\rathn\OneDrive\Pictures\lazybriyani\lazy-biryani\Lazy_Biryani_70_Hours_Project_Timesheet_Report.pdf"
    ]
    build_timesheet_pdf(outputs)
