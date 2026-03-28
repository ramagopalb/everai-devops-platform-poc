output "cluster_name" {
  description = "Name of the EKS cluster"
  value       = module.eks_gpu_cluster.cluster_name
}

output "cluster_endpoint" {
  description = "EKS cluster API server endpoint"
  value       = module.eks_gpu_cluster.cluster_endpoint
  sensitive   = true
}

output "cluster_oidc_issuer_url" {
  description = "OIDC issuer URL for IRSA"
  value       = module.eks_gpu_cluster.oidc_issuer_url
}

output "ecr_repository_url" {
  description = "URL of the ECR repository for model container images"
  value       = aws_ecr_repository.model_serving.repository_url
}

output "model_artifacts_bucket" {
  description = "S3 bucket name for model artifacts"
  value       = aws_s3_bucket.model_artifacts.bucket
}

output "vpc_id" {
  description = "VPC ID"
  value       = module.vpc.vpc_id
}

output "private_subnet_ids" {
  description = "Private subnet IDs"
  value       = module.vpc.private_subnets
}

output "gpu_node_group_name" {
  description = "Name of the GPU node group"
  value       = module.gpu_node_pool.node_group_name
}
