"""
Tests for Kubernetes manifests: GPU Operator, model serving deployment, service, HPA, ArgoCD.
Validates security, resource limits, and EverAI ML platform requirements.
"""
import pytest
import yaml


class TestGPUOperatorConfig:
    """Tests for GPU Operator Helm values."""

    def test_operator_runtime_containerd(self, gpu_operator_values):
        assert gpu_operator_values["operator"]["defaultRuntime"] == "containerd"

    def test_driver_enabled(self, gpu_operator_values):
        assert gpu_operator_values["driver"]["enabled"] is True

    def test_toolkit_enabled(self, gpu_operator_values):
        assert gpu_operator_values["toolkit"]["enabled"] is True

    def test_device_plugin_enabled(self, gpu_operator_values):
        assert gpu_operator_values["devicePlugin"]["enabled"] is True

    def test_dcgm_exporter_enabled(self, gpu_operator_values):
        assert gpu_operator_values["dcgmExporter"]["enabled"] is True

    def test_dcgm_service_monitor_enabled(self, gpu_operator_values):
        assert gpu_operator_values["dcgmExporter"]["serviceMonitor"]["enabled"] is True

    def test_nfd_enabled(self, gpu_operator_values):
        assert gpu_operator_values["nfd"]["enabled"] is True

    def test_mig_manager_enabled(self, gpu_operator_values):
        assert gpu_operator_values["migManager"]["enabled"] is True

    def test_time_slicing_configured(self, gpu_operator_values):
        config_data = gpu_operator_values["devicePlugin"]["config"]["data"]
        assert "any" in config_data
        assert "timeSlicing" in config_data["any"]

    def test_dcgm_scrape_interval(self, gpu_operator_values):
        interval = gpu_operator_values["dcgmExporter"]["serviceMonitor"]["interval"]
        assert interval == "15s"


class TestResourceQuotaManifests:
    """Tests for GPU resource quota and namespace manifests."""

    def test_namespace_ml_inference_present(self, resource_quota_manifests):
        namespaces = [d for d in resource_quota_manifests if d and d.get("kind") == "Namespace"]
        assert len(namespaces) > 0

    def test_namespace_name_correct(self, resource_quota_manifests):
        ns = next(d for d in resource_quota_manifests if d and d.get("kind") == "Namespace")
        assert ns["metadata"]["name"] == "ml-inference"

    def test_resource_quota_present(self, resource_quota_manifests):
        quotas = [d for d in resource_quota_manifests if d and d.get("kind") == "ResourceQuota"]
        assert len(quotas) > 0

    def test_gpu_quota_set(self, resource_quota_manifests):
        quota = next(d for d in resource_quota_manifests if d and d.get("kind") == "ResourceQuota")
        assert "requests.nvidia.com/gpu" in quota["spec"]["hard"]
        assert "limits.nvidia.com/gpu" in quota["spec"]["hard"]

    def test_limit_range_present(self, resource_quota_manifests):
        limits = [d for d in resource_quota_manifests if d and d.get("kind") == "LimitRange"]
        assert len(limits) > 0

    def test_priority_class_high_present(self, resource_quota_manifests):
        pcs = [d for d in resource_quota_manifests if d and d.get("kind") == "PriorityClass"]
        high_pc = [p for p in pcs if "high" in p["metadata"]["name"]]
        assert len(high_pc) > 0

    def test_priority_class_batch_low_present(self, resource_quota_manifests):
        pcs = [d for d in resource_quota_manifests if d and d.get("kind") == "PriorityClass"]
        low_pc = [p for p in pcs if "low" in p["metadata"]["name"]]
        assert len(low_pc) > 0

    def test_namespace_has_argocd_label(self, resource_quota_manifests):
        ns = next(d for d in resource_quota_manifests if d and d.get("kind") == "Namespace")
        assert "app.kubernetes.io/managed-by" in ns["metadata"]["labels"]


class TestDeploymentManifest:
    """Tests for model serving Deployment."""

    def test_deployment_kind(self, deployment_manifest):
        assert deployment_manifest["kind"] == "Deployment"

    def test_deployment_namespace(self, deployment_manifest):
        assert deployment_manifest["metadata"]["namespace"] == "ml-inference"

    def test_deployment_replicas_min_2(self, deployment_manifest):
        assert deployment_manifest["spec"]["replicas"] >= 2

    def test_rolling_update_strategy(self, deployment_manifest):
        strategy = deployment_manifest["spec"]["strategy"]
        assert strategy["type"] == "RollingUpdate"

    def test_max_unavailable_zero(self, deployment_manifest):
        ru = deployment_manifest["spec"]["strategy"]["rollingUpdate"]
        assert ru["maxUnavailable"] == 0

    def test_gpu_node_selector(self, deployment_manifest):
        node_sel = deployment_manifest["spec"]["template"]["spec"]["nodeSelector"]
        assert "node.kubernetes.io/gpu" in node_sel

    def test_gpu_toleration_present(self, deployment_manifest):
        tolerations = deployment_manifest["spec"]["template"]["spec"]["tolerations"]
        gpu_tolerations = [t for t in tolerations if "nvidia.com/gpu" in t.get("key", "")]
        assert len(gpu_tolerations) > 0

    def test_gpu_resource_request(self, deployment_manifest):
        container = deployment_manifest["spec"]["template"]["spec"]["containers"][0]
        assert "nvidia.com/gpu" in container["resources"]["requests"]

    def test_gpu_resource_limit(self, deployment_manifest):
        container = deployment_manifest["spec"]["template"]["spec"]["containers"][0]
        assert "nvidia.com/gpu" in container["resources"]["limits"]

    def test_liveness_probe_configured(self, deployment_manifest):
        container = deployment_manifest["spec"]["template"]["spec"]["containers"][0]
        assert "livenessProbe" in container

    def test_readiness_probe_configured(self, deployment_manifest):
        container = deployment_manifest["spec"]["template"]["spec"]["containers"][0]
        assert "readinessProbe" in container

    def test_prometheus_scrape_annotation(self, deployment_manifest):
        annotations = deployment_manifest["spec"]["template"]["metadata"]["annotations"]
        assert annotations.get("prometheus.io/scrape") == "true"

    def test_prometheus_port_annotation(self, deployment_manifest):
        annotations = deployment_manifest["spec"]["template"]["metadata"]["annotations"]
        assert "prometheus.io/port" in annotations

    def test_otel_endpoint_env(self, deployment_manifest):
        container = deployment_manifest["spec"]["template"]["spec"]["containers"][0]
        env_names = [e["name"] for e in container.get("env", [])]
        assert "OTEL_EXPORTER_OTLP_ENDPOINT" in env_names

    def test_non_root_security_context(self, deployment_manifest):
        container = deployment_manifest["spec"]["template"]["spec"]["containers"][0]
        sc = container.get("securityContext", {})
        assert sc.get("runAsNonRoot") is True

    def test_no_privilege_escalation(self, deployment_manifest):
        container = deployment_manifest["spec"]["template"]["spec"]["containers"][0]
        sc = container.get("securityContext", {})
        assert sc.get("allowPrivilegeEscalation") is False

    def test_pod_anti_affinity_configured(self, deployment_manifest):
        affinity = deployment_manifest["spec"]["template"]["spec"].get("affinity", {})
        assert "podAntiAffinity" in affinity

    def test_termination_grace_period(self, deployment_manifest):
        spec = deployment_manifest["spec"]["template"]["spec"]
        assert spec.get("terminationGracePeriodSeconds", 0) > 0

    def test_priority_class_set(self, deployment_manifest):
        spec = deployment_manifest["spec"]["template"]["spec"]
        assert "priorityClassName" in spec

    def test_init_container_model_downloader(self, deployment_manifest):
        init_containers = deployment_manifest["spec"]["template"]["spec"].get("initContainers", [])
        assert len(init_containers) > 0

    def test_managed_by_argocd_label(self, deployment_manifest):
        labels = deployment_manifest["metadata"].get("labels", {})
        assert "app.kubernetes.io/managed-by" in labels


class TestServiceManifest:
    """Tests for model serving Service."""

    def test_service_kind(self, service_manifest):
        assert service_manifest["kind"] == "Service"

    def test_service_namespace(self, service_manifest):
        assert service_manifest["metadata"]["namespace"] == "ml-inference"

    def test_http_port_configured(self, service_manifest):
        ports = service_manifest["spec"]["ports"]
        http_port = [p for p in ports if p["name"] == "http"]
        assert len(http_port) > 0

    def test_metrics_port_configured(self, service_manifest):
        ports = service_manifest["spec"]["ports"]
        metrics_port = [p for p in ports if p["name"] == "metrics"]
        assert len(metrics_port) > 0

    def test_grpc_port_configured(self, service_manifest):
        ports = service_manifest["spec"]["ports"]
        grpc_port = [p for p in ports if p["name"] == "grpc"]
        assert len(grpc_port) > 0

    def test_service_monitor_kind(self, service_monitor_manifest):
        assert service_monitor_manifest["kind"] == "ServiceMonitor"

    def test_service_monitor_has_interval(self, service_monitor_manifest):
        endpoints = service_monitor_manifest["spec"]["endpoints"]
        assert all("interval" in ep for ep in endpoints)


class TestHPAManifest:
    """Tests for Horizontal Pod Autoscaler."""

    def test_hpa_kind(self, hpa_manifest):
        assert hpa_manifest["kind"] == "HorizontalPodAutoscaler"

    def test_hpa_namespace(self, hpa_manifest):
        assert hpa_manifest["metadata"]["namespace"] == "ml-inference"

    def test_min_replicas_at_least_2(self, hpa_manifest):
        assert hpa_manifest["spec"]["minReplicas"] >= 2

    def test_max_replicas_configured(self, hpa_manifest):
        assert hpa_manifest["spec"]["maxReplicas"] > 0

    def test_cpu_metric_present(self, hpa_manifest):
        metrics = hpa_manifest["spec"]["metrics"]
        resource_metrics = [m for m in metrics if m.get("type") == "Resource"]
        cpu_metrics = [m for m in resource_metrics if m["resource"]["name"] == "cpu"]
        assert len(cpu_metrics) > 0

    def test_scale_down_stabilization(self, hpa_manifest):
        behavior = hpa_manifest["spec"].get("behavior", {})
        scale_down = behavior.get("scaleDown", {})
        assert scale_down.get("stabilizationWindowSeconds", 0) > 0


class TestArgocdAppManifest:
    """Tests for ArgoCD Application manifest."""

    def test_argocd_app_kind(self, argocd_app_manifest):
        assert argocd_app_manifest["kind"] == "Application"

    def test_argocd_namespace(self, argocd_app_manifest):
        assert argocd_app_manifest["metadata"]["namespace"] == "argocd"

    def test_automated_sync_enabled(self, argocd_app_manifest):
        automated = argocd_app_manifest["spec"]["syncPolicy"].get("automated", {})
        assert automated.get("prune") is True or automated.get("selfHeal") is True

    def test_self_heal_enabled(self, argocd_app_manifest):
        automated = argocd_app_manifest["spec"]["syncPolicy"].get("automated", {})
        assert automated.get("selfHeal") is True

    def test_finalizer_present(self, argocd_app_manifest):
        finalizers = argocd_app_manifest["metadata"].get("finalizers", [])
        assert len(finalizers) > 0

    def test_repo_url_correct(self, argocd_app_manifest):
        repo_url = argocd_app_manifest["spec"]["source"]["repoURL"]
        assert "ramagopalb/everai-devops-platform-poc" in repo_url

    def test_retry_configured(self, argocd_app_manifest):
        retry = argocd_app_manifest["spec"]["syncPolicy"].get("retry", {})
        assert retry.get("limit", 0) > 0
