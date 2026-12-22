variable "region" {
  description = "Region for the state bucket (and the site bucket, see infra/site)."
  type        = string
  default     = "eu-central-1"
}

variable "domain_name" {
  description = "Apex domain of the site."
  type        = string
  default     = "matteoroxis.dev"
}

variable "github_owner" {
  description = "GitHub user or organisation that owns the repository."
  type        = string
  default     = "matteoroxis"
}

variable "github_repo" {
  description = "Repository name, without the owner."
  type        = string
  default     = "matteoroxis.dev"
}

# GitHub puts numeric ids in the OIDC subject ("immutable subject"), so a
# repository deleted and recreated under the same name cannot take over the
# roles. Read them with: gh api repos/OWNER/REPO --jq '{id, owner_id: .owner.id}'
variable "github_owner_id" {
  description = "Numeric id of the repository owner."
  type        = number
  default     = 32036260
}

variable "github_repo_id" {
  description = "Numeric id of the repository."
  type        = number
  default     = 1505945872
}
