terraform {
  required_version = ">= 1.7.0"
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 5.50" }
  }
}

variable "name_prefix" { type = string }
variable "secrets" {
  description = "Map of name → description for empty secrets to provision."
  type        = map(string)
  default     = {}
}
variable "kms_key_arn" { type = string }
variable "tags" { type = map(string) default = {} }

resource "aws_secretsmanager_secret" "this" {
  for_each   = var.secrets
  name       = "keo/${var.name_prefix}/${each.key}"
  description = each.value
  kms_key_id = var.kms_key_arn
  tags       = var.tags
}

output "secret_arns" {
  value = { for k, s in aws_secretsmanager_secret.this : k => s.arn }
}
