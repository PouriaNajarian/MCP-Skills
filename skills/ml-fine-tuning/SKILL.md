---
name: ml-fine-tuning
description: Fine-tuning pre-trained models using PEFT (Parameter-Efficient Fine-Tuning), LoRA, QLoRA, full fine-tuning, and adapter methods. Covers Hugging Face Transformers, PEFT library, and TRL for RLHF/DPO.
---

# Skill: Fine-Tuning

## Used By
- [[ml-lead]]
- [[ml-engineer]]
- [[code-reviewer]]

## Description
Fine-tuning pre-trained models using PEFT (Parameter-Efficient Fine-Tuning), LoRA, QLoRA, full fine-tuning, and adapter methods. Covers Hugging Face Transformers, PEFT library, and TRL for RLHF/DPO.

## Key Areas
- Full fine-tuning: all parameters updated, highest quality, highest cost
- PEFT methods: LoRA, AdaLoRA, IA3, Prefix Tuning, Prompt Tuning
- QLoRA: 4-bit quantization + LoRA for memory-efficient fine-tuning
- Adapter stacking and merging
- Instruction tuning / supervised fine-tuning (SFT)
- RLHF: reward modeling, PPO, DPO, ORPO
- Curriculum learning and data mixing strategies
- Catastrophic forgetting mitigation: replay, regularization, freezing
- Chat templates and conversation formatting

## MCP Tools
- [[huggingface]] — Pre-trained models, PEFT configs, tokenizers, datasets
- [[mlflow]] — Track fine-tuning runs, hyperparameters, adapter artifacts
- [[wandb]] — Visualize training curves, compare adapter variants
- [[context7]] — Up-to-date PEFT and Transformers documentation
- [[jupyter]] — Prototype fine-tuning configs in notebooks
- [[filesystem]] — Read/write training scripts and adapter weights
- [[brave-search]] — Research latest fine-tuning techniques and papers

## Methodology
1. Select base model — evaluate pre-trained checkpoints on task
2. Choose fine-tuning strategy — full vs PEFT (LoRA/QLoRA) based on compute and data
3. Prepare training data — format, tokenize, split, augment
4. Configure training — learning rate, batch size, epochs, warmup, scheduler
5. Fine-tune with experiment tracking — log loss, eval metrics, adapter weights
6. Evaluate on held-out set — compare against base model, check for forgetting
7. Merge adapters if needed, export final model for deployment
