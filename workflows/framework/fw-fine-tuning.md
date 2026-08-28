# Workflow: Fw Fine Tuning

**Category:** `framework`  
**Slug:** `fw-fine-tuning`

## Purpose

Framework-style fine-tuning: base model selection, PEFT/LoRA, data prep, evaluation, documentation.

## Keywords

`fine-tuning`, `peft`, `lora`, `qlora`, `framework`

## Trigger

Run this workflow when:
- The task matches: fine-tuning, peft, lora
- A framework-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — ml-web-research

**Skill:** `ml-web-research`  
**Action:** Research latest fine-tuning techniques (PEFT, LoRA variants, RLHF).

```text
1. Invoke skill: ml-web-research
2. Research latest fine-tuning techniques (PEFT, LoRA variants, RLHF).
3. Verify the output before proceeding to the next step
```

### Step 2 — ml-fine-tuning

**Skill:** `ml-fine-tuning`  
**Action:** Select base model, choose strategy (full vs PEFT), define hyperparameters and evaluation protocol.

```text
1. Invoke skill: ml-fine-tuning
2. Select base model, choose strategy (full vs PEFT), define hyperparameters and evaluation protocol.
3. Verify the output before proceeding to the next step
```

### Step 3 — ml-fine-tuning

**Skill:** `ml-fine-tuning`  
**Action:** Implement fine-tuning script with PEFT/LoRA/QLoRA and experiment tracking.

```text
1. Invoke skill: ml-fine-tuning
2. Implement fine-tuning script with PEFT/LoRA/QLoRA and experiment tracking.
3. Verify the output before proceeding to the next step
```

### Step 4 — ml-data-pipeline

**Skill:** `ml-data-pipeline`  
**Action:** Prepare dataset: tokenization, splitting, formatting, augmentation.

```text
1. Invoke skill: ml-data-pipeline
2. Prepare dataset: tokenization, splitting, formatting, augmentation.
3. Verify the output before proceeding to the next step
```

### Step 5 — ml-model-evaluation

**Skill:** `ml-model-evaluation`  
**Action:** Design evaluation comparing fine-tuned vs base model.

```text
1. Invoke skill: ml-model-evaluation
2. Design evaluation comparing fine-tuned vs base model.
3. Verify the output before proceeding to the next step
```

### Step 6 — eng-code-review-and-quality

**Skill:** `eng-code-review-and-quality`  
**Action:** Review for correctness, reproducibility, catastrophic forgetting mitigation.

```text
1. Invoke skill: eng-code-review-and-quality
2. Review for correctness, reproducibility, catastrophic forgetting mitigation.
3. Verify the output before proceeding to the next step
```

### Step 7 — web-documentation

**Skill:** `web-documentation`  
**Action:** Compile model card, fine-tuning guide, and evaluation report.

```text
1. Invoke skill: web-documentation
2. Compile model card, fine-tuning guide, and evaluation report.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (ml-web-research): output verified
- [ ] Step 2 (ml-fine-tuning): output verified
- [ ] Step 3 (ml-fine-tuning): output verified
- [ ] Step 4 (ml-data-pipeline): output verified
- [ ] Step 5 (ml-model-evaluation): output verified
- [ ] Step 6 (eng-code-review-and-quality): output verified
- [ ] Step 7 (web-documentation): output verified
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
- Use `get_workflow("fw-fine-tuning")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*
