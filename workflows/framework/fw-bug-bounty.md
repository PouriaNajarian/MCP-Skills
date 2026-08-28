# Workflow: Fw Bug Bounty

**Category:** `framework`  
**Slug:** `fw-bug-bounty`

## Purpose

Framework-style authorized bug bounty research and responsible disclosure.

## Keywords

`bug-bounty`, `disclosure`, `vulnerability`, `framework`, `authorized`

## Trigger

Run this workflow when:
- The task matches: bug-bounty, disclosure, vulnerability
- A framework-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — web-web-research

**Skill:** `web-web-research`  
**Action:** Research latest bug bounty techniques and tools.

```text
1. Invoke skill: web-web-research
2. Research latest bug bounty techniques and tools.
3. Verify the output before proceeding to the next step
```

### Step 2 — sec-threat-modeling

**Skill:** `sec-threat-modeling`  
**Action:** Review program scope and rules, identify in-scope targets, define success criteria.

```text
1. Invoke skill: sec-threat-modeling
2. Review program scope and rules, identify in-scope targets, define success criteria.
3. Verify the output before proceeding to the next step
```

### Step 3 — sec-web-assessment

**Skill:** `sec-web-assessment`  
**Action:** Assess web and API surface within scope.

```text
1. Invoke skill: sec-web-assessment
2. Assess web and API surface within scope.
3. Verify the output before proceeding to the next step
```

### Step 4 — sec-binary-analysis

**Skill:** `sec-binary-analysis`  
**Action:** Analyze supplied in-scope binaries.

```text
1. Invoke skill: sec-binary-analysis
2. Analyze supplied in-scope binaries.
3. Verify the output before proceeding to the next step
```

### Step 5 — sec-protocol-analysis

**Skill:** `sec-protocol-analysis`  
**Action:** Analyze in-scope protocols and APIs.

```text
1. Invoke skill: sec-protocol-analysis
2. Analyze in-scope protocols and APIs.
3. Verify the output before proceeding to the next step
```

### Step 6 — sec-vulnerability-validation

**Skill:** `sec-vulnerability-validation`  
**Action:** Validate candidates against program rules, confirm reproducibility, assign CVSS.

```text
1. Invoke skill: sec-vulnerability-validation
2. Validate candidates against program rules, confirm reproducibility, assign CVSS.
3. Verify the output before proceeding to the next step
```

### Step 7 — sec-report-writing

**Skill:** `sec-report-writing`  
**Action:** Write reproducible report, submit through official channel.

```text
1. Invoke skill: sec-report-writing
2. Write reproducible report, submit through official channel.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (web-web-research): output verified
- [ ] Step 2 (sec-threat-modeling): output verified
- [ ] Step 3 (sec-web-assessment): output verified
- [ ] Step 4 (sec-binary-analysis): output verified
- [ ] Step 5 (sec-protocol-analysis): output verified
- [ ] Step 6 (sec-vulnerability-validation): output verified
- [ ] Step 7 (sec-report-writing): output verified
- [ ] All steps completed successfully
- [ ] Final deliverable meets acceptance criteria

## Agent Usage

```text
1. Agent receives a task matching this workflow.
2. Follow steps 1-7 in order, loading each skill.
3. Execute each skill's instructions before moving to the next step.
4. Check quality gates before declaring done.
```

## Relationship to Other Workflows

- This workflow belongs to the **framework** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("fw-bug-bounty")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*
