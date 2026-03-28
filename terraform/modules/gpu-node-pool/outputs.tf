output "node_group_name" {
  description = "Name of the GPU node group"
  value       = aws_eks_node_group.gpu.node_group_name
}

output "node_group_arn" {
  description = "ARN of the GPU node group"
  value       = aws_eks_node_group.gpu.arn
}

output "node_group_status" {
  description = "Status of the GPU node group"
  value       = aws_eks_node_group.gpu.status
}

output "launch_template_id" {
  description = "ID of the GPU launch template"
  value       = aws_launch_template.gpu.id
}
