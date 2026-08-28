# Workflow: Fine-Tuning

> Machine-readable definition: [fine-tuning.json](fine-tuning.json)

## Purpose
Fine-tune a pre-trained model using PEFT, LoRA, QLoRA, or full fine-tuning. Covers base model selection, data preparation, fine-tuning implementation, evaluation against base model, and documentation.

> **Scope:** Use for fine-tuning existing pre-trained models (Hugging Face Transformers, etc.) on custom datasets. For training from scratch, use `model-development`.

## Trigger
- Fine-tune a pre-trained model on custom data
- Adapt a foundation model for a specific task
- Domain adaptation for LLMs or vision models
- Performance improvement via task-specific fine-tuning

## Relationship to Other Workflows
- **model-development** — For training models from scratch (no pre-trained base)
- **model-evaluation** — Can be run independently for evaluating fine-tuned models
- **model-deployment** — For deploying the fine-tuned model after evaluation

## Phases

### Phase 0 — Research → Optimize → Execute
**Agent:** All assigned agents per `AGENT_PROTOCOL.md` §7
- Search the web for the latest fine-tuning techniques (PEFT, LoRA variants, RLHF)
- Compare findings against existing `.devin/skills/` and `.devin/mcp/` definitions
- Update the smallest relevant framework artifact if a better approach is found
- Only then proceed to Phase 1

### Phase 1 — Strategy & Configuration
**Agent:** [[ml-lead]]
- Select base model from Hugging Face Hub
- Choose fine-tuning strategy (full vs PEFT: LoRA/QLoRA/IA3)
- Define training hyperparameters (learning rate, batch size, epochs, warmup)
- Define data formatting and tokenization strategy
- Define evaluation protocol (compare against base model)

### Phase 2 — Parallel Implementation
- [[ml-engineer]] — Fine-tuning script with PEFT/LoRA/QLoRA, experiment tracking
- [[data-engineer]] — Dataset preparation, tokenization, splitting, formatting
- [[model-evaluator]] — Evaluation design comparing fine-tuned vs base model

### Phase 3 — Review & Validation
**Agent:** [[code-reviewer]]
- Review fine-tuning implementation for correctness and reproducibility
- Verify PEFT configuration is properly set
- Check for catastrophic forgetting mitigation
- Verify experiment tracking captures all relevant metrics
- Check data formatting and tokenization correctness

### Phase 4 — Documentation
**Agent:** [[tech-writer]]
- Compile fine-tuning documentation including model card
- Create fine-tuning guide with configuration details
- Document evaluation results comparing fine-tuned vs base model
- Update README and knowledge base

### Phase 5 — Knowledge Capture
**Agent:** [[tech-writer]]
- Record reusable fine-tuning techniques
- Update knowledge base
- Document lessons learned

## Quality Gates
- [ ] Base model selection approved by ml-lead
- [ ] Fine-tuning strategy approved (PEFT vs full)
- [ ] Fine-tuning runs successfully with experiment tracking
- [ ] Fine-tuned model outperforms base model on evaluation metrics
- [ ] No catastrophic forgetting detected
- [ ] Code review approved
- [ ] Documentation updated
- [ ] Knowledge base updated

## Outputs
- Fine-tuning plan
- Fine-tuning implementation
- Prepared dataset
- Evaluation design
- Code review report
- Final documentation with model card
