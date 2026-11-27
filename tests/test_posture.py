"""Static posture checks for the repository (no AWS access, no Terraform needed)."""
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP_DIRS = {"__pycache__", ".git", "tests", ".terraform"}


def text_files():
    for p in ROOT.rglob("*"):
        if p.is_file() and not (set(p.relative_to(ROOT).parts) & SKIP_DIRS):
            if p.suffix in {".tf", ".md", ".sh", ".py", ".yml", ".yaml", ".example", ".json"} or p.name == "Dockerfile":
                yield p


def tf_files():
    return [p for p in ROOT.rglob("*.tf") if ".terraform" not in p.parts]


def read(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()


class Posture(unittest.TestCase):
    def test_provider_file_and_pins(self):
        t = read(ROOT / "provider.tf")
        self.assertIn('version = ">= 6.27.0, < 7.0"', t)
        self.assertIn('required_version = ">= 1.10.0"', t)
        self.assertIn('backend "s3" {}', t)
        self.assertFalse((ROOT / "versions.tf").exists())
        self.assertFalse((ROOT / "backend.tf").exists())

    def test_contract_version_two(self):
        t = read(ROOT / "landing_zone.tf")
        self.assertIn('default     = "2"', t)
        self.assertIn("contract_schema_version", t)
        self.assertIn("terraform_data", t)

    def test_only_approved_regions(self):
        for p in tf_files() + list((ROOT / "environments").rglob("*.example")):
            for m in re.findall(r'"((?:us|eu|ap|sa|ca|me|af)-[a-z]+-\d)"', read(p)):
                self.assertIn(m, {"af-south-1", "eu-west-1"}, p)

    def test_no_ireland_alias_needed(self):
        self.assertIsNone(re.search(r"^\s*alias\s*=", read(ROOT / "provider.tf"), re.M))

    def test_landing_zone_resources_not_recreated(self):
        banned = ["aws_vpc", "aws_nat_gateway", "aws_kms_key", "aws_guardduty_detector", "aws_securityhub_account",
                  "aws_cloudtrail", "aws_config_configuration_recorder", "aws_ecr_repository", "aws_internet_gateway",
                  "aws_iam_openid_connect_provider", "aws_acm_certificate", "aws_route53_zone", "aws_subnet",
                  "aws_s3_bucket"]
        for p in tf_files():
            t = read(p)
            for b in banned:
                self.assertIsNone(re.search(r'^resource\s+"%s"' % b, t, re.M), f"{b} in {p}")

    def test_github_identity_is_consumed_not_created(self):
        self.assertFalse((ROOT / "modules/github_oidc").exists())
        for p in tf_files():
            t = read(p)
            self.assertNotIn("aws_iam_openid_connect_provider", t, p)
        lz = read(ROOT / "landing_zone.tf")
        self.assertIn("github_oidc_role_arns", lz)

    def test_tasks_are_private_and_hardened(self):
        t = read(ROOT / "modules/service/main.tf")
        self.assertIn("assign_public_ip = false", t)
        self.assertIn("readonlyRootFilesystem = true", t)
        self.assertIn("deployment_circuit_breaker", t)

    def test_tasks_security_group_only_from_alb(self):
        t = read(ROOT / "main.tf")
        self.assertIn("referenced_security_group_id = module.alb.security_group_id", t)
        self.assertNotIn("0.0.0.0/0", t)

    def test_environments_are_dev_test_prod(self):
        self.assertEqual(sorted(p.name for p in (ROOT / "environments").iterdir() if p.is_dir()), ["dev", "prod", "test"])

    def test_shared_values_live_once(self):
        common = read(ROOT / "environments/common.tfvars.example")
        self.assertIn("landing_zone_state_bucket", common)
        for e in ["dev", "test", "prod"]:
            self.assertFalse((ROOT / "environments" / e / "common.tfvars.example").exists(), e)
            t = read(ROOT / "environments" / e / "terraform.tfvars.example")
            self.assertIn(f'environment            = "{e}"', t)
            self.assertIn(f"landing-zone/{e}/terraform.tfstate", t)

    def test_prod_requires_cmk_and_protection(self):
        t = read(ROOT / "environments/prod/terraform.tfvars.example")
        self.assertIn("require_cmk             = true", t)
        self.assertIn("alb_deletion_protection = true", t)
        self.assertIn("az_count                = 2", t)

    def test_readme_has_encryption_statement(self):
        self.assertIn("Dev/Test use AWS-managed keys, Prod uses CMK where governance requires, following the LZ key_strategy.",
                      read(ROOT / "README.md"))

    def test_only_terraform_is_referenced(self):
        word = "".join(["to", "fu"])
        for p in text_files():
            self.assertNotIn(word, read(p).lower(), p)

    def test_no_account_ids(self):
        for p in text_files():
            self.assertIsNone(re.search(r"(?<![0-9a-zA-Z])\d{12}(?![0-9a-zA-Z])", read(p)), p)

    def test_workflows_do_not_store_aws_keys(self):
        for p in (ROOT / ".github/workflows").glob("*.yml"):
            t = read(p)
            self.assertNotIn("AWS_SECRET_ACCESS_KEY", t, p)
            self.assertNotIn("AWS_ACCESS_KEY_ID", t, p)

    def test_images_are_not_tagged_latest(self):
        for p in (ROOT / ".github/workflows").glob("*.yml"):
            self.assertNotIn(":latest", read(p), p)

    def test_services_run_as_non_root(self):
        for d in (ROOT / "services").iterdir():
            self.assertIn("USER 10001", read(d / "Dockerfile"), d)

    def test_required_docs_exist(self):
        for n in ["BUSINESS-CASE.md", "ISSUES-RESOLVED.md", "DECISIONS.md", "threat-model.md", "dr-and-resilience.md",
                  "finops-and-kms.md", "testing-strategy.md", "roadmap.md", "regional-availability.md",
                  "landing-zone-integration.md", "runbook-github-setup.md"]:
            self.assertTrue((ROOT / "docs" / n).exists(), n)

    def test_eight_diagrams(self):
        self.assertEqual(len(list((ROOT / "architecture/diagrams").glob("*.png"))), 8)

    def test_readme_embeds_diagrams_that_exist(self):
        for rel in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", read(ROOT / "README.md")):
            self.assertTrue((ROOT / rel).exists(), rel)


if __name__ == "__main__":
    unittest.main()
