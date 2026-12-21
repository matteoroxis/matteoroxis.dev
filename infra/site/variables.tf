variable "region" {
  description = "Region of the site bucket."
  type        = string
  default     = "eu-central-1"
}

variable "domain_name" {
  description = "Apex domain. Its Route 53 hosted zone must already exist (created when the domain is registered)."
  type        = string
  default     = "matteoroxis.dev"
}

variable "price_class" {
  description = "CloudFront price class. PriceClass_100 serves from Europe and North America edges only."
  type        = string
  default     = "PriceClass_100"
}
