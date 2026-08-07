---
name: sec-asset-discovery
description: Discovery and inventory of assets belonging to an organization using open-source intelligence and public reconnaissance techniques.
---

# Skill: Asset Discovery

## Used By
- [[osint]]
- [[pentest-lead]]

## Description
Discovery and inventory of assets belonging to an organization using open-source intelligence and public reconnaissance techniques.

## Key Areas
- Subdomain enumeration (DNS brute force, certificate transparency, passive DNS)
- IP range identification and ownership (WHOIS, ASN)
- Cloud asset discovery (public S3 buckets, Azure blobs, GCP storage)
- Technology stack fingerprinting (Wappalyzer, HTTP headers)
- Code repository discovery (GitHub, GitLab, Bitbucket)
- Employee and team enumeration (LinkedIn, GitHub commits)
- Public document metadata extraction
- Shodan/Censys/ZoomEye integration for exposed services
- DNS record analysis (MX, TXT, SPF, DMARC)

## Methodology
1. Identify root domains and IP ranges
2. Enumerate subdomains via multiple techniques
3. Discover cloud assets and public storage
4. Fingerprint technologies and frameworks
5. Build comprehensive external asset inventory
