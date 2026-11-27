# Runbook: GitHub setup

1. Apply dev: `scripts/tf.sh dev init && scripts/tf.sh dev apply`.
2. In the Landing Zone, make sure `github_oidc_role_arns` holds a CI role and a deploy role per environment (docs/landing-zone-integration.md lists the trust and permissions). `terraform output pipeline_permission_targets` shows the ARNs to scope them to.
3. Repository variables (Settings > Secrets and variables > Actions > Variables):
   - `AWS_CI_ROLE_ARN` = the Landing Zone CI role
   - `ECR_REPOSITORY_URL` = `terraform output ecr_repository_url`
   Environments (Settings > Environments): create `dev`, `test`, `prod`. On each, add variable `AWS_DEPLOY_ROLE_ARN` = the Landing Zone deploy role for that environment. Add required reviewers on `prod` (and optionally `test`).
4. Branch protection on `main`: require the `ci`, `security` and `pipeline` checks.
5. Push to `main`. The pipeline builds, pushes `<service>-<sha>`, then deploys dev, test and prod in order.

Notes: the deploy workflow assumes the cluster name `microservices-<environment>`, which is `project_name` plus the environment. Change both together. The first deploy starts one task per service; autoscaling then raises it to `min_count` (two in prod).
