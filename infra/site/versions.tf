terraform {
  required_version = ">= 1.10"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }

  # Partial configuration: bucket and region come from -backend-config
  # (the pipeline passes TF_STATE_BUCKET and AWS_REGION; see infra/README.md).
  backend "s3" {
    key          = "site.tfstate"
    use_lockfile = true
    encrypt      = true
  }
}

provider "aws" {
  region = var.region

  default_tags {
    tags = {
      Project   = var.domain_name
      ManagedBy = "terraform"
      Stack     = "site"
    }
  }
}

# CloudFront only accepts ACM certificates issued in us-east-1.
provider "aws" {
  alias  = "us_east_1"
  region = "us-east-1"

  default_tags {
    tags = {
      Project   = var.domain_name
      ManagedBy = "terraform"
      Stack     = "site"
    }
  }
}
