# Workflow: Bug Bounty Research

> Machine-readable definition: [bug-bounty.json](bug-bounty.json)

## Purpose
Identify and responsibly report vulnerabilities within the scope of authorized bug bounty or vulnerability disclosure programs.

> **Scope:** Only targets covered by a public bug bounty or vulnerability disclosure program.

## Trigger
- New bug bounty program engagement
- Investigating a reported vulnerability
- Reviewing a software update for security changes

## Relationship to Other Workflows
This workflow is a specialized subset of [[reverse-engineering]] focused on the reporting and disclosure cycle. It shares agents and skills with the parent workflow.

## Phases

### Phase 1

### Phase 0  Research  Optimize  Execute
**Agent:** All assigned agents per AGENT_PROTOCOL.md 7
- Search the web for the latest suitable skills, tools, and techniques
- Compare findings against existing .devin/skills/ and .devin/mcp/ definitions
- Update the smallest relevant framework artifact if a better approach is found
- Only then proceed to Phase 1
 — Program Intake
**Agent:** [[research-lead]]
- Review program scope and rules
- Identify in-scope targets
- Define success criteria
- Set up test environment

### Phase 2 — Target Analysis
Uses parallel agents from [[reverse-engineering]]:
- [[binary-analysis]] — Binary/firmware analysis
- [[protocol-analysis]] — Protocol and API analysis
- [[web-security]] — Web and API surface assessment
- [[application-analysis]] — Application behavior review

### Phase 3 — Finding Validation
**Agent:** [[validation]]
- Confirm reproducibility
- Assess business impact
- Eliminate false positives
- Assign severity per program CVSS guidelines

### Phase 4 — Report Submission
**Agent:** [[reporting]]
- Write clear, reproducible report
- Include steps to reproduce
- Describe impact and affected components
- Suggest remediation
- Submit through program's official channel

<!-- ### Phase 5 — Knowledge Capture -->
**Agent:** [[knowledge]]
- Record reusable techniques
- Update knowledge base
- Document lessons learned

## Quality Gates
- [ ] Program rules followed
- [ ] Findings reproduced
- [ ] False positives removed
- [ ] Evidence documented
- [ ] Report submitted through official channel
- [ ] Knowledge base updated

## Outputs
- Submitted vulnerability reports
- Evidence package
- Knowledge base entries
