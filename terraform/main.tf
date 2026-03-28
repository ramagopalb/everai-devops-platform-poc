terraform {
  required_version = ">= 1.5"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.23"
    }
    helm = {
      source  = "hashicorp/helm"
      version = "~> 2.11"
    }
  }

  backend "s3" {
    bucket         = "everai-terraform-state"
    key            = "ml-platform/terraform.tfstate"
    region         = "eu-west-2"
    dynamodb_table = "everai-terraform-locks"
    encrypt        = true
  }
}

provider "aws" {
  region = var.region

  default_tags {
    tags = {
      Project     = "everai-ml-platform"
      ManagedBy   = "terraform"
      Environment = var.environment
      Owner       = "devops-team"
    }
  }
}

# VPC for the EKS cluster
module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "~> 5.0"

  name = "${var.cluster_name}-vpc"
  cidr = var.vpc_cidr

  azs             = ["${var.region}a", "${var.region}b", "${var.region}c"]
  private_subnets = var.private_subnet_cidrs
  public_subnets  = var.public_subnet_cidrs

  enable_nat_gateway   = true
  single_nat_gateway   = var.environment == "production" ? false : true
  enable_dns_hostnames = true
  enable_dns_support   = true

  private_subnet_tags = {
    "kubernetes.io/cluster/${var.cluster_name}" = "owned"
    "kubernetes.io/role/internal-elb"           = "1"
  }

  public_subnet_tags = {
    "kubernetes.io/cluster/${var.cluster_name}" = "shared"
    "kubernetes.io/role/elb"                    = "1"
  }
}

# EKS GPU Cluster
module "eks_gpu_cluster" {
  source = "./modules/eks-gpu-cluster"

  cluster_name       = var.cluster_name
  cluster_version    = var.kubernetes_version
  vpc_id             = module.vpc.vpc_id
  subnet_ids         = module.vpc.private_subnets
  environment        = var.environment
  region             = var.region
  enable_irsa        = true
  enable_gpu_support = true
}

# GPU Node Pool
module "gpu_node_pool" {
  source = "./modules/gpu-node-pool"

  cluster_name   = module.eks_gpu_cluster.cluster_name
  node_role_arn  = module.eks_gpu_cluster.node_role_arn
  subnet_ids     = module.vpc.private_subnets
  instance_types = var.gpu_instance_types
  min_size       = var.gpu_node_min_size
  max_size       = var.gpu_node_max_size
  desired_size   = var.gpu_node_desired_size
  gpu_ami_type   = "AL2_x86_64_GPU"

  labels = {
    "node.kubernetes.io/gpu" = "true"
    "workload-type"          = "ml-inference"
  }

  taints = [
    {
      key    = "nvidia.com/gpu"
      value  = "true"
      effect = "NO_SCHEDULE"
    }
  ]
}

# ECR repository for model container images
resource "aws_ecr_repository" "model_serving" {
  name                 = "${var.cluster_name}/model-serving"
  image_tag_mutability = "MUTABLE"

  image_scanning_configuration {
    scan_on_push = true
  }

  encryption_configuration {
    encryption_type = "AES256"
  }
}

# S3 bucket for model artifacts
resource "aws_s3_bucket" "model_artifacts" {
  bucket = "${var.cluster_name}-model-artifacts"

  lifecycle {
    prevent_destroy = true
  }
}

resource "aws_s3_bucket_versioning" "model_artifacts" {
  bucket = aws_s3_bucket.model_artifacts.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "model_artifacts" {
  bucket = aws_s3_bucket.model_artifacts.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}
