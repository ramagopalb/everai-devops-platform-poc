"""
Tests for GitHub Actions CI/CD pipeline workflow configuration.
Validates ML model pipeline and Terraform plan/apply workflows.
"""
import pytest


class TestMLPipelineWorkflow:
    """Tests for .github/workflows/ml-pipeline.yaml."""

    def test_workflow_has_name(self, ml_pipeline_workflow):
        assert "name" in ml_pipeline_workflow

    def test_workflow_triggers_on_push_main(self, ml_pipeline_workflow):
        on_config = ml_pipeline_workflow.get("on", {})
        assert "push" in on_config
        branches = on_config["push"].get("branches", [])
        assert "main" in branches

    def test_workflow_triggers_on_pr(self, ml_pipeline_workflow):
        on_config = ml_pipeline_workflow.get("on", {})
        assert "pull_request" in on_config

    def test_workflow_manual_dispatch(self, ml_pipeline_workflow):
        on_config = ml_pipeline_workflow.get("on", {})
        assert "workflow_dispatch" in on_config

    def test_build_job_present(self, ml_pipeline_workflow):
        jobs = ml_pipeline_workflow.get("jobs", {})
        assert "build" in jobs

    def test_security_scan_job_present(self, ml_pipeline_workflow):
        jobs = ml_pipeline_workflow.get("jobs", {})
        assert "security-scan" in jobs

    def test_canary_deploy_job_present(self, ml_pipeline_workflow):
        jobs = ml_pipeline_workflow.get("jobs", {})
        assert "canary-deploy" in jobs

    def test_full_rollout_job_present(self, ml_pipeline_workflow):
        jobs = ml_pipeline_workflow.get("jobs", {})
        assert "full-rollout" in jobs

    def test_rollback_job_present(self, ml_pipeline_workflow):
        jobs = ml_pipeline_workflow.get("jobs", {})
        assert "rollback" in jobs

    def test_security_scan_needs_build(self, ml_pipeline_workflow):
        scan_job = ml_pipeline_workflow["jobs"]["security-scan"]
        needs = scan_job.get("needs", [])
        assert "build" in needs

    def test_canary_deploy_needs_security_scan(self, ml_pipeline_workflow):
        canary_job = ml_pipeline_workflow["jobs"]["canary-deploy"]
        needs = canary_job.get("needs", [])
        assert "security-scan" in needs

    def test_full_rollout_needs_canary(self, ml_pipeline_workflow):
        full_job = ml_pipeline_workflow["jobs"]["full-rollout"]
        needs = full_job.get("needs", [])
        assert "canary-deploy" in needs

    def test_build_uses_buildkit(self, ml_pipeline_workflow):
        build_job = ml_pipeline_workflow["jobs"]["build"]
        steps = build_job.get("steps", [])
        step_names = [s.get("name", "") for s in steps]
        buildkit_steps = [n for n in step_names if "build" in n.lower() and ("buildx" in n.lower() or "BuildKit" in n)]
        assert len(buildkit_steps) > 0 or any("docker/build-push-action" in str(s.get("uses", "")) for s in steps)

    def test_trivy_scan_in_security_job(self, ml_pipeline_workflow):
        scan_job = ml_pipeline_workflow["jobs"]["security-scan"]
        steps = scan_job.get("steps", [])
        trivy_steps = [s for s in steps if "trivy" in str(s.get("uses", "")).lower() or
                       "trivy" in str(s.get("name", "")).lower()]
        assert len(trivy_steps) > 0

    def test_ecr_login_in_build_job(self, ml_pipeline_workflow):
        build_job = ml_pipeline_workflow["jobs"]["build"]
        steps = build_job.get("steps", [])
        ecr_steps = [s for s in steps if "amazon-ecr-login" in str(s.get("uses", ""))]
        assert len(ecr_steps) > 0

    def test_rollback_on_failure_condition(self, ml_pipeline_workflow):
        rollback_job = ml_pipeline_workflow["jobs"]["rollback"]
        condition = rollback_job.get("if", "")
        assert "failure" in condition

    def test_aws_env_variables_defined(self, ml_pipeline_workflow):
        env = ml_pipeline_workflow.get("env", {})
        assert "AWS_REGION" in env

    def test_eu_region_configured(self, ml_pipeline_workflow):
        env = ml_pipeline_workflow.get("env", {})
        region = env.get("AWS_REGION", "")
        assert "eu-" in region

    def test_production_environment_protection(self, ml_pipeline_workflow):
        full_rollout = ml_pipeline_workflow["jobs"]["full-rollout"]
        environment = full_rollout.get("environment")
        assert environment is not None

    def test_slack_notification_on_success(self, ml_pipeline_workflow):
        full_rollout = ml_pipeline_workflow["jobs"]["full-rollout"]
        steps = full_rollout.get("steps", [])
        slack_steps = [s for s in steps if "slack" in str(s.get("uses", "")).lower() or
                       "slack" in str(s.get("name", "")).lower()]
        assert len(slack_steps) > 0

    def test_slo_gate_in_canary_deploy(self, ml_pipeline_workflow):
        canary_job = ml_pipeline_workflow["jobs"]["canary-deploy"]
        steps = canary_job.get("steps", [])
        slo_steps = [s for s in steps if "slo" in str(s.get("name", "")).lower() or
                     "slo" in str(s.get("id", "")).lower()]
        assert len(slo_steps) > 0


class TestTerraformWorkflow:
    """Tests for .github/workflows/terraform-plan.yaml."""

    def test_workflow_has_name(self, terraform_workflow):
        assert "name" in terraform_workflow

    def test_triggers_on_terraform_path(self, terraform_workflow):
        on_config = terraform_workflow.get("on", {})
        push_config = on_config.get("push", {})
        paths = push_config.get("paths", [])
        assert any("terraform" in p for p in paths)

    def test_terraform_plan_job_present(self, terraform_workflow):
        jobs = terraform_workflow.get("jobs", {})
        assert "terraform-plan" in jobs

    def test_terraform_apply_job_present(self, terraform_workflow):
        jobs = terraform_workflow.get("jobs", {})
        assert "terraform-apply" in jobs

    def test_plan_has_terraform_init_step(self, terraform_workflow):
        plan_job = terraform_workflow["jobs"]["terraform-plan"]
        steps = plan_job.get("steps", [])
        init_steps = [s for s in steps if "init" in str(s.get("name", "")).lower() or
                      "terraform init" in str(s.get("run", "")).lower()]
        assert len(init_steps) > 0

    def test_plan_has_validate_step(self, terraform_workflow):
        plan_job = terraform_workflow["jobs"]["terraform-plan"]
        steps = plan_job.get("steps", [])
        validate_steps = [s for s in steps if "validate" in str(s.get("name", "")).lower() or
                          "terraform validate" in str(s.get("run", "")).lower()]
        assert len(validate_steps) > 0

    def test_plan_has_format_check(self, terraform_workflow):
        plan_job = terraform_workflow["jobs"]["terraform-plan"]
        steps = plan_job.get("steps", [])
        fmt_steps = [s for s in steps if "format" in str(s.get("name", "")).lower() or
                     "terraform fmt" in str(s.get("run", "")).lower()]
        assert len(fmt_steps) > 0

    def test_apply_only_on_main(self, terraform_workflow):
        apply_job = terraform_workflow["jobs"]["terraform-apply"]
        condition = apply_job.get("if", "")
        assert "main" in condition

    def test_apply_needs_plan(self, terraform_workflow):
        apply_job = terraform_workflow["jobs"]["terraform-apply"]
        needs = apply_job.get("needs", [])
        assert "terraform-plan" in needs

    def test_apply_has_production_environment(self, terraform_workflow):
        apply_job = terraform_workflow["jobs"]["terraform-apply"]
        environment = apply_job.get("environment")
        assert environment is not None

    def test_terraform_version_pinned(self, terraform_workflow):
        env = terraform_workflow.get("env", {})
        assert "TF_VERSION" in env


class TestGPUOperatorTests:
    """Tests specifically for GPU Operator configuration correctness."""

    def test_driver_version_set(self, gpu_operator_values):
        driver = gpu_operator_values.get("driver", {})
        assert "version" in driver
        assert len(driver["version"]) > 0

    def test_toolkit_version_set(self, gpu_operator_values):
        toolkit = gpu_operator_values.get("toolkit", {})
        assert "version" in toolkit

    def test_device_plugin_version_set(self, gpu_operator_values):
        dp = gpu_operator_values.get("devicePlugin", {})
        assert "version" in dp

    def test_dcgm_exporter_version_set(self, gpu_operator_values):
        dcgm = gpu_operator_values.get("dcgmExporter", {})
        assert "version" in dcgm

    def test_node_status_exporter_enabled(self, gpu_operator_values):
        nse = gpu_operator_values.get("nodeStatusExporter", {})
        assert nse.get("enabled") is True

    def test_gfd_enabled(self, gpu_operator_values):
        gfd = gpu_operator_values.get("gfd", {})
        assert gfd.get("enabled") is True
