terraform {
  required_version = ">= 1.10.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = ">= 6.27.0, < 7.0"
    }
  }

  # Partial backend: bucket, region, encrypt and lockfile come from environments/<env>/backend.hcl,
  # the key is passed by scripts/tf.sh (aws-microservices-cicd-platform/<env>.tfstate).
  backend "s3" {}
}

# Every service used here is available in af-south-1 (docs/regional-availability.md), so there is
# no ireland alias. A service that failed the check would be placed on one.
provider "aws" {
  region = var.primary_region

  default_tags {
    tags = local.tags
  }
}
