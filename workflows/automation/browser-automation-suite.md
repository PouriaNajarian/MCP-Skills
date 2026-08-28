# Workflow: Browser Automation Suite

**Category:** `automation`  
**Slug:** `browser-automation-suite`

## Purpose

Build browser automation: scraping, form bots, E2E, scheduling.

## Keywords

`automation`, `scraping`, `playwright`, `scheduler`

## Trigger

Run this workflow when:
- The task matches: automation, scraping, playwright
- A automation-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — web-scraping

**Skill:** `web-scraping`  
**Action:** Selectors + anti-bot handling.

```text
1. Invoke skill: web-scraping
2. Selectors + anti-bot handling.
3. Verify the output before proceeding to the next step
```

### Step 2 — e2e-testing

**Skill:** `e2e-testing`  
**Action:** Playwright flows for forms/journeys.

```text
1. Invoke skill: e2e-testing
2. Playwright flows for forms/journeys.
3. Verify the output before proceeding to the next step
```

### Step 3 — eng-api-and-interface-design

**Skill:** `eng-api-and-interface-design`  
**Action:** Automation API + job model.

```text
1. Invoke skill: eng-api-and-interface-design
2. Automation API + job model.
3. Verify the output before proceeding to the next step
```

### Step 4 — cron-scheduler

**Skill:** `cron-scheduler`  
**Action:** Scheduled runs + retries.

```text
1. Invoke skill: cron-scheduler
2. Scheduled runs + retries.
3. Verify the output before proceeding to the next step
```

### Step 5 — eng-observability-and-instrumentation

**Skill:** `eng-observability-and-instrumentation`  
**Action:** Run logs + failure alerts.

```text
1. Invoke skill: eng-observability-and-instrumentation
2. Run logs + failure alerts.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (web-scraping): output verified
- [ ] Step 2 (e2e-testing): output verified
- [ ] Step 3 (eng-api-and-interface-design): output verified
- [ ] Step 4 (cron-scheduler): output verified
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

- This workflow belongs to the **automation** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("browser-automation-suite")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*
