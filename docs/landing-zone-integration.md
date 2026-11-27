# Landing Zone integration

This repository reads the Landing Zone through `terraform_remote_state` and creates only the workload.

| Consumed (never recreated) | Used for |
|---|---|
| `af_south_1.vpc_id`, `vpc_cidr_block`, `private_subnet_ids`, `public_subnet_ids` | Tasks in private subnets, load balancer in public subnets |
| `ecr_repository_urls["shared-applications"]` | The single image repository for all three services |
| `github_oidc_provider_arn`, `github_oidc_role_arns` | The pipeline's CI and deploy identities. Owned by the Landing Zone. |
| `acm_certificate_arn` | HTTPS listener |
| `route53_zone_id`, `route53_domain_name` | Application host name |
| `monitoring_topic_arn` | Alarm notifications |
| `key_strategy`, `shared_kms_keys` | Log group encryption in prod (`require_cmk`) |
| `vpc_interface_endpoints` | Skip endpoints the Landing Zone already provides |
| `contract_schema_version` | Plan fails unless it is "2" |

Plan-time guards in `landing_zone.tf` fail with a clear message when: the contract version differs, a Region is not approved, the shared ECR key is missing, HTTPS is on but the certificate or domain is missing, `require_cmk` is true but the key strategy is aws-managed, or there are fewer subnets than `az_count`.

## Created here

ECS cluster, one Fargate service per microservice with its execution and task roles, application load balancer and listener rules, task security group, CloudWatch log groups, alarms and dashboard, and (only when absent) ECR, Logs and S3 endpoints.

## Not created here

VPC, NAT, KMS keys, ECR repositories, the OIDC provider and its roles, certificates, hosted zones, Security Hub, GuardDuty, CloudTrail, Config. The test suite fails if any of these appear as a resource.

## GitHub roles (Landing Zone)

The Landing Zone owns the OIDC provider and the roles. The `github_oidc_role_arns` export is empty in the dev state at the time of writing, so add a CI role and a deploy role to the Landing Zone. The `pipeline_permission_targets` output of this repository lists the ARNs to scope them to.

| Role | Trust (recommended) | Permissions |
|---|---|---|
| CI | `repo:<org>/aws-microservices-cicd-platform:ref:refs/heads/main` | `ecr:GetAuthorizationToken`; push actions on the shared-applications repository only |
| Deploy, one per environment | `repo:<org>/aws-microservices-cicd-platform:environment:<env>` | `ecs:RegisterTaskDefinition`, `ecs:DescribeTaskDefinition`; `ecs:DescribeServices`, `ecs:UpdateService` on `service_arns`; `iam:PassRole` on `passable_role_arns` with `iam:PassedToService = ecs-tasks.amazonaws.com` |

## Items for the Landing Zone owner

1. **GitHub roles.** Add the CI and deploy roles above to `github_oidc_role_arns`. Without a deploy role scoped to a pass-role list, the pipeline cannot update services.
2. **Region restriction SCP.** The Landing Zone exports `scp_region_restriction_policy_id`. The platform uses af-south-1 only, plus eu-west-1 for DR, so confirm both are in the allow list.
3. **Cross-account images.** If test or prod run in other accounts, the shared ECR repository policy must allow those accounts to pull.
4. **CMK for logs.** In prod with customer-managed keys, the `analytics` slot key policy must allow the CloudWatch Logs service principal. The slots are null today, so prod with `require_cmk = true` will not plan until the Landing Zone exports a key.
