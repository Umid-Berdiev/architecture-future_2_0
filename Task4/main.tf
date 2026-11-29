# One domain landing zone of "Future 2.0" on Yandex Cloud (IaaS):
# network with a private subnet per zone, NAT gateway for egress, security groups, a bastion with a
# public IP, private application VMs, a data VM with its own data disk, a service account for the VMs
# and an Object Storage bucket for lakehouse raw data. Everything below is created by Terraform; the
# cloud, folder, billing, SSH key and the operator's credentials are prepared manually (see diagram.png).

locals {
  name   = "${var.project}-${var.environment}"
  labels = merge({ project = var.project, environment = var.environment, managed_by = "terraform" }, var.labels)
  # zone → cidr, in the order given in variables
  subnets = { for i, z in var.zones : z => var.subnet_cidrs[i] }
  # cloud-init: create the admin user with the SSH key and allow serial console login via the key
  user_data = <<-EOT
    #cloud-config
    users:
      - name: ${var.ssh_user}
        groups: sudo
        shell: /bin/bash
        sudo: ['ALL=(ALL) NOPASSWD:ALL']
        ssh_authorized_keys:
          - ${trimspace(file(pathexpand(var.ssh_public_key_path)))}
  EOT
}

# ---------------------------------------------------------------- image
data "yandex_compute_image" "os" {
  family = var.image_family
}

# ---------------------------------------------------------------- network
resource "yandex_vpc_network" "this" {
  name        = "${local.name}-net"
  description = "Network of the ${var.project} domain (${var.environment})"
  labels      = local.labels
}

# Egress for private VMs: a shared NAT gateway and a default route through it.
resource "yandex_vpc_gateway" "nat" {
  name   = "${local.name}-nat"
  labels = local.labels
  shared_egress_gateway {}
}

resource "yandex_vpc_route_table" "private" {
  name       = "${local.name}-rt-private"
  network_id = yandex_vpc_network.this.id
  labels     = local.labels

  static_route {
    destination_prefix = "0.0.0.0/0"
    gateway_id         = yandex_vpc_gateway.nat.id
  }
}

resource "yandex_vpc_subnet" "private" {
  for_each = local.subnets

  name           = "${local.name}-subnet-${each.key}"
  zone           = each.key
  network_id     = yandex_vpc_network.this.id
  v4_cidr_blocks = [each.value]
  route_table_id = yandex_vpc_route_table.private.id
  labels         = local.labels
}

# ---------------------------------------------------------------- security groups
resource "yandex_vpc_security_group" "bastion" {
  name        = "${local.name}-sg-bastion"
  description = "SSH from administrators, unrestricted egress"
  network_id  = yandex_vpc_network.this.id
  labels      = local.labels

  ingress {
    description    = "SSH from admin networks"
    protocol       = "TCP"
    port           = 22
    v4_cidr_blocks = var.admin_cidrs
  }
  egress {
    description    = "Any egress"
    protocol       = "ANY"
    v4_cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "yandex_vpc_security_group" "app" {
  name        = "${local.name}-sg-app"
  description = "Application tier: SSH from bastion, app port from inside the network"
  network_id  = yandex_vpc_network.this.id
  labels      = local.labels

  ingress {
    description       = "SSH from bastion"
    protocol          = "TCP"
    port              = 22
    security_group_id = yandex_vpc_security_group.bastion.id
  }
  ingress {
    description    = "Application port from the domain network"
    protocol       = "TCP"
    port           = var.app.port
    v4_cidr_blocks = values(local.subnets)
  }
  ingress {
    description       = "Health checks and traffic between app nodes"
    protocol          = "ANY"
    predefined_target = "self_security_group"
  }
  egress {
    description    = "Any egress (through NAT)"
    protocol       = "ANY"
    v4_cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "yandex_vpc_security_group" "data" {
  name        = "${local.name}-sg-data"
  description = "Data tier: SSH from bastion, data ports from the app tier only"
  network_id  = yandex_vpc_network.this.id
  labels      = local.labels

  ingress {
    description       = "SSH from bastion"
    protocol          = "TCP"
    port              = 22
    security_group_id = yandex_vpc_security_group.bastion.id
  }
  dynamic "ingress" {
    for_each = toset(var.data.ports)
    content {
      description       = "Data port ${ingress.value} from the app tier"
      protocol          = "TCP"
      port              = ingress.value
      security_group_id = yandex_vpc_security_group.app.id
    }
  }
  egress {
    description    = "Any egress (through NAT)"
    protocol       = "ANY"
    v4_cidr_blocks = ["0.0.0.0/0"]
  }
}

# ---------------------------------------------------------------- identity for the VMs
resource "yandex_iam_service_account" "vm" {
  name        = "${local.name}-sa-vm"
  description = "Service account attached to the VMs: access to the lakehouse bucket"
}

resource "yandex_resourcemanager_folder_iam_member" "vm_storage" {
  folder_id = coalesce(var.folder_id, data.yandex_client_config.me.folder_id)
  role      = "storage.editor"
  member    = "serviceAccount:${yandex_iam_service_account.vm.id}"
}

data "yandex_client_config" "me" {}

# ---------------------------------------------------------------- compute: bastion
resource "yandex_compute_instance" "bastion" {
  name        = "${local.name}-bastion"
  hostname    = "${local.name}-bastion"
  platform_id = var.platform_id
  zone        = var.zones[0]
  labels      = merge(local.labels, { tier = "bastion" })

  resources {
    cores         = var.bastion.cores
    core_fraction = var.bastion.core_fraction
    memory        = var.bastion.memory_gb
  }

  boot_disk {
    initialize_params {
      image_id = data.yandex_compute_image.os.id
      size     = var.bastion.disk_gb
      type     = "network-hdd"
    }
  }

  network_interface {
    subnet_id          = yandex_vpc_subnet.private[var.zones[0]].id
    nat                = true # the only public IP in the landing zone
    security_group_ids = [yandex_vpc_security_group.bastion.id]
  }

  scheduling_policy {
    preemptible = var.preemptible
  }

  metadata = {
    user-data          = local.user_data
    serial-port-enable = "1"
  }
}

# ---------------------------------------------------------------- compute: application tier
resource "yandex_compute_instance" "app" {
  count = var.app.count

  name        = "${local.name}-app-${count.index + 1}"
  hostname    = "${local.name}-app-${count.index + 1}"
  platform_id = var.platform_id
  zone        = var.zones[count.index % length(var.zones)]
  labels      = merge(local.labels, { tier = "app" })

  service_account_id = yandex_iam_service_account.vm.id

  resources {
    cores         = var.app.cores
    core_fraction = var.app.core_fraction
    memory        = var.app.memory_gb
  }

  boot_disk {
    initialize_params {
      image_id = data.yandex_compute_image.os.id
      size     = var.app.disk_gb
      type     = "network-hdd"
    }
  }

  network_interface {
    subnet_id          = yandex_vpc_subnet.private[var.zones[count.index % length(var.zones)]].id
    nat                = false # private: egress only through the NAT gateway
    security_group_ids = [yandex_vpc_security_group.app.id]
  }

  scheduling_policy {
    preemptible = var.preemptible
  }

  metadata = {
    user-data          = local.user_data
    serial-port-enable = "1"
  }
}

# ---------------------------------------------------------------- compute: data node with its own disk
resource "yandex_compute_disk" "data" {
  name   = "${local.name}-data-disk"
  zone   = var.zones[0]
  type   = var.data.data_disk_type
  size   = var.data.data_disk_gb
  labels = merge(local.labels, { tier = "data" })
}

resource "yandex_compute_instance" "data" {
  name        = "${local.name}-data"
  hostname    = "${local.name}-data"
  platform_id = var.platform_id
  zone        = var.zones[0]
  labels      = merge(local.labels, { tier = "data" })

  service_account_id = yandex_iam_service_account.vm.id

  resources {
    cores         = var.data.cores
    core_fraction = var.data.core_fraction
    memory        = var.data.memory_gb
  }

  boot_disk {
    initialize_params {
      image_id = data.yandex_compute_image.os.id
      size     = var.data.boot_disk_gb
      type     = "network-hdd"
    }
  }

  # The data disk lives on its own so that the VM can be recreated without losing data.
  secondary_disk {
    disk_id     = yandex_compute_disk.data.id
    device_name = "data"
    auto_delete = false
  }

  network_interface {
    subnet_id          = yandex_vpc_subnet.private[var.zones[0]].id
    nat                = false
    security_group_ids = [yandex_vpc_security_group.data.id]
  }

  scheduling_policy {
    preemptible = var.preemptible
  }

  metadata = {
    user-data          = local.user_data
    serial-port-enable = "1"
  }
}

# ---------------------------------------------------------------- object storage: lakehouse raw
resource "random_id" "bucket" {
  byte_length = 3
}

resource "yandex_storage_bucket" "raw" {
  bucket                = "${local.name}-lakehouse-raw-${random_id.bucket.hex}" # bucket names are global
  folder_id             = coalesce(var.folder_id, data.yandex_client_config.me.folder_id)
  max_size              = var.bucket_max_size_gb * 1024 * 1024 * 1024
  default_storage_class = var.bucket_storage_class
  force_destroy         = true # dev: allow `terraform destroy` to remove a non-empty bucket

  anonymous_access_flags {
    read = false
    list = false
  }

  versioning {
    enabled = false
  }
}
