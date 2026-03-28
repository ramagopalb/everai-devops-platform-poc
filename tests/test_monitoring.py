"""
Tests for monitoring configuration: Prometheus alerts and Grafana dashboards.
"""
import pytest
import json


class TestGPUAlerts:
    """Tests for Prometheus GPU alert rules."""

    def test_alert_rule_kind(self, gpu_alerts):
        assert gpu_alerts["kind"] == "PrometheusRule"

    def test_alert_rule_namespace(self, gpu_alerts):
        assert gpu_alerts["metadata"]["namespace"] == "monitoring"

    def test_prometheus_label_present(self, gpu_alerts):
        labels = gpu_alerts["metadata"]["labels"]
        assert "release" in labels

    def test_gpu_utilisation_group_present(self, gpu_alerts):
        groups = gpu_alerts["spec"]["groups"]
        group_names = [g["name"] for g in groups]
        assert "gpu-utilisation" in group_names

    def test_inference_slo_group_present(self, gpu_alerts):
        groups = gpu_alerts["spec"]["groups"]
        group_names = [g["name"] for g in groups]
        assert "inference-slo" in group_names

    def test_gpu_high_utilisation_alert(self, gpu_alerts):
        all_rules = []
        for group in gpu_alerts["spec"]["groups"]:
            all_rules.extend(group.get("rules", []))
        alert_names = [r.get("alert") for r in all_rules]
        assert "GPUHighUtilisation" in alert_names

    def test_gpu_memory_high_alert(self, gpu_alerts):
        all_rules = []
        for group in gpu_alerts["spec"]["groups"]:
            all_rules.extend(group.get("rules", []))
        alert_names = [r.get("alert") for r in all_rules]
        assert "GPUMemoryHigh" in alert_names

    def test_gpu_memory_critical_alert(self, gpu_alerts):
        all_rules = []
        for group in gpu_alerts["spec"]["groups"]:
            all_rules.extend(group.get("rules", []))
        alert_names = [r.get("alert") for r in all_rules]
        assert "GPUMemoryCritical" in alert_names

    def test_inference_latency_alert(self, gpu_alerts):
        all_rules = []
        for group in gpu_alerts["spec"]["groups"]:
            all_rules.extend(group.get("rules", []))
        alert_names = [r.get("alert") for r in all_rules]
        assert "InferenceLatencyHigh" in alert_names

    def test_inference_error_rate_alert(self, gpu_alerts):
        all_rules = []
        for group in gpu_alerts["spec"]["groups"]:
            all_rules.extend(group.get("rules", []))
        alert_names = [r.get("alert") for r in all_rules]
        assert "InferenceErrorRateHigh" in alert_names

    def test_gpu_node_not_ready_alert(self, gpu_alerts):
        all_rules = []
        for group in gpu_alerts["spec"]["groups"]:
            all_rules.extend(group.get("rules", []))
        alert_names = [r.get("alert") for r in all_rules]
        assert "GPUNodeNotReady" in alert_names

    def test_alerts_have_severity_labels(self, gpu_alerts):
        for group in gpu_alerts["spec"]["groups"]:
            for rule in group.get("rules", []):
                if "alert" in rule:
                    assert "severity" in rule.get("labels", {}), \
                        f"Alert {rule['alert']} missing severity label"

    def test_alerts_have_summary_annotations(self, gpu_alerts):
        for group in gpu_alerts["spec"]["groups"]:
            for rule in group.get("rules", []):
                if "alert" in rule:
                    assert "summary" in rule.get("annotations", {}), \
                        f"Alert {rule['alert']} missing summary annotation"

    def test_alerts_have_description_annotations(self, gpu_alerts):
        for group in gpu_alerts["spec"]["groups"]:
            for rule in group.get("rules", []):
                if "alert" in rule:
                    assert "description" in rule.get("annotations", {}), \
                        f"Alert {rule['alert']} missing description annotation"

    def test_gpu_temperature_alert_present(self, gpu_alerts):
        all_rules = []
        for group in gpu_alerts["spec"]["groups"]:
            all_rules.extend(group.get("rules", []))
        alert_names = [r.get("alert") for r in all_rules]
        assert "GPUTemperatureHigh" in alert_names

    def test_total_alert_count_sufficient(self, gpu_alerts):
        all_rules = []
        for group in gpu_alerts["spec"]["groups"]:
            all_rules.extend(rule for rule in group.get("rules", []) if "alert" in rule)
        assert len(all_rules) >= 6, f"Expected at least 6 alerts, got {len(all_rules)}"

    def test_inference_latency_slo_threshold_500ms(self, gpu_alerts):
        all_rules = []
        for group in gpu_alerts["spec"]["groups"]:
            all_rules.extend(group.get("rules", []))
        latency_alert = next((r for r in all_rules if r.get("alert") == "InferenceLatencyHigh"), None)
        assert latency_alert is not None
        assert "0.5" in latency_alert.get("expr", "")

    def test_error_rate_slo_threshold_1pct(self, gpu_alerts):
        all_rules = []
        for group in gpu_alerts["spec"]["groups"]:
            all_rules.extend(group.get("rules", []))
        error_alert = next((r for r in all_rules if r.get("alert") == "InferenceErrorRateHigh"), None)
        assert error_alert is not None
        assert "0.01" in error_alert.get("expr", "")


class TestGrafanaDashboard:
    """Tests for Grafana GPU dashboard JSON."""

    def test_dashboard_has_title(self, grafana_dashboard):
        assert "title" in grafana_dashboard
        assert len(grafana_dashboard["title"]) > 0

    def test_dashboard_has_uid(self, grafana_dashboard):
        assert "uid" in grafana_dashboard

    def test_dashboard_has_panels(self, grafana_dashboard):
        assert "panels" in grafana_dashboard
        assert len(grafana_dashboard["panels"]) > 0

    def test_dashboard_has_tags(self, grafana_dashboard):
        tags = grafana_dashboard.get("tags", [])
        assert "gpu" in tags

    def test_dashboard_refresh_configured(self, grafana_dashboard):
        assert "refresh" in grafana_dashboard

    def test_gpu_utilisation_panel_present(self, grafana_dashboard):
        titles = [p.get("title", "") for p in grafana_dashboard["panels"]]
        gpu_panels = [t for t in titles if "GPU" in t or "gpu" in t.lower()]
        assert len(gpu_panels) > 0

    def test_inference_latency_panel_present(self, grafana_dashboard):
        titles = [p.get("title", "") for p in grafana_dashboard["panels"]]
        latency_panels = [t for t in titles if "Latency" in t or "latency" in t.lower()]
        assert len(latency_panels) > 0

    def test_dashboard_templates_present(self, grafana_dashboard):
        templating = grafana_dashboard.get("templating", {})
        assert len(templating.get("list", [])) > 0

    def test_dashboard_annotations_present(self, grafana_dashboard):
        annotations = grafana_dashboard.get("annotations", {})
        assert len(annotations.get("list", [])) > 0

    def test_deployment_annotation_present(self, grafana_dashboard):
        annotations = grafana_dashboard.get("annotations", {}).get("list", [])
        deployment_annotations = [a for a in annotations if "Deployment" in a.get("name", "")]
        assert len(deployment_annotations) > 0

    def test_dashboard_schema_version_present(self, grafana_dashboard):
        assert "schemaVersion" in grafana_dashboard

    def test_prometheus_datasource_used(self, grafana_dashboard):
        datasources = set()
        for panel in grafana_dashboard["panels"]:
            ds = panel.get("datasource")
            if ds:
                datasources.add(ds)
        assert "Prometheus" in datasources or any("prometheus" in str(ds).lower() for ds in datasources)
