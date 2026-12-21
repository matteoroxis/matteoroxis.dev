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
