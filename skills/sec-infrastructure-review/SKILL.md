---
name: sec-infrastructure-review
description: Assessment of infrastructure security including exposed services, configuration hardening, container security, and TLS.
---

# Skill: Infrastructure Review

## Used By
- [[infrastructure-security]]
- [[infrastructure-recon]]

## Description
Assessment of infrastructure security including exposed services, configuration hardening, container security, and TLS.

## Key Areas
- Exposed service enumeration and attack surface mapping
- Server and service configuration hardening
- Container security (Docker, Kubernetes pod security, image scanning)
- TLS/SSL configuration (cipher suites, protocol versions, certificate validity)
- Network segmentation and firewall rules
- DNS configuration and subdomain enumeration
- Load balancer and reverse proxy configuration
- Secret management in infrastructure
- CI/CD pipeline security

## Methodology
1. Enumerate all exposed services and ports
2. Review configurations against hardening benchmarks (CIS)
3. Assess container runtime and orchestration security
4. Validate TLS configurations
5. Document findings with remediation guidance
