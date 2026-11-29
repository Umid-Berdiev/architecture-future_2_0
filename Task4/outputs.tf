output "network_id" {
  description = "ID of the domain network"
  value       = yandex_vpc_network.this.id
}

output "subnet_ids" {
  description = "Private subnet IDs by availability zone"
  value       = { for z, s in yandex_vpc_subnet.private : z => s.id }
}

output "nat_gateway_id" {
  description = "ID of the shared NAT gateway used by the private subnets"
  value       = yandex_vpc_gateway.nat.id
}

output "bastion_public_ip" {
  description = "Public IP of the bastion (the only entry point)"
  value       = yandex_compute_instance.bastion.network_interface[0].nat_ip_address
}

output "bastion_private_ip" {
  description = "Private IP of the bastion"
  value       = yandex_compute_instance.bastion.network_interface[0].ip_address
}

output "app_private_ips" {
  description = "Private IPs of the application VMs"
  value       = [for vm in yandex_compute_instance.app : vm.network_interface[0].ip_address]
}

output "data_private_ip" {
  description = "Private IP of the data node"
  value       = yandex_compute_instance.data.network_interface[0].ip_address
}

output "data_disk_id" {
  description = "ID of the persistent data disk attached to the data node"
  value       = yandex_compute_disk.data.id
}

output "vm_service_account_id" {
  description = "Service account attached to the application and data VMs"
  value       = yandex_iam_service_account.vm.id
}

output "lakehouse_bucket" {
  description = "Object Storage bucket for lakehouse raw data"
  value       = yandex_storage_bucket.raw.bucket
}

output "ssh_via_bastion" {
  description = "How to reach a private VM through the bastion"
  value       = "ssh -J ${var.ssh_user}@${yandex_compute_instance.bastion.network_interface[0].nat_ip_address} ${var.ssh_user}@${yandex_compute_instance.data.network_interface[0].ip_address}"
}
