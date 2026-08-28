# Workflow: Model Development

> Machine-readable definition: [model-development.json](model-development.json)

## Purpose
End-to-end model development from architecture to evaluation for ML projects. Covers planning, parallel implementation, evaluation, code review, and documentation.

> **Scope:** Use for new model development, major architecture changes, or cross-cutting ML changes that touch model code, data pipeline, features, and evaluation.

## Trigger
- New model development request
- Major architecture change to existing model
- New ML project requiring full pipeline
- Sprint planning for ML features

## Relationship to Other Workflows
- **fine-tuning** — Subset focusing on fine-tuning a pre-trained model (no architecture from scratch)
- **data-pipeline** — Subset focusing on data pipeline only (no model development)
- **model-deployment** — Subset focusing on deployment only (no development)
- **model-evaluation** — Can be run independently for model evaluation only

## Phases

### Phase 0 — Research → Optimize → Execute
**Agent:** All assigned agents per `AGENT_PROTOCOL.md` §7
- Search the web for the latest suitable skills, tools, and techniques
- Compare findings against existing `.devin/skills/` and `.devin/mcp/` definitions
- Update the smallest relevant framework artifact if a better approach is found
- Only then proceed to Phase 1

### Phase 1 — Architecture & Planning
**Agent:** [[ml-lead]]
- Define model architecture (layers, attention, normalization, residual connections)
- Define training strategy (optimizer, schedule, batch size, epochs)
- Define loss function and evaluation metrics
- Define implementation plan and task breakdown
- Define quality gates and acceptance criteria

### Phase 2 — Parallel Development
- [[ml-engineer]] — Model architecture, training loop, experiment tracking
- [[data-engineer]] — Data loading, preprocessing, validation pipeline
- [[feature-engineer]] — Feature engineering pipeline and selection
- [[model-evaluator]] — Evaluation protocol, metrics, test harness

### Phase 3 — Review & Validation
**Agent:** [[code-reviewer]]
- Review all implementations for correctness, reproducibility, and quality
- Verify experiment tracking is properly configured
- Check for data leakage in preprocessing
- Verify model reproducibility (seeding, deterministic ops)
- Identify refactoring opportunities

### Phase 4 — Documentation
**Agent:** [[tech-writer]]
- Compile model documentation including model card
- Create training guide and architecture document
- Document evaluation results and metrics
- Update README and API docs
- Update knowledge base

### Phase 5 — Knowledge Capture
**Agent:** [[tech-writer]]
- Record reusable techniques
- Update knowledge base
- Document lessons learned

## Quality Gates
- [ ] Architecture approved by ml-lead
- [ ] All implementations pass linting and type checking
- [ ] Model training runs successfully with experiment tracking
- [ ] Evaluation metrics meet acceptance criteria
- [ ] Code review approved
- [ ] Documentation updated
- [ ] Knowledge base updated

## Outputs
- Architecture plan
- Model implementation
- Data pipeline
- Feature engineering pipeline
- Evaluation protocol
- Code review report
- Final documentation
