# Provider and Terraform version pins. Providers are fetched from the Yandex Cloud mirror
# (see ~/.terraformrc in README.md), so no direct access to registry.terraform.io is needed.
terraform {
  required_version = ">= 1.5.0"

  required_providers {
    yandex = {
      source  = "yandex-cloud/yandex"
      version = ">= 0.130.0"
    }
    random = {
      source  = "hashicorp/random"
      version = ">= 3.5.0"
    }
  }
}

# Authentication: the provider reads YC_TOKEN (IAM token from `yc iam create-token`),
# and YC_CLOUD_ID / YC_FOLDER_ID from the environment when the variables below are null.
provider "yandex" {
  cloud_id  = var.cloud_id
  folder_id = var.folder_id
  zone      = var.zones[0]
}
