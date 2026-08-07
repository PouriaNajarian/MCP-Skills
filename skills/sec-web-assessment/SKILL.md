---
name: sec-web-assessment
description: Security assessment of web applications covering both authenticated and unauthenticated attack surfaces.
---

# Skill: Web Assessment

## Used By
- [[web-security]]
- [[web-surface]]

## Description
Security assessment of web applications covering both authenticated and unauthenticated attack surfaces.

## Key Areas
- Application mapping and attack surface identification
- Authentication and session management testing
- Input validation and injection testing (XSS, SQLi, SSRF, SSTI)
- Business logic and workflow abuse
- Client-side security (CSP, CORS, postMessage, prototype pollution)
- File upload and download handling
- Web cache poisoning and deception
- HTTP request smuggling
- Deserialization vulnerabilities
- Web application firewall (WAF) bypass testing

## Methodology
1. Map the full application surface (endpoints, parameters, features)
2. Test authentication and authorization boundaries
3. Test injection and input validation systematically
4. Test business logic for abuse cases
5. Test client-side security controls
6. Document findings with evidence and CVSS ratings
