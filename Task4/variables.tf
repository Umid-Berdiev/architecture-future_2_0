# ---------------------------------------------------------------- identity of the deployment
variable "cloud_id" {
  description = "Yandex Cloud ID. Leave null to take it from the YC_CLOUD_ID environment variable."
  type        = string
  default     = null
}

variable "folder_id" {
  description = "Folder where all Terraform-managed resources are created. Null → YC_FOLDER_ID."
  type        = string
  default     = null
}

variable "project" {
  description = "Short project / domain name used as a prefix for every resource (letters, digits, dashes)."
  type        = string
  default     = "future20-fintech"

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,30}$", var.project))
    error_message = "project must start with a letter and contain only lowercase letters, digits and dashes."
  }
}

variable "environment" {
  description = "Environment name: dev, stage or prod. Part of resource names and labels."
  type        = string
  default     = "dev"

  validation {
    condition     = contains(["dev", "stage", "prod"], var.environment)
    error_message = "environment must be one of: dev, stage, prod."
  }
}

variable "labels" {
  description = "Extra labels attached to every resource (cost allocation per domain, owner, etc.)."
  type        = map(string)
  default     = {}
}

# ---------------------------------------------------------------- network
variable "zones" {
  description = "Availability zones for the private subnets; one subnet per zone. The first zone hosts the bastion and the data VM."
  type        = list(string)
  default     = ["ru-central1-a", "ru-central1-b"]

  validation {
    condition     = length(var.zones) >= 1 && length(var.zones) <= 3
    error_message = "zones must list between one and three availability zones."
  }
}

variable "subnet_cidrs" {
  description = "CIDR block of the private subnet in each zone (same order as `zones`)."
  type        = list(string)
  default     = ["10.10.1.0/24", "10.10.2.0/24"]
}

variable "admin_cidrs" {
  description = "Networks allowed to reach the bastion over SSH. Narrow this to your office / VPN range."
  type        = list(string)
  default     = ["0.0.0.0/0"]
}

# ---------------------------------------------------------------- compute
variable "image_family" {
  description = "Image family for all VMs (the latest image of the family is resolved at plan time)."
  type        = string
  default     = "ubuntu-2204-lts"
}

variable "platform_id" {
  description = "Compute platform of the VMs (standard-v3 = Intel Ice Lake)."
  type        = string
  default     = "standard-v3"
}

variable "preemptible" {
  description = "Create preemptible VMs (up to 24 h lifetime, much cheaper). Use only for dev / test."
  type        = bool
  default     = true
}

variable "ssh_user" {
  description = "Login created on the VMs from the SSH public key below."
  type        = string
  default     = "ubuntu"
}

variable "ssh_public_key_path" {
  description = "Path to the administrator's SSH public key injected into every VM."
  type        = string
}

variable "bastion" {
  description = "Size of the bastion host (the only VM with a public IP)."
  type = object({
    cores         = number
    core_fraction = number
    memory_gb     = number
    disk_gb       = number
  })
  default = { cores = 2, core_fraction = 20, memory_gb = 2, disk_gb = 20 }
}

variable "app" {
  description = "Application tier: `count` identical private VMs spread across the zones."
  type = object({
    count         = number
    cores         = number
    core_fraction = number
    memory_gb     = number
    disk_gb       = number
    port          = number
  })
  default = { count = 2, cores = 2, core_fraction = 20, memory_gb = 2, disk_gb = 20, port = 8080 }
}

variable "data" {
  description = "Data node (ClickHouse / staging) with a separate persistent data disk."
  type = object({
    cores          = number
    core_fraction  = number
    memory_gb      = number
    boot_disk_gb   = number
    data_disk_gb   = number
    data_disk_type = string
    ports          = list(number)
  })
  default = {
    cores        = 2, core_fraction = 20, memory_gb = 4, boot_disk_gb = 20,
    data_disk_gb = 50, data_disk_type = "network-hdd", ports = [8123, 9000]
  }
}

# ---------------------------------------------------------------- storage
variable "bucket_storage_class" {
  description = "Storage class of the lakehouse raw bucket: STANDARD or COLD."
  type        = string
  default     = "STANDARD"
}

variable "bucket_max_size_gb" {
  description = "Hard cap on the bucket size (0 = unlimited). A guard against runaway cost in dev."
  type        = number
  default     = 10
}
