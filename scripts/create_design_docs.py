import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


OUTPUT_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("output/doc")
TMP_DIR = Path("tmp/docs/design")
VERSION = sys.argv[2] if len(sys.argv) > 2 else "v1"
HLD_PATH = OUTPUT_DIR / f"investment-tracker-hld-{VERSION}.docx"
LLD_PATH = OUTPUT_DIR / f"investment-tracker-lld-{VERSION}.docx"

BLUE = "176B87"
LIGHT_BLUE = "D9EAF7"
LIGHT_GREEN = "DDEEDB"
LIGHT_ORANGE = "FBE5D6"
LIGHT_GRAY = "E7E6E6"
DARK = (34, 45, 55)


def font(size=24, bold=False):
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/calibrib.ttf" if bold else "C:/Windows/Fonts/calibri.ttf",
    ]
    for candidate in candidates:
        if os.path.exists(candidate):
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def rounded_box(draw, xy, text, fill, outline=(55, 75, 90), title=False):
    draw.rounded_rectangle(xy, radius=12, fill=fill, outline=outline, width=2)
    x1, y1, x2, y2 = xy
    f = font(23 if title else 20, bold=title)
    lines = text.split("\n")
    heights = []
    for line in lines:
        box = draw.textbbox((0, 0), line, font=f)
        heights.append(box[3] - box[1])
    total = sum(heights) + 6 * (len(lines) - 1)
    y = y1 + ((y2 - y1) - total) / 2
    for line, height in zip(lines, heights):
        box = draw.textbbox((0, 0), line, font=f)
        width = box[2] - box[0]
        draw.text((x1 + ((x2 - x1) - width) / 2, y), line, fill=DARK, font=f)
        y += height + 6


def arrow(draw, start, end, color=(80, 100, 115), width=3):
    draw.line([start, end], fill=color, width=width)
    ex, ey = end
    sx, sy = start
    dx, dy = ex - sx, ey - sy
    length = max((dx * dx + dy * dy) ** 0.5, 1)
    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    tip = (ex, ey)
    left = (ex - 14 * ux + 7 * px, ey - 14 * uy + 7 * py)
    right = (ex - 14 * ux - 7 * px, ey - 14 * uy - 7 * py)
    draw.polygon([tip, left, right], fill=color)


def architecture_diagram(path):
    image = Image.new("RGB", (1600, 980), "white")
    draw = ImageDraw.Draw(image)
    draw.text((40, 24), "Investment Tracker - Phase 1 Logical Architecture", fill=DARK, font=font(32, True))

    rounded_box(draw, (70, 110, 360, 230), "Web UI\nNext.js / React", (218, 238, 247), title=True)
    rounded_box(draw, (655, 90, 945, 250), "Application API\nFastAPI Modular Monolith", (221, 238, 219), title=True)
    rounded_box(draw, (655, 335, 945, 470), "Background Workers\nIngestion / Valuation /\nReports / Notifications", (251, 229, 214), title=True)

    rounded_box(draw, (1180, 85, 1510, 210), "DuckDB File\nTransactions, holdings,\nsnapshots, audit", (231, 230, 230), title=True)
    rounded_box(draw, (1180, 260, 1510, 380), "Managed Files\nPDF/XLSX, raw payloads,\ngenerated reports", (231, 230, 230), title=True)
    rounded_box(draw, (1180, 430, 1510, 550), "Local Files\nExports, backups,\njob artifacts", (231, 230, 230), title=True)

    rounded_box(draw, (70, 370, 420, 500), "File Sources\nPDF / XLSX statements\nPolicy and unit documents", (218, 238, 247), title=True)
    rounded_box(draw, (70, 570, 420, 700), "Market Data\nMFapi.in / FinAPI / AMFI\nNSE-BSE bhavcopy", (218, 238, 247), title=True)
    rounded_box(draw, (70, 770, 420, 900), "External Tools\nGmail MCP\nResearch APIs / Web", (218, 238, 247), title=True)

    rounded_box(draw, (620, 600, 980, 735), "Provider Adapter Layer\nRate limits, retries, provenance,\nnormalization, fallbacks", (221, 238, 219), title=True)
    rounded_box(draw, (620, 805, 980, 920), "Analytics Engine\nPnL, XIRR, allocation,\ntax estimate, confidence", (221, 238, 219), title=True)

    arrow(draw, (360, 170), (655, 170))
    arrow(draw, (800, 250), (800, 335))
    arrow(draw, (945, 150), (1180, 150))
    arrow(draw, (945, 390), (1180, 320))
    arrow(draw, (945, 425), (1180, 490))
    arrow(draw, (420, 435), (655, 400))
    arrow(draw, (420, 635), (620, 655))
    arrow(draw, (420, 835), (620, 675))
    arrow(draw, (800, 735), (800, 805))
    arrow(draw, (980, 860), (1180, 175))
    image.save(path)


def ingestion_diagram(path):
    image = Image.new("RGB", (1600, 780), "white")
    draw = ImageDraw.Draw(image)
    draw.text((40, 24), "File and Email Ingestion Pipeline", fill=DARK, font=font(32, True))
    boxes = [
        ((50, 145, 250, 270), "Source\nPDF / XLSX /\nGmail MCP", (218, 238, 247)),
        ((315, 145, 535, 270), "Store Raw\nChecksum and\nmetadata", (231, 230, 230)),
        ((600, 145, 820, 270), "Detect Format\nSource and\nparser version", (251, 229, 214)),
        ((885, 145, 1105, 270), "Extract\nRows, text,\nstructured fields", (221, 238, 219)),
        ((1170, 145, 1390, 270), "Normalize\nCanonical\nrecords", (221, 238, 219)),
        ((1170, 450, 1390, 575), "Commit\nTransactions and\nsource links", (221, 238, 219)),
        ((885, 450, 1105, 575), "Review\nErrors, warnings,\nduplicates", (251, 229, 214)),
        ((600, 450, 820, 575), "Validate\nPAN, instrument,\namounts, dates", (231, 230, 230)),
        ((315, 450, 535, 575), "Recalculate\nHoldings, tax lots,\nsnapshots", (218, 238, 247)),
        ((50, 450, 250, 575), "Publish\nDashboard and\nreports", (218, 238, 247)),
    ]
    for xy, text, fill in boxes:
        rounded_box(draw, xy, text, fill, title=True)
    for a, b in zip(boxes[:5], boxes[1:5]):
        arrow(draw, (a[0][2], 207), (b[0][0], 207))
    arrow(draw, (1280, 270), (1280, 450))
    arrow(draw, (1170, 512), (1105, 512))
    arrow(draw, (885, 512), (820, 512))
    arrow(draw, (600, 512), (535, 512))
    arrow(draw, (315, 512), (250, 512))
    draw.text((40, 680), "Every stage records status, source provenance, parser version, errors, and retry information.", fill=DARK, font=font(24))
    image.save(path)


def deployment_diagram(path):
    image = Image.new("RGB", (1500, 720), "white")
    draw = ImageDraw.Draw(image)
    draw.text((40, 24), "Phase 1 Deployment Topology", fill=DARK, font=font(32, True))
    rounded_box(draw, (70, 120, 340, 250), "Browser\nPrimary user", (218, 238, 247), title=True)
    rounded_box(draw, (500, 90, 930, 285), "Local Application Host\nWeb UI + FastAPI API\nWorker + Scheduler\nsingle machine", (221, 238, 219), title=True)
    rounded_box(draw, (1100, 80, 1410, 210), "DuckDB\ninvestment_tracker.duckdb\nfile-copy backups", (231, 230, 230), title=True)
    rounded_box(draw, (1100, 260, 1410, 390), "Data Folder\nimports, documents,\nreports, raw payloads", (231, 230, 230), title=True)
    rounded_box(draw, (1100, 440, 1410, 570), "Exports Folder\nCSV / Parquet snapshots\nhuman-readable data", (231, 230, 230), title=True)
    rounded_box(draw, (500, 430, 930, 590), "External Sources\nMarket data, bhavcopy,\nGmail MCP, research sources", (251, 229, 214), title=True)
    arrow(draw, (340, 185), (500, 185))
    arrow(draw, (930, 150), (1100, 145))
    arrow(draw, (930, 210), (1100, 325))
    arrow(draw, (930, 255), (1100, 505))
    arrow(draw, (715, 430), (715, 285))
    image.save(path)


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_text(cell, text, bold=False, size=8.5):
    cell.text = ""
    paragraph = cell.paragraphs[0]
    run = paragraph.add_run(str(text))
    run.bold = bold
    run.font.name = "Aptos"
    run.font.size = Pt(size)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP


def add_table(document, headers, rows, widths=None, font_size=8.5):
    table = document.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for index, header in enumerate(headers):
        set_cell_text(table.rows[0].cells[index], header, True, font_size)
        set_cell_shading(table.rows[0].cells[index], LIGHT_BLUE)
    for row in rows:
        cells = table.add_row().cells
        for index, value in enumerate(row):
            set_cell_text(cells[index], value, False, font_size)
    if widths:
        for row in table.rows:
            for index, width in enumerate(widths):
                row.cells[index].width = Inches(width)
    document.add_paragraph()
    return table


def add_bullets(document, items, level=0):
    style = "List Bullet" if level == 0 else "List Bullet 2"
    for item in items:
        document.add_paragraph(item, style=style)


def add_numbered(document, items):
    for item in items:
        document.add_paragraph(item, style="List Number")


def add_code(document, text):
    paragraph = document.add_paragraph()
    paragraph.style = document.styles["No Spacing"]
    run = paragraph.add_run(text)
    run.font.name = "Consolas"
    run.font.size = Pt(8)
    paragraph.paragraph_format.left_indent = Inches(0.25)
    paragraph.paragraph_format.space_after = Pt(6)
    return paragraph


def configure_document(title, subtitle):
    document = Document()
    section = document.sections[0]
    section.top_margin = Inches(0.65)
    section.bottom_margin = Inches(0.65)
    section.left_margin = Inches(0.7)
    section.right_margin = Inches(0.7)

    styles = document.styles
    styles["Normal"].font.name = "Aptos"
    styles["Normal"].font.size = Pt(9.5)
    for style_name in ["Title", "Heading 1", "Heading 2", "Heading 3"]:
        styles[style_name].font.name = "Aptos Display"
        styles[style_name].font.color.rgb = RGBColor(23, 107, 135)
    styles["Heading 1"].font.size = Pt(15)
    styles["Heading 2"].font.size = Pt(12)
    styles["Heading 3"].font.size = Pt(10.5)

    p = document.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(title)
    r.bold = True
    r.font.name = "Aptos Display"
    r.font.size = Pt(21)
    r.font.color.rgb = RGBColor(23, 107, 135)
    p = document.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(subtitle)
    r.italic = True
    r.font.size = Pt(10.5)
    document.add_paragraph("Version: 1.0")
    document.add_paragraph("Date: 2026-06-15")
    document.add_paragraph("Source baseline: Investment Tracker Requirements v8")
    return document


def build_hld(architecture_png, ingestion_png, deployment_png):
    doc = configure_document(
        "Investment Tracker - High-Level Design",
        "Architecture for the India-only personal investment tracking prototype",
    )

    doc.add_heading("1. Purpose and Scope", level=1)
    doc.add_paragraph(
        "This HLD translates the approved product requirements into an implementable architecture. "
        "It covers the personal-use Phase 1 system for a primary investment manager tracking family investments by PAN, "
        "with file-based ingestion, market-data adapters, ULIP document/email ingestion, portfolio analytics, estimate-only tax, "
        "reports, reminders, and a pluggable Market Research submodule."
    )
    add_bullets(doc, [
        "India-only and INR-first.",
        "Single primary user manages all family investor records.",
        "PDF/XLSX/manual ingestion first; direct broker or AMC integration is deferred.",
        "Daily/EOD valuation is sufficient for Phase 1; intraday trading is not in scope.",
        "Recommendations are on demand and depend on available research data.",
    ])

    doc.add_heading("2. Architecture Decisions", level=1)
    add_table(doc, ["Decision", "Selected Approach", "Rationale"], [
        ("Application shape", "Modular monolith with background workers.", "Fast to build and operate personally while retaining clear module boundaries."),
        ("Frontend", "Next.js/React TypeScript web application.", "Responsive UI, strong table/chart ecosystem, and API-driven separation."),
        ("Backend", "Python 3.12+ with FastAPI.", "Strong PDF/XLSX/data-analysis ecosystem and typed REST APIs."),
        ("Primary database", "DuckDB single-file database.", "Lowest operational overhead for personal local use; excellent analytics and direct CSV/Parquet interoperability."),
        ("Write concurrency", "Single application-controlled writer with queued background jobs.", "DuckDB is best when one local process owns writes; app-level serialization avoids write conflicts."),
        ("Jobs and cache", "In-process scheduler plus durable job table.", "Avoids Redis for Phase 1 while keeping parsing, refresh, recalculation, reports, and reminders asynchronous."),
        ("Document storage", "Local managed data folder.", "Keeps PDF/XLSX/documents/reports as normal files that are easy to inspect and back up."),
        ("Data lineage", "Immutable raw source plus normalized records and versioned calculations.", "Supports auditability, reprocessing, and reproducible reports."),
        ("Provider integration", "Adapter interfaces with configured priority and fallback.", "Market and research providers can change without affecting domain logic."),
        ("Deployment", "Local app process on one trusted machine.", "Simplest setup and maintenance for personal use; Docker remains optional."),
        ("Future migration", "Repository layer isolates DuckDB-specific SQL.", "Allows migration to PostgreSQL later if multi-user hosting or stronger concurrency becomes necessary."),
    ], widths=[1.5, 2.2, 3.8])

    doc.add_heading("3. System Context", level=1)
    add_table(doc, ["Actor / System", "Interaction"], [
        ("Primary investment manager", "Manages family investors, imports statements, reviews holdings, runs reports and research."),
        ("Market data providers", "Supply mutual-fund NAV, IPO/market metadata, and other reference data."),
        ("NSE/BSE reports", "Supply EOD bhavcopy data used for daily stock valuation."),
        ("Gmail MCP", "Finds authorized ULIP statements, receipts, and renewal notices for extraction."),
        ("Research sources", "Supply web/API/document datapoints used by advanced analytics."),
        ("Notification channel", "Delivers in-app and optional email reminders for SIP and premium dates."),
    ])

    doc.add_heading("4. Logical Architecture", level=1)
    doc.add_picture(str(architecture_png), width=Inches(7.2))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_heading("5. Logical Components", level=1)
    add_table(doc, ["Component", "Responsibilities", "Owns"], [
        ("Identity and Family", "Primary-user authentication, investor/PAN profiles, relationships, preferences.", "User, investor, family relationship."),
        ("Portfolio", "Accounts, instruments, transactions, holdings, tax lots, tags and goals.", "Canonical investment ledger."),
        ("Ingestion", "Upload, checksum, format detection, parser execution, validation, review, deduplication.", "Import batches, raw records, parser results."),
        ("Documents", "Encrypted storage, metadata, entity links, extraction status, retention.", "Document metadata and object references."),
        ("Market Data", "Provider adapters, symbols, NAV/prices, bhavcopy jobs, source priority, quality flags.", "Instrument prices and provider runs."),
        ("Valuation and Analytics", "Holdings, realized/unrealized PnL, XIRR/CAGR, allocations, benchmark comparison.", "Calculation runs and portfolio snapshots."),
        ("Tax Estimate", "FIFO tax lots, STCG/LTCG classification, income/charge summaries, assumptions.", "Versioned estimate results."),
        ("Schedules and Notifications", "SIP/premium schedules, due events, reminder rules, delivery state.", "Recurring schedules and notifications."),
        ("Reporting", "Portfolio, ledger, capital gains estimate, tax estimate exports.", "Report requests and generated artifacts."),
        ("Market Research", "Multi-source research ingestion, provenance, enrichment, feature datasets.", "Research observations and derived features."),
        ("Recommendations", "User-selected mode, eligibility checks, evidence, confidence and archived runs.", "Recommendation runs and outputs."),
        ("Administration", "Provider health, parser configuration, job diagnostics, data-quality review.", "Operational settings and audit views."),
    ], widths=[1.35, 4.2, 1.75])

    doc.add_heading("6. Data Architecture", level=1)
    add_bullets(doc, [
        "DuckDB is the authoritative store for users, investors, accounts, instruments, transactions, holdings, schedules, valuations, research metadata, and audit events.",
        "A local managed data folder keeps original PDF/XLSX files, raw provider payloads when appropriate, extraction artifacts, and generated reports.",
        "A durable jobs table plus an in-process scheduler is used for queues, progress status, retries, and idempotent background execution.",
        "Raw source records are immutable. Corrections create replacement mappings or adjustment transactions rather than silently modifying source evidence.",
        "Calculated holdings and snapshots are rebuildable from canonical transactions plus versioned prices and rules.",
        "All money values use fixed-precision DECIMAL columns; timestamps are stored in UTC and displayed in Asia/Kolkata.",
        "CSV and Parquet exports are generated from canonical DuckDB tables for inspection outside the application; external edits are imported through the ingestion workflow rather than treated as direct database updates.",
    ])
    add_table(doc, ["Data Layer", "Examples", "Retention"], [
        ("Raw evidence", "Statements, email attachments, provider payloads, bhavcopy files.", "Configurable; default current Indian financial year."),
        ("Canonical ledger", "Transactions, schedules, payment events, tax lots.", "Retained while portfolio remains active; deletion is explicit and audited."),
        ("Reference and market data", "Instrument masters, NAV, EOD prices, corporate actions.", "Retain enough history to reproduce calculations and reports."),
        ("Derived data", "Holdings, snapshots, analytics, estimates, recommendations.", "Rebuildable; version and retain generated reports as configured."),
        ("Audit data", "Sensitive reads, imports, edits, recalculations, exports.", "Configurable; default current Indian financial year."),
    ])
    doc.add_heading("6.1 Local Data Store Operations", level=2)
    add_table(doc, ["Concern", "DuckDB Phase 1 Design"], [
        ("Memory footprint", "DuckDB runs embedded in the application process and uses memory primarily during active queries, avoiding a separately managed database server."),
        ("Application bootstrap", "Startup checks the DuckDB file, creates the data folder structure, applies SQL migrations, and verifies write access before serving the UI."),
        ("Human-readable access", "Scheduled CSV/Parquet exports are written under data/exports so portfolio data can be inspected without the application."),
        ("Backup", "The DuckDB file plus data/files and data/exports are copied into timestamped backup folders or archives."),
        ("Recovery", "Restore the latest consistent backup of the DuckDB file and managed data folder; derived tables can be rebuilt from canonical ledger and raw imports."),
        ("Migration path", "Repository interfaces and SQL migrations are kept portable enough to support a future PostgreSQL migration if multi-user concurrency is required."),
    ], widths=[1.7, 5.5])

    doc.add_heading("7. Integration Architecture", level=1)
    add_table(doc, ["Domain", "Phase 1 Source Strategy", "Adapter Behavior"], [
        ("Mutual funds", "MFapi.in primary; FinAPI first fallback; AMFI second fallback/reconciliation.", "Map schemes, normalize NAV dates, record source and fallback reason."),
        ("IPO and market info", "FinAPI by Upvaly.", "Cache reference data and expose freshness."),
        ("Stocks", "NSE/BSE EOD bhavcopy.", "Download, checksum, parse, map symbols/ISIN, upsert EOD prices."),
        ("ULIP policy data", "Manual entry, policy documents and unit statements.", "Parser templates produce policy, funds, units, charges, switches, withdrawals."),
        ("ULIP email", "Gmail MCP.", "Search authorized messages, ingest attachments/metadata, avoid duplicate message processing."),
        ("ULIP fund performance", "Insurer pages or suitable data providers.", "Keep generic fund performance separate from policy-specific value."),
        ("Market Research", "Combination of web scraping, APIs, documents and curated data.", "Provider details remain open; every datapoint stores provenance and confidence."),
    ])

    doc.add_heading("8. Major Data Flows", level=1)
    doc.add_heading("8.1 File and Email Ingestion", level=2)
    doc.add_picture(str(ingestion_png), width=Inches(7.2))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_numbered(doc, [
        "User uploads a PDF/XLSX file or initiates a Gmail MCP scan.",
        "The source is checksummed, stored, and registered as an import batch.",
        "A parser is selected using source type, filename, MIME type and content fingerprints.",
        "Extracted records are normalized to canonical transaction, policy, schedule or research models.",
        "Validation identifies hard errors, warnings and probable duplicates.",
        "User reviews uncertain records and commits accepted records.",
        "A recalculation job updates holdings, tax lots, snapshots and affected reports.",
    ])

    doc.add_heading("8.2 Daily Market Valuation", level=2)
    add_numbered(doc, [
        "Scheduler starts provider jobs after expected publication windows.",
        "Mutual-fund NAV adapters run in configured priority order; stock bhavcopy loaders process NSE/BSE files.",
        "Normalized prices are quality checked for date, magnitude, duplicates and stale values.",
        "Affected holdings are recalculated under a distributed lock.",
        "A dated family/investor portfolio snapshot is produced and data freshness is exposed to the UI.",
    ])

    doc.add_heading("8.3 Reminder Flow", level=2)
    add_numbered(doc, [
        "Recurring schedules generate expected payment events.",
        "A daily job selects events entering configured reminder windows.",
        "The notification service creates idempotent in-app/email notifications.",
        "Events remain pending until linked to an imported/manual payment or marked paid, skipped, failed or cancelled.",
    ])

    doc.add_heading("9. Security and Privacy", level=1)
    add_bullets(doc, [
        "Use secure password hashing, short-lived sessions/tokens, CSRF protection where relevant, and optional MFA.",
        "Real personal information, PAN values, policy numbers, account numbers, email addresses, tokens, and portfolio data must never be committed to the repository.",
        "Local PI-bearing values must live only in ignored local configuration files or the private data folder, for example config/app.local.toml, .env, or data/.",
        "Mask PAN, policy numbers and account identifiers in routine UI and logs; encrypt sensitive columns where practical.",
        "Encrypt traffic with TLS where remote access is enabled and encrypt the local data folder at rest using OS-level disk encryption or an application-managed encrypted archive.",
        "Use least-privilege service credentials and keep provider secrets outside source control.",
        "Validate file type and size, scan uploads where available, and never execute document content.",
        "Only sanitized fixtures and placeholder config examples may be committed; generated exports from real data are private artifacts.",
        "Audit sign-in, sensitive-field reveal, upload, import commit, transaction edit/delete, report export and recommendation execution.",
        "Because Phase 1 is personal use, there is no family-member consent workflow; this decision must be revisited before multi-user use.",
    ])

    doc.add_heading("10. Deployment Architecture", level=1)
    doc.add_picture(str(deployment_png), width=Inches(7.0))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_table(doc, ["Environment", "Topology", "Purpose"], [
        ("Local development", "Local web/API process, DuckDB file, managed data folder, optional Docker.", "Developer iteration, sample imports, unit/integration tests."),
        ("Personal production", "Single trusted machine with scheduled file backups and export snapshots.", "Phase 1 operational deployment."),
        ("Future hosted", "Migrate repository layer to PostgreSQL, object storage, and separate workers.", "Public or multi-user deployment after compliance review."),
    ])

    doc.add_heading("11. Availability, Performance and Scaling", level=1)
    add_table(doc, ["Concern", "Phase 1 Target / Design"], [
        ("Dashboard", "Typical family portfolio summary within 3 seconds using snapshots and cached aggregates."),
        ("Imports", "Asynchronous with progress; target 10,000 rows per batch without UI blocking."),
        ("Market refresh", "Daily EOD completion with retries and visible provider freshness."),
        ("Recalculation", "Incremental by impacted investor/instrument/date; full rebuild remains available."),
        ("Availability", "Best-effort personal deployment; architecture remains compatible with 99.5 percent hosted target."),
        ("Scale path", "Split workers and provider adapters first; split services only when operational demand justifies it."),
    ])

    doc.add_heading("12. Observability and Operations", level=1)
    add_bullets(doc, [
        "Structured logs with correlation IDs for HTTP requests, import batches, jobs and provider runs.",
        "Metrics for job duration, parser success, duplicate rate, price freshness, failed symbols, calculation failures and reminder delivery.",
        "Operational screens for import failures, provider health, stale holdings, unmatched instruments and manual overrides.",
        "Daily file-copy backup of the DuckDB database and managed data folder with periodic restore testing.",
        "Health endpoints for API, DuckDB file access, data folder write access, job scheduler, and required provider configuration.",
    ])

    doc.add_heading("13. Failure and Degraded Modes", level=1)
    add_table(doc, ["Failure", "Expected Behavior"], [
        ("Primary MF provider unavailable", "Try configured fallbacks, preserve last known NAV, mark stale and record fallback reason."),
        ("Bhavcopy unavailable", "Retain prior close, mark stock valuations stale, retry after backoff."),
        ("Parser uncertainty", "Do not commit automatically; send records to user review with source evidence."),
        ("Gmail MCP unavailable", "Manual upload remains available; resume scan from last processed message ID."),
        ("Worker failure", "Job remains retryable and idempotent; no partial canonical commit."),
        ("Research source conflict", "Retain observations from each source, lower confidence, and expose evidence."),
    ])

    doc.add_heading("14. Delivery Sequence", level=1)
    add_table(doc, ["Increment", "Scope"], [
        ("1. Foundation", "Authentication, investors, instruments, accounts, manual transactions, document storage."),
        ("2. Ingestion", "PDF/XLSX pipeline, import review, deduplication, parser SDK."),
        ("3. Market data", "MF provider chain, NSE/BSE bhavcopy, daily valuation snapshots."),
        ("4. Analytics", "Holdings, PnL, XIRR, allocation, estimate-only tax and reports."),
        ("5. Schedules", "SIP/premium schedules, payment events and reminders."),
        ("6. ULIP and Gmail", "Policy/unit statement parsers and Gmail MCP extraction."),
        ("7. Research", "Research observation model, configurable collectors and recommendation framework."),
    ])

    doc.add_heading("15. Architecture Risks and Open Decisions", level=1)
    add_table(doc, ["Item", "Current Position"], [
        ("PDF variability", "Use parser templates, confidence and review; prioritize sample statements before broad support."),
        ("Bhavcopy licensing/automation", "Use for personal prototype and re-evaluate terms before broader use."),
        ("Research scraping", "Keep collectors isolated and configurable; record usage restrictions and source provenance."),
        ("Recommendation confidence", "Define scoring after research datapoints and quality rules are finalized."),
        ("Tax rules", "Estimate-only, version rules, and expose assumptions; not filing-grade."),
        ("Retention interpretation", "Configurable with current Indian financial year default; detailed deletion behavior belongs in implementation policy."),
    ])
    return doc


def build_lld(ingestion_png):
    doc = configure_document(
        "Investment Tracker - Low-Level Design",
        "Detailed module, data, API, workflow, and calculation design for Phase 1",
    )

    doc.add_heading("1. Implementation Baseline", level=1)
    add_table(doc, ["Layer", "Reference Technology", "Notes"], [
        ("Web", "Next.js, React, TypeScript, TanStack Query, chart library.", "Responsive operational UI; no server-side business calculations."),
        ("API", "FastAPI, Pydantic, repository layer over DuckDB Python client.", "REST JSON APIs, OpenAPI, typed validation and isolated persistence logic."),
        ("Workers", "In-process scheduler/background worker with durable job table.", "Parser, provider, recalculation, reports and reminders without Redis."),
        ("Database", "DuckDB single-file database.", "UUID text keys, DECIMAL money/quantity, JSON metadata, analytics-friendly local storage."),
        ("Storage", "Local managed data folder.", "Documents, raw files, payloads, backups, exports and reports."),
        ("Parsing", "pdfplumber/PyMuPDF, openpyxl/pandas, optional OCR.", "Structured extraction first; OCR only when text extraction fails."),
        ("Analytics", "Python Decimal, pandas/numpy where appropriate, scipy-finance equivalent for XIRR.", "Domain calculations remain deterministic and tested."),
        ("Packaging", "Local launcher scripts; Docker optional.", "One app stack plus DuckDB file and data folders for low maintenance."),
    ])

    doc.add_heading("1.1 Local Data Layout", level=2)
    add_code(doc, """data/
  investment_tracker.duckdb       # authoritative DuckDB database
  files/
    imports/                      # uploaded PDFs/XLSX and source artifacts
    documents/                    # policy documents and evidence
    raw-provider-payloads/        # optional captured API/web payloads
    reports/                      # generated PDF/XLSX reports
  exports/
    transactions.csv
    holdings.csv
    portfolio_summary.csv
    capital_gains_estimate.csv
    tax_estimate.csv
    market_prices.csv
  backups/
    2026-07-06T120000/
      investment_tracker.duckdb
      files/
      exports/
""")
    add_bullets(doc, [
        "The DuckDB file is the source of truth; CSV/Parquet exports are read-only snapshots for inspection and recovery assistance.",
        "External edits to CSV files are never treated as direct database updates; changes must be imported through the ingestion workflow.",
        "Startup creates missing folders, applies migrations, and runs a lightweight integrity check before enabling background jobs.",
    ])

    doc.add_heading("2. Source-Code Structure", level=1)
    add_code(doc, """apps/
  web/                         # Next.js UI
  api/                         # FastAPI entrypoint and HTTP routes
src/investment_tracker/
  identity/                    # user and investor profiles
  portfolio/                   # accounts, instruments, ledger, holdings
  ingestion/                   # batches, parsers, validation, review
  documents/                   # managed local files and extraction
  market_data/                 # provider adapters and prices
  analytics/                   # PnL, returns, allocation, snapshots
  tax/                         # estimate-only tax lots and summaries
  schedules/                   # SIP/premium schedules and payment events
  notifications/               # reminder policies and delivery
  reporting/                   # PDF/XLSX report generation
  research/                    # observations, collectors, features
  recommendations/            # modes, evidence and confidence
  audit/                       # immutable audit events
  shared/                      # DB, settings, jobs, errors, utilities
tests/
  unit/
  integration/
  fixtures/statements/
""")

    doc.add_heading("3. Core Domain Model", level=1)
    add_table(doc, ["Aggregate", "Key Entities", "Invariants"], [
        ("Family portfolio", "User, Investor, FamilyRelationship.", "PAN unique per family; one primary manager in Phase 1."),
        ("Investment ledger", "Account, Instrument, Transaction, TransactionCharge.", "Committed transactions are source-linked and never silently overwritten."),
        ("Position", "Holding, TaxLot, DisposalAllocation.", "Derived from ledger; quantity and cost must reconcile."),
        ("Market data", "Provider, ProviderRun, PriceObservation, CorporateAction.", "Unique source/instrument/date/type; source and freshness required."),
        ("Ingestion", "Document, ImportBatch, RawRecord, NormalizedRecord, ValidationIssue.", "Checksum deduplication; commit is atomic and idempotent."),
        ("Recurring payment", "PaymentSchedule, PaymentEvent, ReminderRule, Notification.", "One expected event per schedule/due date; notification keys are idempotent."),
        ("Analytics", "CalculationRun, PortfolioSnapshot, HoldingSnapshot, MetricValue.", "Calculation version and as-of date required."),
        ("Research", "ResearchSource, ResearchObservation, ResearchFeature.", "Provenance, observed date, retrieval date, confidence and usage note required."),
        ("Recommendation", "RecommendationRun, RecommendationItem, Evidence.", "Mode selected by user; sources, assumptions and confidence are mandatory."),
    ], widths=[1.2, 2.4, 3.7])

    doc.add_heading("4. Database Schema", level=1)
    doc.add_heading("4.1 Identity and Portfolio Tables", level=2)
    add_table(doc, ["Table", "Important Columns", "Constraints / Indexes"], [
        ("users", "id UUID, email, password_hash, timezone, currency, status, created_at.", "Unique lower(email)."),
        ("investors", "id, user_id, pan_ciphertext, pan_last4, legal_name, dob, relationship, residency, tax_profile.", "Unique user_id + PAN fingerprint; index user_id."),
        ("accounts", "id, investor_id, type, provider_name, masked_reference, currency, status, metadata_json.", "Index investor_id/type."),
        ("instruments", "id, asset_class, name, isin, symbol, exchange, scheme_code, sfin, issuer, status, metadata_json.", "Partial unique identifiers; trigram/name search."),
        ("instrument_aliases", "id, instrument_id, source, alias_type, alias_value.", "Unique source + alias_type + alias_value."),
        ("transactions", "id, investor_id, account_id, instrument_id, type, trade_date, settle_date, quantity, unit_price, gross_amount, net_amount, currency, source_record_id, status.", "Index investor/date and instrument/date; unique source record mapping."),
        ("transaction_charges", "id, transaction_id, charge_type, amount, tax_deductible.", "Index transaction_id."),
        ("holdings", "id, investor_id, account_id, instrument_id, quantity, cost_basis, market_value, price_date, realized_pnl, unrealized_pnl, calculation_run_id.", "Unique investor/account/instrument."),
        ("tax_lots", "id, acquisition_transaction_id, open_quantity, unit_cost, acquisition_date, rule_version.", "Index instrument/acquisition_date."),
        ("disposal_allocations", "id, disposal_transaction_id, tax_lot_id, quantity, proceeds, allocated_cost, gain, term_class.", "Unique disposal + lot."),
    ], font_size=8)

    doc.add_heading("4.2 Ingestion and Document Tables", level=2)
    add_table(doc, ["Table", "Important Columns", "Constraints / Indexes"], [
        ("documents", "id, owner_type/id, category, filename, mime_type, size, checksum, object_key, encrypted, status, retention_until.", "Unique checksum + owner where configured."),
        ("import_batches", "id, user_id, source_type, document_id, parser_key, parser_version, status, totals_json, started_at, completed_at.", "Index status/created_at."),
        ("raw_records", "id, batch_id, row_number, raw_json, raw_text, source_locator.", "Unique batch + row_number."),
        ("normalized_records", "id, raw_record_id, record_type, canonical_json, confidence, status, committed_entity_type/id.", "Index batch-derived status."),
        ("validation_issues", "id, normalized_record_id, severity, code, field, message, resolution.", "Index severity/status."),
        ("email_ingestion_state", "id, mailbox_key, last_cursor, last_scanned_at, query, status.", "Unique mailbox_key."),
        ("email_messages", "id, external_message_id, thread_id, sent_at, sender, subject, metadata_json, processed_at.", "Unique external_message_id."),
    ], font_size=8)

    doc.add_heading("4.3 Market, Schedule and Research Tables", level=2)
    add_table(doc, ["Table", "Important Columns", "Constraints / Indexes"], [
        ("providers", "id, key, domain, priority, enabled, config_json, terms_note.", "Unique key."),
        ("provider_runs", "id, provider_id, job_type, status, requested_at, completed_at, counters_json, error.", "Index provider/date/status."),
        ("price_observations", "id, instrument_id, provider_id, price_type, price_date, value, currency, retrieved_at, quality_status, raw_ref.", "Unique instrument/provider/type/date."),
        ("payment_schedules", "id, investor_id, instrument_id/policy_id, type, amount, frequency, start_date, end_date, next_due_date, grace_days, status, reminder_config_json.", "Index next_due_date/status."),
        ("payment_events", "id, schedule_id, expected_date, expected_amount, paid_date, paid_amount, status, linked_transaction_id.", "Unique schedule + expected_date."),
        ("notifications", "id, event_type, entity_type/id, channel, idempotency_key, scheduled_at, sent_at, status, payload_json.", "Unique idempotency_key."),
        ("research_sources", "id, key, source_type, base_url, enabled, usage_note, config_json.", "Unique key."),
        ("research_observations", "id, source_id, subject_type/id, metric_key, value_json, observed_at, retrieved_at, confidence, raw_ref.", "Index subject/metric/observed_at."),
        ("recommendation_runs", "id, user_id, mode, as_of_date, inputs_json, assumptions_json, confidence, status, calculation_version.", "Index user/date/mode."),
        ("recommendation_items", "id, run_id, subject_type/id, action, rationale, evidence_json, priority.", "Index run_id."),
    ], font_size=8)

    doc.add_heading("5. API Design", level=1)
    doc.add_paragraph("All endpoints use `/api/v1`, JSON, UUID identifiers, ISO-8601 dates, decimal values serialized as strings, and a standard error envelope.")
    add_code(doc, """{
  "error": {
    "code": "IMPORT_VALIDATION_FAILED",
    "message": "The import contains records requiring review.",
    "details": {"batch_id": "...", "error_count": 3},
    "correlation_id": "..."
  }
}""")
    add_table(doc, ["Method and Path", "Purpose", "Important Behavior"], [
        ("POST /auth/login", "Create authenticated session.", "Rate limited; records audit event."),
        ("GET/POST /investors", "List or create family investors.", "PAN accepted only over TLS and stored masked/encrypted."),
        ("GET/POST /accounts", "Manage investment accounts and policies.", "Scoped to investor owned by current user."),
        ("GET/POST /transactions", "Query or manually enter ledger transactions.", "Supports idempotency key and validation."),
        ("POST /imports", "Create upload/import batch.", "Returns presigned upload or accepts multipart for local deployment."),
        ("POST /imports/{id}/parse", "Queue parser execution.", "Idempotent for parser version and document checksum."),
        ("GET /imports/{id}/records", "Review normalized records and validation issues.", "Filter by severity/status."),
        ("POST /imports/{id}/commit", "Atomically commit accepted records.", "Rejects unresolved hard errors."),
        ("GET /portfolio/summary", "Family or investor portfolio snapshot.", "As-of date, filters and freshness included."),
        ("GET /holdings", "Holding-level metrics.", "Supports investor, asset class, account and tag filters."),
        ("GET /instruments/{id}/performance", "Price and performance series.", "Returns source and missing-data intervals."),
        ("POST /market-data/refresh", "Queue authorized refresh.", "Admin/personal user action with job status."),
        ("GET/POST /payment-schedules", "Manage SIP and premium schedules.", "Generates expected events transactionally."),
        ("POST /payment-events/{id}/status", "Mark paid/skipped/failed/cancelled.", "Can link to transaction."),
        ("POST /gmail/scans", "Run Gmail MCP extraction workflow.", "Stores query/cursor; does not expose mailbox credentials."),
        ("POST /reports", "Queue selected report.", "Portfolio, ledger, capital gains estimate or tax estimate."),
        ("GET /reports/{id}/download", "Download generated artifact.", "Short-lived signed URL and audit event."),
        ("POST /research/collect", "Run configured research collectors.", "Provider details remain configuration driven."),
        ("POST /recommendations", "Run selected recommendation mode.", "Checks dataset eligibility and returns evidence/confidence."),
    ], widths=[2.2, 2.0, 3.2], font_size=8)

    doc.add_heading("6. Ingestion Framework", level=1)
    doc.add_picture(str(ingestion_png), width=Inches(7.2))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_heading("6.1 Parser Contract", level=2)
    add_code(doc, """class StatementParser(Protocol):
    key: str
    version: str
    supported_mime_types: set[str]

    def detect(self, document: DocumentRef) -> DetectionResult: ...
    def extract(self, document: DocumentRef) -> list[RawRecord]: ...
    def normalize(self, record: RawRecord, context: ParseContext) -> NormalizedRecord: ...
    def validate(self, record: NormalizedRecord) -> list[ValidationIssue]: ...
""")
    add_bullets(doc, [
        "Detection returns confidence and evidence; parser selection requires a configurable threshold.",
        "Extraction never writes canonical portfolio tables.",
        "Normalization maps source values into typed canonical records with source locators.",
        "Commit occurs only after validation and review, inside an application-controlled write transaction.",
        "Parser version is immutable for a completed batch; reprocessing creates a new attempt.",
    ])

    doc.add_heading("6.2 Supported Initial Parser Families", level=2)
    add_table(doc, ["Parser", "Initial Inputs", "Canonical Outputs"], [
        ("Generic XLSX transaction parser", "Simple downloaded worksheets with configurable column mapping.", "Transactions, charges, accounts, unknown instruments."),
        ("Text PDF statement parser", "PDFs with extractable tables/text.", "Transactions, holdings, policy details, schedules."),
        ("ULIP policy document parser", "Policy schedule and benefit details.", "Policy account, premium schedule, product/fund references."),
        ("ULIP unit statement parser", "Unit transactions and current allocation.", "Funds, units, NAV, charges, switches, withdrawals, value."),
        ("Bhavcopy parser", "NSE/BSE EOD CSV/ZIP.", "Instrument aliases and EOD price observations."),
        ("Gmail attachment parser", "Authorized ULIP messages and attachments.", "Documents plus policy/payment metadata."),
    ])

    doc.add_heading("6.3 Deduplication", level=2)
    add_bullets(doc, [
        "Document duplicate key: SHA-256 checksum plus owner and category.",
        "Email duplicate key: external Gmail message ID and attachment checksum.",
        "Transaction strong key: source reference/contract number when present.",
        "Transaction heuristic key: investor, account, instrument, type, trade date, quantity, net amount and currency.",
        "Probable duplicates are reviewed; automatic rejection is limited to exact strong-key matches.",
    ])

    doc.add_heading("7. Market Data Adapter Design", level=1)
    add_code(doc, """class MarketDataProvider(Protocol):
    key: str
    capabilities: set[Capability]

    async def resolve_instrument(self, query: InstrumentQuery) -> list[InstrumentMatch]: ...
    async def latest_prices(self, instruments: list[InstrumentRef]) -> list[PricePoint]: ...
    async def history(self, instrument: InstrumentRef, start: date, end: date) -> list[PricePoint]: ...
    async def health(self) -> ProviderHealth: ...
""")
    add_table(doc, ["Adapter", "Capability", "Fallback / Quality Rule"], [
        ("MFapiAdapter", "MF scheme lookup, latest and historical NAV.", "Primary; reject invalid date/value and compare suspicious moves."),
        ("FinApiAdapter", "MF fallback, IPO and market information.", "Use when primary missing/stale; store fallback reason."),
        ("AmfiNavAdapter", "MF reconciliation and second fallback.", "Batch parser; authoritative reconciliation source."),
        ("NseBhavcopyAdapter", "NSE EOD equity prices.", "Checksum file; map by symbol/ISIN; retain raw file."),
        ("BseBhavcopyAdapter", "BSE EOD equity prices.", "Cross-check and cover BSE-only instruments."),
        ("UlipFundAdapter", "Fund-level NAV/performance from configurable providers.", "Never substitute for policy units/charges."),
    ])
    add_bullets(doc, [
        "Circuit breaker opens after repeated provider failures.",
        "Rate limiting is provider-specific and implemented in the adapter/job layer.",
        "A price is stale when its date is older than the expected publication calendar for its asset class.",
        "Manual prices require an effective date, user note and audit event, and do not overwrite provider observations.",
    ])

    doc.add_heading("8. Calculation Engine", level=1)
    doc.add_heading("8.1 Calculation Run", level=2)
    add_bullets(doc, [
        "Input scope: investor(s), instruments, effective date range and reason.",
        "Lock key: calculation:{investor_id}:{as_of_date}.",
        "Calculation version includes ledger algorithm, tax-rule version and market-data selection policy.",
        "Outputs are written to staging tables and swapped/committed atomically.",
        "A failed run leaves the prior successful snapshot active.",
    ])

    doc.add_heading("8.2 Holding and PnL Rules", level=2)
    add_table(doc, ["Metric", "Rule"], [
        ("Quantity", "Sum signed unit movements through as-of date."),
        ("Invested amount", "Acquisition cash flows plus capitalized charges, less returned capital where applicable."),
        ("Market value", "Quantity multiplied by selected price/NAV; manual assets use latest effective valuation."),
        ("Unrealized PnL", "Market value minus remaining cost basis."),
        ("Realized PnL", "Disposal proceeds minus allocated lot cost minus eligible disposal charges."),
        ("Income", "Dividends, interest, rent and other income tracked separately from capital gain."),
        ("Portfolio value", "Sum market values plus cash balances where represented."),
    ])

    doc.add_heading("8.3 Return Calculations", level=2)
    add_table(doc, ["Metric", "Implementation"], [
        ("Absolute return", "(Current value + realized proceeds + income - net invested) / net invested."),
        ("CAGR", "(Ending value / beginning value)^(365/days) - 1 when cash flows permit."),
        ("XIRR", "Solve NPV(rate) = 0 using dated signed cash flows; current value is final positive cash flow."),
        ("Time-weighted return", "Chain sub-period returns around external cash flows; optional after MVP."),
        ("Benchmark-relative", "Portfolio return minus selected benchmark return over aligned dates."),
    ])
    add_bullets(doc, [
        "Use Decimal for stored money and quantity; convert to controlled float only inside numerical root finding.",
        "Return null with a reason when cash-flow signs do not permit XIRR or data history is incomplete.",
        "Every response exposes as-of date, selected price source, data gaps and calculation version.",
    ])

    doc.add_heading("9. Tax Estimate Design", level=1)
    add_bullets(doc, [
        "Use FIFO lot matching where applicable for Indian securities in the estimate engine.",
        "Classify holding period using versioned rules by asset class and transaction date.",
        "Keep tax rules in effective-dated configuration rather than hard-coded UI logic.",
        "Produce estimate-only STCG/LTCG, income and charge summaries by PAN and Indian financial year.",
        "Show assumptions, excluded transactions, missing acquisition costs and manual overrides.",
    ])
    add_code(doc, """TaxEstimateResult:
  financial_year: "2026-27"
  investor_id: UUID
  rule_version: "india-estimate-2026.1"
  realized:
    short_term_gain: Decimal
    long_term_gain: Decimal
  income:
    dividends: Decimal
    interest: Decimal
  estimated_liability: Decimal | null
  assumptions: list[str]
  warnings: list[str]
""")

    doc.add_heading("10. SIP and Premium Scheduling", level=1)
    add_bullets(doc, [
        "Frequency values: monthly, quarterly, half-yearly, yearly and custom interval.",
        "Schedule generation creates payment events through a rolling horizon, initially 12 months.",
        "When a schedule changes, future pending events are regenerated; historical events remain unchanged.",
        "Imported/manual transactions can be matched to expected events by account, instrument/policy, date tolerance and amount tolerance.",
        "Default reminder windows are configurable, for example 7 days, 3 days, due date and overdue.",
    ])
    add_table(doc, ["Event Status", "Meaning"], [
        ("UPCOMING", "Future expected payment."),
        ("DUE", "Payment date reached and not matched."),
        ("PAID", "Matched or manually confirmed payment."),
        ("FAILED", "Known failed debit/payment."),
        ("SKIPPED", "Intentionally not paid for this occurrence."),
        ("OVERDUE", "Past due/grace date without payment."),
        ("CANCELLED", "No longer expected due to schedule cancellation."),
    ])

    doc.add_heading("11. Gmail MCP Ingestion", level=1)
    add_numbered(doc, [
        "User initiates a scan with a bounded Gmail query and date range.",
        "The connector returns message metadata and permitted attachments; credentials remain managed by the MCP connector.",
        "Message IDs and attachment checksums are checked for duplicates.",
        "Relevant attachments are stored as Documents and sent through existing parsers.",
        "Extracted premium dates, policy references and fund details require review when confidence is below threshold.",
        "The mailbox cursor and last scan time are saved for incremental scans.",
    ])
    add_bullets(doc, [
        "Initial query patterns should target known insurer senders and terms such as policy statement, unit statement, premium receipt and renewal.",
        "Email body content should be minimized after extraction; retain only what is required for traceability.",
        "Manual upload remains the fallback when Gmail MCP is unavailable.",
    ])

    doc.add_heading("12. Market Research Submodule", level=1)
    add_table(doc, ["Layer", "Responsibility"], [
        ("Collectors", "API, scraper, document or manual collectors fetch raw observations."),
        ("Normalizer", "Maps source-specific fields to metric keys and subject identifiers."),
        ("Quality", "Applies freshness, completeness, conflict and plausibility rules."),
        ("Feature builder", "Builds reusable datasets for analytics and recommendations."),
        ("Provenance", "Links each feature back to observations, raw references and assumptions."),
        ("Registry", "Declares which datapoints are required by each recommendation mode."),
    ])
    add_code(doc, """ResearchObservation:
  subject: {type: "instrument", id: UUID}
  metric_key: "fund.expense_ratio"
  value: 0.0125
  observed_at: datetime
  retrieved_at: datetime
  source_key: "configurable-provider"
  source_url: str | null
  confidence: 0.0..1.0
  usage_note: str | null
  raw_reference: str | null
""")

    doc.add_heading("13. Recommendation Framework", level=1)
    add_code(doc, """class RecommendationMode(Protocol):
    key: str
    required_features: set[str]

    def eligibility(self, context: PortfolioContext) -> EligibilityResult: ...
    def run(self, context: PortfolioContext, parameters: dict) -> RecommendationResult: ...
""")
    add_bullets(doc, [
        "The user selects the mode; the system shows availability based on required data.",
        "Candidate modes are risk-based allocation, goal-based allocation, benchmark-relative review, tax-aware rebalancing, model portfolio comparison and rule-based alerts.",
        "Each output includes selected mode, as-of date, data sources, assumptions, confidence score and evidence links.",
        "Confidence should combine source reliability, freshness, completeness, cross-source agreement and model stability; the exact formula remains configurable.",
        "Recommendation runs are immutable snapshots and never execute trades.",
    ])

    doc.add_heading("14. Reporting", level=1)
    add_table(doc, ["Report", "Required Sections"], [
        ("Portfolio summary", "Family/investor totals, allocation, holdings, returns, freshness, top gains/losses."),
        ("Transaction ledger", "Filtered canonical transactions, charges, source reference and import batch."),
        ("Capital gains estimate", "Disposals, allocated lots, holding period, proceeds, cost and estimated gain."),
        ("Tax estimate", "PAN/FY summary, STCG/LTCG, income, assumptions, exclusions and warnings."),
    ])
    add_bullets(doc, [
        "Report request stores filters, as-of date, calculation version and template version.",
        "Generation is asynchronous; completed files are stored in the managed local reports folder.",
        "PDF and XLSX output use the same query/result model to avoid inconsistent totals.",
    ])

    doc.add_heading("15. Caching and Concurrency", level=1)
    add_table(doc, ["Item", "Strategy"], [
        ("Portfolio summary", "Cache by user/investor/as-of/filter plus calculation run ID; invalidate after successful recalculation."),
        ("Provider responses", "Short cache according to data type; authoritative observation still written to DuckDB."),
        ("Imports", "Batch-level lock prevents duplicate parse/commit jobs."),
        ("Calculations", "Investor/as-of distributed lock; last successful result remains visible."),
        ("Scheduled events", "Unique schedule/date constraint prevents duplicate generation."),
        ("Notifications", "Idempotency key prevents duplicate sends for event/window/channel."),
    ])

    doc.add_heading("16. Security Implementation", level=1)
    add_bullets(doc, [
        "Use Argon2id password hashing and secure HTTP-only cookies or short-lived tokens.",
        "Do not commit real PI, user data, provider tokens, local mailbox identifiers, account numbers, policy numbers, PANs, documents, exports, reports, or DuckDB files.",
        "Use config/app.example.toml for structure only; real values must be read from ignored local files such as config/app.local.toml or .env.",
        "Application startup must refuse to run in development mode if configured private data paths point inside a tracked source directory outside the approved ignored data folder.",
        "Store PAN fingerprint for uniqueness, encrypted PAN for reveal, and last four characters for display.",
        "Use application-level authorization on every investor-scoped query even in single-user Phase 1.",
        "Generate short-lived signed object URLs; do not expose raw object keys publicly.",
        "Redact PAN, policy, account, email body and secrets from logs.",
        "Validate MIME type using content signatures and impose configurable file-size limits.",
        "Keep Gmail MCP tokens and third-party credentials in connector/secret storage, not the application database where avoidable.",
    ])

    doc.add_heading("17. Error Handling and Idempotency", level=1)
    add_table(doc, ["Operation", "Idempotency Key / Recovery"], [
        ("Manual transaction create", "Client idempotency key scoped to user."),
        ("File upload", "Document checksum and batch creation key."),
        ("Parse job", "Batch ID + parser key + version."),
        ("Import commit", "Batch ID + accepted record set version."),
        ("Provider ingestion", "Provider + data type + effective date + source artifact checksum."),
        ("Snapshot calculation", "Investor scope + as-of date + calculation version."),
        ("Notification", "Payment event + reminder window + channel."),
        ("Report", "Request ID; retry replaces failed artifact but preserves request metadata."),
    ])

    doc.add_heading("18. Background Jobs", level=1)
    add_table(doc, ["Job", "Trigger", "Retry / SLA"], [
        ("parse_import", "User action after upload.", "3 retries for transient errors; parser errors go to review."),
        ("commit_import", "User confirms review.", "No blind retry after validation conflict; transactional."),
        ("refresh_mutual_fund_nav", "Daily schedule/manual.", "Provider fallback and exponential backoff."),
        ("ingest_bhavcopy", "Daily after publication window.", "Retry until cutoff; stale alert if missing."),
        ("recalculate_portfolio", "Import/edit/price update.", "Coalesce by investor; retain prior snapshot on failure."),
        ("generate_payment_events", "Nightly and schedule changes.", "Idempotent unique constraints."),
        ("send_reminders", "Daily/hourly depending channel.", "Retry transient delivery failure; idempotent."),
        ("scan_gmail", "Manual or configured schedule.", "Resume from cursor; attachment-level dedupe."),
        ("generate_report", "User request.", "Retry rendering once; preserve diagnostic."),
        ("collect_research", "Manual or collector schedule.", "Collector-specific rate limit and retry policy."),
    ], font_size=8)

    doc.add_heading("19. Testing Strategy", level=1)
    add_table(doc, ["Test Type", "Coverage"], [
        ("Unit", "Calculations, tax lot matching, schedule generation, normalization and confidence rules."),
        ("Golden-file parser", "Known PDF/XLSX fixtures with expected normalized JSON and validation issues."),
        ("Integration", "DuckDB transactions, local file storage, job idempotency and API authorization."),
        ("Provider contract", "Recorded/synthetic responses for success, missing data, throttling and schema changes."),
        ("Reconciliation", "Imported statement totals versus canonical ledger and holdings."),
        ("Property-based", "Transaction sequences preserve quantity/cost invariants and no negative lot quantities."),
        ("End-to-end", "Upload to review to commit to dashboard/report; schedule to reminder; Gmail attachment to ULIP record."),
        ("Security", "PAN masking, object authorization, upload validation and secret/log redaction."),
    ])
    add_bullets(doc, [
        "Financial tests use exact expected Decimal results and documented rounding.",
        "Every production parser requires representative sanitized fixtures.",
        "Calculation-version changes require regression snapshots before deployment.",
    ])

    doc.add_heading("20. Configuration", level=1)
    add_code(doc, """APP_ENV=development
DUCKDB_PATH=./data/investment_tracker.duckdb
DATA_DIR=./data/files
EXPORT_DIR=./data/exports
BACKUP_DIR=./data/backups
APP_TIMEZONE=Asia/Kolkata
BASE_CURRENCY=INR
RETENTION_POLICY=current_indian_financial_year
MF_PROVIDER_ORDER=mfapi,finapi,amfi
MARKET_DATA_STALE_AFTER_DAYS=3
DOCUMENT_MAX_SIZE_MB=25
ALLOW_REAL_DATA_IN_REPOSITORY=false
""")
    doc.add_paragraph(
        "Secrets such as passwords and API keys must be supplied through ignored local config, secret storage or environment injection and must not be committed. "
        "Tracked config files are examples only and must contain placeholders rather than real PI or portfolio data."
    )

    doc.add_heading("21. Migration and Delivery Plan", level=1)
    add_numbered(doc, [
        "Create repository skeleton, local launcher, CI, DuckDB migration scripts and shared error/audit infrastructure.",
        "Implement identity, investors, accounts, instruments and manual transaction ledger.",
        "Implement document storage, import batches, generic XLSX parser and review/commit workflow.",
        "Implement market provider adapters, bhavcopy loaders, holdings and daily snapshots.",
        "Implement analytics, estimate-only tax lots and all four required reports.",
        "Implement SIP/premium schedules, payment events and notifications.",
        "Implement ULIP policy/unit statement parsing and Gmail MCP workflow.",
        "Implement research observation registry and the first user-selectable recommendation mode.",
    ])

    doc.add_heading("22. LLD Completion Criteria", level=1)
    add_bullets(doc, [
        "Database migrations exist for all Phase 1 aggregates.",
        "OpenAPI contracts and error codes are reviewed.",
        "Parser SDK and at least one PDF and XLSX fixture are proven end to end.",
        "Market data fallback and freshness behavior is tested.",
        "Portfolio calculations reconcile against fixture portfolios.",
        "Required reports use versioned calculation outputs.",
        "Security, backup and restore procedures are documented and exercised.",
    ])
    return doc


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    architecture_png = TMP_DIR / "architecture.png"
    ingestion_png = TMP_DIR / "ingestion.png"
    deployment_png = TMP_DIR / "deployment.png"

    architecture_diagram(architecture_png)
    ingestion_diagram(ingestion_png)
    deployment_diagram(deployment_png)

    hld = build_hld(architecture_png, ingestion_png, deployment_png)
    hld.save(HLD_PATH)
    lld = build_lld(ingestion_png)
    lld.save(LLD_PATH)

    for path in [architecture_png, ingestion_png, deployment_png]:
        path.unlink(missing_ok=True)
    try:
        TMP_DIR.rmdir()
        TMP_DIR.parent.rmdir()
    except OSError:
        pass

    print(HLD_PATH)
    print(LLD_PATH)


if __name__ == "__main__":
    main()
