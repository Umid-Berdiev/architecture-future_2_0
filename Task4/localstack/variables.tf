# ---------------------------------------------------------------- emulator
variable "localstack_endpoint" {
  description = "URL of the LocalStack edge endpoint."
  type        = string
  default     = "http://localhost:4566"
}

variable "region" {
  description = "AWS region name used by the emulator (any valid region)."
  type        = string
  default     = "eu-central-1"
}

# ---------------------------------------------------------------- identity of the deployment
variable "project" {
  description = "Short project / domain name used as a prefix for every resource."
  type        = string
  default     = "future20-fintech"

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,30}$", var.project))
    error_message = "project must start with a letter and contain only lowercase letters, digits and dashes."
  }
}

variable "environment" {
  description = "Environment name: dev, stage or prod."
  type        = string
  default     = "dev"

  validation {
    condition     = contains(["dev", "stage", "prod"], var.environment)
    error_message = "environment must be one of: dev, stage, prod."
  }
}

variable "tags" {
  description = "Extra tags attached to every resource."
  type        = map(string)
  default     = {}
}

# ---------------------------------------------------------------- network
variable "vpc_cidr" {
  description = "CIDR block of the domain VPC."
  type        = string
  default     = "10.10.0.0/16"
}

variable "azs" {
  description = "Availability zones for the private subnets (one subnet per zone); the first one also hosts the public subnet."
  type        = list(string)
  default     = ["eu-central-1a", "eu-central-1b"]

  validation {
    condition     = length(var.azs) >= 1 && length(var.azs) <= 3
    error_message = "azs must list between one and three availability zones."
  }
}

variable "public_subnet_cidr" {
  description = "CIDR of the public subnet (bastion, NAT gateway)."
  type        = string
  default     = "10.10.0.0/24"
}

variable "private_subnet_cidrs" {
  description = "CIDRs of the private subnets, same order as `azs`."
  type        = list(string)
  default     = ["10.10.1.0/24", "10.10.2.0/24"]
}

variable "admin_cidrs" {
  description = "Networks allowed to SSH to the bastion."
  type        = list(string)
  default     = ["0.0.0.0/0"]
}

# ---------------------------------------------------------------- compute
variable "ami_id" {
  description = "AMI for all instances. Null → the most recent image the emulator advertises."
  type        = string
  default     = null
}

variable "ssh_public_key_path" {
  description = "Administrator's SSH public key, registered as an EC2 key pair."
  type        = string
}

variable "bastion" {
  description = "Bastion host size."
  type = object({
    instance_type = string
    disk_gb       = number
  })
  default = { instance_type = "t3.micro", disk_gb = 20 }
}

variable "app" {
  description = "Application tier: `count` identical private instances spread across the zones."
  type = object({
    count         = number
    instance_type = string
    disk_gb       = number
    port          = number
  })
  default = { count = 2, instance_type = "t3.small", disk_gb = 20, port = 8080 }
}

variable "data" {
  description = "Data node with a separate EBS data volume."
  type = object({
    instance_type  = string
    boot_disk_gb   = number
    data_disk_gb   = number
    data_disk_type = string
    ports          = list(number)
  })
  default = {
    instance_type = "t3.medium", boot_disk_gb = 20, data_disk_gb = 50, data_disk_type = "gp3",
    ports         = [8123, 9000]
  }
}

# ---------------------------------------------------------------- storage
variable "bucket_force_destroy" {
  description = "Allow `terraform destroy` to delete a non-empty bucket (dev only)."
  type        = bool
  default     = true
}
