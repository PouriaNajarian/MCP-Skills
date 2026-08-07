---
name: sec-api-assessment
description: External-facing API discovery and security assessment, focusing on exposed endpoints and authentication flows.
---

# Skill: API Assessment

## Used By
- [[api-security]]
- [[web-surface]]

## Description
External-facing API discovery and security assessment, focusing on exposed endpoints and authentication flows.

## Key Areas
- API endpoint discovery (documentation, brute force, traffic analysis)
- REST API verb and parameter tampering
- GraphQL introspection, query complexity, batching attacks
- API authentication mechanisms (API keys, OAuth, JWT, mTLS)
- Rate limiting and quota enforcement
- Object-level authorization (BOLA/IDOR)
- Mass assignment and excessive data exposure
- API versioning and deprecation security
- Webhook security and SSRF via callbacks
- gRPC and protobuf analysis

## Methodology
1. Discover all API endpoints and versions
2. Map authentication and authorization models
3. Test each endpoint for injection and authz bypass
4. Test rate limiting and abuse scenarios
5. Document findings with evidence
