# Values for the dev landing zone of the fintech domain, applied against LocalStack.

localstack_endpoint = "http://localhost:4566"
region              = "eu-central-1"

project     = "future20-fintech"
environment = "dev"
tags = {
  Owner      = "platform-team"
  CostCenter = "fintech-domain"
}

vpc_cidr             = "10.10.0.0/16"
azs                  = ["eu-central-1a", "eu-central-1b"]
public_subnet_cidr   = "10.10.0.0/24"
private_subnet_cidrs = ["10.10.1.0/24", "10.10.2.0/24"]
admin_cidrs          = ["0.0.0.0/0"] # narrow to the office / VPN range outside of the lab

ssh_public_key_path = "~/.ssh/future20_lab.pub"

bastion = { instance_type = "t3.micro", disk_gb = 20 }
app     = { count = 2, instance_type = "t3.small", disk_gb = 20, port = 8080 }
data = {
  instance_type = "t3.medium", boot_disk_gb = 20, data_disk_gb = 50, data_disk_type = "gp3",
  ports         = [8123, 9000]
}

bucket_force_destroy = true
