---
name: sec-owasp-testing
description: Systematic testing of web applications against the OWASP Top 10 vulnerability categories.
---

# Skill: OWASP Testing

## Used By
- [[web-security]]

## Description
Systematic testing of web applications against the OWASP Top 10 vulnerability categories.

## Key Areas
- **A01: Broken Access Control** — Verify proper enforcement of authorization rules
- **A02: Cryptographic Failures** — Review encryption usage and data protection
- **A03: Injection** — Test SQL, NoSQL, OS command, and LDAP injection
- **A04: Insecure Design** — Evaluate architectural security decisions
- **A05: Security Misconfiguration** — Review default configs, error handling, headers
- **A06: Vulnerable Components** — Cross-reference with [[dependency-analysis]]
- **A07: Authentication Failures** — See [[authentication-review]]
- **A08: Software/Data Integrity Failures** — Verify integrity checks on critical data
- **A09: Logging/Monitoring Failures** — Assess audit logging coverage
- **A10: SSRF** — Test server-side request forgery vectors

## Methodology
1. Map the application's full attack surface
2. Test each OWASP category systematically
3. Document findings with evidence
4. Rate severity using CVSS
