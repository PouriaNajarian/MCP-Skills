# Workflow: Model Deployment

> Machine-readable definition: [model-deployment.json](model-deployment.json)

## Purpose
Model deployment from packaging to monitoring. Covers deployment architecture, model serving, containerization, CI/CD, monitoring setup, and documentation.

> **Scope:** Use for deploying trained models to production. For full model development including training, use `model-development`.

## Trigger
- Deploy a trained model to production
- Update deployment for an existing model
- Set up CI/CD for model deployment
- Migrate model serving infrastructure

## Relationship to Other Workflows
- **model-development** — Includes deployment config as a phase in full development
- **fine-tuning** — Includes deployment config as a phase in fine-tuning
- **model-evaluation** — Provides evaluation data for deployment validation

## Phases

### Phase 0 — Research → Optimize → Execute
**Agent:** All assigned agents per `AGENT_PROTOCOL.md` §7
- Search the web for the latest MLOps tools and deployment patterns
- Compare findings against existing `.devin/skills/` and `.devin/mcp/` definitions
- Update the smallest relevant framework artifact if a better approach is found
- Only then proceed to Phase 1

### Phase 1 — Deployment Architecture & Planning
**Agent:** [[mlops-lead]]
- Define deployment architecture (serving, scaling, monitoring)
- Choose serving framework (FastAPI, TorchServe, Triton, vLLM)
- Define model packaging format (ONNX, TorchScript, native)
- Define CI/CD pipeline for automated deployment
- Define monitoring and alerting strategy

### Phase 2 — Parallel Implementation
- [[deployment-engineer]] — Model packaging, serving API, Docker, Kubernetes, CI/CD
- [[model-evaluator]] — Deployment validation tests, smoke tests, performance benchmarks

### Phase 3 — Review & Validation
**Agent:** [[code-reviewer]]
- Review deployment implementation for security and scalability
- Verify Docker and Kubernetes configurations
- Check CI/CD pipeline correctness
- Verify monitoring and alerting setup
- Identify security vulnerabilities

### Phase 4 — Documentation
**Agent:** [[tech-writer]]
- Compile deployment documentation
- Create deployment guide and API docs
- Write operational runbook
- Update README and knowledge base

### Phase 5 — Knowledge Capture
**Agent:** [[tech-writer]]
- Record reusable deployment patterns
- Update knowledge base
- Document lessons learned

## Quality Gates
- [ ] Deployment architecture approved by mlops-lead
- [ ] Model packaging verified (ONNX/TorchScript export)
- [ ] Serving API passes smoke tests
- [ ] Docker container builds and runs correctly
- [ ] Kubernetes deployment healthy
- [ ] CI/CD pipeline configured
- [ ] Monitoring and alerting active
- [ ] Code review approved
- [ ] Documentation updated
- [ ] Knowledge base updated

## Outputs
- Deployment architecture plan
- Model packaging (ONNX/TorchScript)
- Serving API implementation
- Docker and Kubernetes configurations
- CI/CD pipeline definition
- Monitoring and alerting setup
- Validation test results
- Code review report
- Final documentation with operational runbook
