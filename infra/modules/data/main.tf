terraform {
  required_version = ">= 1.7.0"
  required_providers {
    aws    = { source = "hashicorp/aws", version = "~> 5.50" }
    random = { source = "hashicorp/random", version = "~> 3.6" }
  }
}

variable "name_prefix" { type = string }
variable "vpc_id"      { type = string }
variable "private_data_subnets" { type = list(string) }

variable "rds_instance_class" { type = string  default = "db.t4g.small" }
variable "rds_allocated_storage" { type = number  default = 50 }
variable "rds_multi_az" { type = bool  default = false }
variable "rds_backup_retention_days" { type = number  default = 7 }

variable "tags" { type = map(string) default = {} }

resource "random_password" "rds" {
  length           = 32
  special          = true
  override_special = "!#$%*-_+="
}

resource "aws_kms_key" "this" {
  description             = "${var.name_prefix} customer-managed key"
  deletion_window_in_days = 30
  enable_key_rotation     = true
  tags                    = merge(var.tags, { Name = "${var.name_prefix}-kms" })
}

resource "aws_kms_alias" "this" {
  name          = "alias/${var.name_prefix}-keo"
  target_key_id = aws_kms_key.this.key_id
}

resource "aws_db_subnet_group" "this" {
  name       = "${var.name_prefix}-db"
  subnet_ids = var.private_data_subnets
  tags       = var.tags
}

resource "aws_security_group" "rds" {
  name   = "${var.name_prefix}-rds"
  vpc_id = var.vpc_id
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
  tags = var.tags
}

resource "aws_db_instance" "this" {
  identifier              = "${var.name_prefix}-keo"
  engine                  = "postgres"
  engine_version          = "16"
  instance_class          = var.rds_instance_class
  allocated_storage       = var.rds_allocated_storage
  storage_type            = "gp3"
  storage_encrypted       = true
  kms_key_id              = aws_kms_key.this.arn
  db_name                 = "keo"
  username                = "keo"
  password                = random_password.rds.result
  multi_az                = var.rds_multi_az
  publicly_accessible     = false
  db_subnet_group_name    = aws_db_subnet_group.this.name
  vpc_security_group_ids  = [aws_security_group.rds.id]
  backup_retention_period = var.rds_backup_retention_days
  deletion_protection     = true
  skip_final_snapshot     = false
  final_snapshot_identifier = "${var.name_prefix}-keo-final"
  tags                    = var.tags
}

resource "aws_s3_bucket" "raw"        { bucket = "${var.name_prefix}-keo-raw" }
resource "aws_s3_bucket" "derived"    { bucket = "${var.name_prefix}-keo-derived" }
resource "aws_s3_bucket" "artifacts"  { bucket = "${var.name_prefix}-keo-artifacts" }
resource "aws_s3_bucket" "logs"       { bucket = "${var.name_prefix}-keo-logs" }

resource "aws_s3_bucket_versioning" "all" {
  for_each = {
    raw       = aws_s3_bucket.raw.id
    derived   = aws_s3_bucket.derived.id
    artifacts = aws_s3_bucket.artifacts.id
    logs      = aws_s3_bucket.logs.id
  }
  bucket = each.value
  versioning_configuration { status = "Enabled" }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "all" {
  for_each = {
    raw       = aws_s3_bucket.raw.id
    derived   = aws_s3_bucket.derived.id
    artifacts = aws_s3_bucket.artifacts.id
    logs      = aws_s3_bucket.logs.id
  }
  bucket = each.value
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm     = "aws:kms"
      kms_master_key_id = aws_kms_key.this.arn
    }
  }
}

resource "aws_s3_bucket_public_access_block" "all" {
  for_each = {
    raw       = aws_s3_bucket.raw.id
    derived   = aws_s3_bucket.derived.id
    artifacts = aws_s3_bucket.artifacts.id
    logs      = aws_s3_bucket.logs.id
  }
  bucket                  = each.value
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

output "rds_endpoint"     { value = aws_db_instance.this.endpoint }
output "rds_password_arn" { value = aws_db_instance.this.master_user_secret[0].secret_arn }
output "kms_key_arn"      { value = aws_kms_key.this.arn }
output "raw_bucket"       { value = aws_s3_bucket.raw.bucket }
output "derived_bucket"   { value = aws_s3_bucket.derived.bucket }
output "artifacts_bucket" { value = aws_s3_bucket.artifacts.bucket }
output "logs_bucket"      { value = aws_s3_bucket.logs.bucket }
