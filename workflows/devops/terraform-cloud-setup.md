# Workflow: Terraform Cloud Setup

**Category:** `devops`  
**Slug:** `terraform-cloud-setup`

## Purpose

Provision cloud infrastructure with Terraform: state, modules, drift.

## Keywords

`terraform`, `iac`, `state`, `modules`

## Trigger

Run this workflow when:
- The task matches: terraform, iac, state
- A devops-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — terraform-iac

**Skill:** `terraform-iac`  
**Action:** State backend + locking.

```text
1. Invoke skill: terraform-iac
2. State backend + locking.
3. Verify the output before proceeding to the next step
```

### Step 2 — eng-api-and-interface-design

**Skill:** `eng-api-and-interface-design`  
**Action:** Module design + input contracts.

```text
1. Invoke skill: eng-api-and-interface-design
2. Module design + input contracts.
3. Verify the output before proceeding to the next step
```

### Step 3 — eng-security-and-hardening

**Skill:** `eng-security-and-hardening`  
**Action:** IAM least privilege + secret handling.

```text
1. Invoke skill: eng-security-and-hardening
2. IAM least privilege + secret handling.
3. Verify the output before proceeding to the next step
```

### Step 4 — web-ci-cd

**Skill:** `web-ci-cd`  
**Action:** Plan/apply pipeline with manual gate.

```text
1. Invoke skill: web-ci-cd
2. Plan/apply pipeline with manual gate.
3. Verify the output before proceeding to the next step
```

### Step 5 — eng-code-review-and-quality

**Skill:** `eng-code-review-and-quality`  
**Action:** fmt/validate/tflint in CI.

```text
1. Invoke skill: eng-code-review-and-quality
2. fmt/validate/tflint in CI.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (terraform-iac): output verified
- [ ] Step 2 (eng-api-and-interface-design): output verified
- [ ] Step 3 (eng-security-and-hardening): output verified
- [ ] Step 4 (web-ci-cd): output verified
- [ ] Step 5 (eng-code-review-and-quality): output verified
- [ ] All steps completed successfully
- [ ] Final deliverable meets acceptance criteria

## Agent Usage

```text
1. Agent receives a task matching this workflow.
2. Follow steps 1-5 in order, loading each skill.
3. Execute each skill's instructions before moving to the next step.
4. Check quality gates before declaring done.
```

## Relationship to Other Workflows

- This workflow belongs to the **devops** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("terraform-cloud-setup")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*
