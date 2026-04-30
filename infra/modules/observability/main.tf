terraform {
  required_version = ">= 1.7.0"
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 5.50" }
  }
}

variable "name_prefix"       { type = string }
variable "log_retention_days" { type = number  default = 30 }
variable "tags" { type = map(string) default = {} }

resource "aws_cloudwatch_log_group" "api" {
  name              = "/keo/${var.name_prefix}/api"
  retention_in_days = var.log_retention_days
  tags              = var.tags
}

resource "aws_cloudwatch_log_group" "ingestion" {
  name              = "/keo/${var.name_prefix}/ingestion"
  retention_in_days = var.log_retention_days
  tags              = var.tags
}

resource "aws_cloudwatch_log_group" "analytics" {
  name              = "/keo/${var.name_prefix}/analytics"
  retention_in_days = var.log_retention_days
  tags              = var.tags
}

output "log_groups" {
  value = [
    aws_cloudwatch_log_group.api.name,
    aws_cloudwatch_log_group.ingestion.name,
    aws_cloudwatch_log_group.analytics.name,
  ]
}
