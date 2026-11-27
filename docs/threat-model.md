# Threat model

| # | Threat | Control |
|---|---|---|
| T1 | Stolen AWS keys in CI | No stored keys. Landing Zone OIDC roles, short-lived sessions, trust scoped to branch or environment (set in the Landing Zone). |
| T2 | Pull request from a fork pushes or deploys | Pull-request runs build and scan but never assume a role. The Landing Zone CI role should trust only `refs/heads/main` and each deploy role only its environment. |
| T3 | Vulnerable image reaches production | Trivy fails the build on fixable HIGH or CRITICAL; Bandit on service code; images are commit-pinned. |
| T4 | Deploy role used to run arbitrary tasks | The Landing Zone deploy role should allow `ecs:UpdateService` only on `service_arns` and `iam:PassRole` only on `passable_role_arns` to `ecs-tasks.amazonaws.com` (output `pipeline_permission_targets`). |
| T5 | Direct access to containers from the internet | Tasks have no public IP; the task security group allows only the load balancer. |
| T6 | Container compromise reaches AWS APIs | Task role is empty; the root filesystem is read-only; processes run as a non-root user; task egress is HTTPS to the VPC and the S3 prefix list only. |
| T7 | Malformed requests | ALB drops invalid headers; the orders service caps body size and validates input. |
| T8 | Bad release takes the service down | Circuit breaker with rollback plus the pipeline's own rollback. |
| T9 | Secrets committed | gitleaks on every pull request; `.gitignore` excludes state, backend and tfvars files. |

Residual risk: no WAF and no load balancer access logs (ADR-004, roadmap). The sample services hold no persistent data.
