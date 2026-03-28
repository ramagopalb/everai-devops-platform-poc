# EverAI DevOps Platform POC

**Candidate:** Ram Gopal Reddy Basireddy
**Role:** Senior DevOps Engineer — EverAI (Europe Remote)
**GitHub:** https://github.com/ramagopalb

---

## Overview

This POC demonstrates a production-grade AI/ML platform DevOps infrastructure tailored for high-growth AI companies like EverAI. It covers:

- GPU cluster management on AWS EKS with NVIDIA GPU Operator
- Kubernetes-based ML model deployment pipeline
- GitOps with ArgoCD for infrastructure reconciliation
- Terraform IaC for AWS infrastructure provisioning
- Full-stack observability: Prometheus + Grafana + OpenTelemetry
- GitHub Actions CI/CD for ML model containers
- GPU utilisation monitoring dashboards

---

## Architecture

```
┌──────────────────────────────────────────────────────────┐
│                     GitHub Actions CI/CD                  │
│  build → scan (Trivy) → push ECR → canary deploy EKS     │
└────────────────────────┬─────────────────────────────────┘
                         │
┌────────────────────────▼─────────────────────────────────┐
│                   AWS EKS GPU Cluster                      │
│  ┌─────────────┐  ┌──────────────┐  ┌──────────────────┐ │
│  │ GPU Node    │  │ Model Serving │  │ ArgoCD GitOps    │ │
│  │ Pool (g4dn) │  │ (FastAPI /    │  │ App-of-apps sync │ │
│  │ NVIDIA GPU  │  │  Triton)      │  │                  │ │
│  │ Operator    │  │               │  │                  │ │
│  └─────────────┘  └──────────────┘  └──────────────────┘ │
└──────────────────────────────────────────────────────────┘
                         │
┌────────────────────────▼─────────────────────────────────┐
│              Observability Stack                           │
│  Prometheus (GPU metrics) → Grafana (dashboards)          │
│  OpenTelemetry collector → distributed traces             │
│  GPU utilisation | inference latency | throughput         │
└──────────────────────────────────────────────────────────┘
```

---

## Repository Structure

```
.
├── README.md
├── terraform/
│   ├── main.tf                    # Root Terraform configuration
│   ├── variables.tf               # Input variables
│   ├── outputs.tf                 # Output values
│   └── modules/
│       ├── eks-gpu-cluster/       # EKS cluster with GPU support
│       │   ├── main.tf
│       │   ├── variables.tf
│       │   └── outputs.tf
│       └── gpu-node-pool/         # GPU node group configuration
│           ├── main.tf
│           ├── variables.tf
│           └── outputs.tf
├── kubernetes/
│   ├── gpu-operator/
│   │   ├── gpu-operator-values.yaml   # NVIDIA GPU Operator Helm values
│   │   └── resource-quota.yaml        # GPU resource quotas
│   └── model-serving/
│       ├── deployment.yaml            # Model serving deployment
│       ├── service.yaml               # Service exposure
│       ├── hpa.yaml                   # Horizontal Pod Autoscaler
│       └── argocd-app.yaml            # ArgoCD application manifest
├── .github/
│   └── workflows/
│       ├── ml-pipeline.yaml           # ML model CI/CD pipeline
│       └── terraform-plan.yaml        # Terraform plan/apply workflow
├── monitoring/
│   ├── dashboards/
│   │   └── gpu-cluster-dashboard.json # Grafana GPU dashboard
│   └── alerts/
│       └── gpu-alerts.yaml            # Prometheus alert rules
└── tests/
    ├── test_terraform_modules.py      # Terraform module validation tests
    ├── test_kubernetes_manifests.py   # K8s manifest validation tests
    ├── test_monitoring.py             # Monitoring configuration tests
    ├── test_gpu_operator.py           # GPU Operator config tests
    ├── test_cicd_pipeline.py          # CI/CD pipeline logic tests
    └── conftest.py                    # pytest fixtures and shared config
```

---

## Key Technologies

| Category | Tools |
|---|---|
| Cloud | AWS EKS, EC2 (g4dn/p3), VPC, IAM, ECR, S3 |
| Orchestration | Kubernetes, Helm, Kustomize, ArgoCD |
| IaC | Terraform, remote state (S3 + DynamoDB) |
| GPU | NVIDIA GPU Operator, DCGM Exporter |
| CI/CD | GitHub Actions, Trivy security scanning |
| Observability | Prometheus, Grafana, OpenTelemetry |
| Languages | Python, Go, Bash/Shell |

---

## Prerequisites

```bash
# Required tools
terraform >= 1.5
kubectl >= 1.28
helm >= 3.12
aws-cli >= 2.0
argocd-cli >= 2.8

# Python dependencies for tests
pip install pytest pytest-cov pyyaml jsonschema boto3 kubernetes
```

---

## Quick Start

### 1. Provision Infrastructure

```bash
cd terraform
terraform init
terraform plan -var="cluster_name=everai-ml-platform" -var="region=eu-west-2"
terraform apply -auto-approve
```

### 2. Install GPU Operator

```bash
helm repo add nvidia https://helm.ngc.nvidia.com/nvidia
helm repo update
helm install gpu-operator nvidia/gpu-operator \
  -n gpu-operator --create-namespace \
  -f kubernetes/gpu-operator/gpu-operator-values.yaml
```

### 3. Deploy ArgoCD GitOps

```bash
kubectl apply -n argocd -f kubernetes/model-serving/argocd-app.yaml
argocd app sync everai-model-serving
```

### 4. Run Tests

```bash
cd tests
pytest -v --cov=. --cov-report=term-missing
```

---

## GPU Monitoring

The Grafana dashboard tracks:
- GPU utilisation per node and pod
- GPU memory usage
- Inference request rate and p99 latency
- Model throughput (tokens/sec)
- Node-level resource pressure

Import `monitoring/dashboards/gpu-cluster-dashboard.json` into Grafana.

---

## CI/CD Pipeline

The GitHub Actions pipeline (`.github/workflows/ml-pipeline.yaml`) runs:

1. Build model container image with BuildKit caching
2. Trivy security scan (fail on CRITICAL)
3. Push to AWS ECR
4. Canary deploy to EKS (10% → 50% → 100%)
5. Prometheus error-rate gate (auto-rollback if p99 > 500ms)
6. Notify Slack on completion

---

## Contact

**Ram Gopal Reddy Basireddy**
Email: Rambasir142@gmail.com
LinkedIn: https://www.linkedin.com/in/ram-ba-29b110261/
GitHub: https://github.com/ramagopalb
