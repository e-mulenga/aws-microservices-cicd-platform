variable "services" {
  description = "Microservices: container port, size, routing and scaling. The key is the service name and the container name."
  type = map(object({
    port              = optional(number, 8080)
    cpu               = optional(number, 256)
    memory            = optional(number, 512)
    path_patterns     = list(string)
    priority          = number
    health_check_path = optional(string, "/health")
    min_count         = optional(number, 1)
    max_count         = optional(number, 2)
  }))

  default = {
    web = {
      path_patterns = ["/*"]
      priority      = 900
    }
    catalog = {
      path_patterns = ["/api/catalog", "/api/catalog/*"]
      priority      = 100
    }
    orders = {
      path_patterns = ["/api/orders", "/api/orders/*"]
      priority      = 110
    }
  }

  validation {
    condition     = length(distinct([for s in values(var.services) : s.priority])) == length(var.services)
    error_message = "Listener rule priorities must be unique."
  }
}

variable "az_count" {
  description = "Availability Zones used for tasks, load balancer and endpoints (1 for dev and test, 2 for prod)"
  type        = number
  default     = 2

  validation {
    condition     = var.az_count >= 1 && var.az_count <= 2
    error_message = "az_count must be 1 or 2 (the Landing Zone VPC has two zones)."
  }
}

variable "initial_desired_count" {
  description = "Desired task count when a service is first created. 0 means the first pipeline deploy starts it (the pipeline owns image and count afterwards)."
  type        = number
  default     = 0
}

variable "initial_image_tag" {
  description = "Image tag used by the first task definition (<service>-<tag>). The pipeline registers real revisions."
  type        = string
  default     = "bootstrap"
}

variable "task_cpu_architecture" {
  description = "Fargate CPU architecture"
  type        = string
  default     = "X86_64"

  validation {
    condition     = contains(["X86_64", "ARM64"], var.task_cpu_architecture)
    error_message = "task_cpu_architecture must be X86_64 or ARM64."
  }
}

variable "enable_https" {
  description = "Serve HTTPS with the Landing Zone certificate and redirect HTTP to it"
  type        = bool
  default     = true
}

variable "app_hostname_prefix" {
  description = "Host name prefix under the Landing Zone domain (for example shop-dev). Empty creates no DNS record."
  type        = string
  default     = ""
}

variable "alb_deletion_protection" {
  description = "Protect the load balancer from deletion"
  type        = bool
  default     = false
}

variable "create_vpc_endpoints" {
  description = "Create the ECR, CloudWatch Logs and S3 endpoints the tasks need (the Landing Zone has no NAT). Existing endpoints are detected and skipped."
  type        = bool
  default     = true
}

variable "container_insights" {
  description = "Enable ECS Container Insights (adds CloudWatch cost)"
  type        = bool
  default     = false
}

variable "log_retention_days" {
  description = "CloudWatch Logs retention for task logs"
  type        = number
  default     = 30
}

variable "enable_alarms" {
  description = "Create alarms that notify the Landing Zone platform topic"
  type        = bool
  default     = true
}

variable "alarm_5xx_threshold" {
  description = "Target 5xx responses in five minutes that raise the alarm"
  type        = number
  default     = 10
}
