import sys

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.shared import Inches, Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


OUTPUT_PATH = sys.argv[1] if len(sys.argv) > 1 else "output/doc/investment-tracker-requirements.docx"


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_text(cell, text, bold=False):
    cell.text = ""
    paragraph = cell.paragraphs[0]
    run = paragraph.add_run(text)
    run.bold = bold
    run.font.size = Pt(9)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP


def add_table(document, headers, rows, widths=None):
    table = document.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr_cells = table.rows[0].cells
    for idx, header in enumerate(headers):
        set_cell_text(hdr_cells[idx], header, bold=True)
        set_cell_shading(hdr_cells[idx], "D9EAF7")
    for row in rows:
        cells = table.add_row().cells
        for idx, value in enumerate(row):
            set_cell_text(cells[idx], value)
    if widths:
        for row in table.rows:
            for idx, width in enumerate(widths):
                row.cells[idx].width = Inches(width)
    document.add_paragraph()
    return table


def add_bullets(document, items, style="List Bullet"):
    for item in items:
        document.add_paragraph(item, style=style)


def add_numbered(document, items):
    for item in items:
        document.add_paragraph(item, style="List Number")


doc = Document()
section = doc.sections[0]
section.top_margin = Inches(0.7)
section.bottom_margin = Inches(0.7)
section.left_margin = Inches(0.75)
section.right_margin = Inches(0.75)

styles = doc.styles
styles["Normal"].font.name = "Aptos"
styles["Normal"].font.size = Pt(10)
for style_name in ["Title", "Heading 1", "Heading 2", "Heading 3"]:
    styles[style_name].font.name = "Aptos Display"

title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title.add_run("Investment Tracker - Comprehensive Requirements")
run.bold = True
run.font.size = Pt(20)

subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
subtitle.add_run("Product requirements for a robust family portfolio, performance, PnL, and tax tracking platform").italic = True

doc.add_paragraph("Version: 1.0")
doc.add_paragraph("Date: 2026-05-25")
doc.add_paragraph("Source: Expanded from inv-tracker-requirement.docx high-level vision.")

doc.add_heading("1. Executive Summary", level=1)
doc.add_paragraph(
    "The Investment Tracker will help users maintain a consolidated view of investments across self and family members, "
    "identified by PAN, while tracking performance, realized and unrealized profit and loss, tax liabilities, allocation risk, "
    "and market-relative insights. The product should support both automated imports and manual entry across asset classes "
    "including mutual funds, stocks, ULIPs, real estate, fixed income, gold, cash equivalents, and custom assets."
)

doc.add_heading("2. Product Goals", level=1)
add_bullets(doc, [
    "Provide a single source of truth for all family investments, ownership, transactions, valuation, and documents.",
    "Show accurate portfolio value, returns, PnL, and tax implications at investor, asset class, account, and family levels.",
    "Compare individual holdings and the overall portfolio against relevant benchmarks and market trends.",
    "Reduce manual effort through file uploads, broker/CAS imports, validation, deduplication, and reconciliation workflows.",
    "Protect sensitive personal, PAN, tax, financial, and document data with strong security and privacy controls.",
    "Enable extensible support for new asset classes, brokers, statements, tax rules, and analytics modules."
])

doc.add_heading("3. Scope", level=1)
add_table(doc, ["Area", "In Scope", "Out of Scope for Initial Release"], [
    ("Users and family", "Registration, PAN capture, family member relationships, investor-level portfolio views managed by the primary investment manager.", "Separate family-member logins, consent flows, complex estate planning, and legal inheritance workflows."),
    ("Investments", "Mutual funds, stocks, ULIPs, real estate, fixed income, gold, cash, other custom assets.", "Direct trade execution or broking."),
    ("Data input", "Manual forms, file upload, statement parsing, import history, validation, error correction.", "Direct broker, AMC, or account aggregator integrations in the first version."),
    ("Analytics", "Returns, PnL, tax estimates, allocation, benchmark comparison, risk concentration.", "Personalized regulated investment advice unless separately licensed."),
    ("Reporting", "Dashboards, exports, estimate-only tax summaries, investor reports, audit trail.", "Official tax filing submission to government portals or filing-grade tax computation."),
])

doc.add_heading("3.1 Phase 1 Product Decisions", level=2)
add_bullets(doc, [
    "The first version shall be India-only and optimized for personal use by a primary investment manager.",
    "The primary user shall manage all family member and investor records; separate family-member login and consent workflows are not required for Phase 1.",
    "Tax calculations shall be estimate-only for launch and shall not be positioned as filing-grade output.",
    "Initial ingestion shall be file-based and manual-entry based; direct broker, AMC, and account aggregator integrations are deferred.",
    "Retention settings shall be configurable, with the initial default aligned to the current Indian financial year.",
    "Research capabilities, recommendations, and portfolio rebalancing suggestions are planned as on-demand features, with clear factual basis and appropriate advice/disclaimer guardrails."
])

doc.add_heading("4. User Personas", level=1)
add_table(doc, ["Persona", "Primary Needs", "Success Criteria"], [
    ("Individual investor", "Track holdings, returns, dividends, taxes, and goals.", "Can understand net worth, PnL, and performance without spreadsheets."),
    ("Family portfolio manager", "Track spouse, parents, children, joint investments, and PAN-level liabilities.", "Can filter and report by person, relationship, asset class, and tax owner."),
    ("High activity investor", "Import broker statements, reconcile trades, monitor realized gains.", "Can upload statements repeatedly without duplicates or broken holdings."),
    ("Tax preparer or CA", "Review transaction history, realized gains, STCG/LTCG, income, and evidence.", "Can export clean summaries with supporting audit trails."),
    ("Product administrator", "Manage masters, data providers, tax rules, parsing templates, and support cases.", "Can correct operational issues without direct database intervention.")
])

doc.add_heading("5. Core Functional Requirements", level=1)
functional_sections = {
    "5.1 Account, Identity, and Family": [
        "The system shall support user registration using email or mobile with secure password and optional multi-factor authentication.",
        "The system shall capture PAN, full name, date of birth, residency status, tax profile, and contact details for the primary user.",
        "The system shall allow users to add family members with relationship, PAN, ownership status, and consent/authorization metadata.",
        "The system shall support individual, joint, nominee, guardian, and minor ownership scenarios where relevant to asset type.",
        "The system shall support investor-level permissions so a user can view or manage only authorized family portfolios.",
        "The system shall validate PAN format and prevent duplicate PAN records within the same family account."
    ],
    "5.2 Investment Master and Asset Classes": [
        "The system shall maintain an asset class taxonomy covering mutual funds, stocks, ETFs, bonds, deposits, PPF/EPF/NPS, ULIPs, real estate, gold, cash, crypto or other custom assets if enabled.",
        "The system shall support instrument masters with identifiers such as ISIN, ticker, exchange, AMC, scheme code, folio, policy number, property identifier, and custom reference IDs.",
        "The system shall allow instrument metadata enrichment such as sector, industry, market cap, geography, risk grade, lock-in, maturity date, expense ratio, and benchmark.",
        "The system shall support inactive, matured, redeemed, sold, transferred, and written-off investment statuses.",
        "The system shall support tagging investments by goal, strategy, broker, family member, liquidity bucket, and custom labels."
    ],
    "5.3 Data Capture and Imports": [
        "The system shall allow manual entry of purchases, sales, SIPs, SWPs, STPs, dividends, bonuses, splits, interest, fees, taxes, and adjustments.",
        "The system shall allow users to register recurring SIP schedules with frequency, start date, end date, installment amount, debit account, folio, mandate details, and next expected payment date.",
        "The system shall allow users to register premium payment schedules for ULIPs, insurance-linked investments, and other recurring premium products with due date, grace period, frequency, amount, payment mode, and policy status.",
        "The system shall track payment status for each SIP installment and premium due date as upcoming, paid, missed, skipped, failed, cancelled, or overdue.",
        "The system shall support upload of consolidated account statements, broker ledgers, demat statements, mutual fund statements, ULIP statements, and custom CSV/XLSX templates.",
        "The system shall parse uploaded files into normalized transactions and holdings with a pre-import review screen.",
        "The system shall detect duplicates using source file, account, instrument, transaction date, quantity, amount, and reference number.",
        "The system shall record import batches, file names, parser version, validation errors, accepted records, rejected records, and user corrections.",
        "The system shall provide downloadable error reports for failed imports.",
        "The system shall allow users to map unknown columns and save reusable import templates."
    ],
    "5.4 Valuation and Market Data": [
        "The system shall fetch latest NAV for mutual funds and latest market price for listed stocks and ETFs from reliable data providers.",
        "The system shall maintain historical price and NAV data required for return calculations, benchmarks, and tax computations.",
        "The system shall allow manual valuation for real estate, private assets, gold, deposits, and custom investments with effective date and evidence notes.",
        "The system shall show data freshness, last updated time, source, and fallback status for every market-derived valuation.",
        "The system shall handle non-trading days, missing prices, stale data, corporate actions, splits, bonuses, mergers, and fund scheme changes.",
        "The system shall preserve historical valuations for auditability instead of overwriting past calculated portfolio snapshots."
    ],
    "5.5 Performance and Analytics": [
        "The system shall calculate absolute return, annualized return, XIRR, CAGR, time-weighted return where applicable, and benchmark-relative performance.",
        "The system shall compute realized PnL, unrealized PnL, dividends, interest, fees, taxes, net inflow, net outflow, and current value.",
        "The system shall support portfolio views by investor, family, asset class, instrument, sector, geography, account, broker, goal, and time period.",
        "The system shall compare mutual funds with scheme benchmark, category average, and selected index.",
        "The system shall compare stocks with market index, sector index, and watchlist peers when available.",
        "The system shall identify concentration risks by asset class, issuer, AMC, sector, geography, market cap, liquidity, and single instrument exposure.",
        "The system shall show contribution to portfolio return by asset class and holding.",
        "The system shall support scenario analysis such as current asset allocation versus target allocation."
    ],
    "5.6 Tax and Compliance Calculations": [
        "The system shall calculate estimated tax liabilities by PAN and financial year.",
        "The system shall classify realized gains as short-term or long-term based on asset type, purchase date, sale date, and current tax rules.",
        "The system shall support lot matching methods required for asset class and jurisdiction, including FIFO where applicable.",
        "The system shall track tax-relevant income such as dividends, interest, rental income, capital gains, TDS, STT, stamp duty, brokerage, and other charges.",
        "The system shall separate tax estimates from official tax advice and display calculation assumptions.",
        "The system shall allow tax rule versions so historical calculations can be reproduced.",
        "The system shall export tax summaries suitable for CA review."
    ],
    "5.7 Dashboards and Reporting": [
        "The system shall provide a consolidated family dashboard with total portfolio value, invested amount, realized PnL, unrealized PnL, XIRR, allocation, and top movers.",
        "The system shall provide investor-level dashboards for each PAN.",
        "The system shall provide holding detail pages with transactions, valuation history, returns, benchmark comparison, documents, and notes.",
        "The system shall support drill-down from portfolio summary to asset class, instrument, transaction, and source import batch.",
        "The system shall generate downloadable reports in PDF and XLSX for portfolio summary, capital gains, income, allocation, and transaction ledger.",
        "The system shall support date range filters, financial year filters, custom grouping, and saved report configurations."
    ],
    "5.8 Alerts and Insights": [
        "The system shall notify users about large price movements, stale valuations, upcoming maturity, premium due dates, policy lapses, SIP failures, and allocation drift.",
        "The system shall notify users about upcoming SIP installments and premium payment due dates based on configurable reminder windows such as 7 days before, 3 days before, on due date, and after overdue status.",
        "The system shall allow reminder escalation for overdue SIPs and premiums until the user marks the payment as paid, skipped, cancelled, or no longer applicable.",
        "The system shall surface insights such as underperforming funds, over-concentration, idle cash, upcoming tax events, and missing transaction evidence.",
        "The system shall allow users to configure alert channels, thresholds, frequency, and quiet hours.",
        "The system shall distinguish factual insights from advice and provide clear supporting data."
    ],
    "5.9 Documents and Evidence": [
        "The system shall allow users to attach documents to investors, holdings, transactions, properties, policies, and import batches.",
        "The system shall support document categories such as statement, contract note, policy document, property deed, receipt, valuation certificate, tax certificate, and note.",
        "The system shall support OCR or metadata extraction where feasible, while requiring user confirmation before accepting extracted financial records.",
        "The system shall retain document upload history, owner, checksum, and access permissions."
    ],
    "5.10 Administration and Support": [
        "The system shall provide admin screens for instrument masters, data provider status, parser templates, tax rule configuration, and support diagnostics.",
        "The system shall support correction workflows for bad imports, wrong mappings, duplicate records, and market data exceptions.",
        "The system shall maintain audit logs for sensitive data access, user changes, imports, deletes, recalculations, and admin actions.",
        "The system shall provide feature flags for staged rollout of asset classes, parsers, and analytics modules."
    ],
    "5.11 Research, Recommendations, and Rebalancing": [
        "The system shall include Market Research as a submodule supporting research-data ingestion, normalization, enrichment, analytics, and recommendation inputs.",
        "The Market Research submodule shall support a combination of API-based data providers, web scraping, document extraction, and manually curated research inputs.",
        "Market Research provider integrations shall remain configurable and replaceable during the prototype phase because advanced analytics may require multiple data points from different sources.",
        "The Market Research submodule shall track source URL/provider, retrieval timestamp, freshness, confidence, parser version, and usage restrictions for every ingested research datapoint.",
        "The system shall provide recommendation and rebalancing modes as user-selectable options.",
        "The system shall support modes such as risk-based allocation, goal-based allocation, benchmark-relative review, tax-aware rebalancing, model portfolio comparison, and rule-based alerts when sufficient research data is available.",
        "The system shall disable, hide, or mark a recommendation mode as unavailable when required research data, market data, tax data, or portfolio data is missing.",
        "Each recommendation shall display the data sources used, key assumptions, and confidence score.",
        "Each recommendation shall preserve the recommendation request, selected mode, inputs, outputs, data timestamp, and confidence score for future review.",
        "Recommendation outputs shall be generated on demand and shall clearly separate factual portfolio analysis from suggested actions."
    ],
}

for heading, reqs in functional_sections.items():
    doc.add_heading(heading, level=2)
    add_bullets(doc, reqs)

doc.add_heading("6. Non-Functional Requirements", level=1)
add_table(doc, ["Category", "Requirement"], [
    ("Security", "Encrypt sensitive data at rest and in transit; PAN and financial identifiers must be masked in routine screens and logs."),
    ("Privacy", "Collect only required personal data, keep real PI and user portfolio data out of the repository, and store real local values only in ignored config/data files."),
    ("Availability", "Target 99.5 percent monthly availability for production once live, excluding planned maintenance."),
    ("Performance", "Dashboard summary should load within 3 seconds for typical portfolios; large imports should process asynchronously with visible progress."),
    ("Scalability", "Support growth from single-user portfolios to multi-member families with thousands of transactions and years of price history."),
    ("Accuracy", "Financial calculations must be deterministic, versioned, testable, and reproducible from raw transaction and price inputs."),
    ("Auditability", "Every calculated number should be traceable to source transactions, valuations, fees, tax rules, and calculation version."),
    ("Accessibility", "User interfaces should meet WCAG 2.1 AA for core workflows."),
    ("Localization", "Support INR and Indian financial year by default; design for additional currencies and jurisdictions later."),
    ("Reliability", "Imports, valuation jobs, and recalculations must be retryable and idempotent."),
    ("Maintainability", "Use modular services for imports, market data, calculations, reporting, tax rules, and notifications."),
    ("Observability", "Capture metrics, structured logs, traces, job status, data freshness, and calculation error rates.")
])

doc.add_heading("7. Data Requirements", level=1)
add_table(doc, ["Entity", "Key Fields"], [
    ("User", "User ID, name, email, mobile, authentication state, preferences, audit metadata."),
    ("Investor", "PAN, legal name, relationship, DOB, residency, tax profile, consent state, masked identifiers."),
    ("Account", "Broker, AMC, folio, demat, bank, policy, property, or custom account reference."),
    ("Instrument", "Asset class, name, ISIN/ticker/scheme code, sector, benchmark, risk metadata, status."),
    ("Transaction", "Investor, account, instrument, type, date, quantity, price, amount, fees, taxes, source, reference."),
    ("Holding", "Current quantity, average cost, invested value, current value, realized PnL, unrealized PnL."),
    ("Recurring Payment Schedule", "Investor, asset, SIP or premium type, amount, frequency, due date, grace period, mandate/payment mode, status, reminder settings."),
    ("Payment Event", "Schedule, expected date, paid date, expected amount, paid amount, status, transaction link, reminder history."),
    ("Valuation", "Instrument, value date, price/NAV/manual value, source, confidence, stale flag."),
    ("Tax Lot", "Acquisition date, cost basis, quantity, disposal mapping, gain classification, tax year."),
    ("Document", "Owner, category, file metadata, checksum, storage reference, linked entity, access permissions."),
    ("Import Batch", "File, parser, source type, status, validation errors, accepted records, rejected records.")
])

doc.add_heading("8. Calculation Requirements", level=1)
add_numbered(doc, [
    "Normalize all cash flows with signed amounts so inflows, outflows, fees, taxes, and income can be reconciled.",
    "Maintain calculation versions for returns, PnL, tax, and allocation so historical reports remain reproducible.",
    "Use XIRR for irregular cash flow investments and display calculation failures with actionable explanations.",
    "Compute average cost and tax lots separately; do not use average cost as a substitute for tax treatment when rules require lot-level logic.",
    "Preserve source transaction immutability; corrections should be stored as reversing or adjustment entries where auditability matters.",
    "Recalculate impacted holdings, tax lots, and dashboards after imports, edits, market data updates, corporate actions, and tax rule changes.",
    "Expose calculation assumptions in reports, including price date, benchmark, fees included, taxes included, and data gaps."
])

doc.add_heading("9. Integrations", level=1)
add_table(doc, ["Integration", "Purpose", "Requirement"], [
    ("Market data provider", "NAV, stock price, index, benchmark history.", "Provider abstraction, retries, stale detection, source attribution."),
    ("File parsing pipeline", "CAS, broker, demat, policy, and custom uploads.", "Parser registry, versioning, review workflow, error reports."),
    ("Notification provider", "Email, SMS, push, or in-app alerts.", "User preferences, throttling, delivery tracking, opt-out."),
    ("Document storage", "Secure evidence and statements.", "Encryption, virus scan, checksum, access controls."),
    ("Export service", "PDF/XLSX reports.", "Repeatable report templates, metadata, and access control."),
    ("Authentication", "Login and MFA.", "Secure session management, password reset, device/session tracking.")
])

doc.add_heading("9.1 Market Data Provider Options", level=2)
doc.add_paragraph(
    "The system should use a provider abstraction layer because free market data sources vary by asset class, freshness, rate limit, licensing terms, "
    "symbol coverage, and reliability. Each provider integration must store source, timestamp, request status, raw response reference, and data quality flags."
)
add_table(doc, ["Provider", "Coverage", "Free Access", "Recommended Use", "Risks / Notes"], [
    (
        "AMFI NAV Download - https://www.amfiindia.com/net-asset-value/nav-download",
        "Indian mutual fund latest and historical NAV.",
        "Public text downloads; historical download is limited to 90 days at a time.",
        "Primary source for mutual fund NAV ingestion and historical backfill.",
        "Not a JSON developer API; requires batch download/parsing and retry handling."
    ),
    (
        "MFapi.in - https://www.mfapi.in/",
        "Indian mutual fund scheme lookup, latest NAV, and historical NAV in JSON.",
        "No authentication and advertised as free.",
        "Convenience API for development and secondary validation against AMFI.",
        "Third-party source; production use should validate freshness and reconcile against AMFI."
    ),
    (
        "mfdata.in - https://mfdata.in/docs",
        "Indian mutual funds, NAV, holdings, sector analysis, ratios, category rankings.",
        "No authentication; rate limited by endpoint.",
        "Useful for richer mutual fund analytics beyond NAV.",
        "Third-party source; validate licensing, uptime, and calculation methodology before production dependency."
    ),
    (
        "FinAPI by Upvaly - https://finapi.upvaly.com/",
        "Indian mutual fund NAV/history, portfolio details, IPO, holidays, and market timing data.",
        "Advertised as live and free with no authentication.",
        "Secondary mutual fund and market-calendar source during prototype phase.",
        "Newer third-party provider; require monitoring, fallback, and terms review."
    ),
    (
        "NSE official reports / bhavcopy - https://www.nseindia.com/static/market-data/eod-historical-data-subscription",
        "Indian exchange EOD data, bhavcopy, historical order/trade data, corporate/reference data.",
        "Official data exists, but reliable automated/historical access may require subscription or agreement.",
        "Authoritative source for production-grade exchange data where licensing is acceptable.",
        "Do not depend on scraping protected web endpoints; confirm legal rights, redistribution limits, and cost."
    ),
    (
        "BSE Bhavcopy - https://www.bseindia.com/markets/MarketInfo/BhavCopy.aspx?ln=en-us",
        "Indian exchange EOD bhavcopy in standardized format.",
        "Public download page; formal commercial data feeds may have tariffs.",
        "EOD price ingestion and cross-check for BSE-listed securities.",
        "Automated use and redistribution should be reviewed against BSE terms and pricing."
    ),
    (
        "Alpha Vantage - https://www.alphavantage.co/documentation/",
        "Global equities, ETFs, FX, crypto, commodities, indicators, fundamentals, and some India/BSE symbols.",
        "Free API key available; free tier is limited and some endpoints require premium access.",
        "Prototype global equity and benchmark data; fallback for non-India holdings.",
        "Free limits are too low for broad production portfolios; verify India symbol coverage and delayed/realtime entitlements."
    ),
    (
        "Twelve Data - https://twelvedata.com/pricing",
        "Stocks, ETFs, forex, crypto, technical indicators, reference data across many markets.",
        "Free plan currently lists 8 API credits per minute and 800 per day.",
        "Developer-friendly prototype source for quotes, time series, and indicators.",
        "Coverage on the free plan is narrower than paid plans; require exchange coverage validation for NSE/BSE."
    ),
    (
        "Stooq - https://stooq.com/db/h/",
        "Free downloadable historical market data across selected global markets, indices, currencies, crypto, and limited India macro/market datasets.",
        "Public free historical data downloads.",
        "Low-cost historical benchmark/reference data where coverage matches need.",
        "Not ideal as the sole source for Indian listed equities; validate symbols, update cadence, and redistribution terms."
    ),
    (
        "Marketstack - https://marketstack.com/pricing",
        "Global EOD and historical stock market data, tickers, exchanges, splits, dividends.",
        "Free plan currently lists 100 requests per month and one year history.",
        "Small prototype or admin validation for global listed securities.",
        "Free plan is too small for active portfolio tracking; production use likely needs paid tier."
    ),
    (
        "Yahoo Finance via yfinance/unofficial endpoints - https://legal.yahoo.com/us/en/yahoo/terms/product-atos/apiforydn/index.html",
        "Broad global quotes and historical data through unofficial libraries and internal endpoints.",
        "No official free finance API for this use case; common libraries rely on unofficial access.",
        "Developer exploration only, not a production dependency.",
        "Legal and reliability risk: endpoints can break, throttle, or violate terms; avoid for commercial production."
    ),
])

doc.add_heading("9.2 Phase 1 Prototype and Personal Market Data Strategy", level=2)
add_bullets(doc, [
    "For mutual funds, use MFapi.in as the primary NAV and scheme-history provider for the prototype.",
    "For mutual funds, use FinAPI by Upvaly as the first fallback and AMFI NAV Download as the second fallback and authoritative reconciliation source.",
    "For IPO and general market information data, use FinAPI by Upvaly during the prototype phase.",
    "For stocks, use NSE/BSE EOD bhavcopy ingestion for daily portfolio valuation instead of intraday scraping.",
    "For ULIP user portfolio data, support manual policy entry and upload of policy documents for folio/policy-level information ingestion.",
    "For ULIPs, support manual upload and parsing of unit statements so fund allocation, units, NAV, charges, switches, withdrawals, and fund value can be captured.",
    "For ULIPs, support automatic fund detail extraction from authorized user emails, including premium receipts, unit statements, renewal reminders, and policy notices.",
    "For ULIP fund-level performance, ingest fund NAV and performance data from available insurer pages or suitable data providers while keeping user policy value separate from generic fund performance.",
    "Avoid relying on unofficial Yahoo Finance scraping/yfinance for production or commercial usage; it can be useful only for local experiments.",
    "Store raw provider responses or immutable normalized snapshots so valuations, PnL, and reports can be reproduced even if providers later revise data.",
    "Implement provider health checks, retry/backoff, rate-limit queues, stale-data indicators, and fallback provider rules before exposing calculated portfolio values.",
    "Create a data-quality dashboard showing last successful refresh, failed symbols, stale instruments, source mismatch, and manual override items."
])

doc.add_heading("9.3 Future Production Market Data Strategy", level=2)
add_bullets(doc, [
    "Reassess licensing, redistribution rights, uptime, symbol coverage, and rate limits before moving from personal prototype to public production use.",
    "For Indian stocks, prefer licensed NSE/BSE data or a licensed market-data vendor if the product needs commercial-grade reliability, redistribution, or near-real-time quotes.",
    "For insurance and ULIP policy-level data, prefer insurer/API partnerships over portal automation for production use.",
    "Keep all provider-specific ingestion behind a common market-data adapter so sources can be replaced without changing portfolio calculations."
])

doc.add_heading("10. User Experience Requirements", level=1)
add_bullets(doc, [
    "The first-run experience shall guide the user through adding self PAN, family members, and the first import or manual investment.",
    "Every dashboard number shall offer a drill-down explaining how it was calculated.",
    "The import review flow shall separate critical errors, warnings, duplicates, and accepted records.",
    "The portfolio experience shall show upcoming SIP and premium payments in a calendar or due list with status, amount, investor, and linked investment.",
    "Screens containing PAN or sensitive identifiers shall mask values by default and require explicit reveal action.",
    "The application shall provide empty states that help users take the next useful action.",
    "The application shall support responsive web use on desktop, tablet, and mobile for core read and entry flows.",
    "Bulk operations shall provide progress, cancellation where safe, and post-completion summaries."
])

doc.add_heading("11. Compliance, Risk, and Legal Guardrails", level=1)
add_bullets(doc, [
    "The Phase 1 product shall be India-only and personal-use oriented.",
    "The product may provide on-demand research, recommendations, and portfolio rebalancing suggestions, but must clearly show rationale, assumptions, risk, and disclaimers.",
    "If the product moves beyond personal use or begins offering regulated investment advice commercially, required licensing and compliance review must be completed before launch.",
    "Tax outputs shall be labelled as estimates and shall show assumptions, data gaps, and financial year coverage.",
    "The product shall comply with applicable Indian privacy, data protection, cyber security, and financial data handling obligations.",
    "The repository shall contain only code, sanitized fixtures, templates, and placeholder configuration; real PANs, policy numbers, account numbers, email addresses, tokens, documents, exports, reports, DuckDB files, and portfolio data shall be excluded.",
    "Real local personal values shall be stored only in ignored local files such as config/app.local.toml, .env, or the private data folder.",
    "The system shall support configurable data retention and deletion policies for personal, financial, tax, import, audit, and document records, defaulting initially to the current Indian financial year.",
    "The first version shall not require a separate consent workflow for family members because the primary user is managing records for personal use."
])

doc.add_heading("12. Acceptance Criteria by Epic", level=1)
add_table(doc, ["Epic", "Acceptance Criteria"], [
    ("Family setup", "A user can create an account, add at least two family members with PAN, and view separate investor profiles."),
    ("Manual entry", "A user can add, edit, and delete transactions for supported asset classes with recalculated holdings."),
    ("File import", "A user can upload a sample statement, review parsed records, fix validation errors, and commit records without duplicates."),
    ("Portfolio dashboard", "A user can see family and investor-level current value, invested value, returns, PnL, allocation, and top holdings."),
    ("Market data", "Mutual fund and stock holdings show current valuation, previous valuation, source, and freshness."),
    ("SIP and premium tracking", "A user can create recurring SIP and premium schedules, view upcoming due dates, mark payments as paid or skipped, and see overdue items."),
    ("Payment reminders", "A user receives configurable notifications before SIP and premium due dates and follow-up notifications when payments become overdue."),
    ("Tax summary", "Realized gains are grouped by PAN, financial year, asset class, and STCG/LTCG classification."),
    ("Reports", "A user can export portfolio summary, transaction ledger, capital gains estimate, and tax estimate reports with filters applied."),
    ("Security", "PAN is masked by default; unauthorized users cannot access another investor portfolio; audit logs capture sensitive actions; real PI and user data are not committed to the repository.")
])

doc.add_heading("13. Suggested Release Phasing", level=1)
add_table(doc, ["Phase", "Capabilities"], [
    ("MVP", "India-only personal use, primary investment manager account, PAN records, manual entry, file-based ingestion, mutual funds, stocks, ULIPs, dashboards, basic PnL, estimate-only tax summary, basic reports."),
    ("Phase 2", "CAS/broker parsers, fixed income, documents, tax lot engine, benchmark comparisons, SIP/premium alerts, email extraction for ULIP fund details."),
    ("Phase 3", "Real estate, advanced allocation, goal tracking, richer tax worksheets, admin tools, reconciliation workflows, on-demand research and recommendations."),
    ("Phase 4", "External account integrations, advisor/CA collaboration, advanced scenario analysis, portfolio rebalancing suggestions, licensing/compliance review if used beyond personal scope.")
])

doc.add_heading("14. Resolved Decisions and Remaining Open Questions", level=1)
doc.add_heading("14.1 Resolved Decisions", level=2)
add_bullets(doc, [
    "First release geography and use case: India-only, personal use.",
    "User model: primary investment manager manages all records initially; no separate family-member login or consent workflow is required for Phase 1.",
    "Tax output level: estimate-only for launch.",
    "Initial ingestion approach: file-based ingestion and manual entry; no direct broker, AMC, or account aggregator integrations in Phase 1.",
    "Retention approach: configurable retention, with initial default aligned to the current Indian financial year.",
    "Initial statement formats: simple downloadable PDF and XLSX statements for mutual funds, stocks, ULIPs, and fixed income.",
    "Email extraction approach: start with the Gmail MCP tool for authorized mailbox access and ULIP fund detail extraction.",
    "Report scope for first usable prototype: portfolio summary, transaction ledger, capital gains estimate, and tax estimate reports are all required.",
    "Research direction: Market Research shall be a separate submodule using a flexible mix of web scraping, APIs, document extraction, and curated inputs; exact provider integrations remain open for now.",
    "Recommendation direction: recommendation and rebalancing modes shall be selected by the user and implemented based on available research data.",
    "Recommendation evidence: each recommendation shall show data sources, assumptions, and a confidence score."
])
doc.add_heading("14.2 Remaining Open Questions", level=2)
add_bullets(doc, [
    "Which research datapoints are required for each recommendation mode, independent of provider selection?",
    "What confidence score methodology should be used for recommendations, including how missing data, stale data, conflicting sources, and model assumptions affect the score?",
    "Which recommendation mode should be implemented first in the prototype once research data availability is confirmed?",
    "What compliance and usage boundaries should apply to web scraping and third-party research data if the product moves beyond personal use?"
])

doc.add_heading("15. Definition of Done for Requirements", level=1)
add_bullets(doc, [
    "Each requirement is traceable to an epic, user workflow, or compliance need.",
    "High-risk calculations have documented formulas, examples, and test cases before implementation.",
    "Data model supports auditability, recalculation, and source traceability.",
    "Security and privacy requirements are included in design before development begins.",
    "MVP scope is explicitly separated from later-phase capabilities."
])

doc.save(OUTPUT_PATH)
print(OUTPUT_PATH)
