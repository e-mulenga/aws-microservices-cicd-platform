# locals {
#   # Picks one subnet ID per unique AZ, preserving order
#   alb_subnet_ids = distinct([
#     for s in data.aws_subnet.public : s.id
#   ])
# }

# ----------- cluster and network access -----------
resource "aws_ecs_cluster" "this" {
  name = local.name_prefix

  setting {
    name  = "containerInsights"
    value = var.container_insights ? "enabled" : "disabled"
  }

  depends_on = [terraform_data.landing_zone_contract]
}

resource "aws_security_group" "tasks" {
  name        = "${local.name_prefix}-tasks"
  description = "Fargate tasks: inbound from the load balancer only, outbound to AWS endpoints only"
  vpc_id      = local.vpc_id

  tags = { Name = "${local.name_prefix}-tasks" }

  lifecycle {
    create_before_destroy = true
  }
}

resource "aws_vpc_security_group_ingress_rule" "tasks_from_alb" {
  for_each = toset([for s in values(var.services) : tostring(s.port)])

  security_group_id            = aws_security_group.tasks.id
  referenced_security_group_id = module.alb.security_group_id
  ip_protocol                  = "tcp"
  from_port                    = tonumber(each.value)
  to_port                      = tonumber(each.value)
  description                  = "Load balancer to container port ${each.value}"
}

resource "aws_vpc_security_group_egress_rule" "alb_to_tasks" {
  for_each = toset([for s in values(var.services) : tostring(s.port)])

  security_group_id            = module.alb.security_group_id
  referenced_security_group_id = aws_security_group.tasks.id
  ip_protocol                  = "tcp"
  from_port                    = tonumber(each.value)
  to_port                      = tonumber(each.value)
  description                  = "Load balancer to tasks on port ${each.value}"
}

resource "aws_vpc_security_group_egress_rule" "tasks_to_endpoints" {
  security_group_id = aws_security_group.tasks.id
  cidr_ipv4         = local.vpc_cidr
  ip_protocol       = "tcp"
  from_port         = 443
  to_port           = 443
  description       = "HTTPS to the VPC interface endpoints (ECR, CloudWatch Logs)"
}

resource "aws_vpc_security_group_egress_rule" "tasks_to_s3" {
  security_group_id = aws_security_group.tasks.id
  prefix_list_id    = data.aws_prefix_list.s3.id
  ip_protocol       = "tcp"
  from_port         = 443
  to_port           = 443
  description       = "HTTPS to S3 through the gateway endpoint (image layers)"
}

module "alb" {
  source = "./modules/alb"

  name_prefix         = "${local.name_prefix}-alb"
  vpc_id              = local.vpc_id
  subnet_ids          = local.alb_subnet_ids
  enable_https        = var.enable_https
  certificate_arn     = local.acm_certificate_arn
  deletion_protection = var.alb_deletion_protection
  hostname            = local.app_fqdn
  zone_id             = local.route53_zone_id

  depends_on = [terraform_data.landing_zone_contract]
}

module "endpoints" {
  source = "./modules/endpoints"
  count  = var.create_vpc_endpoints ? 1 : 0

  name_prefix                 = local.name_prefix
  region                      = var.primary_region
  vpc_id                      = local.vpc_id
  vpc_cidr                    = local.vpc_cidr
  subnet_ids                  = local.task_subnet_ids
  private_route_table_ids     = local.private_route_table_ids
  lz_endpoint_services        = local.lz_endpoint_services
  enable_interface_endpoints  = true
  interface_endpoint_services = ["ecr.api", "ecr.dkr", "logs"]

  depends_on = [terraform_data.landing_zone_contract]
}

# ---------- microservices --------------
module "service" {
  source   = "./modules/service"
  for_each = var.services

  name_prefix        = local.name_prefix
  name               = each.key
  cluster_name       = aws_ecs_cluster.this.name
  cluster_arn        = aws_ecs_cluster.this.arn
  region             = var.primary_region
  vpc_id             = local.vpc_id
  subnet_ids         = local.task_subnet_ids
  security_group_ids = [aws_security_group.tasks.id]
  listener_arn       = module.alb.listener_arn
  alb_arn_suffix     = module.alb.arn_suffix

  image             = "${local.ecr_repository_url}:${each.key}-${var.initial_image_tag}"
  port              = each.value.port
  cpu               = each.value.cpu
  memory            = each.value.memory
  cpu_architecture  = var.task_cpu_architecture
  path_patterns     = each.value.path_patterns
  priority          = each.value.priority
  health_check_path = each.value.health_check_path
  desired_count     = var.initial_desired_count
  min_count         = each.value.min_count
  max_count         = each.value.max_count

  log_retention_days = var.log_retention_days
  log_kms_key_arn    = local.log_kms_arn
  alarm_actions      = var.enable_alarms && local.monitoring_topic_arn != null ? [local.monitoring_topic_arn] : []
  enable_alarms      = var.enable_alarms
  alarm_5xx          = var.alarm_5xx_threshold

  depends_on = [module.endpoints]
}

module "observability" {
  source = "./modules/observability"

  name_prefix    = local.name_prefix
  region         = var.primary_region
  cluster_name   = aws_ecs_cluster.this.name
  alb_arn_suffix = module.alb.arn_suffix
  services       = { for k, s in module.service : k => { name = s.service_name, tg_arn_suffix = s.target_group_arn_suffix } }
}
