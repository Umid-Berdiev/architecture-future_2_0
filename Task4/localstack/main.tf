# One domain landing zone of "Future 2.0", AWS flavour, applied against LocalStack.
# Mirrors Task4/main.tf (Yandex Cloud): network with private subnets per zone, NAT for egress, security groups,
# a bastion with a public IP, private application instances, a data instance with its own volume, an IAM role
# for the instances and an S3 bucket for lakehouse raw data.

locals {
  name            = "${var.project}-${var.environment}"
  tags            = merge({ Project = var.project, Environment = var.environment, ManagedBy = "terraform" }, var.tags)
  private_subnets = { for i, az in var.azs : az => var.private_subnet_cidrs[i] }
  user_data       = <<-EOT
    #cloud-config
    users:
      - name: ubuntu
        groups: sudo
        shell: /bin/bash
        sudo: ['ALL=(ALL) NOPASSWD:ALL']
        ssh_authorized_keys:
          - ${trimspace(file(pathexpand(var.ssh_public_key_path)))}
  EOT
}

# ---------------------------------------------------------------- image
data "aws_ami" "os" {
  most_recent = true
  owners      = ["amazon"]

  filter {
    name   = "name"
    values = ["*"]
  }
}

locals {
  ami_id = coalesce(var.ami_id, data.aws_ami.os.id)
}

# ---------------------------------------------------------------- network
resource "aws_vpc" "this" {
  cidr_block           = var.vpc_cidr
  enable_dns_support   = true
  enable_dns_hostnames = true
  tags                 = merge(local.tags, { Name = "${local.name}-vpc" })
}

resource "aws_internet_gateway" "this" {
  vpc_id = aws_vpc.this.id
  tags   = merge(local.tags, { Name = "${local.name}-igw" })
}

# Public subnet: hosts the NAT gateway and the bastion.
resource "aws_subnet" "public" {
  vpc_id                  = aws_vpc.this.id
  cidr_block              = var.public_subnet_cidr
  availability_zone       = var.azs[0]
  map_public_ip_on_launch = true
  tags                    = merge(local.tags, { Name = "${local.name}-subnet-public", Tier = "public" })
}

resource "aws_subnet" "private" {
  for_each = local.private_subnets

  vpc_id            = aws_vpc.this.id
  cidr_block        = each.value
  availability_zone = each.key
  tags              = merge(local.tags, { Name = "${local.name}-subnet-${each.key}", Tier = "private" })
}

resource "aws_eip" "nat" {
  domain = "vpc"
  tags   = merge(local.tags, { Name = "${local.name}-nat-eip" })
}

# NAT gateway: egress for the private subnets, no inbound connections from the Internet.
resource "aws_nat_gateway" "this" {
  allocation_id = aws_eip.nat.id
  subnet_id     = aws_subnet.public.id
  tags          = merge(local.tags, { Name = "${local.name}-nat" })

  depends_on = [aws_internet_gateway.this]
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.this.id
  tags   = merge(local.tags, { Name = "${local.name}-rt-public" })

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.this.id
  }
}

resource "aws_route_table_association" "public" {
  subnet_id      = aws_subnet.public.id
  route_table_id = aws_route_table.public.id
}

resource "aws_route_table" "private" {
  vpc_id = aws_vpc.this.id
  tags   = merge(local.tags, { Name = "${local.name}-rt-private" })

  route {
    cidr_block     = "0.0.0.0/0"
    nat_gateway_id = aws_nat_gateway.this.id
  }
}

resource "aws_route_table_association" "private" {
  for_each = aws_subnet.private

  subnet_id      = each.value.id
  route_table_id = aws_route_table.private.id
}

# ---------------------------------------------------------------- security groups
resource "aws_security_group" "bastion" {
  name        = "${local.name}-sg-bastion"
  description = "SSH from administrators, unrestricted egress"
  vpc_id      = aws_vpc.this.id
  tags        = merge(local.tags, { Name = "${local.name}-sg-bastion" })

  ingress {
    description = "SSH from admin networks"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = var.admin_cidrs
  }
  egress {
    description = "Any egress"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_security_group" "app" {
  name        = "${local.name}-sg-app"
  description = "Application tier: SSH from bastion, app port from inside the VPC"
  vpc_id      = aws_vpc.this.id
  tags        = merge(local.tags, { Name = "${local.name}-sg-app" })

  ingress {
    description     = "SSH from bastion"
    from_port       = 22
    to_port         = 22
    protocol        = "tcp"
    security_groups = [aws_security_group.bastion.id]
  }
  ingress {
    description = "Application port from the domain network"
    from_port   = var.app.port
    to_port     = var.app.port
    protocol    = "tcp"
    cidr_blocks = [var.vpc_cidr]
  }
  ingress {
    description = "Traffic between app nodes"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    self        = true
  }
  egress {
    description = "Any egress (through NAT)"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_security_group" "data" {
  name        = "${local.name}-sg-data"
  description = "Data tier: SSH from bastion, data ports from the app tier only"
  vpc_id      = aws_vpc.this.id
  tags        = merge(local.tags, { Name = "${local.name}-sg-data" })

  ingress {
    description     = "SSH from bastion"
    from_port       = 22
    to_port         = 22
    protocol        = "tcp"
    security_groups = [aws_security_group.bastion.id]
  }
  dynamic "ingress" {
    for_each = toset(var.data.ports)
    content {
      description     = "Data port ${ingress.value} from the app tier"
      from_port       = ingress.value
      to_port         = ingress.value
      protocol        = "tcp"
      security_groups = [aws_security_group.app.id]
    }
  }
  egress {
    description = "Any egress (through NAT)"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

# ---------------------------------------------------------------- identity for the instances
resource "aws_iam_role" "vm" {
  name = "${local.name}-role-vm"
  tags = local.tags

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "ec2.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy" "vm_bucket" {
  name = "${local.name}-policy-lakehouse-raw"
  role = aws_iam_role.vm.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = ["s3:ListBucket", "s3:GetObject", "s3:PutObject", "s3:DeleteObject"]
      Resource = [aws_s3_bucket.raw.arn, "${aws_s3_bucket.raw.arn}/*"]
    }]
  })
}

resource "aws_iam_instance_profile" "vm" {
  name = "${local.name}-profile-vm"
  role = aws_iam_role.vm.name
}

resource "aws_key_pair" "admin" {
  key_name   = "${local.name}-admin"
  public_key = trimspace(file(pathexpand(var.ssh_public_key_path)))
  tags       = local.tags
}

# ---------------------------------------------------------------- compute: bastion
resource "aws_instance" "bastion" {
  ami                         = local.ami_id
  instance_type               = var.bastion.instance_type
  subnet_id                   = aws_subnet.public.id
  associate_public_ip_address = true # the only public IP in the landing zone
  vpc_security_group_ids      = [aws_security_group.bastion.id]
  key_name                    = aws_key_pair.admin.key_name
  user_data                   = local.user_data
  tags                        = merge(local.tags, { Name = "${local.name}-bastion", Tier = "bastion" })

  root_block_device {
    volume_size = var.bastion.disk_gb
    volume_type = "gp3"
  }
}

# ---------------------------------------------------------------- compute: application tier
resource "aws_instance" "app" {
  count = var.app.count

  ami                         = local.ami_id
  instance_type               = var.app.instance_type
  subnet_id                   = aws_subnet.private[var.azs[count.index % length(var.azs)]].id
  associate_public_ip_address = false # private: egress only through the NAT gateway
  vpc_security_group_ids      = [aws_security_group.app.id]
  iam_instance_profile        = aws_iam_instance_profile.vm.name
  key_name                    = aws_key_pair.admin.key_name
  user_data                   = local.user_data
  tags                        = merge(local.tags, { Name = "${local.name}-app-${count.index + 1}", Tier = "app" })

  root_block_device {
    volume_size = var.app.disk_gb
    volume_type = "gp3"
  }
}

# ---------------------------------------------------------------- compute: data node with its own volume
resource "aws_instance" "data" {
  ami                         = local.ami_id
  instance_type               = var.data.instance_type
  subnet_id                   = aws_subnet.private[var.azs[0]].id
  associate_public_ip_address = false
  vpc_security_group_ids      = [aws_security_group.data.id]
  iam_instance_profile        = aws_iam_instance_profile.vm.name
  key_name                    = aws_key_pair.admin.key_name
  user_data                   = local.user_data
  tags                        = merge(local.tags, { Name = "${local.name}-data", Tier = "data" })

  root_block_device {
    volume_size = var.data.boot_disk_gb
    volume_type = "gp3"
  }
}

# The data volume lives on its own so that the instance can be recreated without losing data.
resource "aws_ebs_volume" "data" {
  availability_zone = var.azs[0]
  size              = var.data.data_disk_gb
  type              = var.data.data_disk_type
  tags              = merge(local.tags, { Name = "${local.name}-data-volume", Tier = "data" })
}

resource "aws_volume_attachment" "data" {
  device_name = "/dev/sdf"
  volume_id   = aws_ebs_volume.data.id
  instance_id = aws_instance.data.id
}

# ---------------------------------------------------------------- object storage: lakehouse raw
resource "random_id" "bucket" {
  byte_length = 3
}

resource "aws_s3_bucket" "raw" {
  bucket        = "${local.name}-lakehouse-raw-${random_id.bucket.hex}"
  force_destroy = var.bucket_force_destroy
  tags          = merge(local.tags, { Name = "${local.name}-lakehouse-raw" })
}

resource "aws_s3_bucket_public_access_block" "raw" {
  bucket                  = aws_s3_bucket.raw.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_versioning" "raw" {
  bucket = aws_s3_bucket.raw.id
  versioning_configuration {
    status = "Suspended"
  }
}
