---
name: sec-attack-path-analysis
description: Correlation of reconnaissance findings into realistic attack paths and prioritized exploitation campaigns.
---

# Skill: Attack Path Analysis

## Used By
- [[attack-planning]]

## Description
Correlation of reconnaissance findings into realistic attack paths and prioritized exploitation campaigns.

## Key Areas
- Attack tree construction from reconnaissance data
- Kill chain mapping (recon → weaponize → deliver → exploit → install → C2 → actions)
- Attack path graph analysis (node/edge correlation)
- Probability and effort estimation per path
- Chaining of multiple vulnerabilities for greater impact
- MITRE ATT&CK technique mapping
- Adversary emulation scenario design
- Blue team detection gap identification along paths

## Methodology
1. Aggregate all reconnaissance findings
2. Build graph of assets, vulnerabilities, and access points
3. Identify chains connecting entry points to high-value targets
4. Score paths by feasibility, impact, and stealth
5. Produce prioritized campaign plan
