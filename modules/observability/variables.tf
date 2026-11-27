variable "name_prefix" {
  type = string
}

variable "region" {
  type = string
}

variable "cluster_name" {
  type = string
}

variable "alb_arn_suffix" {
  type = string
}

variable "services" {
  type = map(object({
    name          = string
    tg_arn_suffix = string
  }))
}
