terraform {
  required_version = ">= 1.7.0"
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 5.50" }
  }
}

provider "aws" {
  region = "us-east-1"
  default_tags {
    tags = {
      Project     = "keo"
      Environment = "staging"
      ManagedBy   = "terraform"
    }
  }
}

locals {
  name_prefix = "keo-staging"
  tags        = { Project = "keo", Environment = "staging" }
}

module "network" {
  source      = "../../modules/network"
  name_prefix = local.name_prefix
  cidr_block  = "10.50.0.0/16"
  az_count    = 2
  tags        = local.tags
}

module "data" {
  source                 = "../../modules/data"
  name_prefix            = local.name_prefix
  vpc_id                 = module.network.vpc_id
  private_data_subnets   = module.network.private_data_subnets
  rds_instance_class     = "db.r6g.large"
  rds_allocated_storage  = 200
  rds_multi_az           = true
  rds_backup_retention_days = 14
  tags                   = local.tags
}

module "compute" {
  source              = "../../modules/compute"
  name_prefix         = local.name_prefix
  vpc_id              = module.network.vpc_id
  private_app_subnets = module.network.private_app_subnets
  public_subnets      = module.network.public_subnet_ids
  tags                = local.tags
}

module "observability" {
  source             = "../../modules/observability"
  name_prefix        = local.name_prefix
  log_retention_days = 90
  tags               = local.tags
}

module "cost_control" {
  source             = "../../modules/cost-control"
  name_prefix        = local.name_prefix
  monthly_budget_usd = 800
  alert_emails       = ["oncall@knowledge-elasticity.org"]
}
