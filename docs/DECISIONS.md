# Decisions

## ADR-001 ECS Fargate in private subnets, no NAT
The Landing Zone VPC has no NAT gateway. Fargate tasks run in private subnets without public IPs and reach ECR, CloudWatch Logs and S3 through VPC endpoints. The endpoints module creates an endpoint only when neither the Landing Zone nor the VPC already has it. Trade-off: interface endpoints cost per hour per Availability Zone, so dev uses one AZ.

## ADR-002 One shared ECR repository, tags `<service>-<sha>`
The Landing Zone owns the repository `shared-applications`. All services push to it with a service-prefixed, commit-pinned tag. Tags are never `latest`, so a rollback names an exact image.

## ADR-003 Pipeline identity is owned by the Landing Zone
The GitHub OIDC provider and the CI and deploy roles are Landing Zone resources, so this repository does not create them. No AWS keys are stored in GitHub. The recommended trust is branch `main` for the CI role and a named GitHub environment for each deploy role, so pull requests cannot assume either. This repository exports `pipeline_permission_targets` so the Landing Zone owner can scope the deploy roles to the exact service and role ARNs.

## ADR-004 No load balancer access logs
Access logs need an S3 bucket in the load balancer's Region. The Landing Zone log buckets are in us-east-1. Creating a log bucket here would duplicate Landing Zone logging, so access logs are left off and recorded as a Checkov skip. Request metrics and alarms are on. Revisit if the Landing Zone adds an af-south-1 log bucket.

## ADR-005 Rolling deployment with circuit breaker
Services use ECS rolling updates (minimum healthy 100%, maximum 200%) with the deployment circuit breaker and rollback. `scripts/deploy_service.py` also waits for the rollout and restores the previous task definition on failure or timeout, so the pipeline result is truthful. Blue/green with CodeDeploy lives in the sister repository `aws-ecs-blue-green-deployment`.

## ADR-006 The pipeline owns task definitions and task count
Terraform creates the first task definition and service, then ignores `task_definition` and `desired_count`. Otherwise every `terraform apply` would roll the services back to the bootstrap image. Consequence: a change to CPU, memory or environment variables in Terraform does not reach a running service until the next pipeline deploy renders the new revision from the live one. Change those through the pipeline, or taint the service deliberately.

## ADR-007 Standard-library services
The sample services use only the Python standard library, so the images have no dependency tree to patch and Trivy findings come from the base image only.
