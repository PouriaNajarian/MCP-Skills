---
name: sec-dependency-analysis
description: Identification and assessment of vulnerabilities in third-party libraries, frameworks, and supply-chain components.
---

# Skill: Dependency Analysis

## Used By
- [[dependency-security]]

## Description
Identification and assessment of vulnerabilities in third-party libraries, frameworks, and supply-chain components.

## Key Areas
- Known CVE matching (NVD, GitHub Advisory, OSV)
- Transitive dependency analysis
- Dependency version pinning and drift
- License compliance (GPL, MIT, Apache, etc.)
- Malicious package detection (typosquatting, dependency confusion)
- SBOM (Software Bill of Materials) generation
- End-of-life / unmaintained package identification
- Package registry security (signing, provenance)

## Methodology
1. Generate full dependency tree (including transitive)
2. Cross-reference against vulnerability databases
3. Check for outdated or end-of-life packages
4. Verify license compatibility
5. Flag suspicious or unverified packages
6. Recommend upgrades and mitigations
