# Workflow: Fw Reverse Engineering

**Category:** `framework`  
**Slug:** `fw-reverse-engineering`

## Purpose

Framework-style authorized reverse engineering and bug bounty research.

## Keywords

`reverse-engineering`, `binary`, `protocol`, `bug-bounty`, `framework`

## Trigger

Run this workflow when:
- The task matches: reverse-engineering, binary, protocol
- A framework-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — web-web-research

**Skill:** `web-web-research`  
**Action:** Research latest reverse engineering techniques and tools.

```text
1. Invoke skill: web-web-research
2. Research latest reverse engineering techniques and tools.
3. Verify the output before proceeding to the next step
```

### Step 2 — sec-threat-modeling

**Skill:** `sec-threat-modeling`  
**Action:** Confirm authorization, review program rules, define objectives.

```text
1. Invoke skill: sec-threat-modeling
2. Confirm authorization, review program rules, define objectives.
3. Verify the output before proceeding to the next step
```

### Step 3 — sec-binary-analysis

**Skill:** `sec-binary-analysis`  
**Action:** Analyze binaries, identify libraries, map executable structure.

```text
1. Invoke skill: sec-binary-analysis
2. Analyze binaries, identify libraries, map executable structure.
3. Verify the output before proceeding to the next step
```

### Step 4 — sec-protocol-analysis

**Skill:** `sec-protocol-analysis`  
**Action:** Analyze communication protocols, document formats, identify trust boundaries.

```text
1. Invoke skill: sec-protocol-analysis
2. Analyze communication protocols, document formats, identify trust boundaries.
3. Verify the output before proceeding to the next step
```

### Step 5 — sec-application-analysis

**Skill:** `sec-application-analysis`  
**Action:** Review application behavior, identify sensitive data flows, analyze local storage.

```text
1. Invoke skill: sec-application-analysis
2. Review application behavior, identify sensitive data flows, analyze local storage.
3. Verify the output before proceeding to the next step
```

### Step 6 — sec-vulnerability-validation

**Skill:** `sec-vulnerability-validation`  
**Action:** Confirm reproducibility, assess impact, eliminate false positives, assign severity.

```text
1. Invoke skill: sec-vulnerability-validation
2. Confirm reproducibility, assess impact, eliminate false positives, assign severity.
3. Verify the output before proceeding to the next step
```

### Step 7 — sec-report-writing

**Skill:** `sec-report-writing`  
**Action:** Prepare responsible disclosure report with reproduction steps and mitigations.

```text
1. Invoke skill: sec-report-writing
2. Prepare responsible disclosure report with reproduction steps and mitigations.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (web-web-research): output verified
- [ ] Step 2 (sec-threat-modeling): output verified
- [ ] Step 3 (sec-binary-analysis): output verified
- [ ] Step 4 (sec-protocol-analysis): output verified
- [ ] Step 5 (sec-application-analysis): output verified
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
- Use `get_workflow("fw-reverse-engineering")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*
