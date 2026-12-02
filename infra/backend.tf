terraform {
  required_version = ">= 1.10"
  backend "s3" {
    bucket       = "foundry-tfstate-vinsl"
    key          = "infra/terraform.tfstate"
    region       = "eu-west-3"
    encrypt      = true
    use_lockfile = true
  }
}
