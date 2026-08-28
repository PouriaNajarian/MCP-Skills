# Workflow: K8S Deploy Pipeline

**Category:** `devops`  
**Slug:** `k8s-deploy-pipeline`

## Purpose

Deploy a service to Kubernetes: containerize, manifests, GitOps, monitoring.

## Keywords

`kubernetes`, `docker`, `gitops`, `ci/cd`

## Trigger

Run this workflow when:
- The task matches: kubernetes, docker, gitops
- A devops-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — docker-containerization

**Skill:** `docker-containerization`  
**Action:** Multi-stage Dockerfile + .dockerignore.

```text
1. Invoke skill: docker-containerization
2. Multi-stage Dockerfile + .dockerignore.
3. Verify the output before proceeding to the next step
```

### Step 2 — google-gke-basics

**Skill:** `google-gke-basics`  
**Action:** Cluster + workload manifests (deploy, svc, hpa).

```text
1. Invoke skill: google-gke-basics
2. Cluster + workload manifests (deploy, svc, hpa).
3. Verify the output before proceeding to the next step
```

### Step 3 — web-ci-cd

**Skill:** `web-ci-cd`  
**Action:** CI build + image push + CD deploy.

```text
1. Invoke skill: web-ci-cd
2. CI build + image push + CD deploy.
3. Verify the output before proceeding to the next step
```

### Step 4 — eng-observability-and-instrumentation

**Skill:** `eng-observability-and-instrumentation`  
**Action:** Prometheus metrics + dashboards.

```text
1. Invoke skill: eng-observability-and-instrumentation
2. Prometheus metrics + dashboards.
3. Verify the output before proceeding to the next step
```

### Step 5 — eng-shipping-and-launch

**Skill:** `eng-shipping-and-launch`  
**Action:** Health probes, rollback, canary.

```text
1. Invoke skill: eng-shipping-and-launch
2. Health probes, rollback, canary.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (docker-containerization): output verified
- [ ] Step 2 (google-gke-basics): output verified
- [ ] Step 3 (web-ci-cd): output verified
- [ ] Step 4 (eng-observability-and-instrumentation): output verified
- [ ] Step 5 (eng-shipping-and-launch): output verified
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
- Use `get_workflow("k8s-deploy-pipeline")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*
