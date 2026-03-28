"""
Shared pytest fixtures and configuration for EverAI DevOps Platform POC tests.
"""
import pytest
import json
import yaml
import os

# Path helpers
POC_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TERRAFORM_DIR = os.path.join(POC_ROOT, "terraform")
K8S_DIR = os.path.join(POC_ROOT, "kubernetes")
MONITORING_DIR = os.path.join(POC_ROOT, "monitoring")
GITHUB_WORKFLOWS_DIR = os.path.join(POC_ROOT, ".github", "workflows")


@pytest.fixture(scope="session")
def terraform_main():
    """Load terraform/main.tf content."""
    path = os.path.join(TERRAFORM_DIR, "main.tf")
    with open(path) as f:
        return f.read()


@pytest.fixture(scope="session")
def terraform_variables():
    """Load terraform/variables.tf content."""
    path = os.path.join(TERRAFORM_DIR, "variables.tf")
    with open(path) as f:
        return f.read()


@pytest.fixture(scope="session")
def terraform_outputs():
    """Load terraform/outputs.tf content."""
    path = os.path.join(TERRAFORM_DIR, "outputs.tf")
    with open(path) as f:
        return f.read()


@pytest.fixture(scope="session")
def eks_cluster_main():
    """Load eks-gpu-cluster module main.tf."""
    path = os.path.join(TERRAFORM_DIR, "modules", "eks-gpu-cluster", "main.tf")
    with open(path) as f:
        return f.read()


@pytest.fixture(scope="session")
def gpu_node_pool_main():
    """Load gpu-node-pool module main.tf."""
    path = os.path.join(TERRAFORM_DIR, "modules", "gpu-node-pool", "main.tf")
    with open(path) as f:
        return f.read()


@pytest.fixture(scope="session")
def gpu_node_pool_variables():
    """Load gpu-node-pool variables.tf."""
    path = os.path.join(TERRAFORM_DIR, "modules", "gpu-node-pool", "variables.tf")
    with open(path) as f:
        return f.read()


@pytest.fixture(scope="session")
def gpu_operator_values():
    """Load GPU operator Helm values."""
    path = os.path.join(K8S_DIR, "gpu-operator", "gpu-operator-values.yaml")
    with open(path) as f:
        return yaml.safe_load(f)


@pytest.fixture(scope="session")
def resource_quota_manifests():
    """Load all K8s manifests from resource-quota.yaml."""
    path = os.path.join(K8S_DIR, "gpu-operator", "resource-quota.yaml")
    with open(path) as f:
        return list(yaml.safe_load_all(f))


@pytest.fixture(scope="session")
def deployment_manifest():
    """Load model-serving deployment.yaml."""
    path = os.path.join(K8S_DIR, "model-serving", "deployment.yaml")
    with open(path) as f:
        docs = list(yaml.safe_load_all(f))
    return [d for d in docs if d and d.get("kind") == "Deployment"][0]


@pytest.fixture(scope="session")
def configmap_manifest():
    """Load model-serving ConfigMap."""
    path = os.path.join(K8S_DIR, "model-serving", "deployment.yaml")
    with open(path) as f:
        docs = list(yaml.safe_load_all(f))
    return [d for d in docs if d and d.get("kind") == "ConfigMap"][0]


@pytest.fixture(scope="session")
def service_manifest():
    """Load model-serving service.yaml."""
    path = os.path.join(K8S_DIR, "model-serving", "service.yaml")
    with open(path) as f:
        docs = list(yaml.safe_load_all(f))
    return [d for d in docs if d and d.get("kind") == "Service"][0]


@pytest.fixture(scope="session")
def service_monitor_manifest():
    """Load ServiceMonitor manifest."""
    path = os.path.join(K8S_DIR, "model-serving", "service.yaml")
    with open(path) as f:
        docs = list(yaml.safe_load_all(f))
    return [d for d in docs if d and d.get("kind") == "ServiceMonitor"][0]


@pytest.fixture(scope="session")
def hpa_manifest():
    """Load HPA manifest."""
    path = os.path.join(K8S_DIR, "model-serving", "hpa.yaml")
    with open(path) as f:
        docs = list(yaml.safe_load_all(f))
    return [d for d in docs if d and d.get("kind") == "HorizontalPodAutoscaler"][0]


@pytest.fixture(scope="session")
def argocd_app_manifest():
    """Load ArgoCD application manifest."""
    path = os.path.join(K8S_DIR, "model-serving", "argocd-app.yaml")
    with open(path) as f:
        docs = list(yaml.safe_load_all(f))
    return [d for d in docs if d and d.get("kind") == "Application"][0]


@pytest.fixture(scope="session")
def gpu_alerts():
    """Load GPU alert rules."""
    path = os.path.join(MONITORING_DIR, "alerts", "gpu-alerts.yaml")
    with open(path) as f:
        return yaml.safe_load(f)


@pytest.fixture(scope="session")
def grafana_dashboard():
    """Load Grafana dashboard JSON."""
    path = os.path.join(MONITORING_DIR, "dashboards", "gpu-cluster-dashboard.json")
    with open(path) as f:
        return json.load(f)


@pytest.fixture(scope="session")
def ml_pipeline_workflow():
    """Load ML pipeline GitHub Actions workflow."""
    path = os.path.join(GITHUB_WORKFLOWS_DIR, "ml-pipeline.yaml")
    with open(path) as f:
        return yaml.safe_load(f)


@pytest.fixture(scope="session")
def terraform_workflow():
    """Load Terraform GitHub Actions workflow."""
    path = os.path.join(GITHUB_WORKFLOWS_DIR, "terraform-plan.yaml")
    with open(path) as f:
        return yaml.safe_load(f)
