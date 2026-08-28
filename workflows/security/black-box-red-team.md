# Workflow: Black-Box Red Team Assessment

> Machine-readable definition: [black-box-red-team.json](black-box-red-team.json)

## Purpose
Simulate a realistic external attacker with minimal prior knowledge of the target to evaluate the organization's ability to prevent, detect, respond to, and recover from attacks.

> **Scope:** Perform this workflow only on systems you own or have explicit written authorization to assess.

## Trigger
Run this workflow:
- Before major releases
- Before external security audits
- Quarterly or annually
- After significant infrastructure changes
- Following major acquisitions or integrations

## Objectives
- Evaluate the external attack surface
- Identify realistic attack paths
- Measure detection and response capabilities
- Validate security controls
- Improve organizational resilience

## Assumptions
The Red Team begins with only publicly available information. No access to:
- Source code
- Internal documentation
- Internal credentials
- Internal architecture
- Production secrets

## Inputs
- Scope definition
- Rules of engagement
- Authorized targets
- Success criteria
- Time limits

## Deliverables
- Executive summary
- Technical findings
- Attack path diagrams
- Timeline of activities
- Detection timeline
- Risk assessment
- Recommendations
- Lessons learned

## Phases

### Phase 1

### Phase 0  Research  Optimize  Execute
**Agent:** All assigned agents per AGENT_PROTOCOL.md 7
- Search the web for the latest suitable skills, tools, and techniques
- Compare findings against existing .devin/skills/ and .devin/mcp/ definitions
- Update the smallest relevant framework artifact if a better approach is found
- Only then proceed to Phase 1
 — Engagement Planning
**Agent:** [[red-team-lead]]
- Review scope
- Confirm authorization
- Define objectives
- Assign specialist agents
- Manage execution timeline

**Outputs:** Engagement plan, Objectives, Success criteria

### Phase 2 — Parallel Reconnaissance

| Agent | Responsibilities | Skills |
|-------|-----------------|--------|
| [[osint]] | Discover public assets, collect org metadata, identify exposed technologies, build external inventory | Open-source intelligence, Asset discovery |
| [[infrastructure-recon]] | Enumerate exposed services, identify public entry points, map network footprint | Infrastructure reconnaissance |
| [[web-surface]] | Review public applications, identify exposed APIs, assess external auth flows | Web assessment, API assessment |
| [[cloud-exposure]] | Review public cloud resources, assess exposed storage, identify config weaknesses | Cloud assessment |

### Phase 3 — Attack Path Analysis
**Agent:** [[attack-planning]]
- Correlate reconnaissance findings
- Build attack hypotheses
- Prioritize realistic attack paths

**Outputs:** Attack tree, Risk ranking, Campaign plan

### Phase 4 — Authorized Validation
Specialized agents validate whether identified attack paths are exploitable within the agreed engagement scope. Examples include:
- Authentication assessment
- Authorization assessment
- Business logic assessment
- API assessment
- Configuration review
- Session management review

> All validation should follow the approved rules of engagement and avoid unnecessary disruption.

### Phase 5 — Blue Team Evaluation
**Agent:** [[detection-review]]
- Measure alert generation
- Measure logging quality
- Measure response time
- Identify visibility gaps

**Deliverables:** Detection timeline, Coverage assessment, Improvement recommendations

### Phase 6 — Reporting
**Agent:** [[reporting]]
- Document attack chain
- Document business impact
- Assign risk ratings
- Recommend mitigations

**Outputs:** Executive report, Technical report, Remediation roadmap

### Phase 7 — Lessons Learned
**Participants:** Red Team, Blue Team, Engineering, Operations

**Topics:**
- Successful controls
- Missed detections
- Process improvements
- Security roadmap updates

## Quality Gates
- [ ] Scope respected
- [ ] Rules of engagement followed
- [ ] Findings validated
- [ ] Evidence documented
- [ ] Detection analysis completed
- [ ] Recommendations prioritized
- [ ] Final report approved

## Agent Collaboration
```
Red Team Lead
    │
    ▼
Engagement Planning
    │
 ┌──┼──────────┬───────────┬──────────┐
 ▼  ▼          ▼           ▼
OSINT Infra    Web Surface Cloud Exposure
 └──────┬──────┴───────────┘
        ▼
Attack Planning Agent
        ▼
Authorized Validation Agents
        ▼
Detection Review Agent
        ▼
Reporting Agent
        ▼
Lessons Learned Session
```

## Workflow Summary
1. Define scope and obtain authorization
2. Conduct external reconnaissance in parallel
3. Build and prioritize attack paths
4. Validate findings within the approved engagement scope
5. Assess detection and response effectiveness
6. Produce technical and executive reports
7. Hold a lessons-learned session and update the security roadmap
