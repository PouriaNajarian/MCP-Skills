# Workflow: Penetration Testing

> Machine-readable definition: [penetration-test.json](penetration-test.json)

## Purpose
Perform an authorized penetration test against the application or infrastructure to identify, validate, and prioritize security vulnerabilities before release.

> **Scope:** This workflow is intended for systems you own or have explicit permission to test.

## Trigger
Run this workflow:
- Before a production release
- After major architectural changes
- After authentication or authorization changes
- Following significant infrastructure updates
- After remediation of critical vulnerabilities
- On a scheduled basis (e.g., quarterly)

## Inputs
- Source code
- Running application
- API documentation
- Architecture documentation
- Security policies
- Test environment
- Scope and authorization

## Deliverables
- Penetration test report
- Evidence of findings
- Risk ratings
- Remediation recommendations
- Retest results
- Executive summary

## Phases

### Phase 1

### Phase 0  Research  Optimize  Execute
**Agent:** All assigned agents per AGENT_PROTOCOL.md 7
- Search the web for the latest suitable skills, tools, and techniques
- Compare findings against existing .devin/skills/ and .devin/mcp/ definitions
- Update the smallest relevant framework artifact if a better approach is found
- Only then proceed to Phase 1
 — Scope & Planning
**Agent:** [[pentest-lead]]

- Define engagement scope
- Identify targets
- Confirm authorization
- Define testing rules
- Coordinate other agents

**Outputs:** Test plan, Target inventory, Rules of engagement

### Phase 2 — Parallel Assessment

| Agent | Responsibilities | Skills | MCP Tools |
|-------|-----------------|--------|-----------|
| [[web-security]] | Auth assessment, session management, input validation, business logic | OWASP Top 10, session analysis, API assessment | Browser, Playwright, Filesystem |
| [[api-security]] | REST/GraphQL testing, JWT validation, rate limiting, object authz | API security, authentication analysis | API client, Browser, Filesystem |
| [[infrastructure-security]] | Exposed services, config assessment, container security, TLS | Infrastructure assessment, container review | Docker, Kubernetes, Filesystem |
| [[cloud-security]] | IAM review, secret management, storage config, network policy | Cloud security, IAM analysis | Cloud provider APIs, Filesystem |
| [[dependency-security]] | Third-party libraries, known vulnerabilities, license compliance | Dependency analysis, supply-chain security | GitHub, Package managers, Filesystem |

### Phase 3 — Validation
**Agent:** [[exploitation]]
- Verify reported findings
- Assess impact
- Eliminate false positives
- Document reproducible evidence

### Phase 4 — Reporting
**Agent:** [[security-documentation]]
- Create executive summary
- Document technical findings
- Recommend mitigations
- Assign severity

**Outputs:** Security report, Remediation checklist, Risk matrix

### Phase 5 — Remediation
**Agents:** Development Team
- Fix vulnerabilities
- Update tests
- Improve security controls

### Phase 6 — Retesting
**Agent:** [[pentest-lead]]
- Verify fixes
- Confirm vulnerabilities are resolved
- Close findings

## Quality Gates
- [ ] Scope completed
- [ ] Critical findings documented
- [ ] Evidence collected
- [ ] Risk ratings assigned
- [ ] Remediation completed
- [ ] Regression tests pass
- [ ] Retest completed
- [ ] Final report approved

## Agent Collaboration
```
Pen Test Lead
    │
    ▼
Scope Definition
    │
 ┌──┼───────┬────────┬────────┐
 ▼  ▼       ▼        ▼        ▼
Web API  Infra    Cloud    Dependency
 └──┬───────┴────────┴────────┘
    ▼
Exploitation Agent
    ▼
Documentation Agent
    ▼
Development Team
    ▼
Retest
```

## Workflow Summary
1. Define scope and authorization
2. Plan the engagement
3. Execute specialized security assessments in parallel
4. Validate findings and remove false positives
5. Produce a detailed report
6. Remediate confirmed vulnerabilities
7. Retest fixes
8. Approve release when security gates are satisfied
