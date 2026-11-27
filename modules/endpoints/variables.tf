variable "name_prefix" {
  type        = string
  description = "Naming prefix for endpoint resources."
}

variable "region" {
  type        = string
  description = "AWS region where the VPC and endpoints reside."
}

variable "vpc_id" {
  type        = string
  description = "The ID of the VPC where the endpoints will be created."
}

variable "vpc_cidr" {
  type        = string
  description = "CIDR block of the target VPC allowed to reach endpoint ENIs."
}

variable "subnet_ids" {
  description = "Private subnets for the interface endpoints"
  type        = list(string)
}

variable "private_route_table_ids" {
  description = "Route tables the S3 gateway endpoint attaches to"
  type        = set(string)
}

variable "lz_endpoint_services" {
  description = "Endpoint service names the Landing Zone already provides (for example com.amazonaws.af-south-1.logs)"
  type        = set(string)
  default     = []
}

variable "enable_interface_endpoints" {
  type        = bool
  default     = false
  description = "Whether to create interface VPC endpoints and their security group."
}

variable "enable_s3_endpoint" {
  type        = bool
  default     = false
  description = "Whether to create the S3 gateway VPC endpoint."
}

variable "interface_endpoint_services" {
  type        = list(string)
  default     = []
  description = "List of AWS service names (for example, ecr.api, ecr.dkr, logs) for interface VPC endpoints."
}
