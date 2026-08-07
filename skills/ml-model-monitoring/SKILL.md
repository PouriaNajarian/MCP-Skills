---
name: ml-model-monitoring
description: Post-deployment model monitoring, drift detection, performance tracking, and alerting. Covers data drift, concept drift, prediction quality, and operational health metrics.
---

# Skill: Model Monitoring

## Used By
- [[mlops-lead]]
- [[deployment-engineer]]
- [[model-evaluator]]

## Description
Post-deployment model monitoring, drift detection, performance tracking, and alerting. Covers data drift, concept drift, prediction quality, and operational health metrics.

## Key Areas
- Data drift: feature distribution shift (KS test, PSI, Wasserstein distance)
- Concept drift: target distribution shift, model performance degradation over time
- Prediction monitoring: confidence distribution, calibration drift, prediction latency
- Operational metrics: QPS, latency p50/p95/p99, error rate, GPU utilization
- Alerting: threshold-based, anomaly-based, multi-level severity
- Monitoring tools: Evidently, NannyML, Arize, Fiddler, custom dashboards
- Retraining triggers: scheduled, performance-based, drift-based
- Feedback loops: ground truth collection, human-in-the-loop evaluation
- Model decay: tracking model staleness, champion/challenger comparison

## MCP Tools
- [[mlflow]] — Track production model versions and performance metrics
- [[wandb]] — Monitor production metrics, create alert dashboards
- [[filesystem]] — Read monitoring configs, write drift reports
- [[brave-search]] — Research latest monitoring tools and drift detection methods

## Methodology
1. Define monitoring metrics — data drift, concept drift, operational, business
2. Set up baseline distributions from training data
3. Configure drift detection — statistical tests, thresholds, windows
4. Deploy monitoring pipeline — log predictions, compute metrics, trigger alerts
5. Set up dashboards — Grafana, W&B, MLflow for real-time visibility
6. Define alerting rules — severity levels, notification channels, escalation
7. Establish retraining triggers — when to retrain, how to validate, rollout
8. Document monitoring architecture, alert runbook, and retraining protocol
