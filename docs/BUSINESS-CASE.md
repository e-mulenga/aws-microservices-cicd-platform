# Business case

## Problem
Teams that ship several small services often have manual or inconsistent releases: images built on laptops, long-lived cloud keys in CI, and no automatic way back when a release fails. Each service ends up with its own recipe, which raises risk and slows delivery.

## Solution
One platform, one pipeline, three example microservices (web, catalog, orders) on ECS Fargate in the AWS Landing Zone. A change merged to `main` is tested, scanned, built into a commit-pinned image, pushed to the shared ECR repository, and rolled out to dev, test and prod through approval gates. Deploys roll back on failure. Nothing is stored in GitHub except role ARNs.

## Benefits

| Outcome | How |
|---|---|
| Faster, repeatable releases | One pipeline for every service; adding a service is a map entry in `services` |
| Lower credential risk | Landing Zone OIDC roles with short-lived tokens, meant to be scoped per branch and environment |
| Fewer bad releases reaching users | Tests, Bandit and Trivy gate the build; circuit breaker and rollback gate the rollout |
| Lower run cost | Fargate with no idle servers, no NAT gateway, one-AZ non-production |
| No duplicated foundations | VPC, ECR, DNS, certificate, OIDC provider and alerts come from the Landing Zone |

## Costs and trade-offs
Interface endpoints and the load balancer carry hourly charges per environment (docs/finops-and-kms.md). Rolling deploys are simpler than blue/green but shift traffic gradually rather than instantly.

## Success measures
Lead time from merge to production, failed-deploy rate and time to roll back, and cost per environment.
