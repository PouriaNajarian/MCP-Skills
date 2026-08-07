---
name: sec-network-scanning
description: Network scanning and enumeration using Nmap MCP, Kali MCP, and pentest MCP tools. Covers port scanning, service detection, OS fingerprinting, and NSE vulnerability scripts.
---

# Skill: Network Scanning

## Used By
- [[infrastructure-recon]]
- [[infrastructure-security]]
- [[port-scanner]]
- [[service-scanner]]

## Description
Network scanning and enumeration using Nmap MCP, Kali MCP, and pentest MCP tools. Covers port scanning, service detection, OS fingerprinting, and NSE vulnerability scripts.

## Key Areas
- TCP/UDP port scanning (connect, SYN, FIN, XMAS, NULL, ACK)
- Service version detection with adjustable probe intensity
- OS fingerprinting via TCP/IP stack analysis
- NSE vulnerability scripts (safe categories: auth, default, discovery, safe, version, vuln)
- Host discovery via ping sweeps
- Quick scan presets for rapid reconnaissance

## MCP Tools
- [[nmap-scanner]] — Primary Nmap MCP (6 tools, 9 scan types)
- [[kali-security]] — Kali MCP port_scan tool with presets
- [[pentest-toolkit]] — pentestMCP Nmap integration

## Methodology
1. Discover live hosts (`discover-hosts` / `network_discovery`)
2. Quick scan for top ports (`quick-scan`)
3. Full port scan on discovered hosts (`scan-ports`)
4. Detect services and versions (`detect-services`)
5. Run NSE vulnerability scripts (`scan-vulnerabilities`)
6. Parse and document findings
