# Workflow: Data Pipeline

> Machine-readable definition: [data-pipeline.json](data-pipeline.json)

## Purpose
Data pipeline development from ingestion to validation. Covers data architecture, ingestion, cleaning, feature engineering, data versioning with DVC, and documentation.

> **Scope:** Use for building or refactoring data pipelines for ML projects. For model development, use `model-development` which includes data pipeline as a phase.

## Trigger
- New data pipeline for ML project
- Major refactoring of existing data pipeline
- Data quality issues requiring pipeline overhaul
- New data source integration

## Relationship to Other Workflows
- **model-development** — Includes data pipeline as a phase in full model development
- **fine-tuning** — Includes data preparation as a phase in fine-tuning
- **model-evaluation** — Uses data pipeline for evaluation data preparation

## Phases

### Phase 0 — Research → Optimize → Execute
**Agent:** All assigned agents per `AGENT_PROTOCOL.md` §7
- Search the web for the latest data engineering tools and techniques
- Compare findings against existing `.devin/skills/` and `.devin/mcp/` definitions
- Update the smallest relevant framework artifact if a better approach is found
- Only then proceed to Phase 1

### Phase 1 — Pipeline Architecture & Planning
**Agent:** [[data-lead]]
- Define data architecture (sources, storage, processing, output)
- Define data quality standards and validation rules
- Define DVC pipeline stages and dependencies
- Define data splitting strategy (train/val/test)
- Define feature engineering requirements

### Phase 2 — Parallel Implementation
- [[data-engineer]] — Data ingestion, cleaning, preprocessing, DVC pipeline
- [[feature-engineer]] — Feature engineering, selection, and transformation pipeline

### Phase 3 — Review & Validation
**Agent:** [[code-reviewer]]
- Review pipeline implementation for correctness and reproducibility
- Check for data leakage in preprocessing and splitting
- Verify DVC pipeline is properly configured
- Verify data quality checks are comprehensive
- Identify refactoring opportunities

### Phase 4 — Documentation
**Agent:** [[tech-writer]]
- Compile data pipeline documentation
- Create data dictionary and schema documentation
- Document pipeline diagram and DVC stages
- Update README and knowledge base

### Phase 5 — Knowledge Capture
**Agent:** [[tech-writer]]
- Record reusable data pipeline patterns
- Update knowledge base
- Document lessons learned

## Quality Gates
- [ ] Pipeline architecture approved by data-lead
- [ ] DVC pipeline is reproducible
- [ ] Data quality checks pass on all data
- [ ] No data leakage detected
- [ ] Feature engineering pipeline documented
- [ ] Code review approved
- [ ] Documentation updated
- [ ] Knowledge base updated

## Outputs
- Pipeline architecture plan
- Data pipeline implementation
- Feature engineering pipeline
- DVC pipeline configuration
- Data quality report
- Code review report
- Final documentation with data dictionary
