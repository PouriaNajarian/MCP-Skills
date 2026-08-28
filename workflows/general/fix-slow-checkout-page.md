# Workflow: Fix Slow Checkout Page

**Category:** `general`  
**Slug:** `fix-slow-checkout-page`

## Purpose

Diagnose and optimize a slow checkout page using performance monitoring, React/Next.js best practices, Stripe integration review, and full-stack query optimization.

## Keywords

`checkout`, `performance`, `core-web-vitals`, `stripe`, `nextjs`

## Trigger

Run this workflow when:
- The task matches: checkout, performance, core-web-vitals
- A general-related deliverable is needed
- Multiple skills must be coordinated in sequence

## Steps

### Step 1 — cf-web-perf

**Skill:** `cf-web-perf`  
**Action:** Run Chrome DevTools MCP to measure Core Web Vitals (LCP, INP, CLS) on the checkout page for desktop and mobile. Have the LLM analyze the lab and field metrics, identify the worst-performing web vital, and summarize the most likely frontend causes.

```text
1. Invoke skill: cf-web-perf
2. Run Chrome DevTools MCP to measure Core Web Vitals (LCP, INP, CLS) on the checkout page for desktop and mobile. Have the LLM analyze the lab and field metrics, identify the worst-performing web vital, and summarize the most likely frontend causes.
3. Verify the output before proceeding to the next step
```

### Step 2 — web-performance-optimization

**Skill:** `web-performance-optimization`  
**Action:** Run a Lighthouse audit on the checkout route using the web-performance-optimization skill. Ask the LLM to combine Lighthouse findings with the Core Web Vitals data and produce a prioritized list of fixes for issues like render-blocking resources, large JavaScript bundles, and slow resource loading.

```text
1. Invoke skill: web-performance-optimization
2. Run a Lighthouse audit on the checkout route using the web-performance-optimization skill. Ask the LLM to combine Lighthouse findings with the Core Web Vitals data and produce a prioritized list of fixes for issues like render-blocking resources, large JavaScript bundles, and slow resource loading.
3. Verify the output before proceeding to the next step
```

### Step 3 — vercel-react-best-practices

**Skill:** `vercel-react-best-practices`  
**Action:** Review the checkout page implementation using Vercel React best practices. Instruct the LLM to detect server/client component misuse, missing Suspense boundaries, excessive client-state effects, large context providers, and expensive un-memoized components, then refactor the code accordingly.

```text
1. Invoke skill: vercel-react-best-practices
2. Review the checkout page implementation using Vercel React best practices. Instruct the LLM to detect server/client component misuse, missing Suspense boundaries, excessive client-state effects, large context providers, and expensive un-memoized components, then refactor the code accordingly.
3. Verify the output before proceeding to the next step
```

### Step 4 — stripe-stripe-best-practices

**Skill:** `stripe-stripe-best-practices`  
**Action:** Audit the Stripe integration using Stripe best practices. Have the LLM verify that Checkout Sessions or PaymentIntents are used correctly, Stripe.js is loaded asynchronously, unnecessary API calls are eliminated, and the payment flow does not block the main thread or add avoidable network round trips.

```text
1. Invoke skill: stripe-stripe-best-practices
2. Audit the Stripe integration using Stripe best practices. Have the LLM verify that Checkout Sessions or PaymentIntents are used correctly, Stripe.js is loaded asynchronously, unnecessary API calls are eliminated, and the payment flow does not block the main thread or add avoidable network round trips.
3. Verify the output before proceeding to the next step
```

### Step 5 — eng-performance-optimization

**Skill:** `eng-performance-optimization`  
**Action:** Trace the backend performance of checkout endpoints using eng-performance-optimization. Ask the LLM to inspect Hono/API route latency, database queries, N+1 problems, missing indexes, and caching opportunities; then optimize slow queries, add edge caching, and set appropriate cache-control headers.

```text
1. Invoke skill: eng-performance-optimization
2. Trace the backend performance of checkout endpoints using eng-performance-optimization. Ask the LLM to inspect Hono/API route latency, database queries, N+1 problems, missing indexes, and caching opportunities; then optimize slow queries, add edge caching, and set appropriate cache-control headers.
3. Verify the output before proceeding to the next step
```

### Step 6 — cf-web-perf

**Skill:** `cf-web-perf`  
**Action:** Re-run cf-web-perf and Lighthouse on the optimized checkout page. Have the LLM compare before/after metrics, verify that Core Web Vitals pass, check for regressions, and document any remaining performance risks with next-step recommendations.

```text
1. Invoke skill: cf-web-perf
2. Re-run cf-web-perf and Lighthouse on the optimized checkout page. Have the LLM compare before/after metrics, verify that Core Web Vitals pass, check for regressions, and document any remaining performance risks with next-step recommendations.
3. Verify the output before proceeding to the next step
```

## Quality Gates

- [ ] Step 1 (cf-web-perf): output verified
- [ ] Step 2 (web-performance-optimization): output verified
- [ ] Step 3 (vercel-react-best-practices): output verified
- [ ] Step 4 (stripe-stripe-best-practices): output verified
- [ ] Step 5 (eng-performance-optimization): output verified
- [ ] Step 6 (cf-web-perf): output verified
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

- This workflow belongs to the **general** category.
- Combine with `get_task_advice(task)` for cross-catalog recommendations.
- Use `get_workflow("fix-slow-checkout-page")` to retrieve this workflow programmatically.

---
*Generated from `workflows.json` by `generate_workflow_mds.py`*
