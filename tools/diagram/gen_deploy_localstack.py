"""Draw the deployment automation diagram of the LocalStack variant of Task 4 (AWS provider against a local
AWS emulator). Same structure as gen_deploy.py; resource names follow Task4/localstack/main.tf.

    python3 tools/diagram/gen_deploy_localstack.py Task4/localstack
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dfd_lib import Diagram  # noqa: E402
from gen_deploy import S_GROUP, S_SUB, S_DEP, S_FLOW, S_MAN, MANUAL, TF, TOOL, OUTSIDE, box, dep, esc  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else "Task4/localstack"
os.makedirs(OUT, exist_ok=True)


def build():
    d = Diagram()
    p = d.page("deployment-localstack")
    p.title("Диаграмма автоматизации развёртывания — вариант LocalStack: та же landing zone домена, AWS-провайдер, "
            "локальный эмулятор", w=1700)
    p.text("<i>Серое — подготавливается вручную; жёлтое — рабочее место инженера; синее — ресурсы, которыми управляет "
           "Terraform (Task4/localstack/main.tf); белое — вне рамок. Синие стрелки — зависимости в графе Terraform; "
           "красные — ход выполнения. Эмулятор принимает вызовы AWS API и хранит состояние ресурсов в памяти "
           "контейнера — платёжный аккаунт не нужен.</i>", 20, 40, 1700, 36)

    # ---- manual
    p.vertex(None, "Подготавливается вручную (один раз)", S_GROUP.format(fill="#FAFAFA", stroke="#999999", dash=1),
             20, 100, 340, 480)
    box(p, "docker", "Docker Desktop", "запущенный демон Docker", 40, 140, w=300, kind=MANUAL)
    box(p, "ls", "Контейнер LocalStack", "docker compose up -d; порт 4566; SERVICES=ec2,s3,iam,sts", 40, 210, w=300,
        h=56, kind=MANUAL)
    box(p, "creds", "Учётные данные-заглушки", "access_key/secret_key = test; endpoints → localhost:4566", 40, 280,
        w=300, h=56, kind=MANUAL)
    box(p, "sshkey", "SSH-ключ администратора", "ssh-keygen; публичная часть → aws_key_pair", 40, 350, w=300,
        kind=MANUAL)
    box(p, "mirror", "Зеркало провайдеров ~/.terraformrc", "hashicorp/aws и random из terraform-mirror.yandexcloud.net",
        40, 420, w=300, h=56, kind=MANUAL)
    box(p, "state", "Remote state (опц.)", "в задании — локальный state", 40, 490, w=300, kind=MANUAL)

    # ---- workstation
    p.vertex(None, "Рабочее место инженера / CI-конвейер", S_GROUP.format(fill="#FFFBE6", stroke="#D6B656", dash=0),
             400, 100, 300, 480)
    box(p, "code", "Код инфраструктуры", "versions.tf · variables.tf · main.tf · outputs.tf · terraform.tfvars", 420,
        140, w=260, h=64, kind=TOOL)
    box(p, "init", "terraform init", "провайдеры aws, random из зеркала; lock-файл", 420, 220, w=260, kind=TOOL)
    box(p, "plan", "terraform plan", "граф ресурсов, diff с состоянием", 420, 292, w=260, kind=TOOL)
    box(p, "apply", "terraform apply", "вызовы AWS API → LocalStack", 420, 364, w=260, kind=TOOL)
    box(p, "statef", "terraform.tfstate", "локально, в .gitignore; outputs", 420, 436, w=260, kind=TOOL)
    box(p, "destroy", "terraform destroy", "снос; затем docker compose down", 420, 508, w=260, kind=TOOL)

    # ---- terraform-managed
    p.vertex(None, "Управляется Terraform — эмулируемый аккаунт AWS (LocalStack)",
             S_GROUP.format(fill="#F3F8FE", stroke="#6C8EBF", dash=0), 740, 100, 960, 600)
    box(p, "ami", "data: aws_ami", "актуальный образ эмулятора", 760, 140, w=180, h=50)
    box(p, "role", "IAM role + instance profile", "aws_iam_role, policy на бакет, aws_iam_instance_profile", 960, 140,
        w=260, h=50)
    box(p, "kp", "aws_key_pair", "публичный SSH-ключ", 1240, 140, w=150, h=50)
    box(p, "bucket", "S3: lakehouse-raw", "aws_s3_bucket + public_access_block + versioning; random_id", 1410, 140,
        w=270, h=50)

    box(p, "vpc", "VPC 10.10.0.0/16", "aws_vpc", 760, 230, w=180, h=50)
    box(p, "igw", "Internet Gateway", "aws_internet_gateway", 960, 230, w=180, h=50)
    box(p, "eip", "Elastic IP", "aws_eip (vpc)", 1160, 230, w=130, h=50)
    box(p, "nat", "NAT Gateway", "aws_nat_gateway в публичной подсети", 1310, 230, w=190, h=50)
    box(p, "rtpub", "RT public → IGW", "aws_route_table + association", 1520, 230, w=160, h=50)

    p.vertex(None, "Подсети", S_SUB.format(stroke="#6C8EBF"), 760, 310, 640, 90)
    box(p, "snp", "Subnet public 10.10.0.0/24", "zone a; map_public_ip; bastion, NAT", 770, 334, w=200, h=56)
    box(p, "sna", "Subnet private a 10.10.1.0/24", "RT private → NAT", 980, 334, w=200, h=56)
    box(p, "snb", "Subnet private b 10.10.2.0/24", "RT private → NAT", 1190, 334, w=200, h=56)
    box(p, "rtprv", "RT private → NAT", "aws_route_table + associations", 1430, 334, w=250, h=56)

    p.vertex(None, "Группы безопасности", S_SUB.format(stroke="#6C8EBF"), 760, 420, 640, 80)
    box(p, "sgb", "SG bastion", "22 от admin_cidrs; egress any", 770, 442, w=200, h=50)
    box(p, "sga", "SG app", "22 от SG bastion; 8080 из VPC; self", 980, 442, w=200, h=50)
    box(p, "sgd", "SG data", "22 от SG bastion; 8123, 9000 от SG app", 1190, 442, w=200, h=50)

    p.vertex(None, "Инстансы EC2 (cloud-init: пользователь + SSH-ключ)", S_SUB.format(stroke="#6C8EBF"), 760, 520, 920,
             160)
    box(p, "bastion", "bastion — публичный IP", "t3.micro, root 20 ГБ gp3; public subnet", 770, 560, w=210, h=60)
    box(p, "app1", "app-1 (приватный)", "t3.small, 20 ГБ; zone a; instance profile", 1000, 560, w=210, h=60)
    box(p, "app2", "app-2 (приватный)", "t3.small, 20 ГБ; zone b; instance profile", 1230, 560, w=210, h=60)
    box(p, "datavm", "data (приватный)", "t3.medium, 20 ГБ; zone a", 1460, 560, w=210, h=60)
    box(p, "vol", "EBS data 50 ГБ gp3", "aws_ebs_volume + aws_volume_attachment /dev/sdf", 1460, 630, w=210, h=40)
    box(p, "out", "outputs: IP bastion и NAT, приватные IP, ID VPC/подсетей/NAT/тома, имя бакета, ssh -J", "", 770,
        640, w=660, h=30)

    p.vertex(None, "Вне рамок: настройка ПО на инстансах (Ansible), managed-сервисы, DNS/TLS/мониторинг — как в "
             "основном варианте", S_GROUP.format(fill="#FFFFFF", stroke="#BBBBBB", dash=1), 740, 720, 960, 40)

    # flows
    p.edge("docker", "ls", "", S_MAN, exit_=(0.5, 1), entry=(0.5, 0))
    p.edge("creds", "code", "provider aws { endpoints }", S_MAN, exit_=(1, 0.5), entry=(0, 0.5), points=[(380, 308),
           (380, 172)])
    p.edge("sshkey", "code", "", S_MAN, exit_=(1, 0.5), entry=(0, 0.8), points=[(370, 378), (370, 191)])
    p.edge("mirror", "init", "источник провайдеров", S_MAN, exit_=(1, 0.5), entry=(0, 0.5), points=[(390, 448),
           (390, 248)])
    p.edge("code", "init", "", S_FLOW, exit_=(0.5, 1), entry=(0.5, 0))
    p.edge("init", "plan", "", S_FLOW, exit_=(0.5, 1), entry=(0.5, 0))
    p.edge("plan", "apply", "утверждение", S_FLOW, exit_=(0.5, 1), entry=(0.5, 0), lab=(0, 0))
    p.edge("apply", "statef", "", S_FLOW, exit_=(0.5, 1), entry=(0.5, 0))
    p.edge("statef", "destroy", "", S_FLOW, exit_=(0.5, 1), entry=(0.5, 0))
    p.edge("apply", "vpc", "AWS API → http://localhost:4566", S_FLOW, exit_=(1, 0.5), entry=(0, 0.5),
           points=[(720, 392), (720, 255)], lab=(0.8, 0))
    p.edge("ls", "vpc", "", S_MAN, exit_=(1, 0.3), entry=(0, 0.2), points=[(372, 227), (372, 90), (730, 90),
           (730, 240)])

    # dependencies
    dep(p, "vpc", "igw", "", exit_=(1, 0.5), entry=(0, 0.5))
    dep(p, "igw", "nat", "depends_on", exit_=(0.5, 0), entry=(0.5, 0), points=[(1050, 215), (1405, 215)], lab=(0.5, 0))
    dep(p, "eip", "nat", "", exit_=(1, 0.5), entry=(0, 0.5))
    dep(p, "igw", "rtpub", "", exit_=(0.9, 1), entry=(0.5, 1), points=[(1122, 300), (1600, 300)])
    dep(p, "vpc", "snp", "", exit_=(0.3, 1), entry=(0.3, 0))
    dep(p, "snp", "nat", "", exit_=(0.9, 0), entry=(0.3, 1), points=[(950, 310), (1367, 310)])
    dep(p, "vpc", "sna", "", exit_=(0.7, 1), entry=(0.3, 0), points=[(886, 300), (1040, 300)])
    dep(p, "vpc", "snb", "", exit_=(0.9, 1), entry=(0.2, 0), points=[(922, 305), (1230, 305)])
    dep(p, "nat", "rtprv", "", exit_=(0.7, 1), entry=(0.6, 0))
    dep(p, "rtprv", "snb", "", exit_=(0, 0.5), entry=(1, 0.5))
    dep(p, "vpc", "sgb", "", exit_=(0, 0.8), entry=(0, 0.5), points=[(750, 270), (750, 467)])
    dep(p, "sgb", "sga", "", exit_=(1, 0.5), entry=(0, 0.5))
    dep(p, "sga", "sgd", "", exit_=(1, 0.5), entry=(0, 0.5))
    dep(p, "snp", "bastion", "", exit_=(0.2, 1), entry=(0.2, 0), points=[(810, 410), (812, 410)])
    dep(p, "sna", "app1", "", exit_=(0.5, 1), entry=(0.5, 0), points=[(1080, 410), (1105, 410)])
    dep(p, "snb", "app2", "", exit_=(0.5, 1), entry=(0.5, 0), points=[(1290, 410), (1335, 410)])
    dep(p, "sna", "datavm", "", exit_=(0.9, 1), entry=(0.3, 0), points=[(1160, 405), (1523, 405)])
    dep(p, "sgb", "bastion", "", exit_=(0.5, 1), entry=(0.6, 0))
    dep(p, "sga", "app1", "", exit_=(0.5, 1), entry=(0.8, 0))
    dep(p, "sgd", "datavm", "", exit_=(0.5, 1), entry=(0.6, 0), points=[(1290, 510), (1586, 510)])
    dep(p, "ami", "bastion", "ami", exit_=(0, 0.5), entry=(0, 0.5), points=[(748, 165), (748, 590)], lab=(0.5, 0))
    dep(p, "role", "datavm", "instance_profile", exit_=(0.5, 0), entry=(0.9, 0),
        points=[(1090, 125), (1690, 125), (1690, 550), (1649, 550)], lab=(0.6, 0))
    dep(p, "role", "bucket", "policy", exit_=(1, 0.5), entry=(0, 0.7), points=[(1400, 175)], lab=(-0.5, 12))
    dep(p, "kp", "app2", "key_name", exit_=(0.5, 1), entry=(0.5, 0), points=[(1315, 205), (1700, 205), (1700, 540),
        (1335, 540)], lab=(0.3, 0))
    dep(p, "vol", "datavm", "attachment", exit_=(0.5, 0), entry=(0.5, 1), lab=(0, 0))
    dep(p, "bastion", "out", "", exit_=(0.5, 1), entry=(0.3, 0))
    p.text("<b>Отличия от основного варианта.</b> NAT в AWS требует публичную подсеть, Internet Gateway и Elastic IP "
           "(в Yandex Cloud shared egress gateway обходится без них); права инстансов — IAM role + instance profile "
           "вместо сервисного аккаунта; эмулятор создаёт объекты API, но не запускает реальные VM — поэтому вариант "
           "доказывает корректность конфигурации и графа зависимостей, а не производительность.", 20, 600, 680, 100)
    d.write(os.path.join(OUT, "deployment.drawio"))
    print("localstack deployment diagram written")


build()
