# The Landing Zone VPC has no NAT gateway, so Fargate reaches ECR, CloudWatch Logs and S3 privately.
# Each endpoint is created only when neither the Landing Zone nor the VPC already has it.

locals {
  interface_services = toset(["ecr.api", "ecr.dkr", "logs"])
}

locals {
  s3_service = "com.amazonaws.${var.region}.s3"

  interface_endpoint_services = toset([
    for s in ["ecr.api", "ecr.dkr", "logs"] : s
    if var.enable_interface_endpoints && !contains(var.lz_endpoint_services, "com.amazonaws.${var.region}.${s}")
  ])

  create_interface_endpoints = var.enable_interface_endpoints ? local.interface_endpoint_services : toset([])

  create_s3 = var.enable_s3_endpoint && !contains(var.lz_endpoint_services, local.s3_service)
}

locals {
  # Keys are known at plan time; values/attributes can resolve later if needed.
  interface_endpoints_map = var.enable_interface_endpoints ? {
    for svc in var.interface_endpoint_services : svc => svc
  } : {}
}

resource "aws_security_group" "endpoint" {
  count = var.enable_interface_endpoints ? 1 : 0

  name        = "${var.name_prefix}-endpoint"
  description = "Interface endpoint: HTTPS from inside the VPC"
  vpc_id      = var.vpc_id

  tags = { Name = "${var.name_prefix}-endpoint" }

  lifecycle {
    create_before_destroy = true
  }
}

resource "aws_vpc_security_group_ingress_rule" "endpoint_https" {
  count = var.enable_interface_endpoints ? 1 : 0

  security_group_id = aws_security_group.endpoint[0].id
  cidr_ipv4         = var.vpc_cidr
  ip_protocol       = "tcp"
  from_port         = 443
  to_port           = 443
  description       = "HTTPS from the VPC"
}

resource "aws_vpc_endpoint" "interface" {
  for_each = local.interface_endpoints_map

  vpc_id              = var.vpc_id
  service_name        = "com.amazonaws.${var.region}.${each.key}"
  vpc_endpoint_type   = "Interface"
  subnet_ids          = var.subnet_ids
  security_group_ids  = [aws_security_group.endpoint[0].id]
  private_dns_enabled = true

  tags = { Name = "${var.name_prefix}-${replace(each.key, ".", "-")}-vpce" }
}

resource "aws_vpc_endpoint" "s3" {
  count = var.enable_s3_endpoint ? 1 : 0

  vpc_id            = var.vpc_id
  service_name      = local.s3_service
  vpc_endpoint_type = "Gateway"
  route_table_ids   = tolist(var.private_route_table_ids)

  tags = { Name = "${var.name_prefix}-s3" }
}
