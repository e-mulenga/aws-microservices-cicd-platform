# FinOps and encryption

Dev/Test use AWS-managed keys, Prod uses CMK where governance requires, following the LZ key_strategy. This repository never creates keys.

## Cost drivers (per environment)

| Driver | Notes |
|---|---|
| Fargate tasks | 3 services x 0.25 vCPU / 0.5 GB. Dev runs one task each; prod runs at least two. |
| Application load balancer | One per environment, billed hourly plus LCUs. |
| Interface endpoints | ECR api, ECR dkr and Logs, per AZ per hour. Skipped when the Landing Zone already provides them. |
| CloudWatch | Log ingestion and retention (30 days; 90 in prod), dashboard, alarms. |
| NAT gateway | None. This is the saving that the endpoints trade against. |

## Levers

- `initial_desired_count = 0` and `min_count` set the floor. Scale a non-production environment to zero by setting the services' desired count to 0 outside working hours.
- `az_count = 1` outside prod halves endpoint and task placement cost.
- `log_retention_days` caps log storage.
- The cost dashboard repository (`aws-cost-optimization-dashboard`) reports this platform's spend by the `Environment` and `Project` tags applied through provider `default_tags`.

## Encryption

- Log groups use the CloudWatch default (AWS-managed) unless the Landing Zone key strategy is not aws-managed, in which case the `log_kms_domain` slot key is used.
- `require_cmk = true` (prod) fails the plan when the Landing Zone does not provide a customer-managed key.
- ECR encryption belongs to the Landing Zone repository. Transport is TLS 1.3 policy at the load balancer and HTTPS to all AWS endpoints.
