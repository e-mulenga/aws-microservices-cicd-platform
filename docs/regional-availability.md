# Regional availability

Checked on 2026-11-26 against the AWS General Reference service endpoint pages. Every service this repository uses is available in the primary Region **af-south-1** (Cape Town), so nothing runs in Ireland today.

| Service | af-south-1 | eu-west-1 | Source |
|---|---|---|---|
| Amazon ECS | yes | yes | https://docs.aws.amazon.com/en_gb/general/latest/gr/ecs-service.html |
| AWS Fargate | yes | yes | https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate-Regions.html |
| Elastic Load Balancing | yes | yes | https://docs.aws.amazon.com/general/latest/gr/elb.html |
| Application Auto Scaling | yes | yes | https://docs.aws.amazon.com/general/latest/gr/as-app.html |
| Amazon ECR | yes | yes | https://docs.aws.amazon.com/general/latest/gr/ecr.html |
| CloudWatch | yes | yes | https://docs.aws.amazon.com/general/latest/gr/cw_region.html |

Rules applied:

- **Ireland rule.** A service missing in af-south-1 would run in eu-west-1 through a provider alias, and the alias would be added in `provider.tf` at that point. None is needed, so `provider.tf` has no alias.
- **Fargate CPU architecture.** The Fargate Regions page does not separate ARM64 availability, so the tasks default to `X86_64` (`task_cpu_architecture`). Switch to `ARM64` after confirming it for af-south-1 and rebuilding the images for that architecture.
- **Landing Zone logging is in us-east-1.** The Landing Zone log buckets sit outside the load balancer's Region, which is why the load balancer has no access logs (docs/DECISIONS.md, ADR-004).
