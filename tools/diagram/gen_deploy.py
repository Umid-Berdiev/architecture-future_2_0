"""Draw the Task 4 deployment automation diagram (what Terraform manages vs what is prepared manually).

    python3 tools/diagram/gen_deploy.py Task4

The picture mirrors the resources in Task4/main.tf; dependency arrows follow the Terraform graph.
"""
import html
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dfd_lib import Diagram  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else "Task4"
os.makedirs(OUT, exist_ok=True)

S_GROUP = ("rounded=1;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};strokeWidth=2;align=left;"
           "verticalAlign=top;spacing=8;fontSize=12;fontStyle=1;fontColor=#333333;arcSize=4;dashed={dash};")
S_BOX = ("rounded=1;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};align=center;fontSize=10;"
         "fontColor=#333333;arcSize=10;")
S_SUB = ("rounded=1;whiteSpace=wrap;html=1;fillColor=none;strokeColor={stroke};strokeWidth=1;align=left;"
         "verticalAlign=top;spacing=6;fontSize=10;fontStyle=2;fontColor=#555555;dashed=1;dashPattern=4 3;arcSize=6;")
S_DEP = ("edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;endArrow=block;endFill=1;strokeColor=#6C8EBF;"
         "strokeWidth=1.2;fontSize=9;fontColor=#555555;labelBackgroundColor=#FFFFFF;jumpStyle=arc;jumpSize=8;")
S_FLOW = ("edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;endArrow=block;endFill=1;strokeColor=#B85450;"
          "strokeWidth=2;fontSize=10;fontStyle=1;fontColor=#B85450;labelBackgroundColor=#FFFFFF;")
S_MAN = ("edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;endArrow=block;endFill=1;strokeColor=#999999;"
         "strokeWidth=1.2;dashed=1;dashPattern=4 3;fontSize=9;fontColor=#555555;labelBackgroundColor=#FFFFFF;")
S_TEXT = "text;html=1;align=left;verticalAlign=top;fontSize=10;strokeColor=none;fillColor=none;whiteSpace=wrap;"

MANUAL = ("#F5F5F5", "#999999")   # grey: prepared by hand
TF = ("#DAE8FC", "#6C8EBF")       # blue: managed by Terraform
TOOL = ("#FFF2CC", "#D6B656")     # yellow: engineer's workstation / pipeline
OUTSIDE = ("#FFFFFF", "#BBBBBB")  # white: out of Task 4 scope


def esc(t):
    return html.escape(t, quote=False)


def box(p, key, title, sub, x, y, w=170, h=56, kind=TF):
    label = f"<b>{esc(title)}</b>" + (f"<br><font style='font-size:9px;color:#555555'>{esc(sub)}</font>" if sub else "")
    return p.vertex(key, label, S_BOX.format(fill=kind[0], stroke=kind[1]), x, y, w, h)


def dep(p, a, b, label="", points=None, exit_=None, entry=None, lab=None):
    p.edge(a, b, esc(label), S_DEP, points, exit_, entry, lab=lab)


def build():
    d = Diagram()
    p = d.page("deployment")
    p.title("Диаграмма автоматизации развёртывания — landing zone домена «Будущего 2.0» в Yandex Cloud", w=1700)
    p.text("<i>Серое — создаётся вручную один раз (bootstrap); жёлтое — рабочее место инженера и конвейер; "
           "синее — ресурсы, которыми управляет Terraform (Task4/main.tf); белое — вне рамок задания. "
           "Синие стрелки — зависимости ресурсов в графе Terraform; красные — ход выполнения.</i>",
           20, 40, 1700, 36)

    # ---- manual bootstrap
    p.vertex(None, "Создаётся вручную (bootstrap, один раз)", S_GROUP.format(fill="#FAFAFA", stroke="#999999", dash=1),
             20, 100, 340, 560)
    box(p, "org", "Организация и платёжный аккаунт", "консоль Yandex Cloud, договор", 40, 140, w=300, kind=MANUAL)
    box(p, "cloud", "Облако и каталог (folder)", "по одному каталогу на домен и среду", 40, 210, w=300, kind=MANUAL)
    box(p, "ident", "Учётная запись оператора / сервисный аккаунт Terraform", "yc init → OAuth; роли editor, "
        "vpc.admin, storage.admin, iam.serviceAccounts.admin", 40, 280, w=300, h=64, kind=MANUAL)
    box(p, "sshkey", "SSH-ключ администратора", "ssh-keygen; публичная часть — в tfvars", 40, 358, w=300, kind=MANUAL)
    box(p, "quota", "Квоты и бюджет каталога", "лимит vCPU/дисков, бюджет с уведомлением", 40, 428, w=300, kind=MANUAL)
    box(p, "state", "Бакет для remote state (опц.)", "для команды; в задании — локальный state", 40, 498, w=300,
        kind=MANUAL)
    box(p, "mirror", "Зеркало провайдеров ~/.terraformrc", "terraform-mirror.yandexcloud.net", 40, 568, w=300,
        kind=MANUAL)

    # ---- workstation / pipeline
    p.vertex(None, "Рабочее место инженера / CI-конвейер", S_GROUP.format(fill="#FFFBE6", stroke="#D6B656", dash=0),
             400, 100, 300, 560)
    box(p, "code", "Код инфраструктуры", "versions.tf · variables.tf · main.tf · outputs.tf · terraform.tfvars",
        420, 140, w=260, h=64, kind=TOOL)
    box(p, "env", "Окружение запуска", "YC_TOKEN = yc iam create-token; YC_CLOUD_ID; YC_FOLDER_ID", 420, 220, w=260,
        h=56, kind=TOOL)
    box(p, "init", "terraform init", "провайдеры yandex, random из зеркала; lock-файл", 420, 300, w=260, kind=TOOL)
    box(p, "plan", "terraform plan", "граф ресурсов, diff с состоянием", 420, 372, w=260, kind=TOOL)
    box(p, "apply", "terraform apply", "создание ресурсов по графу зависимостей", 420, 444, w=260, kind=TOOL)
    box(p, "statef", "terraform.tfstate", "локально, в .gitignore; outputs", 420, 516, w=260, kind=TOOL)
    box(p, "destroy", "terraform destroy", "снос лабораторной среды после скриншота", 420, 588, w=260, kind=TOOL)

    # ---- terraform-managed resources inside the folder
    p.vertex(None, "Управляется Terraform — каталог домена в Yandex Cloud", S_GROUP.format(fill="#F3F8FE",
             stroke="#6C8EBF", dash=0), 740, 100, 960, 580)
    box(p, "img", "data: образ ОС", "yandex_compute_image: ubuntu-2204-lts", 760, 140, w=200, h=50)
    box(p, "sa", "Сервисный аккаунт VM", "yandex_iam_service_account + роль storage.editor", 980, 140, w=220, h=50)
    box(p, "rnd", "random_id", "суффикс имени бакета", 1220, 140, w=140, h=50)
    box(p, "bucket", "Object Storage: lakehouse-raw", "yandex_storage_bucket: STANDARD, лимит 10 ГБ, без "
        "анонимного доступа", 1380, 140, w=300, h=50)

    box(p, "net", "VPC Network", "yandex_vpc_network", 760, 230, w=200, h=50)
    box(p, "gw", "NAT Gateway", "yandex_vpc_gateway: shared_egress_gateway", 980, 230, w=220, h=50)
    box(p, "rt", "Route table 0.0.0.0/0 → NAT", "yandex_vpc_route_table", 1220, 230, w=200, h=50)

    p.vertex(None, "Подсети (по одной на зону доступности)", S_SUB.format(stroke="#6C8EBF"), 760, 310, 420, 90)
    box(p, "sn_a", "Subnet ru-central1-a", "10.10.1.0/24, route table → NAT", 770, 334, w=195, h=56)
    box(p, "sn_b", "Subnet ru-central1-b", "10.10.2.0/24, route table → NAT", 975, 334, w=195, h=56)

    p.vertex(None, "Группы безопасности", S_SUB.format(stroke="#6C8EBF"), 1220, 310, 460, 90)
    box(p, "sg_b", "SG bastion", "22/tcp от admin_cidrs; egress any", 1230, 334, w=140, h=56)
    box(p, "sg_a", "SG app", "22 от SG bastion; 8080 из сети; self", 1380, 334, w=140, h=56)
    box(p, "sg_d", "SG data", "22 от SG bastion; 8123, 9000 от SG app", 1530, 334, w=140, h=56)

    p.vertex(None, "Виртуальные машины (standard-v3, preemptible в dev, cloud-init: пользователь + SSH-ключ)",
             S_SUB.format(stroke="#6C8EBF"), 760, 430, 920, 150)
    box(p, "bastion", "VM bastion — публичный IP", "2 vCPU 20 %, 2 ГБ, boot 20 ГБ HDD; zone a; nat = true", 770,
        470, w=210, h=70)
    box(p, "app1", "VM app-1 (приватная)", "2 vCPU 20 %, 2 ГБ, boot 20 ГБ; zone a; egress через NAT", 1000, 470,
        w=210, h=70)
    box(p, "app2", "VM app-2 (приватная)", "2 vCPU 20 %, 2 ГБ, boot 20 ГБ; zone b; egress через NAT", 1230, 470,
        w=210, h=70)
    box(p, "datavm", "VM data (приватная)", "2 vCPU 20 %, 4 ГБ, boot 20 ГБ; zone a; SA → бакет", 1460, 470, w=210,
        h=70)
    box(p, "disk", "Disk data 50 ГБ network-hdd", "yandex_compute_disk; auto_delete = false", 1460, 600, w=210, h=50)

    box(p, "out", "outputs: IP bastion, приватные IP, ID сети/подсетей/NAT, имя бакета, команда ssh -J", "", 760,
        610, w=560, h=40)

    # ---- outside the scope
    p.vertex(None, "Вне рамок Task 4 (следующие шаги)", S_GROUP.format(fill="#FFFFFF", stroke="#BBBBBB", dash=1),
             740, 710, 960, 90)
    box(p, "cfg", "Настройка ПО на VM", "Ansible / cloud-init: ClickHouse на data, сервисы домена на app", 760, 740,
        w=300, h=46, kind=OUTSIDE)
    box(p, "paas", "Managed-сервисы домена", "Kafka, PostgreSQL, Kubernetes — отдельные модули", 1080, 740, w=280,
        h=46, kind=OUTSIDE)
    box(p, "dns", "DNS, TLS, мониторинг", "Cloud DNS, Certificate Manager, Monitoring", 1380, 740, w=300, h=46,
        kind=OUTSIDE)

    # ---- flows: manual → workstation
    p.edge("ident", "env", "токен, ID облака и каталога", S_MAN, exit_=(1, 0.5), entry=(0, 0.5))
    p.edge("sshkey", "code", "путь к публичному ключу", S_MAN, exit_=(1, 0.5), entry=(0, 0.8),
           points=[(380, 386), (380, 191)])
    p.edge("mirror", "init", "источник провайдеров", S_MAN, exit_=(1, 0.5), entry=(0, 0.5),
           points=[(390, 596), (390, 328)])
    # workstation flow
    p.edge("code", "init", "", S_FLOW, exit_=(0.5, 1), entry=(0.5, 0), points=[(550, 212), (550, 290)])
    p.edge("env", "init", "", S_FLOW, exit_=(0.5, 1), entry=(0.5, 0))
    p.edge("init", "plan", "", S_FLOW, exit_=(0.5, 1), entry=(0.5, 0))
    p.edge("plan", "apply", "утверждение", S_FLOW, exit_=(0.5, 1), entry=(0.5, 0), lab=(0, 0))
    p.edge("apply", "statef", "", S_FLOW, exit_=(0.5, 1), entry=(0.5, 0))
    p.edge("statef", "destroy", "", S_FLOW, exit_=(0.5, 1), entry=(0.5, 0))
    p.edge("apply", "net", "Yandex Cloud API (yc provider)", S_FLOW, exit_=(1, 0.5), entry=(0, 0.5),
           points=[(720, 472), (720, 255)], lab=(0.8, 0))

    # dependencies inside Terraform graph
    dep(p, "net", "rt", "", exit_=(0.5, 0), entry=(0.5, 0), points=[(860, 220), (1320, 220)])
    dep(p, "gw", "rt", "", exit_=(1, 0.5), entry=(0, 0.5))
    dep(p, "net", "sn_a", "", exit_=(0.3, 1), entry=(0.3, 0))
    dep(p, "rt", "sn_b", "", exit_=(0.5, 1), entry=(0.7, 0), points=[(1320, 300), (1112, 300)])
    dep(p, "net", "sg_b", "", exit_=(0.9, 1), entry=(0.5, 0), points=[(940, 300), (1300, 300)])
    dep(p, "sg_b", "sg_a", "", exit_=(1, 0.5), entry=(0, 0.5))
    dep(p, "sg_a", "sg_d", "", exit_=(1, 0.5), entry=(0, 0.5))
    dep(p, "sn_a", "bastion", "", exit_=(0.3, 1), entry=(0.3, 0))
    dep(p, "sn_a", "app1", "", exit_=(0.7, 1), entry=(0.3, 0), points=[(906, 415), (1063, 415)])
    dep(p, "sn_b", "app2", "", exit_=(0.7, 1), entry=(0.3, 0), points=[(1112, 420), (1293, 420)])
    dep(p, "sn_a", "datavm", "", exit_=(0.9, 1), entry=(0.2, 0), points=[(945, 410), (1502, 410)])
    dep(p, "sg_b", "bastion", "", exit_=(0.5, 1), entry=(0.8, 0), points=[(1300, 405), (938, 405)])
    dep(p, "sg_a", "app2", "", exit_=(0.5, 1), entry=(0.7, 0), points=[(1450, 425), (1377, 425)])
    dep(p, "sg_d", "datavm", "", exit_=(0.5, 1), entry=(0.7, 0))
    dep(p, "img", "bastion", "image_id", exit_=(0, 0.5), entry=(0, 0.5), points=[(750, 165), (750, 505)],
        lab=(0.5, 0))
    dep(p, "sa", "datavm", "service_account_id", exit_=(0.5, 0), entry=(0.9, 0),
        points=[(1090, 125), (1690, 125), (1690, 460), (1649, 460)], lab=(0.6, 0))
    dep(p, "sa", "bucket", "роль storage.editor", exit_=(1, 0.5), entry=(0, 0.7), points=[(1370, 175)],
        lab=(-0.5, 12))
    dep(p, "rnd", "bucket", "", exit_=(1, 0.3), entry=(0, 0.3))
    dep(p, "disk", "datavm", "secondary_disk", exit_=(0.5, 0), entry=(0.5, 1), lab=(0, 0))
    dep(p, "bastion", "out", "", exit_=(0.5, 1), entry=(0.3, 0))
    dep(p, "bucket", "out", "", exit_=(0.5, 1), entry=(0.9, 0), points=[(1530, 590), (1264, 590)])
    p.edge("datavm", "cfg", "после apply", S_MAN, exit_=(0.3, 1), entry=(0.5, 0), points=[(1523, 700), (910, 700)])

    p.text("<b>Что не автоматизируется и почему.</b> Организация, биллинг, облако и каталог создаются один раз и "
           "требуют договора и прав владельца; учётная запись Terraform и её роли — вопрос доверия, их выдаёт "
           "администратор; SSH-ключ генерируется на стороне администратора и в репозиторий не попадает; квоты и "
           "бюджет — защита от неожиданных затрат; бакет для state нужен раньше первого apply.",
           20, 700, 680, 90)
    d.write(os.path.join(OUT, "deployment.drawio"))
    print("deployment diagram written")


build()
