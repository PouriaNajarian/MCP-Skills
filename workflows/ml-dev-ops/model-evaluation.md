# Workflow: Model Evaluation

> Machine-readable definition: [model-evaluation.json](model-evaluation.json)

## Purpose
Comprehensive model evaluation including metrics, benchmarks, cross-validation, ablation studies, statistical significance testing, bias/fairness analysis, and reporting.

> **Scope:** Use for thorough evaluation of trained or fine-tuned models. For deployment, use `model-deployment` after evaluation is complete.

## Trigger
- Evaluate a trained model before deployment
- Compare multiple model versions
- Benchmark against SOTA or baseline models
- Bias and fairness audit
- Robustness and OOD evaluation

## Relationship to Other Workflows
- **model-development** — Includes evaluation as a phase in full development
- **fine-tuning** — Includes evaluation comparing fine-tuned vs base model
- **model-deployment** — Should be run before deployment to validate model quality

## Phases

### Phase 0 — Research → Optimize → Execute
**Agent:** All assigned agents per `AGENT_PROTOCOL.md` §7
- Search the web for the latest evaluation metrics and benchmarks
- Compare findings against existing `.devin/skills/` and `.devin/mcp/` definitions
- Update the smallest relevant framework artifact if a better approach is found
- Only then proceed to Phase 1

### Phase 1 — Evaluation Protocol Design
**Agent:** [[ml-lead]]
- Define evaluation metrics (classification, regression, ranking, generation)
- Define evaluation datasets (held-out test, OOD, adversarial)
- Define cross-validation strategy
- Define ablation study plan
- Define statistical significance tests
- Define bias and fairness evaluation criteria
- Define acceptance criteria

### Phase 2 — Parallel Implementation
- [[model-evaluator]] — Full evaluation suite: metrics, cross-validation, ablation, statistical tests
- [[data-engineer]] — Evaluation data preparation: held-out, OOD, adversarial samples
- [[ml-engineer]] — Inference scripts and batch evaluation runner

### Phase 3 — Review & Validation
**Agent:** [[code-reviewer]]
- Review evaluation implementation for correctness and statistical validity
- Verify cross-validation is properly implemented
- Check for data leakage in evaluation
- Verify statistical tests are appropriate
- Verify reproducibility of evaluation results

### Phase 4 — Documentation
**Agent:** [[tech-writer]]
- Compile evaluation report with metrics summary
- Document ablation study results
- Include bias and fairness analysis
- Create model comparison tables
- Document recommendations for improvement
- Update knowledge base

### Phase 5 — Knowledge Capture
**Agent:** [[tech-writer]]
- Record reusable evaluation patterns
- Update knowledge base
- Document lessons learned

## Quality Gates
- [ ] Evaluation protocol approved by ml-lead
- [ ] All metrics computed with confidence intervals
- [ ] Cross-validation results are consistent
- [ ] Ablation study completed
- [ ] Statistical significance tests passed
- [ ] Bias and fairness analysis completed
- [ ] Results are reproducible
- [ ] Code review approved
- [ ] Documentation updated
- [ ] Knowledge base updated

## Outputs
- Evaluation protocol
- Evaluation results with metrics and confidence intervals
- Evaluation data preparation report
- Inference implementation
- Ablation study results
- Bias and fairness analysis
- Statistical significance test results
- Code review report
- Final evaluation report with recommendations
