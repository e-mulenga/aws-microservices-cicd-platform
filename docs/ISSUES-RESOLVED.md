# Design issues resolved

| Issue | Resolution |
|---|---|
| The Landing Zone VPC has no NAT, so Fargate cannot reach ECR or CloudWatch Logs | ECR (api, dkr), Logs and S3 gateway endpoints, created only when the Landing Zone or the VPC lacks them. Task egress is restricted to the VPC CIDR and the S3 prefix list. |
| The Landing Zone does not export route tables | The S3 gateway endpoint resolves route tables from the private subnets with `aws_route_table` lookups. |
| The Landing Zone exports the ECR repository URL but not its ARN | The repository name and ARN are derived from the URL and exported for scoping the Landing Zone CI role. |
| `terraform apply` would reset running services to the bootstrap image | Terraform ignores `task_definition` and `desired_count`; the pipeline owns them (ADR-006). |
| A new service has no image on first apply | Services start at zero tasks; the first pipeline run supplies the image and `--desired-count`. |
| A rollout can stall without failing | `deploy_service.py` polls the PRIMARY deployment, and on FAILED or TIMEOUT restores the previous task definition and exits non-zero. |
| Fork pull requests must not reach AWS | Pull-request jobs never assume a role; the Landing Zone roles are meant to trust `refs/heads/main` and named environments only. |
| The load balancer cannot log to the Landing Zone log buckets (us-east-1) | Access logs are off and documented (ADR-004). |
| Python `str.format` broke on the JavaScript braces in the web page | Version substitution uses `str.replace`. |
| Duplicating the Landing Zone's GitHub identity | The OIDC provider and roles are consumed from the Landing Zone; this repository exports the ARNs they need to be scoped to. |
