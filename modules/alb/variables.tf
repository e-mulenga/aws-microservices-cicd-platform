variable "name_prefix" {
  type = string
}

variable "vpc_id" {
  type = string
}

variable "subnet_ids" {
  description = "List of at least two subnet IDs across distinct Availability Zones for the ALB."
  type        = list(string)

  validation {
    condition     = length(var.subnet_ids) >= 2
    error_message = "At least two subnet IDs across different Availability Zones must be provided for the ALB."
  }
}

variable "enable_https" {
  type = bool
}

variable "certificate_arn" {
  description = "Landing Zone ACM certificate in the load balancer's Region"
  type        = string
  default     = null
}

variable "deletion_protection" {
  type = bool
}

variable "hostname" {
  description = "Application host name for the Route 53 alias; null skips the record"
  type        = string
  default     = null
}

variable "zone_id" {
  description = "Landing Zone hosted zone"
  type        = string
  default     = null
}
