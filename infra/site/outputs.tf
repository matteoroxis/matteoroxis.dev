output "SITE_BUCKET" {
  value = aws_s3_bucket.site.bucket
}

output "CF_DISTRIBUTION_ID" {
  description = "Repository variable used by the deploy workflow to invalidate the cache."
  value       = aws_cloudfront_distribution.site.id
}

output "url" {
  value = "https://${var.domain_name}"
}
