---
name: web-backend-regulations
description: Backend legal compliance and data protection regulations for API and server-side applications. Covers GDPR data processing, SOC 2 controls, HIPAA compliance, audit logging, data residency, encrypti...
---

# Skill: Backend Regulations & Compliance

## Used By
- [[backend-dev]]
- [[api-dev]]
- [[tech-lead]]
- [[code-reviewer]]
- [[qa-lead]]
- [[cloud-engineer]]
- [[devops-lead]]

## Description
Backend legal compliance and data protection regulations for API and server-side applications. Covers GDPR data processing, SOC 2 controls, HIPAA compliance, audit logging, data residency, encryption requirements, access controls, and API security standards for Cloudflare Workers and Hono applications.

## Key Areas

### GDPR (General Data Protection Regulation)
- **Data minimization**: APIs fetch and transmit only necessary data — no bulk exposure
- **Data subject rights**: Access (Art 15), rectification (Art 16), erasure (Art 17), portability (Art 20)
- **Breach notification**: 72 hours to supervisory authority — audit logs make this achievable
- **Data Processing Agreement (DPA)**: Required with every third-party processor
- **Data residency**: EU personal data must be processed in compliant regions
- **Encryption**: TLS 1.2+ in transit, AES-256 at rest for personal data
- **Pseudonymization**: Replace user identifiers with hashed values for analytics
- **Retention policies**: Define and enforce automated data cleanup (TTL)
- **Records of processing (Art 30)**: Document all processing activities, data categories, transfers

### SOC 2 Type II
- **Audit logging**: Every API call produces an immutable, append-only audit log entry
- **Individual user attribution**: No shared credentials, no generic service accounts
- **Least privilege**: Centralized authorization via API Gateway or middleware
- **Tamper-evident logs**: Cryptographic chaining (each entry hashes previous entry)
- **Tenant isolation**: Per-tenant data separation, Row-Level Security in databases
- **Access reviews**: Periodic verification of user access rights
- **Change management**: Documented approval process for production changes
- **Incident response**: Documented procedures, evidence preservation

### HIPAA (Health Insurance Portability and Accountability Act)
- **Business Associate Agreements (BAAs)**: Required before sending PHI to any third-party API
- **Unique user identification**: No shared credentials for PHI access
- **Audit controls**: Logging of who accessed PHI, when, and what they did
- **Transmission security**: TLS 1.2+ for all PHI in transit — no exceptions
- **Encryption at rest**: Required for PHI in databases, object storage, caches
- **No AI exemptions**: LLMs processing PHI are subject to HIPAA (2026 update)

### API Security Standards
- **Scoped JWTs**: Cryptographically signed tokens with data scope limits
- **Rate limiting**: Both security control and compliance requirement
- **Input validation**: Zod schemas for all API inputs
- **Output sanitization**: PII detection and redaction in API responses
- **Shadow API elimination**: No undocumented, unmonitored endpoints
- **API inventory**: Complete catalog of all endpoints for SOC 2 audits
- **OpenAPI/Swagger**: Privacy annotations in API specs (`x-gdpr-data-categories`)

### Cloudflare-Specific Compliance
- **Workers data residency**: EU data stays in EU edge locations
- **D1 encryption**: AES-256 at rest, TLS 1.2+ in transit
- **KV/R2 encryption**: Server-side encryption with optional customer-managed keys
- **Audit logs**: Cloudflare Workers trace events, Cloudflare Logs for compliance
- **Secrets management**: Wrangler secrets, never commit to version control
- **DDoS protection**: Cloudflare WAF as compliance control for availability

### Audit Logging Architecture
- **Append-only storage**: No UPDATE or DELETE on audit log tables
- **PII separation**: Store actor identity in separate table, link by user ID
- **PII redaction**: Detect and redact PII in request/response bodies
- **Query capability**: Support data subject access requests (DSAR) by actor email
- **Retention policy**: Documented retention period with pseudonymization after expiry
- **Per-tenant isolation**: Tenant A logs never accessible to Tenant B

## MCP Tools
- [[mcp-sentry]] — Error monitoring with audit trail for production incidents
- [[mcp-cloudflare]] — Cloudflare Workers, D1, KV, R2 configuration and compliance
- [[mcp-filesystem]] — Read and write compliance-related code
- [[mcp-graphify]] — Query codebase for data handling patterns
- [[mcp-brave-search]] — Research latest compliance requirements and regulatory updates
- [[mcp-deepwiki]] — AI-powered codebase context for compliance audit
- [[mcp-github]] — Repository access for audit trail and change management

## Methodology
1. Research current regulations via Brave Search (GDPR, SOC 2, HIPAA updates)
2. Audit data flows via Graphify — identify all endpoints handling personal data
3. Verify data minimization — APIs return only necessary fields, no bulk exposure
4. Check encryption — TLS 1.2+ in transit, AES-256 at rest for all personal data
5. Verify audit logging — every API call produces immutable, append-only log entry
6. Check individual user attribution — no shared credentials, no generic service accounts
7. Verify access controls — centralized authorization, least privilege, scoped JWTs
8. Check data residency — EU personal data processed in compliant regions
9. Verify retention policies — automated cleanup, pseudonymization after retention period
10. Audit API inventory — no shadow APIs, complete endpoint catalog
11. Check PII handling in logs — detection, redaction, separation from event data
12. Verify secrets management — no secrets in code, Wrangler secrets or env vars
13. Document compliance status in audit report with regulation references

## Compliance Checklist (Pre-Launch)

### GDPR
- [ ] Data minimization enforced — APIs return only necessary fields
- [ ] Audit logging — every API call logged with individual user attribution
- [ ] Encryption: TLS 1.2+ in transit, AES-256 at rest
- [ ] Data subject request endpoints (access, erasure, portability)
- [ ] Data Processing Agreement (DPA) with all third-party processors
- [ ] Data residency configured for EU users
- [ ] Retention policy defined and automated cleanup implemented
- [ ] Breach notification procedure documented (72-hour timeline)
- [ ] Privacy annotations in OpenAPI specs (`x-gdpr-data-categories`)

### SOC 2
- [ ] Append-only audit log table (no UPDATE/DELETE)
- [ ] Tamper-evident logs (cryptographic chaining)
- [ ] Per-tenant data isolation enforced
- [ ] Centralized authorization (single `can()` function or middleware)
- [ ] Periodic access review process documented
- [ ] Change management approval workflow
- [ ] Incident response procedure documented
- [ ] Complete API inventory — no shadow endpoints

### HIPAA (if applicable)
- [ ] Business Associate Agreements signed with all third-party APIs
- [ ] Unique user identification for all PHI access
- [ ] Audit controls logging all PHI access
- [ ] Encryption at rest for all PHI storage
- [ ] No AI/LLM processing of PHI without BAA

### API Security
- [ ] Scoped JWTs with data scope limits
- [ ] Rate limiting configured
- [ ] Input validation (Zod schemas) on all endpoints
- [ ] PII detection and redaction in API responses
- [ ] No undocumented endpoints (shadow APIs)
- [ ] Secrets managed via Wrangler secrets or env vars — never in code

### Cloudflare-Specific
- [ ] Workers data residency configured for EU
- [ ] D1/KV/R2 encryption enabled
- [ ] Cloudflare Logs configured for compliance audit trail
- [ ] WAF rules configured as availability control
- [ ] DDoS protection enabled
