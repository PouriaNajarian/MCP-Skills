---
name: sec-osint-intelligence
description: Full-spectrum OSINT using 37 tools across 12 data sources via the OSINT MCP server. Covers DNS, WHOIS, certificate transparency, Shodan, VirusTotal, Censys, SecurityTrails, Wayback Machine, and more.
---

# Skill: OSINT Intelligence

## Used By
- [[osint]]
- [[infrastructure-recon]]
- [[cloud-exposure]]
- [[red-team-lead]]
- [[subdomain-enumerator]]
- [[tech-fingerprinter]]

## Description
Full-spectrum OSINT using 37 tools across 12 data sources via the OSINT MCP server. Covers DNS, WHOIS, certificate transparency, Shodan, VirusTotal, Censys, SecurityTrails, Wayback Machine, and more.

## Key Areas
- Multi-source subdomain enumeration (crt.sh, SecurityTrails, VirusTotal, HackerTarget)
- DNS analysis (A, AAAA, MX, TXT, NS, SOA, CNAME, SRV records)
- Email security analysis (SPF, DMARC, DKIM with risk scoring)
- Infrastructure mapping (ASN, BGP, GeoIP, WHOIS)
- Attack surface discovery (Shodan, Censys host details)
- Threat intelligence (VirusTotal, GreyNoise IP context)
- Historical analysis (Wayback Machine, DNS history)

## MCP Tools
- [[osint-intelligence]] — Primary OSINT MCP (37 tools, 12 sources)
- [[pentest-toolkit]] — pentestMCP theHarvester, subfinder, WHOIS
- [[kali-security]] — Kali MCP recon tools (theharvester, recon-ng, amass)
- [[github]] — GitHub MCP for code search and advisory lookup

## Methodology
1. Start with domain reconnaissance (DNS, WHOIS, CT logs)
2. Enumerate subdomains from all available sources
3. Enrich with Shodan/Censys for infrastructure details
4. Check threat intelligence (VirusTotal, GreyNoise)
5. Map full attack surface
6. Identify high-risk assets (CI/CD, admin panels, legacy systems)
