terraform {
  backend "s3" {
    bucket         = "keo-tfstate"
    key            = "environments/prod/terraform.tfstate"
    region         = "us-east-1"
    dynamodb_table = "keo-terraform-lock"
    encrypt        = true
  }
}
