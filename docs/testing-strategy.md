# Testing strategy

| Layer | Where | What |
|---|---|---|
| Service unit tests | `services/*/tests` | Routing, validation, size limits, error responses. Standard library only. |
| Deploy tool tests | `tests/test_deploy_service.py` | Task-definition rendering, rollout polling, rollback, first-deploy desired count, using a fake ECS client. |
| Posture tests | `tests/test_posture.py` | Provider pins, Landing Zone contract, approved Regions, nothing Landing Zone-owned recreated (including the OIDC provider and roles), required docs, diagrams. |
| Terraform | CI `terraform fmt` and `validate` | Syntax and schema, without credentials. |
| Security scans | CI `security` workflow | tfsec, Checkov, Trivy (filesystem and image), gitleaks, Bandit. |
| Pipeline | `pipeline.yml` | Tests and scans gate every build; deploy gates by GitHub environment. |

Run locally: `scripts/validate.sh`.

After the first apply, verify with the application URL from `terraform output app_url`: the web page loads, `/api/catalog` returns items, and a POST to `/api/orders` returns 201.
