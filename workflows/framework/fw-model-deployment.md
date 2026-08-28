# Workflow: Fw Model Deployment

**Category:** `framework`  
**Slug:** `fw-model-deployment`

## Purpose

Framework-style model deployment: packaging, serving, Docker, Kubernetes, CI/CD, monitoring.

## Keywords

`model-deployment`, `mlops`, `serving`, `docker`, `kubernetes`, `framework`

## Trigger

Run this workflow when:
- The task matches: model-deployment, mlops, serving
- A framework-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — ml-web-research

**Skill:** `ml-web-research`  
**Action:** Research latest MLOps tools and deployment patterns.

```text
1. Invoke skill: ml-web-research
2. Research latest MLOps tools and deployment patterns.
3. Verify the output before proceeding to the next step
```

### Step 2 — eng-writing-plans

**Skill:** `eng-writing-plans`  
**Action:** Define deployment architecture, serving framework, packaging format, CI/CD, monitoring.

```text
1. Invoke skill: eng-writing-plans
2. Define deployment architecture, serving framework, packaging format, CI/CD, monitoring.
3. Verify the output before proceeding to the next step
```

### Step 3 — ml-mlops-deployment

**Skill:** `ml-mlops-deployment`  
**Action:** Implement model packaging, serving API, Docker, Kubernetes deployment.

```text
1. Invoke skill: ml-mlops-deployment
2. Implement model packaging, serving API, Docker, Kubernetes deployment.
3. Verify the output before proceeding to the next step
```

### Step 4 — ml-model-evaluation

**Skill:** `ml-model-evaluation`  
**Action:** Design deployment validation tests, smoke tests, and performance benchmarks.

```text
1. Invoke skill: ml-model-evaluation
2. Design deployment validation tests, smoke tests, and performance benchmarks.
3. Verify the output before proceeding to the next step
```

### Step 5 — eng-code-review-and-quality

**Skill:** `eng-code-review-and-quality`  
**Action:** Review for security, scalability, and correctness.

```text
1. Invoke skill: eng-code-review-and-quality
2. Review for security, scalability, and correctness.
3. Verify the output before proceeding to the next step
```

### Step 6 — web-documentation

**Skill:** `web-documentation`  
**Action:** Compile deployment guide, API docs, and operational runbook.

```text
1. Invoke skill: web-documentation
2. Compile deployment guide, API docs, and operational runbook.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (ml-web-research): output verified
- [ ] Step 2 (eng-writing-plans): output verified
- [ ] Step 3 (ml-mlops-deployment): output verified
- [ ] Step 4 (ml-model-evaluation): output verified
- [ ] Step 5 (eng-code-review-and-quality): output verified
- [ ] Step 6 (web-documentation): output verified
- [ ] All steps completed successfully
- [ ] Final deliverable meets acceptance criteria

## Agent Usage

```text
1. Agent receives a task matching this workflow.
2. Follow steps 1-6 in order, loading each skill.
3. Execute each skill's instructions before moving to the next step.
4. Check quality gates before declaring done.
```

## Relationship to Other Workflows

- This workflow belongs to the **framework** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("fw-model-deployment")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*
