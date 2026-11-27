output "cluster_name" {
  value = aws_ecs_cluster.this.name
}

output "services" {
  description = "Per service: ECS service name and container name (used by the pipeline)"
  value       = { for k, s in module.service : k => { service = s.service_name, container = k } }
}

output "alb_dns_name" {
  value = module.alb.dns_name
}

output "app_url" {
  description = "URL of the platform"
  value       = local.app_fqdn != null ? "${var.enable_https ? "https" : "http"}://${local.app_fqdn}" : "${var.enable_https ? "https" : "http"}://${module.alb.dns_name}"
}

output "ecr_repository_url" {
  description = "Landing Zone shared repository (consumed)"
  value       = local.ecr_repository_url
}

output "github_oidc_role_arns" {
  description = "GitHub OIDC roles owned by the Landing Zone (consumed). Use them as AWS_CI_ROLE_ARN and AWS_DEPLOY_ROLE_ARN."
  value       = local.github_oidc_role_arns
}

output "pipeline_permission_targets" {
  description = "What the Landing Zone's GitHub roles must be allowed to touch for this environment (docs/landing-zone-integration.md)"
  value = {
    cluster_arn        = aws_ecs_cluster.this.arn
    service_arns       = [for s in values(module.service) : "arn:${local.partition}:ecs:${var.primary_region}:${local.account_id}:service/${aws_ecs_cluster.this.name}/${s.service_name}"]
    passable_role_arns = flatten([for s in values(module.service) : [s.execution_role_arn, s.task_role_arn]])
    ecr_repository_arn = local.ecr_repository_arn
  }
}

output "key_strategy" {
  value = local.key_strategy
}

output "dashboard_name" {
  value = module.observability.dashboard_name
}
