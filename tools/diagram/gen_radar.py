"""Draw the Task 3 technology radar of "Future 2.0" as a draw.io file.

    python3 tools/diagram/gen_radar.py Task3

Four quadrants x four rings (Adopt, Trial, Assess, Hold). Blips are data below; the polar layout is computed.
A circle is a technology already in the landscape, a triangle is a proposed one. The same list, with the full
rationale, lives in Task3/01-tech-radar.md — keep the numbers in sync.
"""
import html
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dfd_lib import Diagram  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else "Task3"
os.makedirs(OUT, exist_ok=True)

RINGS = [("Adopt", 0, 185, "#2E8B57"), ("Trial", 185, 285, "#1F77B4"), ("Assess", 285, 370, "#B38F00"),
         ("Hold", 370, 450, "#7F7F7F")]
# quadrant: (title, start angle, end angle) — angles in degrees, mathematical orientation (0 = east, ccw)
QUADRANTS = {
    "lang": ("Языки и фреймворки", 90, 180),
    "plat": ("Платформы и инфраструктура", 0, 90),
    "data": ("Данные и аналитика", 270, 360),
    "meth": ("Методологии и практики", 180, 270),
}
# (quadrant, ring, name, current?, scenarios)
BLIPS = [
    # ---- languages & frameworks
    ("lang", "Adopt", "Go — финтех-сервисы", True, "S2"),
    ("lang", "Adopt", "Java / Spring Boot — финтех, адаптеры, Data API", True, "S2 S4"),
    ("lang", "Adopt", "Python / FastAPI — ИИ-сервисы", True, "S3"),
    ("lang", "Adopt", "TypeScript / SPA — портал самообслуживания", False, "S1"),
    ("lang", "Adopt", "dbt — модели данных как код", False, "S1 S4"),
    ("lang", "Adopt", "Avro / Protobuf — схемы контрактов", False, "S4 S5"),
    ("lang", "Trial", "Cube — семантический слой", False, "S1 S5"),
    ("lang", "Assess", "Kotlin — новые доменные сервисы на JVM", False, "S2 S4"),
    ("lang", "Hold", "PowerBuilder — клиент операторов", True, "S6"),
    ("lang", "Hold", "Apache Camel — только адаптер легаси", True, "S5"),
    ("lang", "Hold", "T-SQL: бизнес-логика в хранимых процедурах DWH", True, "S2 S3"),
    # ---- platforms & infrastructure
    ("plat", "Adopt", "Yandex Cloud managed-сервисы, 3 зоны доступности", False, "S6 S1"),
    ("plat", "Adopt", "Managed Kubernetes — среды доменов", False, "S2 S3 S4"),
    ("plat", "Adopt", "Managed Kafka + Schema Registry", False, "S1 S4 S5"),
    ("plat", "Adopt", "API Gateway (Yandex API Gateway / Kong)", False, "S2 S3 S4"),
    ("plat", "Adopt", "Terraform — IaC-шаблон домена", False, "S4 S6"),
    ("plat", "Adopt", "Keycloak + Yandex Cloud IAM — SSO, MFA", False, "S5"),
    ("plat", "Adopt", "Yandex KMS + Vault — ключи по доменам", False, "S5"),
    ("plat", "Adopt", "GitLab CI + Privacy Gate", False, "S5 S4"),
    ("plat", "Adopt", "Yandex Monitoring + VictoriaMetrics", False, "S6 S1"),
    ("plat", "Trial", "OPA — ABAC / RLS", False, "S5 S1"),
    ("plat", "Trial", "OpenSearch — аудит и SIEM", False, "S5"),
    ("plat", "Trial", "Yandex Backup + кросс-региональный DR", False, "S6"),
    ("plat", "Assess", "Service mesh (Istio) — mTLS внутри домена", False, "S5"),
    ("plat", "Assess", "Yandex IoT Core — телеметрия оборудования", False, "S4"),
    ("plat", "Hold", "On-prem SQL Server 2008 (DWH) → in-place 2019, заморозка", True, "S5 S6"),
    ("plat", "Hold", "On-prem площадка без DR", True, "S6"),
    # ---- data & analytics
    ("data", "Adopt", "Object Storage + Apache Iceberg — lakehouse", False, "S1 S6"),
    ("data", "Adopt", "Managed ClickHouse — витрины", False, "S1 S6"),
    ("data", "Adopt", "Spark на Data Proc — трансформации", False, "S1 S6"),
    ("data", "Adopt", "Managed Airflow — оркестрация", False, "S1"),
    ("data", "Adopt", "Data Transfer / Debezium — CDC без медтаблиц", False, "S1 S5"),
    ("data", "Adopt", "OpenMetadata — каталог, контракты, lineage", False, "S1 S4 S5"),
    ("data", "Adopt", "Yandex DataLens — BI и конструктор отчётов", False, "S1"),
    ("data", "Adopt", "DataSphere + MLflow — ML-платформа", False, "S3"),
    ("data", "Trial", "Trino — федеративные запросы, песочницы", False, "S1 S2 S3 S4"),
    ("data", "Trial", "Soda / Great Expectations — качество данных", False, "S1"),
    ("data", "Assess", "Feast — feature store", False, "S3"),
    ("data", "Assess", "Managed Greenplum — MPP для сложных соединений", False, "S1"),
    ("data", "Assess", "Apache Flink — потоковая аналитика", False, "S1 S6"),
    ("data", "Assess", "Apache Superset — резервный BI", False, "S1"),
    ("data", "Hold", "Power BI с кастомизациями — поэтапный вывод", True, "S1"),
    ("data", "Hold", "ETL-трансформации внутри DWH", True, "S1"),
    # ---- methods & practices
    ("meth", "Adopt", "DDD: домены и ограниченные контексты", False, "S2 S3 S4"),
    ("meth", "Adopt", "Data Mesh: доменные data products", False, "S1 S4"),
    ("meth", "Adopt", "Data contracts: схема + теги + SLA", False, "S4 S5"),
    ("meth", "Adopt", "Privacy by Design, тегирование данных", False, "S5"),
    ("meth", "Adopt", "ABAC и RLS по домену и уровню доступа", False, "S5 S1"),
    ("meth", "Adopt", "Strangler fig — вынос логики из DWH", False, "S2 S3"),
    ("meth", "Adopt", "Anti-corruption layer перед легаси", False, "S5"),
    ("meth", "Adopt", "IaC и GitOps", False, "S4 S6"),
    ("meth", "Trial", "SLO для data products и отчётов (SRE)", False, "S6 S1"),
    ("meth", "Trial", "MLOps: реестр, валидация, мониторинг дрейфа", False, "S3"),
    ("meth", "Trial", "DataOps: тесты dbt, Privacy Gate в CI", False, "S1 S5"),
    ("meth", "Trial", "FinOps — контроль облачных затрат", False, "S6"),
    ("meth", "Assess", "Federated computational governance (совет доменов)", False, "S4"),
    ("meth", "Hold", "Точечные интеграции через ESB", True, "S4"),
    ("meth", "Hold", "Логика расчётов в BI-отчётах", True, "S1"),
    ("meth", "Hold", "Отчёты «под заказ» через команду DWH", True, "S1"),
]

CX, CY, R = 500, 590, 450
S_RING = "ellipse;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#BBBBBB;strokeWidth=1.2;"
S_AXIS = "endArrow=none;html=1;strokeColor=#BBBBBB;strokeWidth=1.2;"
S_BLIP_C = ("ellipse;whiteSpace=wrap;html=1;fillColor={c};strokeColor=#FFFFFF;fontColor=#FFFFFF;fontSize=9;"
            "fontStyle=1;")
S_BLIP_T = ("triangle;direction=north;whiteSpace=wrap;html=1;fillColor={c};strokeColor=#FFFFFF;fontColor=#FFFFFF;"
            "fontSize=8;fontStyle=1;spacingTop=6;")
S_QTITLE = "text;html=1;align={al};verticalAlign=middle;fontSize=14;fontStyle=1;strokeColor=none;fillColor=none;"
S_RLABEL = ("text;html=1;align=center;verticalAlign=middle;fontSize=10;fontStyle=1;fontColor={c};strokeColor=none;"
            "fillColor=none;")
S_LIST = "text;html=1;align=left;verticalAlign=top;fontSize=9;strokeColor=none;fillColor=none;whiteSpace=wrap;"


def esc(t):
    return html.escape(t, quote=False)


def build():
    d = Diagram()
    p = d.page("radar")
    p.title("Технологический радар «Будущего 2.0» — текущие технологии и предлагаемые изменения", w=1700)
    p.text("<i>Кольца: Adopt — используем / внедряем в целевой архитектуре; Trial — пилотируем в одном домене; "
           "Assess — изучаем, решение позже; Hold — не развиваем, выводим. Круг — технология уже в ландшафте, "
           "треугольник — предлагаемая. Цифра — номер в реестре 01-tech-radar.md; метки S1…S6 — "
           "бизнес-сценарии из Задания 1.</i>", 20, 40, 1700, 36)

    # rings (outer first so inner ones draw on top) and axes
    for name, r0, r1, c in reversed(RINGS):
        p.vertex(None, "", S_RING, CX - r1, CY - r1, 2 * r1, 2 * r1)
    p.vertex("ax_l", "", "shape=rectangle;fillColor=none;strokeColor=none;", CX - R, CY, 1, 1)
    p.vertex("ax_r", "", "shape=rectangle;fillColor=none;strokeColor=none;", CX + R, CY, 1, 1)
    p.vertex("ax_t", "", "shape=rectangle;fillColor=none;strokeColor=none;", CX, CY - R, 1, 1)
    p.vertex("ax_b", "", "shape=rectangle;fillColor=none;strokeColor=none;", CX, CY + R, 1, 1)
    p.edge("ax_l", "ax_r", "", S_AXIS)
    p.edge("ax_t", "ax_b", "", S_AXIS)
    for name, r0, r1, c in RINGS:
        p.vertex(None, f"<b>{name}</b>", S_RLABEL.format(c=c), CX + 2, CY - (r0 + r1) // 2 - 7, 50, 14)
    # quadrant titles
    p.vertex(None, esc(QUADRANTS["lang"][0]), S_QTITLE.format(al="left"), CX - R - 10, CY - R - 30, 300, 24)
    p.vertex(None, esc(QUADRANTS["plat"][0]), S_QTITLE.format(al="right"), CX + R - 290, CY - R - 30, 300, 24)
    p.vertex(None, esc(QUADRANTS["meth"][0]), S_QTITLE.format(al="left"), CX - R - 10, CY + R + 6, 300, 24)
    p.vertex(None, esc(QUADRANTS["data"][0]), S_QTITLE.format(al="right"), CX + R - 290, CY + R + 6, 300, 24)

    # blips: numbered globally in list order, placed per (quadrant, ring)
    numbered = [(i + 1, *b) for i, b in enumerate(BLIPS)]
    groups = {}
    for n, q, ring, name, cur, sc in numbered:
        groups.setdefault((q, ring), []).append((n, name, cur, sc))
    for (q, ring), items in groups.items():
        _, a0, a1 = QUADRANTS[q]
        r0, r1 = [(rr[1], rr[2]) for rr in RINGS if rr[0] == ring][0]
        color = [rr[3] for rr in RINGS if rr[0] == ring][0]
        k = len(items)
        for i, (n, name, cur, sc) in enumerate(items):
            # spread along the angle; alternate between inner and outer part of the ring band
            ang = math.radians(a0 + 9 + (a1 - a0 - 18) * (i + 0.5) / k)
            frac = 0.35 if i % 2 == 0 else 0.7
            if ring == "Adopt":
                frac = (0.4, 0.68, 0.94)[i % 3]
            rr = r0 + (r1 - r0) * frac
            x, y = CX + rr * math.cos(ang), CY - rr * math.sin(ang)
            style = (S_BLIP_C if cur else S_BLIP_T).format(c=color)
            size = 24
            p.vertex(None, str(n), style, round(x - size / 2), round(y - size / 2), size, size)

    # legend lists by quadrant
    cols = {"lang": (1010, 120), "plat": (1390, 120), "meth": (1010, 620), "data": (1390, 620)}
    for q, (x, y) in cols.items():
        title, _, _ = QUADRANTS[q]
        rows = ""
        for ring, _, _, color in RINGS:
            its = [(n, name, cur, sc) for n, qq, rr, name, cur, sc in numbered if qq == q and rr == ring]
            if not its:
                continue
            rows += f"<div style='margin-top:4px'><b><font color='{color}'>{ring}</font></b></div>"
            for n, name, cur, sc in its:
                mark = "●" if cur else "▲"
                rows += (f"<div><b>{n}</b> {mark} {esc(name)} <font color='#777777'>· {esc(sc)}</font></div>")
        p.vertex(None, f"<font style='font-size:12px'><b>{esc(title)}</b></font>{rows}", S_LIST, x, y, 360, 440)

    p.text("<b>Легенда.</b> ● — уже в ландшафте, ▲ — предлагается; цвет — кольцо. Технологии в Hold сохраняются "
           "только на переходный период и имеют план вывода (см. реестр).", 20, 1085, 900, 40)
    d.write(os.path.join(OUT, "Future2_0_tech_radar.drawio"))
    print("radar written:", len(BLIPS), "blips")


build()
