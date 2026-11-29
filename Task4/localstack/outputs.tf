output "vpc_id" {
  description = "ID of the domain VPC"
  value       = aws_vpc.this.id
}

output "public_subnet_id" {
  description = "Public subnet (bastion, NAT gateway)"
  value       = aws_subnet.public.id
}

output "private_subnet_ids" {
  description = "Private subnet IDs by availability zone"
  value       = { for az, s in aws_subnet.private : az => s.id }
}

output "nat_gateway_id" {
  description = "NAT gateway used by the private subnets"
  value       = aws_nat_gateway.this.id
}

output "nat_public_ip" {
  description = "Elastic IP of the NAT gateway"
  value       = aws_eip.nat.public_ip
}

output "bastion_public_ip" {
  description = "Public IP of the bastion (the only entry point)"
  value       = aws_instance.bastion.public_ip
}

output "app_private_ips" {
  description = "Private IPs of the application instances"
  value       = [for i in aws_instance.app : i.private_ip]
}

output "data_private_ip" {
  description = "Private IP of the data node"
  value       = aws_instance.data.private_ip
}

output "data_volume_id" {
  description = "ID of the persistent data volume attached to the data node"
  value       = aws_ebs_volume.data.id
}

output "instance_profile" {
  description = "IAM instance profile attached to the application and data instances"
  value       = aws_iam_instance_profile.vm.name
}

output "lakehouse_bucket" {
  description = "S3 bucket for lakehouse raw data"
  value       = aws_s3_bucket.raw.bucket
}

output "ssh_via_bastion" {
  description = "How to reach a private instance through the bastion"
  value       = "ssh -J ubuntu@${aws_instance.bastion.public_ip} ubuntu@${aws_instance.data.private_ip}"
}
