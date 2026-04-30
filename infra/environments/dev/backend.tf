terraform {
  backend "s3" {
    bucket         = "keo-tfstate"  # update via bootstrap output
    key            = "environments/dev/terraform.tfstate"
    region         = "us-east-1"
    dynamodb_table = "keo-terraform-lock"
    encrypt        = true
  }
}
