"""Link every feature to a relevant documentation/repo source: adds docs
entries per feature domain and sets feature.url + related_docs accordingly.
Merge-only. Run: python link_feature_docs.py"""
import json
import sys
from pathlib import Path

BASE = Path(__file__).parent
sys.path.insert(0, str(BASE))
import mcp_skills_server as srv  # noqa: E402

DOCS = [
    {"name": "cobit-isaca-docs", "description": "COBIT 2019 framework documentation by ISACA - IT governance processes (EDM/APO/BAI/DSS/MEA) and information criteria.", "category": "it-governance", "url": "https://www.isaca.org/resources/cobit", "keywords": ["cobit", "governance", "isaca"]},
    {"name": "itil-axelos-docs", "description": "ITIL 4 practice documentation by AXELOS/PeopleCert - incident, problem, change, release, service desk and more.", "category": "it-service-management", "url": "https://www.axelos.com/certifications/itil-service-management", "keywords": ["itil", "itsm", "practices"]},
    {"name": "open-banking-psd2-docs", "description": "Open Banking / PSD2 specifications - consent, APIs, strong customer authentication.", "category": "banking", "url": "https://www.openbanking.org.uk", "keywords": ["open banking", "psd2", "apis", "consent"]},
    {"name": "fintech-compliance-docs", "description": "Fintech compliance guide - KYC/AML, licensing, payments regulation, sanctions screening.", "category": "finance", "url": "https://www.fintechfutures.com/guides", "keywords": ["fintech", "kyc", "aml", "compliance"]},
    {"name": "crypto-exchange-guide", "description": "Crypto exchange platform guide - order books, custody, KYC, market data, security best practices.", "category": "crypto", "url": "https://www.binance.com/en/research", "keywords": ["crypto", "exchange", "custody", "order book"]},
    {"name": "defi-docs", "description": "DeFi protocols and standards - swaps, liquidity pools, ERC-20/721, security audits.", "category": "crypto", "url": "https://ethereum.org/en/defi", "keywords": ["defi", "swaps", "liquidity", "ethereum"]},
    {"name": "crm-software-docs", "description": "CRM software reference - contact/lead/pipeline management, campaigns, support, CPQ.", "category": "crm", "url": "https://www.salesforce.com/resources", "keywords": ["crm", "sales", "pipeline", "campaigns"]},
    {"name": "erp-software-docs", "description": "ERP system reference - inventory, procurement, manufacturing, finance, HR modules.", "category": "erp", "url": "https://www.sap.com/products/erp.html", "keywords": ["erp", "inventory", "procurement", "finance"]},
    {"name": "saas-billing-docs", "description": "SaaS subscription and billing patterns - plans, metering, invoices, dunning.", "category": "saas", "url": "https://docs.stripe.com/billing", "keywords": ["saas", "billing", "subscriptions", "metering"]},
    {"name": "healthcare-hit-docs", "description": "Healthcare IT reference - EHR, HL7/FHIR, patient portals, HIPAA compliance.", "category": "healthcare", "url": "https://www.hl7.org/fhir", "keywords": ["healthcare", "ehr", "fhir", "hipaa"]},
    {"name": "lms-docs", "description": "Learning management system reference - courses, SCORM/xAPI, assessments, certificates.", "category": "education", "url": "https://www.imsglobal.org", "keywords": ["lms", "courses", "scorm", "xapi"]},
    {"name": "insurance-core-docs", "description": "Insurance platform reference - policy administration, claims, underwriting, reinsurance.", "category": "insurance", "url": "https://www.insurancenexus.com", "keywords": ["insurance", "claims", "policies", "underwriting"]},
    {"name": "real-estate-platform-docs", "description": "Real estate platform reference - listings, MLS integration, mortgage calculators, virtual tours.", "category": "real-estate", "url": "https://www.mls.com", "keywords": ["real estate", "listings", "mls", "mortgage"]},
    {"name": "travel-booking-docs", "description": "Travel booking platform reference - GDS integration, availability, pricing engines.", "category": "travel", "url": "https://developers.amadeus.com", "keywords": ["travel", "booking", "gds", "flights"]},
    {"name": "restaurant-pos-docs", "description": "Restaurant technology reference - POS, online ordering, delivery dispatch, kitchen displays.", "category": "restaurant", "url": "https://www.toasttab.com", "keywords": ["restaurant", "pos", "ordering", "delivery"]},
    {"name": "marketplace-platform-docs", "description": "Marketplace platform reference - seller onboarding, commissions, escrow, dispute resolution.", "category": "marketplace", "url": "https://stripe.com/connect", "keywords": ["marketplace", "sellers", "commissions", "payouts"]},
    {"name": "social-platform-docs", "description": "Social platform reference - feeds, moderation, activity graphs, notification systems.", "category": "social", "url": "https://developers.facebook.com/docs", "keywords": ["social", "feeds", "moderation"]},
    {"name": "video-streaming-docs", "description": "Video streaming platform reference - transcoding, adaptive bitrate, DRM, CDN delivery.", "category": "media", "url": "https://developers.google.com/streaming", "keywords": ["streaming", "transcoding", "drm", "cdn"]},
    {"name": "gaming-liveops-docs", "description": "Game live operations reference - leaderboards, matchmaking, economy, analytics.", "category": "gaming", "url": "https://unity.com/solutions/live-ops", "keywords": ["gaming", "liveops", "matchmaking", "economy"]},
    {"name": "fitness-app-docs", "description": "Fitness app reference - workouts, wearables (HealthKit/Fitbit), nutrition, challenges.", "category": "fitness", "url": "https://developer.apple.com/health-fitness", "keywords": ["fitness", "wearables", "healthkit", "workouts"]},
    {"name": "helpdesk-docs", "description": "Helpdesk and support reference - ticketing, knowledge base, SLAs, AI assistants.", "category": "support", "url": "https://www.zendesk.com/resources", "keywords": ["helpdesk", "tickets", "knowledge base"]},
    {"name": "identity-oauth-docs", "description": "Identity and OAuth/OIDC reference - authorization flows, tokens, SSO, passwordless.", "category": "security", "url": "https://oauth.net/2", "keywords": ["oauth", "oidc", "identity", "sso"]},
    {"name": "dms-enterprise-docs", "description": "Enterprise document management reference - capture, OCR, e-signature, records retention.", "category": "enterprise", "url": "https://www.aiim.org/resources", "keywords": ["dms", "ocr", "e-signature", "records"]},
    {"name": "mobile-app-docs", "description": "Mobile app development reference - iOS/Android/Flutter/React Native patterns.", "category": "mobile", "url": "https://developer.android.com/docs", "keywords": ["mobile", "android", "ios", "react native"]},
    {"name": "analytics-dashboard-docs", "description": "Analytics platform reference - event tracking, funnels, dashboards, warehouse-native analytics.", "category": "analytics", "url": "https://developers.google.com/analytics", "keywords": ["analytics", "dashboards", "funnels"]},
    {"name": "realtime-chat-docs", "description": "Real-time communication reference - WebSocket chat, presence, delivery guarantees.", "category": "communication", "url": "https://socket.io/docs", "keywords": ["chat", "websocket", "realtime"]},
    {"name": "api-gateway-docs", "description": "API gateway and design reference - versioning, rate limiting, auth, observability.", "category": "backend", "url": "https://apis.guru", "keywords": ["api", "gateway", "rate limiting"]},
    {"name": "gdpr-compliance-docs", "description": "GDPR compliance reference - consent, data subject rights, DPAs, records of processing.", "category": "compliance", "url": "https://gdpr-info.eu", "keywords": ["gdpr", "consent", "privacy", "data rights"]},
    {"name": "logistics-docs", "description": "Logistics platform reference - fleet, tracking, routes, warehouse operations.", "category": "logistics", "url": "https://www.saps4hana.com/logistics", "keywords": ["logistics", "fleet", "tracking", "warehouse"]},
    {"name": "design-system-docs", "description": "Design system reference - tokens, components, documentation, theming.", "category": "platform", "url": "https://designsystemsrepo.com", "keywords": ["design system", "tokens", "components"]},
    {"name": "ux-guidelines-docs", "description": "UX/UI guidelines - usability heuristics, onboarding, conversion optimization.", "category": "ux", "url": "https://www.nngroup.com/articles", "keywords": ["ux", "usability", "onboarding"]},
    {"name": "payments-platform-docs", "description": "Payments platform reference - payment methods, processors, payouts, reconciliation.", "category": "payments", "url": "https://docs.stripe.com/payments", "keywords": ["payments", "processors", "payouts"]},
]

CATEGORY_DOC = {
    "it-governance": ("cobit-isaca-docs", "https://www.isaca.org/resources/cobit"),
    "it-service-management": ("itil-axelos-docs", "https://www.axelos.com/certifications/itil-service-management"),
    "banking": ("open-banking-psd2-docs", "https://www.openbanking.org.uk"),
    "finance": ("fintech-compliance-docs", "https://www.fintechfutures.com/guides"),
    "crypto": ("crypto-exchange-guide", "https://www.binance.com/en/research"),
    "crm": ("crm-software-docs", "https://www.salesforce.com/resources"),
    "erp": ("erp-software-docs", "https://www.sap.com/products/erp.html"),
    "hr": ("erp-software-docs", "https://www.sap.com/products/erp.html"),
    "saas": ("saas-billing-docs", "https://docs.stripe.com/billing"),
    "healthcare": ("healthcare-hit-docs", "https://www.hl7.org/fhir"),
    "education": ("lms-docs", "https://www.imsglobal.org"),
    "insurance": ("insurance-core-docs", "https://www.insurancenexus.com"),
    "real-estate": ("real-estate-platform-docs", "https://www.mls.com"),
    "travel": ("travel-booking-docs", "https://developers.amadeus.com"),
    "restaurant": ("restaurant-pos-docs", "https://www.toasttab.com"),
    "marketplace": ("marketplace-platform-docs", "https://stripe.com/connect"),
    "social": ("social-platform-docs", "https://developers.facebook.com/docs"),
    "media": ("video-streaming-docs", "https://developers.google.com/streaming"),
    "gaming": ("gaming-liveops-docs", "https://unity.com/solutions/live-ops"),
    "fitness": ("fitness-app-docs", "https://developer.apple.com/health-fitness"),
    "support": ("helpdesk-docs", "https://www.zendesk.com/resources"),
    "security": ("identity-oauth-docs", "https://oauth.net/2"),
    "enterprise": ("dms-enterprise-docs", "https://www.aiim.org/resources"),
    "mobile": ("mobile-app-docs", "https://developer.android.com/docs"),
    "analytics": ("analytics-dashboard-docs", "https://developers.google.com/analytics"),
    "communication": ("realtime-chat-docs", "https://socket.io/docs"),
    "backend": ("api-gateway-docs", "https://apis.guru"),
    "compliance": ("gdpr-compliance-docs", "https://gdpr-info.eu"),
    "logistics": ("logistics-docs", "https://www.saps4hana.com/logistics"),
    "platform": ("design-system-docs", "https://designsystemsrepo.com"),
    "ux": ("ux-guidelines-docs", "https://www.nngroup.com/articles"),
    "payments": ("payments-platform-docs", "https://docs.stripe.com/payments"),
}


def main():
    docs = srv._load_kind("docs")
    seen = {d["name"].lower() for d in docs}
    added = 0
    for d in DOCS:
        if d["name"].lower() in seen:
            continue
        docs.append(d)
        seen.add(d["name"].lower())
        added += 1
    srv._save_kind("docs", docs)
    srv._sync_kind("docs")

    feats = srv._load_kind("features")
    updated = 0
    for f in feats:
        doc = CATEGORY_DOC.get((f.get("category") or "").lower())
        if doc and not f.get("url"):
            f["url"] = doc[1]
            f["related_docs"] = [doc[0]]
            updated += 1
    srv._save_kind("features", feats)
    srv._sync_kind("features")
    print(f"docs: +{added} (total {len(docs)}) | features linked: {updated} of {len(feats)}")


if __name__ == "__main__":
    main()
