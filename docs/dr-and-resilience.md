# Resilience and disaster recovery

## Within af-south-1
- Production runs two Availability Zones (`az_count = 2`) with at least two tasks per service, behind a load balancer that health-checks targets.
- Rolling updates keep 100% of tasks healthy during a deploy; a failed rollout rolls back automatically.
- Target tracking scales each service on CPU between `min_count` and `max_count`.

## Regional failure
The services are stateless, so recovery is a rebuild, not a restore.

| | Target | Basis |
|---|---|---|
| RTO | 2 hours | Apply the stack in eu-west-1 through an Ireland provider alias, push the images, switch the Route 53 record. |
| RPO | 0 | No persistent data. The images and code are in ECR and Git. |

Steps: confirm the Landing Zone exports an `eu_west_1` VPC and endpoints; add the alias provider and a second stack invocation (the Region guard in `landing_zone.tf` already approves eu-west-1 as DR); run the pipeline against eu-west-1; move the DNS record. This path has not been exercised and is on the roadmap as a game day.

## Limits
Failover is manual. Images are not replicated to eu-west-1 by this repository; configure ECR replication in the Landing Zone to remove the re-push step.
