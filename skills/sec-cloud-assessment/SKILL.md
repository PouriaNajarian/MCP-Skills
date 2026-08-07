---
name: sec-cloud-assessment
description: External assessment of cloud resources to identify publicly exposed assets and configuration weaknesses.
---

# Skill: Cloud Assessment

## Used By
- [[cloud-exposure]]
- [[cloud-security]]

## Description
External assessment of cloud resources to identify publicly exposed assets and configuration weaknesses.

## Key Areas
- Public storage discovery (S3, Azure Blob, GCP Storage)
- IAM exposure (publicly accessible role policies, cross-account trust)
- Exposed management interfaces (RDP, SSH, web consoles)
- Container registry exposure and image security
- Serverless function public endpoints
- CDN and WAF configuration review
- Cloud metadata service (IMDS) exposure
- Public load balancer and API gateway configuration
- DNS and certificate transparency for cloud assets
- Cloud-specific attack paths (SSRF to metadata, token theft)

## Methodology
1. Identify all public cloud assets via OSINT and reconnaissance
2. Assess each asset for configuration weaknesses
3. Test for unauthorized access to storage and services
4. Evaluate IAM exposure and privilege boundaries
5. Document findings with cloud provider-specific remediation
