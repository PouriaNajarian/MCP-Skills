---
name: ml-mlops-deployment
description: Model packaging, serving, deployment, and CI/CD for ML systems. Covers FastAPI, ONNX, TensorRT, Docker, Kubernetes, model registries, and deployment patterns (batch, real-time, edge).
---

# Skill: MLOps Deployment

## Used By
- [[mlops-lead]]
- [[deployment-engineer]]
- [[ml-engineer]]

## Description
Model packaging, serving, deployment, and CI/CD for ML systems. Covers FastAPI, ONNX, TensorRT, Docker, Kubernetes, model registries, and deployment patterns (batch, real-time, edge).

## Key Areas
- Model packaging: pickle, ONNX, TorchScript, SafeTensors, model cards
- Model serving: FastAPI, TorchServe, TF Serving, Triton Inference Server, vLLM
- Model optimization: quantization (PTQ, QAT), pruning, distillation, ONNX export
- Container deployment: Docker, Docker Compose, Kubernetes, Helm charts
- Serving patterns: batch inference, real-time API, streaming, edge deployment
- A/B testing and canary deployments for model rollout
- Model registry: MLflow Model Registry, W&B Model Registry, versioning
- CI/CD for ML: model testing, validation gates, automated deployment
- Infrastructure: GPU allocation, autoscaling, load balancing, health checks

## MCP Tools
- [[mlflow]] — Model registry, model versioning, deployment stage management
- [[wandb]] — Model registry, deployment tracking
- [[huggingface]] — Model hub deployment, Spaces, Inference Endpoints
- [[github]] — CI/CD pipelines, repository management
- [[filesystem]] — Read/write deployment configs and Dockerfiles
- [[brave-search]] — Research latest MLOps tools and deployment patterns

## Methodology
1. Package model — export to serving format (ONNX, TorchScript, or native)
2. Build serving API — FastAPI endpoint with input validation and error handling
3. Containerize — Dockerfile with CUDA/cPU support, minimal image size
4. Configure deployment — Kubernetes manifests, resource limits, autoscaling
5. Set up CI/CD — automated testing, model validation, deployment pipeline
6. Deploy with canary — gradual rollout, monitor metrics, rollback on failure
7. Document deployment architecture, API specs, and operational runbook
