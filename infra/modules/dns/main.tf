terraform {
  required_version = ">= 1.7.0"
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 5.50" }
  }
}

variable "domain_name" { type = string }
variable "tags" { type = map(string) default = {} }

resource "aws_route53_zone" "this" {
  name = var.domain_name
  tags = var.tags
}

resource "aws_acm_certificate" "this" {
  domain_name               = var.domain_name
  subject_alternative_names = ["www.${var.domain_name}", "api.${var.domain_name}"]
  validation_method         = "DNS"
  lifecycle { create_before_destroy = true }
}

output "zone_id"         { value = aws_route53_zone.this.zone_id }
output "certificate_arn" { value = aws_acm_certificate.this.arn }
