"""Seed the features dataset with quality software features across industries
(IT governance/COBIT/ITIL, banking, finance, crypto/exchange, CRM, ERP, HR,
healthcare, education, logistics, insurance, real-estate, travel, restaurant,
marketplace, social, streaming, gaming, fitness, dating, job board, helpdesk).
MERGE-ONLY: existing names are skipped. Run: python seed_features.py"""
import json
from pathlib import Path

BASE = Path(__file__).parent
FEATURES = [
    # --- IT governance & service management (COBIT / ITIL / ISO 20000) ---
    {"name": "it-governance", "description": "COBIT-style IT governance: EDM (evaluate, direct, monitor), APO, BAI, DSS, MEA process domains linking IT goals to business goals.", "category": "it-governance", "keywords": ["cobit", "governance", "edm", "apo", "bai", "dss", "mea"]},
    {"name": "it-strategy", "description": "IT strategy management: align IT strategy with business strategy, portfolio of initiatives, value delivery.", "category": "it-governance", "keywords": ["strategy", "itil", "alignment"]},
    {"name": "it-risk-management", "description": "IT risk management: risk register, assessments, mitigation plans, residual risk reporting (COBIT/Risk IT).", "category": "it-governance", "keywords": ["risk", "cobit", "assessment"]},
    {"name": "it-compliance", "description": "IT compliance: policy management, control testing, evidence collection for SOX/ISO 27001/GDPR audits.", "category": "it-governance", "keywords": ["compliance", "audit", "iso 27001"]},
    {"name": "it-asset-management", "description": "ITAM: hardware/software inventory, license management, asset lifecycle, CMDB integration.", "category": "it-governance", "keywords": ["itam", "assets", "license", "cmdb"]},
    {"name": "service-catalog", "description": "Service catalogue management: service definitions, pricing, requestable services, SLAs per service.", "category": "it-service-management", "keywords": ["itil", "catalog", "sla"]},
    {"name": "incident-management", "description": "Incident management: ticket intake, prioritization, escalation, status tracking, resolution SLAs.", "category": "it-service-management", "keywords": ["itil", "incidents", "tickets", "sla"]},
    {"name": "problem-management", "description": "Problem management: root cause analysis, known errors, workarounds, permanent fixes.", "category": "it-service-management", "keywords": ["itil", "problems", "rca"]},
    {"name": "change-management", "description": "Change enablement: change requests, approvals, CAB, risk assessment, implementation windows.", "category": "it-service-management", "keywords": ["itil", "changes", "cab"]},
    {"name": "release-management", "description": "Release management: release planning, builds, deployment, rollback plans, release calendar.", "category": "it-service-management", "keywords": ["itil", "releases", "deployment"]},
    {"name": "service-desk", "description": "Service desk: single point of contact, knowledge base, self-service portal, chat, phone integration.", "category": "it-service-management", "keywords": ["itil", "helpdesk", "support"]},
    {"name": "request-management", "description": "Service request management: request fulfilment workflows with approvals and automation.", "category": "it-service-management", "keywords": ["itil", "requests", "workflow"]},
    {"name": "configuration-management", "description": "Configuration management / CMDB: configuration items, relationships, impact analysis.", "category": "it-service-management", "keywords": ["itil", "cmdb", "configuration items"]},
    {"name": "capacity-management", "description": "Capacity and performance management: capacity planning, thresholds, trend analysis.", "category": "it-service-management", "keywords": ["itil", "capacity", "performance"]},
    {"name": "availability-management", "description": "Availability management: availability targets, redundancy design, downtime analysis.", "category": "it-service-management", "keywords": ["itil", "availability", "uptime"]},
    {"name": "service-continuity", "description": "IT service continuity management: BCP, DR plans, failover testing, RTO/RPO targets.", "category": "it-service-management", "keywords": ["itil", "disaster recovery", "bcp", "rto"]},
    {"name": "it-financial-management", "description": "IT financial management: cost allocation, chargeback/showback, budgeting, TCO analysis.", "category": "it-governance", "keywords": ["itil", "finance", "chargeback"]},
    {"name": "service-level-management", "description": "Service level management: SLA definition, monitoring, breach tracking, service credits.", "category": "it-service-management", "keywords": ["itil", "sla", "service credits"]},
    {"name": "knowledge-management", "description": "Knowledge management: wiki, articles, AI search, knowledge contribution workflows.", "category": "it-service-management", "keywords": ["itil", "knowledge base", "wiki"]},
    {"name": "monitoring-event-management", "description": "Monitoring and event management: metric collection, thresholds, alert correlation, event consoles.", "category": "it-service-management", "keywords": ["itil", "monitoring", "alerts", "events"]},
    {"name": "continual-improvement", "description": "Continual improvement: CSI register, improvement plans, PDCA cycles, metrics tracking.", "category": "it-service-management", "keywords": ["itil", "improvement", "pdca"]},
    {"name": "portfolio-management", "description": "IT portfolio management: project/application/service portfolio scoring and prioritization.", "category": "it-governance", "keywords": ["cobit", "portfolio", "prioritization"]},

    # --- Banking ---
    {"name": "account-management", "description": "Banking accounts: current/savings accounts, balance, statements, transaction history.", "category": "banking", "keywords": ["accounts", "banking", "statements"]},
    {"name": "card-management", "description": "Card management: issue/freeze/report cards, limits, contactless, virtual cards.", "category": "banking", "keywords": ["cards", "debit", "credit", "virtual card"]},
    {"name": "payments-transfers", "description": "Payments and transfers: SEPA/ACH/wire/instant transfers, scheduled payments, beneficiary management.", "category": "banking", "keywords": ["payments", "transfers", "sepa", "ach"]},
    {"name": "kyc-aml", "description": "KYC/AML: identity verification, risk scoring, sanctions screening, transaction monitoring, suspicious activity reporting.", "category": "banking", "keywords": ["kyc", "aml", "sanctions", "identity"]},
    {"name": "fraud-detection", "description": "Fraud detection: real-time rules and ML scoring, velocity checks, device fingerprinting, case management.", "category": "banking", "keywords": ["fraud", "scoring", "case management"]},
    {"name": "lending", "description": "Lending: loan origination, credit scoring, repayment schedules, collateral management.", "category": "banking", "keywords": ["loans", "credit", "origination"]},
    {"name": "mobile-banking", "description": "Mobile banking app: biometric login, quick balance, push alerts, card controls, P2P.", "category": "banking", "keywords": ["mobile", "banking app", "p2p"]},
    {"name": "open-banking", "description": "Open banking: PSD2 APIs, consent management, third-party provider integrations.", "category": "banking", "keywords": ["open banking", "psd2", "apis"]},
    {"name": "treasury-management", "description": "Treasury: cash position, liquidity forecasting, FX, interbank transfers, sweep accounts.", "category": "banking", "keywords": ["treasury", "liquidity", "fx"]},

    # --- Finance / accounting ---
    {"name": "general-ledger", "description": "General ledger: chart of accounts, journal entries, multi-currency, fiscal year close.", "category": "finance", "keywords": ["gl", "accounting", "journal"]},
    {"name": "invoicing", "description": "Invoicing: invoice generation, numbering, overdue reminders, PDF delivery, e-invoicing.", "category": "finance", "keywords": ["invoices", "billing"]},
    {"name": "expense-management", "description": "Expense management: receipts capture, approval workflows, policy checks, reimbursement.", "category": "finance", "keywords": ["expenses", "receipts", "reimbursement"]},
    {"name": "payroll", "description": "Payroll: salary processing, tax deductions, payslips, statutory filings.", "category": "finance", "keywords": ["payroll", "salaries", "tax"]},
    {"name": "tax-management", "description": "Tax management: VAT/GST/sales tax calculation, returns, filing schedules, tax codes.", "category": "finance", "keywords": ["tax", "vat", "gst", "returns"]},
    {"name": "budgeting-forecasting", "description": "Budgeting and forecasting: budget versions, variance analysis, rolling forecasts.", "category": "finance", "keywords": ["budget", "forecast", "variance"]},
    {"name": "reconciliation", "description": "Reconciliation: bank/ledger matching, rules-based auto-match, discrepancy workflows.", "category": "finance", "keywords": ["reconciliation", "matching"]},
    {"name": "financial-reporting", "description": "Financial reporting: P&L, balance sheet, cash flow statements, IFRS/GAAP compliance, board packs.", "category": "finance", "keywords": ["reports", "p&l", "ifrs", "gaap"]},
    {"name": "treasury-cashflow", "description": "Cash flow management: cash flow forecasting, working capital, DSO/DIO analysis.", "category": "finance", "keywords": ["cash flow", "working capital", "dso"]},

    # --- Crypto / exchange ---
    {"name": "order-book-trading", "description": "Order book trading: limit/market/stop orders, order matching, depth charts.", "category": "crypto", "keywords": ["order book", "trading", "orders"]},
    {"name": "spot-futures-margin", "description": "Spot, futures and margin trading with leverage, liquidation engine and funding rates.", "category": "crypto", "keywords": ["spot", "futures", "margin", "leverage"]},
    {"name": "crypto-wallets", "description": "Crypto wallets: hot/cold storage, withdrawal whitelisting, multi-sig, seed phrase management.", "category": "crypto", "keywords": ["wallet", "withdrawal", "multisig"]},
    {"name": "crypto-kyc", "description": "Crypto exchange KYC/AML: ID verification, travel rule compliance, risk tiers.", "category": "crypto", "keywords": ["kyc", "aml", "travel rule"]},
    {"name": "fiat-onoff-ramp", "description": "Fiat on/off ramp: bank transfers, card purchases, local payment methods, conversion.", "category": "crypto", "keywords": ["fiat", "on ramp", "off ramp"]},
    {"name": "staking", "description": "Staking: staking pools, rewards calculation, unbonding periods, validator delegation.", "category": "crypto", "keywords": ["staking", "rewards", "validators"]},
    {"name": "crypto-market-data", "description": "Market data: real-time tickers, candlesticks, order book streams, WebSocket APIs.", "category": "crypto", "keywords": ["market data", "tickers", "websocket"]},
    {"name": "trading-bots", "description": "Trading bots: strategy builders, backtesting, API trading, stop-loss automation.", "category": "crypto", "keywords": ["bots", "backtesting", "automation"]},
    {"name": "defi-integration", "description": "DeFi: swaps, liquidity pools, yield aggregation, smart contract interactions.", "category": "crypto", "keywords": ["defi", "swaps", "liquidity pools"]},
    {"name": "nft-marketplace", "description": "NFT marketplace: minting, listings, auctions, royalties, collections.", "category": "crypto", "keywords": ["nft", "auctions", "royalties"]},

    # --- CRM ---
    {"name": "contact-management", "description": "Contact management: unified customer records, deduplication, segmentation, enrichment.", "category": "crm", "keywords": ["contacts", "crm", "segmentation"]},
    {"name": "lead-management", "description": "Lead management: capture, scoring, routing, nurture campaigns, conversion tracking.", "category": "crm", "keywords": ["leads", "scoring", "routing"]},
    {"name": "opportunity-pipeline", "description": "Opportunity pipeline: stages, probability, forecasting, deal stages, win/loss analysis.", "category": "crm", "keywords": ["pipeline", "opportunities", "forecast"]},
    {"name": "sales-automation", "description": "Sales automation: task sequences, email templates, meeting scheduling, activity tracking.", "category": "crm", "keywords": ["sales", "automation", "sequences"]},
    {"name": "crm-campaigns", "description": "Campaign management: email/SMS campaigns, audience building, A/B testing, analytics.", "category": "crm", "keywords": ["campaigns", "email marketing", "ab testing"]},
    {"name": "customer-support-ticketing", "description": "Customer support: tickets, SLA timers, canned responses, CSAT surveys, omnichannel inbox.", "category": "crm", "keywords": ["tickets", "support", "csat"]},
    {"name": "crm-reports", "description": "CRM analytics: dashboards, funnels, revenue reports, team performance.", "category": "crm", "keywords": ["crm reports", "dashboards", "funnels"]},
    {"name": "loyalty-program", "description": "Loyalty: points, tiers, rewards, redemptions, referrals, member app.", "category": "crm", "keywords": ["loyalty", "points", "rewards"]},
    {"name": "cpq", "description": "CPQ: configure-price-quote with product rules, pricing matrices, quote approval.", "category": "crm", "keywords": ["cpq", "quoting", "pricing"]},

    # --- ERP / operations ---
    {"name": "inventory-management", "description": "Inventory: stock levels, multi-warehouse, batches/serials, reorder points, stocktake.", "category": "erp", "keywords": ["inventory", "stock", "warehouse"]},
    {"name": "procurement", "description": "Procurement: purchase orders, supplier management, approvals, goods receipt, 3-way match.", "category": "erp", "keywords": ["procurement", "purchase orders", "suppliers"]},
    {"name": "manufacturing", "description": "Manufacturing: BOM, work orders, routing, MRP, shop floor tracking, quality control.", "category": "erp", "keywords": ["manufacturing", "bom", "mrp"]},
    {"name": "supply-chain", "description": "Supply chain: demand planning, sourcing, logistics, shipment tracking, vendor scorecards.", "category": "erp", "keywords": ["supply chain", "logistics", "planning"]},
    {"name": "erp-finance", "description": "ERP finance: AP/AR, GL, multi-entity consolidation, fixed assets, cash management.", "category": "erp", "keywords": ["ap", "ar", "gl", "fixed assets"]},
    {"name": "hr-core", "description": "HR core: employee records, org charts, contracts, attendance, leave management.", "category": "hr", "keywords": ["hr", "employees", "leave"]},
    {"name": "recruitment", "description": "Recruitment: job postings, applicant tracking, interview scheduling, offer management.", "category": "hr", "keywords": ["ats", "recruiting", "applicants"]},
    {"name": "performance-review", "description": "Performance management: OKRs, reviews, 360 feedback, development plans.", "category": "hr", "keywords": ["okr", "reviews", "feedback"]},

    # --- Healthcare / education / logistics / insurance ---
    {"name": "patient-management", "description": "Patient management: EHR records, appointments, prescriptions, billing, lab orders.", "category": "healthcare", "keywords": ["ehr", "patients", "appointments"]},
    {"name": "telehealth", "description": "Telehealth: video consultations, e-prescriptions, remote monitoring, intake forms.", "category": "healthcare", "keywords": ["telehealth", "video visit", "remote care"]},
    {"name": "lms", "description": "LMS: courses, lessons, quizzes, enrollments, certificates, progress tracking.", "category": "education", "keywords": ["lms", "courses", "quizzes"]},
    {"name": "fleet-management", "description": "Fleet management: vehicle tracking, maintenance schedules, fuel logs, driver management.", "category": "logistics", "keywords": ["fleet", "tracking", "maintenance"]},
    {"name": "claims-management", "description": "Insurance claims: claim intake, damage assessment, adjudication, payouts, fraud checks.", "category": "insurance", "keywords": ["claims", "insurance", "adjudication"]},
    {"name": "policy-management", "description": "Insurance policy: quotes, underwriting, policy issuance, renewals, endorsements.", "category": "insurance", "keywords": ["policies", "underwriting", "quotes"]},

    # --- Vertical platforms ---
    {"name": "property-listing", "description": "Real estate: property listings, virtual tours, mortgage calculators, agent portals.", "category": "real-estate", "keywords": ["listings", "properties", "mortgage"]},
    {"name": "booking-engine", "description": "Travel: flight/hotel booking engine, availability, pricing rules, itinerary management.", "category": "travel", "keywords": ["booking", "flights", "hotels"]},
    {"name": "restaurant-ordering", "description": "Restaurant: online ordering, table reservations, kitchen display, delivery dispatch.", "category": "restaurant", "keywords": ["ordering", "reservations", "delivery"]},
    {"name": "marketplace-seller", "description": "Marketplace: seller onboarding, listings, commissions, payouts, dispute resolution.", "category": "marketplace", "keywords": ["marketplace", "sellers", "commissions"]},
    {"name": "content-publishing", "description": "Social: content publishing, feeds, reactions, comments, moderation, analytics.", "category": "social", "keywords": ["social", "feeds", "moderation"]},
    {"name": "video-streaming", "description": "Streaming: video upload/transcode, adaptive bitrate, DRM, playlists, watch history.", "category": "media", "keywords": ["streaming", "video", "drm"]},
    {"name": "game-liveops", "description": "Gaming: leaderboards, achievements, matchmaking, in-game purchases, analytics.", "category": "gaming", "keywords": ["gaming", "leaderboards", "matchmaking"]},
    {"name": "fitness-tracking", "description": "Fitness: workout plans, activity tracking, wearables sync, challenges, nutrition.", "category": "fitness", "keywords": ["fitness", "workouts", "wearables"]},
    {"name": "dating-matching", "description": "Dating: profiles, matching algorithms, chat, moderation, safety features.", "category": "social", "keywords": ["dating", "matching", "profiles"]},
    {"name": "job-board", "description": "Job board: job postings, candidate profiles, applications, matching, hiring pipelines.", "category": "hr", "keywords": ["jobs", "candidates", "applications"]},
    {"name": "helpdesk-ai", "description": "AI helpdesk: chat assistants, intent routing, summarization, agent copilots.", "category": "support", "keywords": ["ai", "chatbot", "copilot"]},
    {"name": "multi-vendor-payments", "description": "Payments platform: merchant onboarding, payouts, split payments, marketplace fees.", "category": "payments", "keywords": ["merchants", "payouts", "split payments"]},
    {"name": "identity-verification", "description": "Identity verification: document checks, liveness, watchlist screening, re-verification.", "category": "security", "keywords": ["identity", "verification", "liveness"]},
    {"name": "document-management", "description": "DMS: document capture, OCR, versioning, e-signature, retention policies.", "category": "enterprise", "keywords": ["dms", "ocr", "e-signature"]},
]


def main():
    path = BASE / "features.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    items = data.get("features", [])
    seen = {i["name"].lower() for i in items}
    added = 0
    for f in FEATURES:
        if f["name"].lower() in seen:
            continue
        items.append(f)
        seen.add(f["name"].lower())
        added += 1
    data["features"] = items
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"features: +{added} added (total {len(items)})")


if __name__ == "__main__":
    main()
