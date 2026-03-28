variable "cluster_name" {
  description = "Name of the EKS cluster"
  type        = string
}

variable "node_role_arn" {
  description = "IAM role ARN for worker nodes"
  type        = string
}

variable "subnet_ids" {
  description = "Subnet IDs for the node group"
  type        = list(string)
}

variable "instance_types" {
  description = "EC2 instance types for GPU nodes"
  type        = list(string)
  default     = ["g4dn.xlarge"]
}

variable "gpu_ami_type" {
  description = "AMI type for GPU nodes (must be GPU-optimised)"
  type        = string
  default     = "AL2_x86_64_GPU"
}

variable "min_size" {
  description = "Minimum number of GPU nodes"
  type        = number
  default     = 0
}

variable "max_size" {
  description = "Maximum number of GPU nodes"
  type        = number
  default     = 10
}

variable "desired_size" {
  description = "Desired number of GPU nodes"
  type        = number
  default     = 2
}

variable "labels" {
  description = "Kubernetes labels for GPU nodes"
  type        = map(string)
  default     = {}
}

variable "taints" {
  description = "Kubernetes taints for GPU nodes"
  type = list(object({
    key    = string
    value  = string
    effect = string
  }))
  default = []
}
