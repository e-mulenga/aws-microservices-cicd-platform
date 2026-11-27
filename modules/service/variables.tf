variable "name_prefix" {
  type = string
}

variable "name" {
  type = string
}

variable "cluster_name" {
  type = string
}

variable "cluster_arn" {
  type = string
}

variable "region" {
  type = string
}

variable "vpc_id" {
  type = string
}

variable "subnet_ids" {
  type = list(string)
}

variable "security_group_ids" {
  type = list(string)
}

variable "listener_arn" {
  type = string
}

variable "alb_arn_suffix" {
  type = string
}

variable "image" {
  description = "Bootstrap image reference. The pipeline replaces it on every deploy."
  type        = string
}

variable "port" {
  type = number
}

variable "cpu" {
  type = number
}

variable "memory" {
  type = number
}

variable "cpu_architecture" {
  type    = string
  default = "X86_64"
}

variable "path_patterns" {
  type = list(string)
}

variable "priority" {
  type = number
}

variable "health_check_path" {
  type    = string
  default = "/health"
}

variable "desired_count" {
  type = number
}

variable "min_count" {
  type = number
}

variable "max_count" {
  type = number
}

variable "log_retention_days" {
  type = number
}

variable "log_kms_key_arn" {
  description = "Customer-managed key for the log group; null keeps the CloudWatch default"
  type        = string
  default     = null
}

variable "alarm_actions" {
  type    = list(string)
  default = []
}

variable "enable_alarms" {
  type    = bool
  default = true
}

variable "alarm_5xx" {
  type    = number
  default = 10
}
