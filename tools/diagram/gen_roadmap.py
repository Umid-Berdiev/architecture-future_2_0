"""Draw the Task 3 roadmap (swimlanes by track, bars by month, milestones) as a draw.io file.

    python3 tools/diagram/gen_roadmap.py Task3

Stages are data below (id, name, start month, end month, business goal); geometry is computed.
Details of every stage — results, teams, resources — are in Task3/02-roadmap.md.
"""
import html
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dfd_lib import Diagram  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else "Task3"
os.makedirs(OUT, exist_ok=True)

GOALS = {  # business goal → colour
    "portal": ("Портал самообслуживания и скорость решений (S1)", "#7B5EA7"),
    "indep": ("Независимое развитие и масштабирование (S2–S4)", "#1F77B4"),
    "quality": ("Качество мед- и финсервисов, регуляторика (S5)", "#2E8B57"),
    "cloud": ("Надёжность и затраты, облако (S6)", "#D79B00"),
}
# lane → list of (id, name, start month, end month, goal)
LANES = [
    ("Архитектура и управление данными — офис CDO", [
        ("A1", "Целевая архитектура, границы доменов, план проектов", 1, 3, "indep"),
        ("A2", "Каталог, контракты, теги, владельцы data products", 2, 6, "portal"),
        ("A3", "Operating model: совет доменов, SLA data products", 6, 9, "indep"),
        ("A4", "Расширение каталога и контрактов на партнёров", 9, 12, "indep"),
    ]),
    ("Платформа данных и портал", [
        ("B1", "Фундамент: lakehouse, Kafka, Airflow, dbt", 2, 5, "portal"),
        ("B2", "Первые data products и витрины: головной офис, операции клиник", 3, 6, "portal"),
        ("B3", "Портал MVP: DataLens, семантический слой, RLS", 4, 6, "portal"),
        ("B4", "Перенос отчётов Power BI в семантический слой", 6, 9, "portal"),
        ("B5", "Песочницы доменов, Data API, подписки", 7, 10, "indep"),
        ("B6", "Все домены в витрине; SLO отчётов", 9, 12, "portal"),
    ]),
    ("Домены: финтех, ИИ, головной офис, партнёры", [
        ("C1", "Вынос финтех-логики из DWH; контракт «Счёт v2»; API Gateway", 3, 8, "indep"),
        ("C2", "Контур ИИ: ML-платформа, медхранилище, контракт «Диагностика v1»", 4, 9, "quality"),
        ("C3", "Корпоративные сервисы головного офиса вне DWH", 5, 10, "indep"),
        ("C4", "Шаблон домена; пилот партнёра (фарма)", 9, 12, "indep"),
    ]),
    ("Безопасность и регуляторика", [
        ("D1", "Требования к облаку: ПДн, ГОСТ 57580, лицензии; модель угроз", 1, 3, "quality"),
        ("D2", "IAM/SSO, ABAC (OPA), KMS, Privacy Gate", 2, 6, "quality"),
        ("D3", "Аудит и SIEM, DLP, мониторинг доступа", 5, 9, "quality"),
        ("D4", "Аудит соответствия и подготовка к проверкам", 10, 12, "quality"),
    ]),
    ("Облако и инфраструктура", [
        ("E1", "Landing zone Yandex Cloud: IaC, сети, среды доменов", 1, 4, "cloud"),
        ("E2", "Миграция платформы данных и контуров финтеха / ИИ", 4, 9, "cloud"),
        ("E3", "DR: 3 зоны, резервный регион, тесты восстановления", 7, 11, "cloud"),
        ("E4", "FinOps и автомасштабирование", 9, 12, "cloud"),
    ]),
    ("Легаси: медсистема клиник", [
        ("F1", "Заморозка DWH: запрет новых трансформаций, инвентаризация логики", 1, 3, "indep"),
        ("F2", "In-place SQL Server 2019; Camel как адаптер; CDC без медтаблиц", 3, 7, "quality"),
        ("F3", "Вывод Power BI; остановка старых ETL", 8, 11, "portal"),
        ("F4", "Поддержка PowerBuilder подрядчиком; план замены медсистемы", 10, 12, "cloud"),
    ]),
]
MILESTONES = [
    (3, "M1 · Промежуточное состояние", "архитектура согласована, домены определены, проекты витрины запланированы"),
    (6, "M2 · Портал MVP", "первые витрины: финансы группы и операции клиник; доступ по уровню"),
    (9, "M3 · Домены независимы", "финтех и ИИ вне DWH; контракты, Kafka; DataLens вместо Power BI"),
    (12, "M4 · Финальное состояние", "портал самообслуживания для всех доменов; облако с DR; легаси только в клиниках"),
]

X0, Y0 = 300, 130          # grid origin
MW, LH = 110, 26           # month width, bar height
S_LANE = ("rounded=0;whiteSpace=wrap;html=1;fillColor=#F7F7F7;strokeColor=#CCCCCC;align=left;verticalAlign=middle;"
          "spacing=8;fontSize=11;fontStyle=1;fontColor=#333333;")
S_GRID = "endArrow=none;html=1;strokeColor=#DDDDDD;strokeWidth=1;"
S_MONTH = "text;html=1;align=center;verticalAlign=middle;fontSize=10;fontColor=#555555;strokeColor=none;fillColor=none;"
S_Q = ("rounded=0;whiteSpace=wrap;html=1;fillColor=#E6E6E6;strokeColor=#CCCCCC;align=center;fontSize=11;"
       "fontStyle=1;fontColor=#333333;")
S_BAR = ("rounded=1;whiteSpace=wrap;html=1;fillColor={c};strokeColor=none;fontColor=#FFFFFF;fontSize=9;align=left;"
         "spacingLeft=6;arcSize=20;")
S_MS = "endArrow=none;html=1;strokeColor=#B85450;strokeWidth=2;dashed=1;dashPattern=6 3;"
S_MS_LBL = ("rounded=1;whiteSpace=wrap;html=1;fillColor=#F8CECC;strokeColor=#B85450;fontSize=9;align=left;"
            "spacing=4;verticalAlign=top;fontColor=#333333;")
S_PT = "shape=rectangle;fillColor=none;strokeColor=none;"


def esc(t):
    return html.escape(t, quote=False)


def build():
    d = Diagram()
    p = d.page("roadmap")
    p.title("Роадмап изменений технологического ландшафта «Будущего 2.0» — 12 месяцев", w=1700)
    p.text("<i>Полосы — этапы (детали, результаты, команды и ресурсы — в 02-roadmap.md); цвет — бизнес-цель, "
           "которой служит этап; красные линии — контрольные точки.</i>", 20, 40, 1700, 20)

    # header: quarters and months
    for q in range(4):
        p.vertex(None, f"Квартал {q + 1}", S_Q, X0 + q * 3 * MW, Y0 - 50, 3 * MW, 22)
    for m in range(12):
        p.vertex(None, f"мес. {m + 1}", S_MONTH, X0 + m * MW, Y0 - 26, MW, 20)

    # lanes
    y = Y0
    lane_tops = []
    for lane, stages in LANES:
        rows = {}
        # assign a row per stage, packing non-overlapping stages into the same row
        for sid, name, s, e, g in stages:
            r = 0
            while any(not (e < s2 or s > e2) for (s2, e2) in rows.get(r, [])):
                r += 1
            rows.setdefault(r, []).append((s, e))
        nrows = len(rows)
        h = 16 + nrows * (LH + 8)
        lane_tops.append((y, h))
        p.vertex(None, esc(lane), S_LANE, 20, y, X0 - 20, h)
        p.vertex(None, "", "rounded=0;fillColor=none;strokeColor=#CCCCCC;", X0, y, 12 * MW, h)
        placed = {}
        for sid, name, s, e, g in stages:
            r = 0
            while any(not (e < s2 or s > e2) for (s2, e2) in placed.get(r, [])):
                r += 1
            placed.setdefault(r, []).append((s, e))
            bx, by = X0 + (s - 1) * MW + 3, y + 8 + r * (LH + 8)
            bw = (e - s + 1) * MW - 6
            p.vertex(None, f"<b>{sid}</b> {esc(name)}", S_BAR.format(c=GOALS[g][1]), bx, by, bw, LH)
        y += h + 6
    total_h = y - Y0

    # month grid lines
    for m in range(1, 12):
        key_a, key_b = f"g{m}a", f"g{m}b"
        p.vertex(key_a, "", S_PT, X0 + m * MW, Y0, 1, 1)
        p.vertex(key_b, "", S_PT, X0 + m * MW, Y0 + total_h - 6, 1, 1)
        p.cells.insert(0, p.cells.pop())  # keep the points behind
        p.cells.insert(0, p.cells.pop())
        p.edge(key_a, key_b, "", S_GRID)
        p.cells.insert(0, p.cells.pop())

    # milestones
    for i, (m, title, desc) in enumerate(MILESTONES):
        x = X0 + m * MW
        p.vertex(f"m{m}a", "", S_PT, x, Y0 - 56, 1, 1)
        p.vertex(f"m{m}b", "", S_PT, x, Y0 + total_h + 10, 1, 1)
        p.edge(f"m{m}a", f"m{m}b", "", S_MS)
        p.vertex(None, f"<b>{esc(title)}</b><br>{esc(desc)}", S_MS_LBL, x - 300, Y0 + total_h + 14 + (i % 2) * 70,
                 296, 60)

    # legend of goals
    ly = Y0 + total_h + 170
    p.text("<b>Бизнес-цель этапа:</b>", 20, ly, 200, 20)
    lx = 190
    for key, (label, c) in GOALS.items():
        p.vertex(None, "", f"rounded=1;fillColor={c};strokeColor=none;", lx, ly + 3, 18, 14)
        p.text(esc(label), lx + 24, ly, 330, 20)
        lx += 370
    d.write(os.path.join(OUT, "Future2_0_roadmap.drawio"))
    print("roadmap written")


build()
