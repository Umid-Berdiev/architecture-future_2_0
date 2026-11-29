"""Draw the Task 2 domain map (context map) of "Future 2.0" as a draw.io file.

    python3 tools/diagram/gen_domains.py Task2

Each domain box lists its bounded contexts, owner, the data it never publishes and the data product it publishes.
Numbered edges are context-map relationships; the table at the bottom names the DDD pattern of each.
"""
import html
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dfd_lib import Diagram  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else "Task2"
os.makedirs(OUT, exist_ok=True)

KIND = {  # fill, stroke, label
    "core": ("#DAE8FC", "#6C8EBF", "Core domain"),
    "supporting": ("#D5E8D4", "#82B366", "Supporting domain"),
    "generic": ("#E1D5E7", "#9673A6", "Generic domain / platform"),
    "legacy": ("#E6E6E6", "#666666", "Legacy"),
}
S_DOMAIN = ("rounded=1;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};strokeWidth=2;align=left;"
            "verticalAlign=top;spacing=10;fontSize=12;fontColor=#333333;arcSize=6;")
S_CTX = ("rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor={stroke};align=center;fontSize=10;"
         "fontColor=#333333;arcSize=12;")
S_CTX_LEGACY = S_CTX.replace("#FFFFFF", "#F0F0F0") + "dashed=1;"
S_BAND = ("rounded=1;whiteSpace=wrap;html=1;fillColor=#E1D5E7;strokeColor=#9673A6;strokeWidth=2;align=center;"
          "fontSize=12;fontColor=#333333;arcSize=6;")
S_REL = ("edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;endArrow=block;endFill=1;strokeColor=#333333;"
         "strokeWidth=1.5;fontSize=12;fontStyle=1;labelBackgroundColor=#FFFFFF;jumpStyle=arc;jumpSize=10;")
S_REL_BI = S_REL + "startArrow=block;startFill=1;"
S_PUB = ("edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;endArrow=block;endFill=1;strokeColor=#9673A6;"
         "strokeWidth=1.5;fontSize=10;fontColor=#5B4480;labelBackgroundColor=#FFFFFF;jumpStyle=arc;jumpSize=10;")
S_TABLE = "text;html=1;align=left;verticalAlign=top;fontSize=10;strokeColor=none;fillColor=none;whiteSpace=wrap;"


def esc(t):
    return html.escape(t, quote=False)


def domain(p, key, x, y, w, h, name, kind, owner, contexts, keeps, product):
    fill, stroke, klabel = KIND[kind]
    head = (f"<font style='font-size:14px'><b>{esc(name)}</b></font>&nbsp;&nbsp;"
            f"<font style='font-size:10px;color:#555555'>{klabel} · владелец: {esc(owner)}</font>")
    p.vertex(key, head, S_DOMAIN.format(fill=fill, stroke=stroke), x, y, w, h)
    n = len(contexts)
    gap, cw = 10, (w - 20 - 10 * (n - 1)) // n
    for i, (cname, cdesc, legacy) in enumerate(contexts):
        label = f"<b>{esc(cname)}</b><br><font style='font-size:9px;color:#555555'>{esc(cdesc)}</font>"
        style = (S_CTX_LEGACY if legacy else S_CTX).format(stroke=stroke)
        p.vertex(f"{key}-c{i}", label, style, x + 10 + i * (cw + gap), y + 36, cw, 78)
    foot = (f"<font style='font-size:10px'><b>Не покидает домен:</b> {esc(keeps)}<br>"
            f"<b>Публикует (data product):</b> {esc(product)}</font>")
    p.vertex(None, foot, "text;html=1;align=left;verticalAlign=top;fontSize=10;strokeColor=none;fillColor=none;"
             "whiteSpace=wrap;", x + 10, y + 120, w - 20, h - 126)


def rel(p, a, b, label, exit_=None, entry=None, points=None, lab=None, bi=False):
    p.edge(a, b, f"<b>{label}</b>", S_REL_BI if bi else S_REL, points, exit_, entry, lab=lab)


def pub(p, a, b, label, exit_=None, entry=None, points=None, lab=None):
    p.edge(a, b, esc(label), S_PUB, points, exit_, entry, lab=lab)


RELS = [
    ("①", "Клиники → Финтех", "Customer–Supplier через Open Host Service финтеха",
     "клиники — заказчик платёжных и кредитных возможностей; контракт «Счёт» версионируется на стороне финтеха; "
     "новый финансовый сервис (рассрочка) добавляется расширением контракта без изменений в медсистеме"),
    ("②", "Клиники ↔ ИИ-сервисы", "Customer–Supplier + Anti-Corruption Layer",
     "ИИ — поставщик заключений по запросу врача; адаптер легаси псевдонимизирует запрос (case_id вместо ФИО); "
     "обучающие выборки передаются по соглашению; медицинские данные ходят только между этими двумя доменами"),
    ("③", "Головной офис → Клиники", "Supplier (справочники) / Conformist (события)",
     "головной офис — источник справочников сети, персонала и бюджета; клиники потребляют их как есть, "
     "а события операций клиник головной офис читает из data product"),
    ("④", "Клиники → Фарма", "Customer–Supplier через Published Language «Рецепт v1»",
     "электронный рецепт без диагноза; статус отпуска возвращается в карту через адаптер; "
     "фарма подключается по шаблону домена без доработки DWH"),
    ("⑤", "Фарма → Финтех", "Conformist к OHS финтеха", "оплата заказов тем же контрактом «Счёт», что и клиники — "
     "новый партнёр переиспользует уже опубликованный интерфейс"),
    ("⑥", "Головной офис ↔ Медэлектроника", "Customer–Supplier", "инвентарь и закупки владеют парком оборудования; "
     "электроника поставляет телеметрию, прогноз отказов и заявки на сервис"),
    ("⑦", "Клиники ⇸ Платформа данных (медданные)", "Separate Ways",
     "медкарты, истории болезни и результаты исследований не публикуются ни в каком контракте; "
     "в платформу уходят только операционные показатели клиник"),
    ("PL", "Каждый домен → Интеграционная платформа → Платформа данных", "Published Language (data product)",
     "домен публикует контракт (схема Avro, теги, владелец, SLA) и отвечает за него; платформа данных — downstream, "
     "принимает только контракты без тега med"),
]


def build():
    d = Diagram()
    p = d.page("domain-map")
    p.title("Карта доменов «Будущего 2.0» — ограниченные контексты и связи между ними (context map)", w=1700)
    p.text("<i>Синий — core-домены (создают ценность для пациента и клиента банка), зелёный — supporting "
           "(обеспечивают core-домены и подключаются по шаблону), фиолетовый — generic-платформы (одинаковы для "
           "всех доменов). Серый пунктир — унаследованный контекст, замороженный на год. Нумерованные стрелки — "
           "связи контекстов, расшифровка в таблице внизу; фиолетовые — публикация data product.</i>",
           20, 40, 1700, 36)

    # ---- row 1: core
    Y1, H1 = 100, 200
    domain(p, "clin", 40, Y1, 520, H1, "Клиники", "core", "медицинский директор", [
        ("Приём и расписание", "записи, загрузка врачей, очереди", False),
        ("Медкарты и исследования", "карты, снимки, заключения, e-рецепты — медсистема (DWH, легаси)", True),
        ("Биллинг клиник", "счета за услуги, статусы оплаты", False),
    ], "медкарты, истории болезни, снимки, результаты исследований",
            "«Операции клиник»: записи, загрузка, выручка, персонал, инвентарь — без медданных")
    domain(p, "fin", 600, Y1, 520, H1, "Финтех (банк)", "core", "CEO финтех-компании", [
        ("Счета и платежи", "оплата услуг, переводы", False),
        ("Кредитование", "скоринг, рассрочка на лечение", False),
        ("Комплаенс и отчётность ЦБ", "115-ФЗ, формы ЦБ — внутри домена", False),
    ], "детальные операции и договоры (банковская тайна)",
            "«Финансы клиентов»: агрегаты и обезличенные транзакции по клиникам")
    domain(p, "ai", 1160, Y1, 520, H1, "ИИ-сервисы", "core", "CTO ИИ-компании", [
        ("Диагностический инференс", "заключение по снимку по запросу врача", False),
        ("MLOps и обучение", "датасеты, реестр моделей, валидация", False),
        ("Медхранилище ИИ", "снимки и заключения по case_id, срок хранения", False),
    ], "снимки, разметка, обучающие выборки", "«Метрики ИИ»: объёмы, точность, SLA, биллинг")

    # ---- integration band
    YB = 340
    p.vertex("band", "<b>Интеграционная платформа</b> — generic: API Gateway (синхронные вызовы по контрактам, "
             "OAuth2, mTLS) и Kafka + Schema Registry (события и data products, ACL по доменам). "
             "Все связи между доменами проходят через неё; прямых подключений к чужим базам нет.",
             S_BAND, 40, YB, 1640, 70)

    # ---- row 2: supporting
    Y2, H2 = 460, 200
    domain(p, "ho", 40, Y2, 520, H2, "Головной офис", "supporting", "CFO", [
        ("Финансы группы", "консолидация, бюджет", False),
        ("Персонал", "штат, графики", False),
        ("Закупки и инвентарь", "ТМЦ, парк оборудования", False),
        ("Управление сетью клиник", "справочники, нормативы", False),
    ], "кадровые данные сотрудников (ПДн)", "«Финансы и персонал группы»: консолидация, штат, инвентарь по клиникам")
    domain(p, "ph", 600, Y2, 520, H2, "Фарма (новый партнёр)", "supporting", "команда партнёра", [
        ("Электронные рецепты", "приём рецепта, резерв", False),
        ("Заказы и остатки", "отпуск, доставка, склад", False),
    ], "коммерческие условия с поставщиками", "«Отпуск препаратов и остатки» по клиникам и препаратам")
    domain(p, "el", 1160, Y2, 520, H2, "Медэлектроника (новый партнёр)", "supporting", "команда партнёра", [
        ("Парк и телеметрия", "device_id, показания, события", False),
        ("Сервис и прогноз отказов", "график обслуживания, заявки", False),
    ], "конструкторская документация, прошивки", "«Доступность оборудования» по клиникам и типам")

    # ---- row 3: generic
    Y3, H3 = 720, 170
    domain(p, "dp", 40, Y3, 1060, H3, "Платформа данных и портал самообслуживания", "generic", "офис CDO", [
        ("Lakehouse и витрины", "raw → clean → marts, ClickHouse", False),
        ("Семантический слой и каталог", "метрики, RLS, контракты, lineage", False),
        ("Портал и BI", "конструктор отчётов, DataLens, подписки", False),
        ("Песочницы доменов", "витрины команды домена", False),
    ], "ничего — платформа не владеет бизнес-данными, только хранит data products",
            "— (downstream: принимает контракты без тега med)")
    domain(p, "sec", 1130, Y3, 550, H3, "Платформа безопасности и среды", "generic", "CISO", [
        ("IAM / SSO", "домен, роль, уровень доступа", False),
        ("Политики (OPA)", "ABAC, RLS", False),
        ("KMS, аудит, SIEM", "ключи по доменам, журнал", False),
        ("IaC-шаблон домена", "среда, топики, место в каталоге", False),
    ], "—", "токены, решения ABAC/RLS, ключи и аудит для всех доменов")

    # ---- context-map relationships
    rel(p, "clin", "fin", "①", exit_=(1, 0.85), entry=(0, 0.85), lab=(0, -14))
    rel(p, "clin", "ai", "②", exit_=(0.85, 0), entry=(0.15, 0), points=[(482, 82), (1238, 82)], lab=(0, -12),
        bi=True)
    rel(p, "ho", "clin", "③", exit_=(0.2, 0), entry=(0.2, 1), lab=(-0.6, 14))
    rel(p, "clin", "ph", "④", exit_=(0.8, 1), entry=(0.2, 0), points=[(456, 448), (704, 448)], lab=(0.6, -12))
    rel(p, "ph", "fin", "⑤", exit_=(0.8, 0), entry=(0.8, 1), lab=(-0.6, 14))
    rel(p, "ho", "el", "⑥", exit_=(0.9, 1), entry=(0.3, 1), points=[(508, 680), (1316, 680)], lab=(0, -12),
        bi=True)
    p.vertex(None, "<b>⑦ Separate Ways:</b> медкарты и исследования ⇸ платформа данных",
             "text;html=1;align=left;verticalAlign=middle;fontSize=11;fontColor=#B85450;strokeColor=none;"
             "fillColor=none;", 1030, 316, 380, 18)

    # ---- data products → band → data platform
    pub(p, "clin", "band", "PL «Операции клиник»", exit_=(0.5, 1), entry=(0.158, 0), lab=(0, 0))
    pub(p, "fin", "band", "PL «Финансы клиентов»", exit_=(0.5, 1), entry=(0.5, 0), lab=(0, 0))
    pub(p, "ai", "band", "PL «Метрики ИИ»", exit_=(0.5, 1), entry=(0.841, 0), lab=(0, 0))
    pub(p, "ho", "band", "PL «Финансы и персонал группы»", exit_=(0.5, 0), entry=(0.158, 1), lab=(0, 0))
    pub(p, "ph", "band", "PL «Отпуск препаратов»", exit_=(0.5, 0), entry=(0.5, 1), lab=(0, 0))
    pub(p, "el", "band", "PL «Доступность оборудования»", exit_=(0.5, 0), entry=(0.841, 1), lab=(0, 0))
    pub(p, "band", "dp", "data products по контрактам; тег med отклоняется",
        exit_=(0.33, 1), entry=(0.5, 0), points=[(581, 700)], lab=(0.92, 0))
    pub(p, "band", "sec", "OAuth2-клиенты, ACL, политики", exit_=(0.6707, 1), entry=(0.02, 0), lab=(0.92, 0))
    pub(p, "dp", "sec", "", exit_=(1, 0.9), entry=(0, 0.9))

    # ---- table of relationships
    rows = "".join(f"<tr><td style='padding:3px 8px 3px 0;vertical-align:top;white-space:nowrap'><b>{esc(n)}</b></td>"
                   f"<td style='padding:3px 8px 3px 0;vertical-align:top;white-space:nowrap'>{esc(pair)}</td>"
                   f"<td style='padding:3px 8px 3px 0;vertical-align:top;white-space:nowrap'><i>{esc(pat)}</i></td>"
                   f"<td style='padding:3px 0;vertical-align:top'>{esc(why)}</td></tr>" for n, pair, pat, why in RELS)
    p.vertex(None, f"<b>Связи контекстов</b><table style='border-collapse:collapse;font-size:10px'>{rows}</table>",
             S_TABLE, 40, 920, 1640, 230)
    d.write(os.path.join(OUT, "Future2_0_domain_map.drawio"))
    print("domain map written")


build()
