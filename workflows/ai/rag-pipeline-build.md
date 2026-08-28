# Workflow: Rag Pipeline Build

**Category:** `ai`  
**Slug:** `rag-pipeline-build`

## Purpose

Build a RAG pipeline: ingestion, embeddings, retrieval, evaluation.

## Keywords

`rag`, `embeddings`, `retrieval`, `evaluation`

## Trigger

Run this workflow when:
- The task matches: rag, embeddings, retrieval
- A ai-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — ml-data-pipeline

**Skill:** `ml-data-pipeline`  
**Action:** Ingest + chunk + clean documents.

```text
1. Invoke skill: ml-data-pipeline
2. Ingest + chunk + clean documents.
3. Verify the output before proceeding to the next step
```

### Step 2 — ml-feature-engineering

**Skill:** `ml-feature-engineering`  
**Action:** Embedding strategy + metadata enrichment.

```text
1. Invoke skill: ml-feature-engineering
2. Embedding strategy + metadata enrichment.
3. Verify the output before proceeding to the next step
```

### Step 3 — eng-api-and-interface-design

**Skill:** `eng-api-and-interface-design`  
**Action:** Retrieval API with reranking.

```text
1. Invoke skill: eng-api-and-interface-design
2. Retrieval API with reranking.
3. Verify the output before proceeding to the next step
```

### Step 4 — ml-model-evaluation

**Skill:** `ml-model-evaluation`  
**Action:** Recall/hallucination eval set.

```text
1. Invoke skill: ml-model-evaluation
2. Recall/hallucination eval set.
3. Verify the output before proceeding to the next step
```

### Step 5 — eng-observability-and-instrumentation

**Skill:** `eng-observability-and-instrumentation`  
**Action:** Query/quality monitoring.

```text
1. Invoke skill: eng-observability-and-instrumentation
2. Query/quality monitoring.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (ml-data-pipeline): output verified
- [ ] Step 2 (ml-feature-engineering): output verified
- [ ] Step 3 (eng-api-and-interface-design): output verified
- [ ] Step 4 (ml-model-evaluation): output verified
- [ ] Step 5 (eng-observability-and-instrumentation): output verified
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

- This workflow belongs to the **ai** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("rag-pipeline-build")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*
