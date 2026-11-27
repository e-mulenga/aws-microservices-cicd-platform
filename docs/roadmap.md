# Roadmap

1. AWS WAF on the load balancer (clears CKV2_AWS_28).
2. Load balancer access logs once an af-south-1 log bucket exists in the Landing Zone.
3. Eu-west-1 disaster recovery game day and an Ireland provider alias stack.
4. ECR replication to eu-west-1 in the Landing Zone.
5. Blue/green deployment option (see `aws-ecs-blue-green-deployment`).
6. ARM64 tasks after confirming Fargate ARM64 in af-south-1.
7. Persistent order storage (DynamoDB) with a task role scoped to one table.
