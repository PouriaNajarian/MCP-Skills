# Workflow: Reverse Engineering & Bug Bounty Research

> Machine-readable definition: [reverse-engineering.json](reverse-engineering.json)

## Purpose
Conduct authorized reverse engineering and bug bounty research to understand software behavior, identify security issues, and prepare responsible vulnerability reports.

> **Scope:** This workflow applies only to software, firmware, applications, or services that you own, have explicit permission to analyze, or that are covered by a public bug bounty or vulnerability disclosure program.

## Trigger
Run this workflow when:
- Assessing a target within an approved bug bounty program
- Performing defensive reverse engineering
- Analyzing third-party software for security
- Investigating a reported vulnerability
- Reviewing a software update for security changes

## Objectives
- Understand application architecture
- Map application functionality
- Identify security weaknesses
- Validate findings responsibly
- Produce high-quality vulnerability reports

## Inputs
- Program scope
- Rules of engagement
- Target application or firmware
- Version information
- Public documentation
- Test environment

## Deliverables
- Reverse engineering notes
- Component inventory
- Security observations
- Reproducible findings
- Responsible disclosure report
- Lessons learned

## Phases

### Phase 1

### Phase 0  Research  Optimize  Execute
**Agent:** All assigned agents per AGENT_PROTOCOL.md 7
- Search the web for the latest suitable skills, tools, and techniques
- Compare findings against existing .devin/skills/ and .devin/mcp/ definitions
- Update the smallest relevant framework artifact if a better approach is found
- Only then proceed to Phase 1
 — Scope & Preparation
**Agent:** [[research-lead]]
- Confirm authorization
- Review program rules
- Define objectives
- Coordinate specialist agents

**Outputs:** Research plan, Target inventory, Success criteria

### Phase 2 — Parallel Analysis

| Agent | Responsibilities | Skills |
|-------|-----------------|--------|
| [[binary-analysis]] | Analyze binaries, identify libraries/dependencies, map executable structure | Binary analysis, Software architecture analysis |
| [[protocol-analysis]] | Analyze communication protocols, document request/response formats, identify trust boundaries | Protocol analysis, API analysis |
| [[application-analysis]] | Review application behavior, identify sensitive data flows, analyze local storage | Application security assessment |
| [[web-security]] | Review application features, analyze auth flows, assess API design, document exposed functionality | Web security assessment, API review |

**Supporting:** [[reporting]] — Maintains research notes, records hypotheses, documents findings, tracks evidence

### Phase 3 — Finding Validation
**Agent:** [[validation]]
- Confirm reproducibility
- Assess business impact
- Eliminate false positives
- Assign severity

### Phase 4 — Bug Bounty Report
**Agent:** [[reporting]]
- Prepare responsible disclosure
- Include reproduction steps
- Describe impact
- Recommend mitigations

**Deliverables:** Executive summary, Technical details, Evidence, Suggested remediation

### Phase 5 — Knowledge Capture
**Agent:** [[knowledge]]
- Update internal documentation
- Record reusable techniques
- Update project knowledge base
- Improve future workflows

## Quality Gates
- [ ] Authorization confirmed
- [ ] Program rules followed
- [ ] Findings reproduced
- [ ] False positives removed
- [ ] Evidence documented
- [ ] Report completed
- [ ] Responsible disclosure submitted (if applicable)
- [ ] Internal knowledge base updated

## Agent Collaboration
```
Research Lead
    │
    ▼
Scope Review
    │
 ┌──┼────────┬────────┬────────┐
 ▼  ▼        ▼        ▼
Binary Protocol Web/API Application
 └──────┬──────┴────────┘
        ▼
Validation Agent
        ▼
Reporting Agent
        ▼
Knowledge Agent
```

## Workflow Summary
1. Confirm authorization and program scope
2. Plan the research
3. Perform specialized analysis in parallel
4. Validate potential findings
5. Prepare a high-quality responsible disclosure report
6. Capture lessons learned and reusable knowledge
