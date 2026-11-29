# Задание 4. Облачная инфраструктура: IaaS и Terraform

## Состав

| Файл | Содержание |
|---|---|
| [`diagram.png`](diagram.png) / `deployment.drawio` | **Диаграмма автоматизации развёртывания**: что создаётся вручную (bootstrap), что делает инженер / конвейер, какие ресурсы управляются Terraform и как они зависят друг от друга |
| `versions.tf` | версии Terraform и провайдеров (`yandex-cloud/yandex`, `hashicorp/random`), блок `provider` |
| `main.tf` | инфраструктура: сеть, NAT gateway и таблица маршрутов, подсети по зонам, группы безопасности, сервисный аккаунт, bastion, VM приложений, узел данных с отдельным диском, бакет Object Storage |
| `variables.tf` | переменные с типами, значениями по умолчанию и проверками |
| `outputs.tf` | ключевые параметры: IP bastion, приватные IP, ID сети, подсетей, NAT, диска, имя бакета, команда `ssh -J` |
| `terraform.tfvars` | значения для среды dev домена финтеха |
| [`justification.md`](justification.md) | обоснование выбора ресурсов и параметров, декларативного подхода и IaC |
| [`plan.png`](plan.png), `plan.log` | результат `terraform init`, `validate` и `plan`: 17 ресурсов к созданию (полный вывод — в `plan.log`) |
| [`apply-attempt.png`](apply-attempt.png), `apply-attempt.log`, `destroy.log` | попытка `terraform apply` в Yandex Cloud и последующий `destroy` — см. раздел «Статус проверки» |
| [`localstack/`](localstack/README.md) | **та же landing zone на AWS-провайдере, применённая к локальному эмулятору LocalStack**: [`apply.png`](localstack/apply.png) — `Apply complete! Resources: 29 added`; своя диаграмма, конфигурация и логи |
| `.terraform.lock.hcl` | зафиксированные версии и контрольные суммы провайдеров |

Разворачивается landing zone одного домена «Будущего 2.0» в Yandex Cloud — тот «IaC-шаблон домена», который
упоминается в Заданиях 1–3.

## Как запустить

1. Подготовка (вручную, один раз): аккаунт Yandex Cloud с платёжным аккаунтом, облако и каталог; `yc init`;
   SSH-ключ (`ssh-keygen -t ed25519 -f ~/.ssh/future20_lab`); файл `~/.terraformrc` с зеркалом провайдеров:

   ```hcl
   provider_installation {
     network_mirror {
       url     = "https://terraform-mirror.yandexcloud.net/"
       include = ["registry.terraform.io/*/*"]
     }
     direct {
       exclude = ["registry.terraform.io/*/*"]
     }
   }
   ```

2. Переменные окружения (идентификаторы и токен не хранятся в репозитории):

   ```bash
   export YC_TOKEN=$(yc iam create-token)
   export YC_CLOUD_ID=$(yc config get cloud-id)
   export YC_FOLDER_ID=$(yc config get folder-id)
   ```

3. Запуск из директории `Task4`:

   ```bash
   terraform init
   terraform plan
   terraform apply
   terraform destroy   # после скриншота — лабораторная среда больше не нужна
   ```

Состояние хранится локально и исключено из git (`.gitignore`).

## Статус проверки

| Шаг | Результат |
|---|---|
| `terraform init` | провайдеры `yandex-cloud/yandex` и `hashicorp/random` установлены из зеркала; lock-файл в репозитории |
| `terraform validate` | конфигурация валидна |
| `terraform plan` | **17 ресурсов к созданию**, 0 изменений, 0 удалений — [`plan.png`](plan.png), полный вывод в `plan.log` |
| `terraform apply` | выполнен частично: созданы бесплатные ресурсы (сеть, сервисный аккаунт, роль, `random_id`); платные (NAT gateway, группы безопасности, диск, бакет, VM) отклонены облаком с `PermissionDenied: Operation is not permitted in the folder` |
| `terraform destroy` | созданные ресурсы удалены, состояние пустое — `destroy.log` |

Причина остановки `apply` — не конфигурация, а платёжный аккаунт: он привязан к облаку, но не активирован
(Billing API: `active: false`, `balance: 0`), а учебный аккаунт не позволял внести предоплату на момент сдачи.
Роль `resource-manager.clouds.owner` у оператора есть, бесплатные ресурсы создались, план полный.
Чтобы полный цикл `apply → destroy` всё же был продемонстрирован, та же архитектура описана AWS-провайдером и
применена к локальному эмулятору LocalStack — см. [`localstack/`](localstack/README.md):
`Apply complete! Resources: 29 added`, затем `Destroy complete!`. Скриншот `apply` в Yandex Cloud будет добавлен
после активации платёжного аккаунта — достаточно повторить шаг 3 из раздела «Как запустить».
