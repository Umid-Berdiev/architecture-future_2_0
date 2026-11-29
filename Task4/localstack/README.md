# Задание 4, вариант LocalStack: та же landing zone, AWS-провайдер, локальный эмулятор

Этот вариант существует потому, что `terraform apply` в Yandex Cloud был заблокирован неактивированным платёжным
аккаунтом (см. [`../README.md`](../README.md), раздел «Статус проверки»). Здесь та же архитектура домена
описана ресурсами AWS и применена к **LocalStack 4.6 (community)** — локальному эмулятору AWS API в Docker.
Результат — полноценный цикл `init → plan → apply → destroy` без облачного аккаунта и платежей.

## Состав

| Файл | Содержание |
|---|---|
| [`diagram.png`](diagram.png) / `deployment.drawio` | диаграмма автоматизации развёртывания для этого варианта: ручная подготовка (Docker, контейнер LocalStack, учётные данные-заглушки), конвейер Terraform, ресурсы под управлением Terraform и их зависимости |
| `versions.tf` | провайдеры `hashicorp/aws` и `hashicorp/random`; блок `provider "aws"` с эндпоинтами `localhost:4566` |
| `main.tf` | VPC, Internet Gateway, публичная подсеть, приватные подсети по зонам, Elastic IP + NAT Gateway, таблицы маршрутов, три группы безопасности, IAM role + instance profile, key pair, bastion, два app-инстанса, data-инстанс с отдельным EBS-томом, S3-бакет с блокировкой публичного доступа |
| `variables.tf`, `outputs.tf`, `terraform.tfvars` | переменные с проверками, выводы, значения для dev |
| `docker-compose.yml` | запуск LocalStack (`SERVICES=ec2,s3,iam,sts`) |
| [`plan.png`](plan.png), `plan.log` | `init`, `validate`, `plan`: 29 ресурсов к созданию |
| [`apply.png`](apply.png), `apply.log` | **`Apply complete! Resources: 29 added`** и выводы (IP bastion, приватные IP, ID VPC/подсетей/NAT/тома, имя бакета) |
| `destroy.log` | `Destroy complete! Resources: 29 destroyed` |

## Соответствие основному варианту

| Yandex Cloud (`../main.tf`) | AWS / LocalStack (`main.tf`) | Примечание |
|---|---|---|
| `yandex_vpc_network` | `aws_vpc` | одна сеть на домен и среду |
| `yandex_vpc_gateway` (shared egress) + `yandex_vpc_route_table` | `aws_internet_gateway` + `aws_eip` + `aws_nat_gateway` + публичная подсеть + две таблицы маршрутов | в AWS NAT требует публичную подсеть и Elastic IP |
| `yandex_vpc_subnet` × 2 | `aws_subnet` private × 2 + public × 1 | — |
| `yandex_vpc_security_group` × 3 | `aws_security_group` × 3 | те же правила: 22 от bastion, 8080 из сети, 8123/9000 от app |
| `yandex_iam_service_account` + роль | `aws_iam_role` + `aws_iam_role_policy` + `aws_iam_instance_profile` | доступ инстансов к бакету без статических ключей |
| metadata `ssh-keys` / cloud-init | `aws_key_pair` + `user_data` | — |
| `yandex_compute_instance` × 4 | `aws_instance` × 4 | bastion с публичным IP, остальные приватные |
| `yandex_compute_disk` + `secondary_disk` | `aws_ebs_volume` + `aws_volume_attachment` | том переживает пересоздание инстанса |
| `yandex_storage_bucket` | `aws_s3_bucket` + `public_access_block` + `versioning` | — |

Обоснование размеров, NAT и подхода IaC — общее, см. [`../justification.md`](../justification.md).

## Как воспроизвести

```bash
docker compose up -d
terraform init && terraform validate
terraform plan -out=lab.tfplan
terraform apply lab.tfplan
terraform destroy -auto-approve
docker compose down
```

Ограничение эмулятора: LocalStack создаёт объекты API (инстансы, тома, сети), но не запускает реальные виртуальные
машины, поэтому вариант подтверждает корректность конфигурации, графа зависимостей и жизненного цикла, а не
производительность. Образ `localstack/localstack:latest` с конца 2025 года требует лицензионный токен — используется
community-тег `4.6`.
