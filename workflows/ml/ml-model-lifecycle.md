# Workflow: Ml Model Lifecycle

**Category:** `ml`  
**Slug:** `ml-model-lifecycle`

## Purpose

Train, evaluate, deploy, and monitor an ML model.

## Keywords

`ml`, `model`, `train`, `evaluate`, `deploy`

## Trigger

Run this workflow when:
- The task matches: ml, model, train
- A ml-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — ml-data-pipeline

**Skill:** `ml-data-pipeline`  
**Action:** Prepare and version the dataset.

```text
1. Invoke skill: ml-data-pipeline
2. Prepare and version the dataset.
3. Verify the output before proceeding to the next step
```

### Step 2 — ml-model-development

**Skill:** `ml-model-development`  
**Action:** Implement and train the model.

```text
1. Invoke skill: ml-model-development
2. Implement and train the model.
3. Verify the output before proceeding to the next step
```

### Step 3 — ml-model-evaluation

**Skill:** `ml-model-evaluation`  
**Action:** Evaluate with proper metrics and cross-validation.

```text
1. Invoke skill: ml-model-evaluation
2. Evaluate with proper metrics and cross-validation.
3. Verify the output before proceeding to the next step
```

### Step 4 — ml-mlops-deployment

**Skill:** `ml-mlops-deployment`  
**Action:** Package and serve, then monitor for drift.

```text
1. Invoke skill: ml-mlops-deployment
2. Package and serve, then monitor for drift.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (ml-data-pipeline): output verified
- [ ] Step 2 (ml-model-development): output verified
- [ ] Step 3 (ml-model-evaluation): output verified
- [ ] Step 4 (ml-mlops-deployment): output verified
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

- This workflow belongs to the **ml** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("ml-model-lifecycle")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*
