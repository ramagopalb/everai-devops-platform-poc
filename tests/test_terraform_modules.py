"""
Tests for Terraform modules: EKS GPU cluster and GPU node pool.
Validates configuration correctness, security posture, and EverAI requirements.
"""
import pytest
import re
import os


class TestTerraformMain:
    """Tests for root terraform/main.tf."""

    def test_required_terraform_version(self, terraform_main):
        assert 'required_version = ">= 1.5"' in terraform_main

    def test_aws_provider_present(self, terraform_main):
        assert '"hashicorp/aws"' in terraform_main

    def test_kubernetes_provider_present(self, terraform_main):
        assert '"hashicorp/kubernetes"' in terraform_main

    def test_helm_provider_present(self, terraform_main):
        assert '"hashicorp/helm"' in terraform_main

    def test_s3_backend_configured(self, terraform_main):
        assert 'backend "s3"' in terraform_main

    def test_s3_backend_encryption_enabled(self, terraform_main):
        assert 'encrypt        = true' in terraform_main

    def test_dynamodb_state_locking(self, terraform_main):
        assert 'dynamodb_table' in terraform_main

    def test_eks_gpu_cluster_module_referenced(self, terraform_main):
        assert 'module "eks_gpu_cluster"' in terraform_main

    def test_gpu_node_pool_module_referenced(self, terraform_main):
        assert 'module "gpu_node_pool"' in terraform_main

    def test_vpc_module_referenced(self, terraform_main):
        assert 'module "vpc"' in terraform_main

    def test_default_tags_configured(self, terraform_main):
        assert 'default_tags' in terraform_main

    def test_project_tag_present(self, terraform_main):
        assert 'Project' in terraform_main

    def test_managed_by_tag_present(self, terraform_main):
        assert 'ManagedBy' in terraform_main

    def test_ecr_repository_created(self, terraform_main):
        assert 'aws_ecr_repository' in terraform_main

    def test_ecr_scan_on_push(self, terraform_main):
        assert 'scan_on_push = true' in terraform_main

    def test_s3_model_artifacts_bucket(self, terraform_main):
        assert 'aws_s3_bucket' in terraform_main and 'model_artifacts' in terraform_main

    def test_s3_versioning_enabled(self, terraform_main):
        assert 'aws_s3_bucket_versioning' in terraform_main

    def test_s3_encryption_enabled(self, terraform_main):
        assert 'aws_s3_bucket_server_side_encryption_configuration' in terraform_main

    def test_nat_gateway_enabled(self, terraform_main):
        assert 'enable_nat_gateway   = true' in terraform_main

    def test_private_subnets_configured(self, terraform_main):
        assert 'private_subnets' in terraform_main

    def test_gpu_support_enabled(self, terraform_main):
        assert 'enable_gpu_support = true' in terraform_main


class TestTerraformVariables:
    """Tests for terraform/variables.tf."""

    def test_cluster_name_variable_exists(self, terraform_variables):
        assert 'variable "cluster_name"' in terraform_variables

    def test_region_variable_exists(self, terraform_variables):
        assert 'variable "region"' in terraform_variables

    def test_region_default_eu_west_2(self, terraform_variables):
        assert 'eu-west-2' in terraform_variables

    def test_environment_variable_has_validation(self, terraform_variables):
        assert 'validation' in terraform_variables

    def test_environment_validation_contains_production(self, terraform_variables):
        assert '"production"' in terraform_variables

    def test_gpu_instance_types_variable(self, terraform_variables):
        assert 'variable "gpu_instance_types"' in terraform_variables

    def test_gpu_instance_default_contains_g4dn(self, terraform_variables):
        assert 'g4dn' in terraform_variables

    def test_gpu_node_min_size_variable(self, terraform_variables):
        assert 'variable "gpu_node_min_size"' in terraform_variables

    def test_gpu_node_max_size_variable(self, terraform_variables):
        assert 'variable "gpu_node_max_size"' in terraform_variables

    def test_kubernetes_version_variable(self, terraform_variables):
        assert 'variable "kubernetes_version"' in terraform_variables

    def test_vpc_cidr_variable(self, terraform_variables):
        assert 'variable "vpc_cidr"' in terraform_variables


class TestEKSClusterModule:
    """Tests for eks-gpu-cluster module."""

    def test_eks_cluster_resource_present(self, eks_cluster_main):
        assert 'resource "aws_eks_cluster" "this"' in eks_cluster_main

    def test_endpoint_private_access_enabled(self, eks_cluster_main):
        assert 'endpoint_private_access = true' in eks_cluster_main

    def test_endpoint_public_access_disabled(self, eks_cluster_main):
        assert 'endpoint_public_access  = false' in eks_cluster_main

    def test_cluster_logging_enabled(self, eks_cluster_main):
        assert 'enabled_cluster_log_types' in eks_cluster_main

    def test_secrets_encryption_configured(self, eks_cluster_main):
        assert '"secrets"' in eks_cluster_main

    def test_kms_key_created(self, eks_cluster_main):
        assert 'aws_kms_key' in eks_cluster_main

    def test_kms_key_rotation_enabled(self, eks_cluster_main):
        assert 'enable_key_rotation     = true' in eks_cluster_main

    def test_cloudwatch_log_group_created(self, eks_cluster_main):
        assert 'aws_cloudwatch_log_group' in eks_cluster_main

    def test_iam_cluster_role_created(self, eks_cluster_main):
        assert 'aws_iam_role" "cluster"' in eks_cluster_main

    def test_iam_node_role_created(self, eks_cluster_main):
        assert 'aws_iam_role" "node"' in eks_cluster_main

    def test_irsa_oidc_provider(self, eks_cluster_main):
        assert 'aws_iam_openid_connect_provider' in eks_cluster_main

    def test_security_group_created(self, eks_cluster_main):
        assert 'aws_security_group' in eks_cluster_main

    def test_node_ecr_policy_attached(self, eks_cluster_main):
        assert 'AmazonEC2ContainerRegistryReadOnly' in eks_cluster_main

    def test_node_cni_policy_attached(self, eks_cluster_main):
        assert 'AmazonEKS_CNI_Policy' in eks_cluster_main


class TestGPUNodePoolModule:
    """Tests for gpu-node-pool module."""

    def test_eks_node_group_resource(self, gpu_node_pool_main):
        assert 'resource "aws_eks_node_group" "gpu"' in gpu_node_pool_main

    def test_gpu_ami_type_configured(self, gpu_node_pool_main):
        assert 'gpu_ami_type' in gpu_node_pool_main

    def test_scaling_config_present(self, gpu_node_pool_main):
        assert 'scaling_config' in gpu_node_pool_main

    def test_update_config_present(self, gpu_node_pool_main):
        assert 'update_config' in gpu_node_pool_main

    def test_taint_support_present(self, gpu_node_pool_main):
        assert 'dynamic "taint"' in gpu_node_pool_main

    def test_nvidia_gpu_label(self, gpu_node_pool_main):
        assert 'node.kubernetes.io/gpu-type' in gpu_node_pool_main

    def test_cluster_autoscaler_tags(self, gpu_node_pool_main):
        assert 'cluster-autoscaler' in gpu_node_pool_main.lower() or 'k8s.io/cluster-autoscaler' in gpu_node_pool_main

    def test_launch_template_created(self, gpu_node_pool_main):
        assert 'aws_launch_template' in gpu_node_pool_main

    def test_imds_tokens_required(self, gpu_node_pool_main):
        assert 'http_tokens' in gpu_node_pool_main and '"required"' in gpu_node_pool_main

    def test_ebs_encryption(self, gpu_node_pool_main):
        assert 'encrypted             = true' in gpu_node_pool_main

    def test_lifecycle_ignore_desired_size(self, gpu_node_pool_main):
        assert 'ignore_changes' in gpu_node_pool_main and 'desired_size' in gpu_node_pool_main

    def test_gpu_node_pool_variables_complete(self, gpu_node_pool_variables):
        required_vars = ['cluster_name', 'node_role_arn', 'subnet_ids',
                         'instance_types', 'min_size', 'max_size', 'desired_size']
        for var in required_vars:
            assert f'variable "{var}"' in gpu_node_pool_variables, f"Missing variable: {var}"
