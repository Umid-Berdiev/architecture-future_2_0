# Values for the dev landing zone of the fintech domain.
# cloud_id and folder_id are intentionally not set here: they come from YC_CLOUD_ID / YC_FOLDER_ID
# in the environment, so that the repository stays free of account identifiers.

project     = "future20-fintech"
environment = "dev"
labels = {
  owner       = "platform-team"
  cost_center = "fintech-domain"
}

zones        = ["ru-central1-a", "ru-central1-b"]
subnet_cidrs = ["10.10.1.0/24", "10.10.2.0/24"]
admin_cidrs  = ["0.0.0.0/0"] # narrow to the office / VPN range outside of the lab

image_family = "ubuntu-2204-lts"
platform_id  = "standard-v3"
preemptible  = true # lab run: cheap, destroyed right after the screenshot

ssh_user            = "ubuntu"
ssh_public_key_path = "~/.ssh/future20_lab.pub"

bastion = { cores = 2, core_fraction = 20, memory_gb = 2, disk_gb = 20 }
app     = { count = 2, cores = 2, core_fraction = 20, memory_gb = 2, disk_gb = 20, port = 8080 }
data = {
  cores        = 2, core_fraction = 20, memory_gb = 4, boot_disk_gb = 20,
  data_disk_gb = 50, data_disk_type = "network-hdd", ports = [8123, 9000]
}

bucket_storage_class = "STANDARD"
bucket_max_size_gb   = 10
