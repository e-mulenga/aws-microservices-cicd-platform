# aws-microservices-cicd-platform

End-to-end CI/CD for containerised microservices on AWS. Three example services (web, catalog, orders) run on ECS Fargate in the AWS Enterprise Landing Zone. A merge to `main` is tested, scanned, built, pushed to the shared ECR repository and rolled out to dev, test and prod with approvals and automatic rollback. Terraform only.

![Executive view](architecture/diagrams/executive-architecture.png)

## What it builds

- ECS cluster and one Fargate service per microservice, in the Landing Zone's private subnets, with no public IPs and no NAT.
- Application load balancer with HTTPS (Landing Zone certificate), HTTP-to-HTTPS redirect, path routing to each service, and an optional Route 53 alias.
- ECR, CloudWatch Logs and S3 endpoints, only when the Landing Zone or VPC does not already have them.
- Pipeline identity comes from the Landing Zone: its GitHub OIDC provider and roles are consumed, not recreated here. No stored AWS keys.
- Autoscaling on CPU, alarms to the Landing Zone monitoring topic, and a CloudWatch dashboard.

![Landing Zone integration](architecture/diagrams/landing-zone-integration.png)

## Landing Zone integration

Reads the Landing Zone through remote state (contract_schema_version "2") and creates only the workload. It does not create a VPC, NAT, KMS key, ECR repository, OIDC provider, certificate or hosted zone. Details and the items for the Landing Zone owner are in [docs/landing-zone-integration.md](docs/landing-zone-integration.md).

## Regions

Primary af-south-1, DR eu-west-1. Every service used is available in af-south-1 (checked 2026-11-26, [docs/regional-availability.md](docs/regional-availability.md)), so no Ireland provider alias is needed. A service missing in af-south-1 would run in Ireland through an alias.

## Encryption

Dev/Test use AWS-managed keys, Prod uses CMK where governance requires, following the LZ key_strategy.

## Pipeline

![CI/CD flow](architecture/diagrams/ci-cd-flow.png)

| Stage | What happens |
|---|---|
| Pull request | Unit tests, Bandit, image build, Trivy image scan. No AWS access. |
| Main | Same checks, then push `<service>-<sha>` to the shared ECR repository using the Landing Zone CI role. |
| dev, test, prod | `deploy.yml` assumes the Landing Zone deploy role for the environment, registers a new task definition and updates each service. A failed rollout is restored to the previous task definition. |

![Security architecture](architecture/diagrams/security-architecture.png)

## Layout

```
provider.tf landing_zone.tf variables.tf data.tf main.tf outputs.tf   Terraform root
modules/{alb,service,endpoints,observability}
services/{web,catalog,orders}      Python services, Dockerfiles, unit tests
scripts/                           tf.sh, deploy_service.py, validate.sh, generate-diagrams.py
environments/common.tfvars.example   shared values
environments/{dev,test,prod}       per-environment *.example files and a README
.github/workflows/                 ci, security, pipeline, deploy
tests/                             posture and deploy-tool tests
```

## Deploy

```bash
# copy environments/common.tfvars.example and environments/dev/{backend.hcl,terraform.tfvars}.example to their names
# without .example, then fill in the Landing Zone values
scripts/tf.sh dev init
scripts/tf.sh dev plan
scripts/tf.sh dev apply
```

Then follow [docs/runbook-github-setup.md](docs/runbook-github-setup.md) to set the GitHub variables and environments. Run `scripts/validate.sh` before a pull request; CI runs `terraform validate` without credentials.

## Docs

[Business case](docs/BUSINESS-CASE.md) · [Decisions](docs/DECISIONS.md) · [Issues resolved](docs/ISSUES-RESOLVED.md) · [Landing Zone integration](docs/landing-zone-integration.md) · [Regional availability](docs/regional-availability.md) · [FinOps and KMS](docs/finops-and-kms.md) · [Threat model](docs/threat-model.md) · [DR and resilience](docs/dr-and-resilience.md) · [Testing](docs/testing-strategy.md) · [Roadmap](docs/roadmap.md) · [GitHub setup runbook](docs/runbook-github-setup.md)

Related: `aws-enterprise-landing-zone-terraform` (the Landing Zone), `aws-ecs-blue-green-deployment` (blue/green alternative), `aws-devsecops-pipeline`, `aws-cost-optimization-dashboard`.

## Licence

MIT, see [LICENSE](LICENSE).

---

## 👤 Author

**Emmanuel Mulenga** — Multi-Cloud Engineer
- 🌐 [![LinkedIn](https://img.shields.io/badge/LinkedIn-0A66C2?style=flat&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/emmanuel-mulenga)
- 💻 [![GitHub Profile](https://img.shields.io/badge/GitHub-e--mulenga-181717?style=flat&logo=github)](https://github.com/e-mulenga)

---