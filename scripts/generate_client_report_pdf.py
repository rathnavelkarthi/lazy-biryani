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
    Two-pass canvas to dynamically compute and print total page count 'Page X of Y'
    along with running professional header and footer.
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
            self.drawRightString(w - 36, h - 26, "TECHNICAL HANDOVER & CLIENT SPECIFICATION REPORT")
            self.setStrokeColor(colors.HexColor("#CBD5E1"))
            self.setLineWidth(0.75)
            self.line(36, h - 30, w - 36, h - 30)

        # Running Footer (all pages)
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.75)
        self.line(36, 38, w - 36, 38)

        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748B"))
        self.drawString(36, 26, "CONFIDENTIAL  *  PREPARED FOR CLIENT DELIVERY  *  SEPTEMBER 2026")
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(w - 36, 26, page_str)
        self.restoreState()


def build_pdf(output_path):
    # Printable width: 612 - 72 = 540 pt
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=40,
        bottomMargin=46,
    )

    styles = getSampleStyleSheet()

    # Custom palette
    NAVY = colors.HexColor("#0F172A")
    SLATE = colors.HexColor("#334155")
    MUTED = colors.HexColor("#64748B")
    AMBER = colors.HexColor("#D97706")
    BG_LIGHT = colors.HexColor("#F8FAFC")
    BORDER_COLOR = colors.HexColor("#CBD5E1")
    LINE_BORDER = colors.HexColor("#E2E8F0")
    GREEN = colors.HexColor("#059669")

    # Typography styles
    style_cover_badge = ParagraphStyle(
        "CoverBadge",
        fontName="Helvetica-Bold",
        fontSize=9,
        leading=11,
        textColor=AMBER,
    )

    style_title = ParagraphStyle(
        "DocTitle",
        fontName="Helvetica-Bold",
        fontSize=20,
        leading=24,
        textColor=NAVY,
        spaceAfter=3,
    )

    style_subtitle = ParagraphStyle(
        "DocSubtitle",
        fontName="Helvetica",
        fontSize=9.5,
        leading=13.5,
        textColor=SLATE,
        spaceAfter=10,
    )

    style_h1 = ParagraphStyle(
        "SectionH1",
        fontName="Helvetica-Bold",
        fontSize=11.5,
        leading=15,
        textColor=NAVY,
        spaceBefore=8,
        spaceAfter=5,
        keepWithNext=True,
    )

    style_h2 = ParagraphStyle(
        "SectionH2",
        fontName="Helvetica-Bold",
        fontSize=9.5,
        leading=13,
        textColor=NAVY,
        spaceBefore=7,
        spaceAfter=4,
        keepWithNext=True,
    )

    style_body = ParagraphStyle(
        "BodyDark",
        fontName="Helvetica",
        fontSize=8.2,
        leading=11.5,
        textColor=SLATE,
    )

    style_table_header = ParagraphStyle(
        "TableHeader",
        fontName="Helvetica-Bold",
        fontSize=8,
        leading=10.5,
        textColor=colors.white,
    )

    style_table_cell = ParagraphStyle(
        "TableCell",
        fontName="Helvetica",
        fontSize=7.8,
        leading=10.5,
        textColor=SLATE,
    )

    style_table_cell_bold = ParagraphStyle(
        "TableCellBold",
        fontName="Helvetica-Bold",
        fontSize=7.8,
        leading=10.5,
        textColor=NAVY,
    )

    style_table_cell_amber = ParagraphStyle(
        "TableCellAmber",
        fontName="Helvetica-Bold",
        fontSize=7.8,
        leading=10.5,
        textColor=AMBER,
    )

    style_table_cell_green = ParagraphStyle(
        "TableCellGreen",
        fontName="Helvetica-Bold",
        fontSize=7.8,
        leading=10.5,
        textColor=GREEN,
    )

    story = []

    # =============================================================
    # PAGE 1: EXECUTIVE SUMMARY & DEVELOPMENT TIMELINE
    # =============================================================
    story.append(Paragraph("PROJECT HANDOVER & TECHNICAL SPECIFICATION REPORT", style_cover_badge))
    story.append(Paragraph("Lazy Biryani E-Commerce Platform", style_title))
    story.append(Paragraph("Full-Stack Next.js 16 Web Application, Supabase Cloud Database, and HDFC SmartGateway Integration", style_subtitle))

    # Summary table
    summary_data = [
        [
            Paragraph("Client Entity", style_table_cell_bold),
            Paragraph("KMK Enterprises (Brand: Lazy Biryani)", style_table_cell),
            Paragraph("Total Duration", style_table_cell_bold),
            Paragraph("5 Months (Apr 15 - Sep 17, 2026)", style_table_cell_amber),
        ],
        [
            Paragraph("Technology Stack", style_table_cell_bold),
            Paragraph("Next.js 16 (App Router), React 19, TypeScript, TailwindCSS", style_table_cell),
            Paragraph("Codebase Volume", style_table_cell_bold),
            Paragraph("78 Source Files | 8,013 Lines Added", style_table_cell),
        ],
        [
            Paragraph("Database / Backend", style_table_cell_bold),
            Paragraph("Supabase Managed PostgreSQL + Row Level Security (RLS)", style_table_cell),
            Paragraph("Version Commits", style_table_cell_bold),
            Paragraph("26 Versioned Milestone Commits", style_table_cell),
        ],
        [
            Paragraph("Payment Gateway", style_table_cell_bold),
            Paragraph("HDFC SmartGateway (Direct Checkout, Live & UAT)", style_table_cell),
            Paragraph("Hosting Environment", style_table_cell_bold),
            Paragraph("Hostinger VPS / Node.js Standalone Server", style_table_cell),
        ],
        [
            Paragraph("Compliance Status", style_table_cell_bold),
            Paragraph("Audit Cleared: Mandatory Policies + 40 Test Cases Master Log", style_table_cell_green),
            Paragraph("Report Date", style_table_cell_bold),
            Paragraph("September 2026", style_table_cell),
        ],
    ]

    t_summary = Table(summary_data, colWidths=[110, 160, 110, 160])
    t_summary.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), BG_LIGHT),
        ('BOX', (0, 0), (-1, -1), 1, BORDER_COLOR),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, LINE_BORDER),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(t_summary)
    story.append(Spacer(1, 10))

    # SECTION 1: TIMELINE
    story.append(Paragraph("1. Project Timeline and Development Effort", style_h1))
    story.append(Paragraph(
        "Development spanned 5 full months from April 15, 2026 to September 17, 2026, comprising approximately 22 active weeks of engineering, payment gateway integration, and bank compliance underwriting. The engagement progressed through four structured phases:",
        style_body
    ))
    story.append(Spacer(1, 6))

    timeline_data = [
        [
            Paragraph("Phase / Period", style_table_header),
            Paragraph("Focus Area", style_table_header),
            Paragraph("Core Deliverables & Engineering Work", style_table_header),
            Paragraph("Status", style_table_header),
        ],
        [
            Paragraph("Phase 1<br/><font color='#64748B'>Apr 15 - Apr 20</font>", style_table_cell_bold),
            Paragraph("Platform Foundation & Storefront Setup", style_table_cell_bold),
            Paragraph("Initialized Next.js 16 App Router architecture, UI components, cart context, product catalog, and Hostinger standalone server deployment wrapper (server.js).", style_table_cell),
            Paragraph("Completed", style_table_cell_green),
        ],
        [
            Paragraph("Phase 2<br/><font color='#64748B'>Jul 20 - Jul 22</font>", style_table_cell_bold),
            Paragraph("Supabase Database & Authentication", style_table_cell_bold),
            Paragraph("Implemented Supabase PostgreSQL schema, Row Level Security (RLS) policies, automatic profile trigger, user login/signup, password reset, and admin backoffice views.", style_table_cell),
            Paragraph("Completed", style_table_cell_green),
        ],
        [
            Paragraph("Phase 3<br/><font color='#64748B'>Jul 22 - Aug 28</font>", style_table_cell_bold),
            Paragraph("HDFC SmartGateway Integration", style_table_cell_bold),
            Paragraph("Integrated HDFC SmartGateway API: order creation endpoint, direct gateway redirection, response parser supporting both GET & POST callbacks, webhook verification, and dynamic product price admin API.", style_table_cell),
            Paragraph("Completed", style_table_cell_green),
        ],
        [
            Paragraph("Phase 4<br/><font color='#64748B'>Sep 01 - Sep 17</font>", style_table_cell_bold),
            Paragraph("Bank Compliance, Testing & Audit Master Logs", style_table_cell_bold),
            Paragraph("Conducted 40+ simulated transactions covering CHARGED, AUTHORIZATION_FAILED, and ABANDONED states. Fixed failed receipt logic, generated master CSV/Excel audit reports for bank underwriting, and added mandatory legal pages.", style_table_cell),
            Paragraph("Completed", style_table_cell_green),
        ],
    ]

    t_timeline = Table(timeline_data, colWidths=[90, 120, 260, 70])
    t_timeline.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('BOX', (0, 0), (-1, -1), 1, BORDER_COLOR),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, LINE_BORDER),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BG_LIGHT]),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_timeline)
    story.append(Spacer(1, 10))

    story.append(Paragraph("Development Velocity & Sprints Summary", style_h2))
    story.append(Paragraph(
        "Active work took place across 4 intensive development sprints: an initial foundation sprint in April (setting up storefront, standalone build, cart), followed by major feature iterations in July and August (backend authentication, HDFC SmartGateway checkout routes, order callbacks), culminating in September with final bank audit evidence compilation and compliance verification.",
        style_body
    ))

    # =============================================================
    # PAGE 2: DATABASE ARCHITECTURE & SCHEMA SETUP
    # =============================================================
    story.append(PageBreak())
    story.append(Paragraph("2. Database Architecture and Schema Setup", style_h1))
    story.append(Paragraph(
        "The backend utilizes Supabase PostgreSQL with custom Row Level Security (RLS) policies, stored procedure triggers, and dedicated payment tracking fields. This architecture isolates customer data while allowing secure administrative order management.",
        style_body
    ))
    story.append(Spacer(1, 6))

    db_data = [
        [
            Paragraph("Table Name", style_table_header),
            Paragraph("Columns & Data Types", style_table_header),
            Paragraph("Constraints & Foreign Keys", style_table_header),
            Paragraph("Security & Access Rules (RLS)", style_table_header),
        ],
        [
            Paragraph("products", style_table_cell_bold),
            Paragraph("id (TEXT, PK)<br/>name (TEXT)<br/>slug (TEXT, UNIQUE)<br/>price (INTEGER)<br/>original_price (INTEGER)<br/>description (TEXT)<br/>spice_level (INTEGER 1-5)<br/>image (TEXT)<br/>tag (TEXT)<br/>available (BOOLEAN)<br/>created_at (TIMESTAMPTZ)", style_table_cell),
            Paragraph("CHECK spice_level BETWEEN 1 AND 5.<br/>Unique slug constraint for SEO URLs.", style_table_cell),
            Paragraph("<b>Public Read:</b> Enabled for all users.<br/><b>Write/Update:</b> Restricted to Service Role (via secure admin API routes).", style_table_cell),
        ],
        [
            Paragraph("profiles", style_table_cell_bold),
            Paragraph("id (UUID, PK)<br/>name (TEXT)<br/>email (TEXT)<br/>role (TEXT: 'user' | 'admin')<br/>created_at (TIMESTAMPTZ)", style_table_cell),
            Paragraph("REFERENCES auth.users(id) ON DELETE CASCADE.<br/>CHECK role IN ('admin', 'user').", style_table_cell),
            Paragraph("<b>Read/Update:</b> Restricted to own user record (auth.uid() = id).<br/>Role elevation guarded on database level.", style_table_cell),
        ],
        [
            Paragraph("orders", style_table_cell_bold),
            Paragraph("id (TEXT, PK)<br/>user_id (UUID, FK)<br/>user_name (TEXT)<br/>items (JSONB)<br/>total (INTEGER)<br/>status (TEXT)<br/>address (TEXT)<br/>payment_method (TEXT)<br/>payment_status (TEXT)<br/>payment_id (TEXT)<br/>gateway_order_id (TEXT)<br/>created_at (TIMESTAMPTZ)", style_table_cell),
            Paragraph("REFERENCES profiles(id).<br/>CHECK status IN ('pending', 'preparing', 'out_for_delivery', 'delivered', 'cancelled').<br/>B-Tree indexes on gateway_order_id and payment_status.", style_table_cell),
            Paragraph("<b>Customers:</b> Can read/create own orders (auth.uid() = user_id).<br/><b>Admins:</b> Read/update all orders using admin check or Service Role bypass.", style_table_cell),
        ],
    ]

    t_db = Table(db_data, colWidths=[70, 160, 140, 170])
    t_db.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('BOX', (0, 0), (-1, -1), 1, BORDER_COLOR),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, LINE_BORDER),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BG_LIGHT]),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_db)
    story.append(Spacer(1, 10))

    story.append(Paragraph("Database Triggers, Functions & Performance Optimization", style_h2))
    story.append(Paragraph(
        "<b>1. Profile Auto-Creation Trigger (handle_new_user):</b> An automated PL/pgSQL function bound to <code>AFTER INSERT ON auth.users</code> automatically populates the <code>profiles</code> table with the user's name, email, and default customer role upon registration.<br/>"
        "<b>2. Order ID Generation Logic:</b> Standardized order IDs prefixed with <code>LB...</code> are generated client-and-server-side to satisfy bank transaction naming standards and eliminate collision risks across high-concurrency ordering periods.<br/>"
        "<b>3. JSONB Line Item Snapshots:</b> Instead of fragile relational joins that could alter historical records when products are renamed or re-priced, the <code>items</code> column stores an exact JSON snapshot of kit contents, unit pricing, and selected spice level at the moment of checkout.<br/>"
        "<b>4. B-Tree Payment Indexes:</b> Explicit indexes on <code>idx_orders_gateway_order_id</code> and <code>idx_orders_payment_status</code> ensure instant order lookups when HDFC webhooks or return redirects hit the server.",
        style_body
    ))

    # =============================================================
    # PAGE 3: CODEBASE METRICS & CHANGE HISTORY
    # =============================================================
    story.append(PageBreak())
    story.append(Paragraph("3. Engineering Metrics and Changelog", style_h1))
    story.append(Paragraph(
        "Over the 5-month project lifecycle, the codebase evolved from an initial Next.js boilerplate into an e-commerce platform with bank-grade security. Git metrics confirm significant engineering work across the full stack:",
        style_body
    ))
    story.append(Spacer(1, 6))

    metrics_data = [
        [
            Paragraph("Total Files Created/Updated", style_table_cell_bold),
            Paragraph("78 Source Files", style_table_cell),
            Paragraph("Lines of Code Added", style_table_cell_bold),
            Paragraph("+8,013 Lines", style_table_cell_amber),
        ],
        [
            Paragraph("Version-Controlled Commits", style_table_cell_bold),
            Paragraph("26 Commits", style_table_cell),
            Paragraph("Backend API Endpoints", style_table_cell_bold),
            Paragraph("7 Route Handlers", style_table_cell),
        ],
        [
            Paragraph("Simulated Audit Transactions", style_table_cell_bold),
            Paragraph("40+ Verified Cases", style_table_cell),
            Paragraph("Compliance Documents", style_table_cell_bold),
            Paragraph("4 Legal Policies Added", style_table_cell),
        ],
    ]

    t_metrics = Table(metrics_data, colWidths=[140, 130, 140, 130])
    t_metrics.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), BG_LIGHT),
        ('BOX', (0, 0), (-1, -1), 1, BORDER_COLOR),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, LINE_BORDER),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_metrics)
    story.append(Spacer(1, 10))

    story.append(Paragraph("Key Version Milestones and Technical Iterations", style_h2))

    commits_data = [
        [
            Paragraph("Commit / Date", style_table_header),
            Paragraph("Engineering Milestone", style_table_header),
            Paragraph("Technical Problem Solved & Scope", style_table_header),
        ],
        [
            Paragraph("fc39ed4<br/><font color='#64748B'>2026-09-17</font>", style_table_cell_bold),
            Paragraph("Failed Transaction Handling & Bank Audit Cleared", style_table_cell_bold),
            Paragraph("Resolved issue where cancelled or failed transactions displayed charged amounts on receipt screens. Enforced correct zero-charge states and completed HDFC bank compliance verification.", style_table_cell),
        ],
        [
            Paragraph("59b4920<br/><font color='#64748B'>2026-08-28</font>", style_table_cell_bold),
            Paragraph("HDFC Gateway Callback Support (GET & POST)", style_table_cell_bold),
            Paragraph("Added multi-protocol support for bank redirect callbacks, handling both POST form data and GET redirect queries with trailing-slash normalization.", style_table_cell),
        ],
        [
            Paragraph("16db4fa<br/><font color='#64748B'>2026-08-28</font>", style_table_cell_bold),
            Paragraph("Admin Price Update API & Reload Fix", style_table_cell_bold),
            Paragraph("Implemented dynamic product pricing API route allowing store admins to change menu prices on the fly without database downtime.", style_table_cell),
        ],
        [
            Paragraph("0461d48<br/><font color='#64748B'>2026-08-28</font>", style_table_cell_bold),
            Paragraph("Direct Redirect to HDFC SmartGateway", style_table_cell_bold),
            Paragraph("Replaced popup modals with direct server-to-bank redirection for higher conversion rates and seamless UPI / Card / NetBanking bank checkout flows.", style_table_cell),
        ],
        [
            Paragraph("22642b0<br/><font color='#64748B'>2026-08-18</font>", style_table_cell_bold),
            Paragraph("SmartGateway Order Status Inquiry Route", style_table_cell_bold),
            Paragraph("Built server-to-server status check API to automatically reconcile pending payments against HDFC's gateway when customers delay returning from bank apps.", style_table_cell),
        ],
        [
            Paragraph("bf2802d<br/><font color='#64748B'>2026-07-22</font>", style_table_cell_bold),
            Paragraph("Mandatory KMK Enterprises Legal Pages", style_table_cell_bold),
            Paragraph("Created Terms & Conditions, Returns & Refunds, Shipping Policy, and Privacy Policy required for Indian payment gateway merchant underwriting.", style_table_cell),
        ],
        [
            Paragraph("8e0661e<br/><font color='#64748B'>2026-07-22</font>", style_table_cell_bold),
            Paragraph("HDFC SmartGateway Core Integration", style_table_cell_bold),
            Paragraph("Built end-to-end checkout API (/api/payment/smartgateway/create-order), webhook processing, and cryptographic signature verification.", style_table_cell),
        ],
        [
            Paragraph("a581277<br/><font color='#64748B'>2026-04-20</font>", style_table_cell_bold),
            Paragraph("Supabase Integration & Order Management", style_table_cell_bold),
            Paragraph("Integrated Supabase Auth, profiles table, cart persistence, order creation, and initial administrative dashboard.", style_table_cell),
        ],
        [
            Paragraph("4c16fb7<br/><font color='#64748B'>2026-04-16</font>", style_table_cell_bold),
            Paragraph("Hostinger Node.js Standalone Deployment", style_table_cell_bold),
            Paragraph("Developed custom server.js entry point to enable Next.js standalone SSR execution on Hostinger cloud hosting environments.", style_table_cell),
        ],
    ]

    t_commits = Table(commits_data, colWidths=[90, 160, 290])
    t_commits.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('BOX', (0, 0), (-1, -1), 1, BORDER_COLOR),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, LINE_BORDER),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BG_LIGHT]),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_commits)

    # =============================================================
    # PAGE 4: COMPREHENSIVE FEATURE MATRIX
    # =============================================================
    story.append(PageBreak())
    story.append(Paragraph("4. Implemented Feature Matrix", style_h1))
    story.append(Paragraph(
        "The application provides a comprehensive direct-to-consumer e-commerce experience. Below is the complete catalog of live features categorized by module:",
        style_body
    ))
    story.append(Spacer(1, 6))

    features_data = [
        [
            Paragraph("Module", style_table_header),
            Paragraph("Feature Name", style_table_header),
            Paragraph("Description & Technical Capability", style_table_header),
            Paragraph("Status", style_table_header),
        ],
        [
            Paragraph("Customer Experience", style_table_cell_bold),
            Paragraph("Interactive Storefront", style_table_cell_bold),
            Paragraph("High-converting landing page with hero banner, step-by-step preparation guides, customer testimonials, and responsive navigation.", style_table_cell),
            Paragraph("Live", style_table_cell_green),
        ],
        [
            Paragraph("Product Catalog", style_table_cell_bold),
            Paragraph("Dynamic Biryani Meal Kits", style_table_cell_bold),
            Paragraph("Database-driven menu items with custom spice indicators (1 to 5), discount badges, description copy, stock availability, and image rendering.", style_table_cell),
            Paragraph("Live", style_table_cell_green),
        ],
        [
            Paragraph("Cart System", style_table_cell_bold),
            Paragraph("Persistent Shopping Cart", style_table_cell_bold),
            Paragraph("Client-side cart state with local storage persistence, item count badges, quantity controls, real-time itemized pricing, and free shipping triggers.", style_table_cell),
            Paragraph("Live", style_table_cell_green),
        ],
        [
            Paragraph("Authentication", style_table_cell_bold),
            Paragraph("User Identity & Profiles", style_table_cell_bold),
            Paragraph("Supabase Auth email/password login, account registration, profile auto-sync, password reset flow, and role-based permissions (customer vs admin).", style_table_cell),
            Paragraph("Live", style_table_cell_green),
        ],
        [
            Paragraph("Checkout", style_table_cell_bold),
            Paragraph("Address & Order Routing", style_table_cell_bold),
            Paragraph("Full delivery address validation form, contact details collection, standardized order ID generation (LB...), and automatic order record placement.", style_table_cell),
            Paragraph("Live", style_table_cell_green),
        ],
        [
            Paragraph("Payment Gateway", style_table_cell_bold),
            Paragraph("HDFC SmartGateway Engine", style_table_cell_bold),
            Paragraph("Direct payment redirect supporting UPI, Credit/Debit cards, NetBanking. Supports HMAC signature verification, callback return URL, and webhook updates.", style_table_cell),
            Paragraph("Live", style_table_cell_green),
        ],
        [
            Paragraph("Payment Gateway", style_table_cell_bold),
            Paragraph("Payment Status Inquiry", style_table_cell_bold),
            Paragraph("Real-time server-side inquiry API checking payment status against HDFC's gateway to reconcile pending or abandoned transactions.", style_table_cell),
            Paragraph("Live", style_table_cell_green),
        ],
        [
            Paragraph("Customer Portal", style_table_cell_bold),
            Paragraph("Order History & Tracking", style_table_cell_bold),
            Paragraph("Customer dashboard displaying past orders, line-item breakdowns, delivery addresses, transaction references, and live order status.", style_table_cell),
            Paragraph("Live", style_table_cell_green),
        ],
        [
            Paragraph("Admin Backoffice", style_table_cell_bold),
            Paragraph("Live Orders Management", style_table_cell_bold),
            Paragraph("Admin dashboard with live order feed, order status controls (Pending -> Preparing -> Out for Delivery -> Delivered), customer contacts, and payment ID lookup.", style_table_cell),
            Paragraph("Live", style_table_cell_green),
        ],
        [
            Paragraph("Admin Backoffice", style_table_cell_bold),
            Paragraph("Product & Pricing Manager", style_table_cell_bold),
            Paragraph("Dedicated admin interface to update kit prices, compare original vs selling price, toggle stock availability, and manage catalog items.", style_table_cell),
            Paragraph("Live", style_table_cell_green),
        ],
        [
            Paragraph("Bank Compliance", style_table_cell_bold),
            Paragraph("Statutory Merchant Policies", style_table_cell_bold),
            Paragraph("Tailored legal pages compliant with Indian payment banking standards: Terms & Conditions, Privacy Policy, Shipping Policy, and Refund Policy.", style_table_cell),
            Paragraph("Live", style_table_cell_green),
        ],
        [
            Paragraph("Bank Compliance", style_table_cell_bold),
            Paragraph("Audit Evidence & Master Logs", style_table_cell_bold),
            Paragraph("Comprehensive audit evidence including 40+ simulated transactions in CSV and Excel formats, proving correct debit/failure handling for bank sign-off.", style_table_cell),
            Paragraph("Live", style_table_cell_green),
        ],
    ]

    t_features = Table(features_data, colWidths=[95, 125, 260, 60])
    t_features.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('BOX', (0, 0), (-1, -1), 1, BORDER_COLOR),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, LINE_BORDER),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BG_LIGHT]),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(t_features)

    # =============================================================
    # PAGE 5: CLIENT HANDOVER KIT & ENVIRONMENT CONFIGURATION
    # =============================================================
    story.append(PageBreak())
    story.append(Paragraph("5. Client Handover Kit and System Configuration", style_h1))
    story.append(Paragraph(
        "This section details all access credentials, platform accounts, and production environment variables that the client must receive to assume complete ownership of the system.",
        style_body
    ))
    story.append(Spacer(1, 6))

    story.append(Paragraph("Deliverables and Account Ownership Checklist", style_h2))

    handover_items = [
        [
            Paragraph("Asset / Account", style_table_header),
            Paragraph("Access URL / Platform", style_table_header),
            Paragraph("Client Responsibility & Action Needed", style_table_header),
        ],
        [
            Paragraph("Supabase Cloud Database", style_table_cell_bold),
            Paragraph("supabase.com/dashboard", style_table_cell),
            Paragraph("Transfer project ownership to client's primary business email. Client will have full control over PostgreSQL data, backups, and user credentials.", style_table_cell),
        ],
        [
            Paragraph("HDFC SmartGateway Portal", style_table_cell_bold),
            Paragraph("smartgateway.hdfcbank.com", style_table_cell),
            Paragraph("Merchant login for settling payments, viewing daily transactions, managing refund requests, and updating KYC bank account numbers.", style_table_cell),
        ],
        [
            Paragraph("Hostinger Hosting / VPS", style_table_cell_bold),
            Paragraph("hpanel.hostinger.com", style_table_cell),
            Paragraph("Full server access for web hosting, Node.js process management, SSL certificate auto-renewals, and server restarts.", style_table_cell),
        ],
        [
            Paragraph("Domain Registrar & DNS", style_table_cell_bold),
            Paragraph("Registrar Portal (e.g. GoDaddy/Hostinger)", style_table_cell),
            Paragraph("Domain DNS control pointing A records and CNAME to the production server. Ensure ownership is registered under KMK Enterprises.", style_table_cell),
        ],
        [
            Paragraph("Source Code Repository", style_table_cell_bold),
            Paragraph("GitHub / Private Git Remote", style_table_cell),
            Paragraph("Invite client GitHub account as Owner/Admin of the repository. Hand over full commit history and build scripts.", style_table_cell),
        ],
        [
            Paragraph("Bank Audit Evidence Files", style_table_cell_bold),
            Paragraph("Order_Transactions_Master.csv / .xlsx", style_table_cell),
            Paragraph("Hand over transaction logs containing 40+ simulated test orders proving bank gateway compliance for merchant onboarding records.", style_table_cell),
        ],
    ]

    t_handover = Table(handover_items, colWidths=[120, 150, 270])
    t_handover.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('BOX', (0, 0), (-1, -1), 1, BORDER_COLOR),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, LINE_BORDER),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BG_LIGHT]),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_handover)
    story.append(Spacer(1, 8))

    story.append(Paragraph("Production Environment Configuration (.env.local)", style_h2))

    env_data = [
        [
            Paragraph("Variable Key", style_table_header),
            Paragraph("Purpose / Service", style_table_header),
            Paragraph("Sensitivity & Handling", style_table_header),
        ],
        [
            Paragraph("NEXT_PUBLIC_SUPABASE_URL", style_table_cell_bold),
            Paragraph("Public URL for Supabase API and database endpoints.", style_table_cell),
            Paragraph("Public (safe for client-side bundle).", style_table_cell),
        ],
        [
            Paragraph("NEXT_PUBLIC_SUPABASE_ANON_KEY", style_table_cell_bold),
            Paragraph("Anonymous public key for frontend queries guarded by RLS.", style_table_cell),
            Paragraph("Public (read permissions guarded by RLS).", style_table_cell),
        ],
        [
            Paragraph("SUPABASE_SERVICE_ROLE_KEY", style_table_cell_bold),
            Paragraph("Administrative master key used exclusively by server API routes.", style_table_cell),
            Paragraph("STRICTLY CONFIDENTIAL. Never expose to client-side.", style_table_cell_amber),
        ],
        [
            Paragraph("SMARTGATEWAY_MERCHANT_ID", style_table_cell_bold),
            Paragraph("Merchant ID assigned by HDFC Bank / SmartGateway.", style_table_cell),
            Paragraph("Production credential from bank welcome email.", style_table_cell),
        ],
        [
            Paragraph("SMARTGATEWAY_API_KEY", style_table_cell_bold),
            Paragraph("HDFC SmartGateway API authentication key for order generation.", style_table_cell),
            Paragraph("STRICTLY CONFIDENTIAL.", style_table_cell_amber),
        ],
        [
            Paragraph("SMARTGATEWAY_RESPONSE_KEY", style_table_cell_bold),
            Paragraph("Secret key for validating HMAC-SHA512 response checksums.", style_table_cell),
            Paragraph("STRICTLY CONFIDENTIAL. Used for payment security.", style_table_cell_amber),
        ],
        [
            Paragraph("SMARTGATEWAY_BASE_URL", style_table_cell_bold),
            Paragraph("Endpoint URL (UAT testing URL vs Live bank URL).", style_table_cell),
            Paragraph("Switch to production URL upon live bank activation.", style_table_cell),
        ],
        [
            Paragraph("NEXT_PUBLIC_SMARTGATEWAY_TEST_MODE", style_table_cell_bold),
            Paragraph("Set to 'false' in production for real customer transactions.", style_table_cell),
            Paragraph("Toggle between sandbox and live settlement mode.", style_table_cell),
        ],
    ]

    t_env = Table(env_data, colWidths=[180, 180, 180])
    t_env.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('BOX', (0, 0), (-1, -1), 1, BORDER_COLOR),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, LINE_BORDER),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BG_LIGHT]),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_env)
    story.append(Spacer(1, 8))

    story.append(Paragraph("Pre-Launch Verification Checklist", style_h2))
    story.append(Paragraph(
        "- <b>SSL Certificate:</b> Verify valid HTTPS lock in browser via Hostinger Let's Encrypt auto-renewal.<br/>"
        "- <b>Live Bank Payment Test:</b> Place a live Rs. 1 test order with a personal UPI/Card to confirm settlement into KMK Enterprises bank account.<br/>"
        "- <b>Admin Authentication:</b> Confirm client can log in at <code>/login</code> with an admin profile to access order feeds.<br/>"
        "- <b>Webhook Health:</b> Ensure HDFC payment response callbacks return 200 OK on production URLs.",
        style_body
    ))

    # =============================================================
    # PAGE 6: OPERATIONS MANUAL & FORMAL SIGN-OFF
    # =============================================================
    story.append(PageBreak())
    story.append(Paragraph("6. Platform Operations Manual and Formal Acceptance", style_h1))
    story.append(Paragraph(
        "This operational runbook explains standard day-to-day procedures for operating the Lazy Biryani platform, fulfilling orders, updating products, and managing settlements.",
        style_body
    ))
    story.append(Spacer(1, 6))

    story.append(Paragraph("Order Fulfillment & Lifecycle Management", style_h2))
    story.append(Paragraph(
        "<b>1. Order Receipt:</b> When a customer completes checkout via HDFC SmartGateway, the database is updated via real-time webhook and the order immediately surfaces in the <code>/admin</code> dashboard.<br/>"
        "<b>2. Order Status Progression:</b> Kitchen staff review incoming items and update the order state progressively:<br/>"
        "&nbsp;&nbsp;&bull; <b>Pending:</b> Order received and payment confirmed by gateway.<br/>"
        "&nbsp;&nbsp;&bull; <b>Preparing:</b> Biryani kit packaged and packed in fulfillment facility.<br/>"
        "&nbsp;&nbsp;&bull; <b>Out for Delivery:</b> Handed over to logistics courier with tracking dispatched.<br/>"
        "&nbsp;&nbsp;&bull; <b>Delivered:</b> Confirmed delivery to customer address.<br/>"
        "Customers can check status in real time by visiting <code>/orders</code> on the storefront.",
        style_body
    ))
    story.append(Spacer(1, 6))

    story.append(Paragraph("Catalog & Price Management", style_h2))
    story.append(Paragraph(
        "To modify prices, mark items out of stock, or launch new biryani kits, log into <code>/admin/products</code>. Price updates call <code>/api/admin/products</code> using the secure Supabase Service Role key, updating the live storefront immediately without requiring server reboots or code changes.",
        style_body
    ))
    story.append(Spacer(1, 6))

    story.append(Paragraph("Server Maintenance & Node.js Standalone Runtime", style_h2))
    story.append(Paragraph(
        "The application runs on Hostinger using Node.js via <code>server.js</code>. Key maintenance steps:<br/>"
        "- <b>Restarting Service:</b> In Hostinger hPanel > Node.js, click 'Restart Application'. The server reboots cleanly in ~2 seconds.<br/>"
        "- <b>Static Files:</b> Build artifacts are compiled in <code>.next/standalone</code> with zero external runtime dependencies.<br/>"
        "- <b>Database Backups:</b> Automated daily database snapshots are stored in the Supabase Cloud dashboard.",
        style_body
    ))
    story.append(Spacer(1, 6))

    story.append(Paragraph("Payment Settlements & Refunds", style_h2))
    story.append(Paragraph(
        "HDFC SmartGateway automatically aggregates daily customer receipts and settles funds on a standard T+1 / T+2 business day schedule into KMK Enterprises' registered account. In case of customer cancellations, refunds can be processed directly via the HDFC Merchant Portal using the original transaction reference.",
        style_body
    ))
    story.append(Spacer(1, 10))

    # Formal Acceptance Sign-Off Block
    story.append(Paragraph("Project Handover & Acceptance Sign-Off", style_h2))
    story.append(Paragraph(
        "By signing below, the Client confirms that all features, database schemas, payment integrations, compliance pages, and deliverables described in this report have been demonstrated, verified, and accepted in working order.",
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
                "<b>Development Lead / Engineering Team</b><br/><br/>"
                "Signature: ___________________________<br/><br/>"
                "Name: Rathnavel Karthi<br/>"
                "Role: Lead Full-Stack Engineer<br/>"
                "Date: September 2026",
                style_table_cell
            ),
            Paragraph(
                "<b>Client Representative / Authorized Signatory</b><br/><br/>"
                "Signature: ___________________________<br/><br/>"
                "Name: _______________________________<br/>"
                "Title / Company: KMK Enterprises (Lazy Biryani)<br/>"
                "Date: _______________________________",
                style_table_cell
            ),
        ],
    ]

    t_signoff = Table(signoff_data, colWidths=[270, 270])
    t_signoff.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('BOX', (0, 0), (-1, -1), 1, BORDER_COLOR),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, LINE_BORDER),
        ('BACKGROUND', (0, 1), (-1, -1), BG_LIGHT),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(t_signoff)

    # Build document
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated PDF: {output_path}")

if __name__ == "__main__":
    out_file = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "Lazy_Biryani_Client_Handover_and_Project_Summary.pdf"
    )
    build_pdf(out_file)
