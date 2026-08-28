# Workflow: Fw Black Box Red Team

**Category:** `framework`  
**Slug:** `fw-black-box-red-team`

## Purpose

Framework-style authorized black-box red team engagement with parallel reconnaissance.

## Keywords

`red-team`, `black-box`, `reconnaissance`, `osint`, `framework`

## Trigger

Run this workflow when:
- The task matches: red-team, black-box, reconnaissance
- A framework-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — web-web-research

**Skill:** `web-web-research`  
**Action:** Research latest red team techniques and tools.

```text
1. Invoke skill: web-web-research
2. Research latest red team techniques and tools.
3. Verify the output before proceeding to the next step
```

### Step 2 — sec-threat-modeling

**Skill:** `sec-threat-modeling`  
**Action:** Define engagement plan, confirm authorization, define objectives and success criteria.

```text
1. Invoke skill: sec-threat-modeling
2. Define engagement plan, confirm authorization, define objectives and success criteria.
3. Verify the output before proceeding to the next step
```

### Step 3 — sec-osint-intelligence

**Skill:** `sec-osint-intelligence`  
**Action:** Gather OSINT: public assets, org metadata, exposed technologies.

```text
1. Invoke skill: sec-osint-intelligence
2. Gather OSINT: public assets, org metadata, exposed technologies.
3. Verify the output before proceeding to the next step
```

### Step 4 — sec-network-scanning

**Skill:** `sec-network-scanning`  
**Action:** Infrastructure reconnaissance: enumerate services, identify entry points, map network.

```text
1. Invoke skill: sec-network-scanning
2. Infrastructure reconnaissance: enumerate services, identify entry points, map network.
3. Verify the output before proceeding to the next step
```

### Step 5 — sec-web-assessment

**Skill:** `sec-web-assessment`  
**Action:** Map web attack surface: public apps, exposed APIs, external auth flows.

```text
1. Invoke skill: sec-web-assessment
2. Map web attack surface: public apps, exposed APIs, external auth flows.
3. Verify the output before proceeding to the next step
```

### Step 6 — sec-cloud-security

**Skill:** `sec-cloud-security`  
**Action:** Review cloud exposure: public resources, exposed storage, config weaknesses.

```text
1. Invoke skill: sec-cloud-security
2. Review cloud exposure: public resources, exposed storage, config weaknesses.
3. Verify the output before proceeding to the next step
```

### Step 7 — sec-attack-path-analysis

**Skill:** `sec-attack-path-analysis`  
**Action:** Correlate findings, build attack hypotheses, prioritize attack paths.

```text
1. Invoke skill: sec-attack-path-analysis
2. Correlate findings, build attack hypotheses, prioritize attack paths.
3. Verify the output before proceeding to the next step
```

### Step 8 — sec-vulnerability-validation

**Skill:** `sec-vulnerability-validation`  
**Action:** Validate attack paths within engagement scope.

```text
1. Invoke skill: sec-vulnerability-validation
2. Validate attack paths within engagement scope.
3. Verify the output before proceeding to the next step
```

### Step 9 — sec-report-writing

**Skill:** `sec-report-writing`  
**Action:** Document attack chain, business impact, risk ratings, and mitigations.

```text
1. Invoke skill: sec-report-writing
2. Document attack chain, business impact, risk ratings, and mitigations.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (web-web-research): output verified
- [ ] Step 2 (sec-threat-modeling): output verified
- [ ] Step 3 (sec-osint-intelligence): output verified
- [ ] Step 4 (sec-network-scanning): output verified
- [ ] Step 5 (sec-web-assessment): output verified
- [ ] Step 6 (sec-cloud-security): output verified
- [ ] Step 7 (sec-attack-path-analysis): output verified
- [ ] Step 8 (sec-vulnerability-validation): output verified
- [ ] Step 9 (sec-report-writing): output verified
- [ ] All steps completed successfully
- [ ] Final deliverable meets acceptance criteria

## Agent Usage

```text
1. Agent receives a task matching this workflow.
2. Follow steps 1-9 in order, loading each skill.
3. Execute each skill's instructions before moving to the next step.
4. Check quality gates before declaring done.
```

## Relationship to Other Workflows

- This workflow belongs to the **framework** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("fw-black-box-red-team")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*
