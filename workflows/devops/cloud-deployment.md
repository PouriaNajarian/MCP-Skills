# Workflow: Cloud Deployment

**Category:** `devops`  
**Slug:** `cloud-deployment`

## Purpose

Deploy a service to the cloud with IaC, CI/CD and monitoring.

## Keywords

`deploy`, `cloud`, `ci`, `cd`, `kubernetes`

## Trigger

Run this workflow when:
- The task matches: deploy, cloud, ci
- A devops-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — docker-containerization

**Skill:** `docker-containerization`  
**Action:** Create an optimized Dockerfile with multi-stage build.

```text
1. Invoke skill: docker-containerization
2. Create an optimized Dockerfile with multi-stage build.
3. Verify the output before proceeding to the next step
```

### Step 2 — terraform-iac

**Skill:** `terraform-iac`  
**Action:** Define infrastructure as code with state management.

```text
1. Invoke skill: terraform-iac
2. Define infrastructure as code with state management.
3. Verify the output before proceeding to the next step
```

### Step 3 — eng-ci-cd-and-automation

**Skill:** `eng-ci-cd-and-automation`  
**Action:** Wire CI/CD with quality gates.

```text
1. Invoke skill: eng-ci-cd-and-automation
2. Wire CI/CD with quality gates.
3. Verify the output before proceeding to the next step
```

### Step 4 — eng-observability-and-instrumentation

**Skill:** `eng-observability-and-instrumentation`  
**Action:** Add logging, metrics, and health checks.

```text
1. Invoke skill: eng-observability-and-instrumentation
2. Add logging, metrics, and health checks.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (docker-containerization): output verified
- [ ] Step 2 (terraform-iac): output verified
- [ ] Step 3 (eng-ci-cd-and-automation): output verified
- [ ] Step 4 (eng-observability-and-instrumentation): output verified
- [ ] All steps completed successfully
- [ ] Final deliverable meets acceptance criteria

## Agent Usage

```text
1. Agent receives a task matching this workflow.
2. Follow steps 1-4 in order, loading each skill.
3. Execute each skill's instructions before moving to the next step.
4. Check quality gates before declaring done.
```

## Relationship to Other Workflows

- This workflow belongs to the **devops** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("cloud-deployment")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*
