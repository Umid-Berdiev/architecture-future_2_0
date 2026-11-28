"""Generate the Task 1 target-state C4 diagrams of "Future 2.0" (system context and container) as draw.io files.

    python3 tools/diagram/gen_c4.py Task1

Colour code (see legend on each page): blue — domain services, light blue — UI channels, purple — the cloud data
platform (self-service portal), green — cross-cutting governance and security blocks, grey — legacy systems kept
for the year and external systems. Yellow badges S1…S6 mark which key business scenario a container supports.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c4_lib import C4Diagram  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else "Task1"
os.makedirs(OUT, exist_ok=True)

SCENARIOS = ("<b>Ключевые бизнес-сценарии (метки на контейнерах):</b> "
             "<b>S1</b> — быстрая подготовка отчётности и самообслуживание; "
             "<b>S2</b> — независимое развитие финтех-направления; "
             "<b>S3</b> — независимое развитие ИИ-направления; "
             "<b>S4</b> — подключение новых бизнесов (фарма, медэлектроника) без доработки DWH; "
             "<b>S5</b> — изоляция медицинских и финансовых данных, требования регуляторов; "
             "<b>S6</b> — надёжность и масштабирование в облаке.")
LEGEND = ("<b>Легенда.</b> Синий — доменные сервисы и хранилища; голубой — пользовательские интерфейсы; "
          "<font color='#7B5EA7'><b>фиолетовый</b></font> — облачная платформа данных (витрина самообслуживания); "
          "<font color='#2E8B57'><b>зелёный</b></font> — сквозные блоки управления данными и безопасности; "
          "серый — унаследованные системы, сохраняемые на год, и внешние системы; тёмно-синий человек — сотрудник, "
          "серый — внешний пользователь. Жёлтая пунктирная граница — шаблон домена для будущих бизнесов; "
          "пунктирная связь — появляется по мере подключения.")
GREEN, GOLD = "#2E8B57", "#B38F00"


def tags(p, x, y, w, labels):
    """Place scenario badges right-aligned on the top edge of a container at (x, y, w)."""
    bx = x + w - 46
    for lab in reversed(labels):
        p.badge(lab, bx, y - 9)
        bx -= 48


# ============================================================================ context
def context():
    d = C4Diagram()
    p = d.page("context")
    p.title("TO-BE: Диаграмма контекста C4 — экосистема «Будущее 2.0» (горизонт 12 месяцев)", w=1700)
    p.text("<i>Четыре домена развиваются независимо, обмениваются через интеграционную платформу и публикуют "
           "неперсональные операционные данные в облачную платформу данных. Медицинские карты, истории болезни и "
           "результаты исследований остаются в контуре клиник и ИИ-сервисов и в витрину не попадают.</i>",
           20, 42, 1700, 40)

    # people
    p.person("op", "Оператор клиники", "Регистратура и врач: работа в медицинской системе", 300, 100)
    p.person("pat", "Пациент", "Обслуживается в клинике; его медданные не покидают контур клиник", 40, 560,
             external=True)
    p.person("bank_cl", "Клиент банка", "Счета, кредиты, оплата медуслуг", 1500, 100, external=True)
    p.person("biz", "Бизнес-пользователь домена", "Сам строит отчёты и срезы в пределах своего уровня доступа",
             300, 1180)
    p.person("mgmt", "Руководство группы (CEO, CFO, CDO)", "Сквозные KPI по всем направлениям", 560, 1180)
    p.person("de", "Команда данных домена", "Владеет data product домена: контракт, качество, SLA", 1500, 1180)

    # domain systems
    p.system("clin", "Медицинская система клиник", "Бывший DWH: SQL Server + PowerBuilder. Бизнес-логика заморожена, "
             "финтех- и ИИ-логика выведена. Хранит медкарты и снимки", 300, 330, kind="legacy", w=260, h=130)
    p.system("fin", "Финтех-платформа (банк)", "Сервисы на Go и Java, собственные данные и релизный цикл; "
             "отчётность в ЦБ внутри домена", 1500, 330, w=260, h=130)
    p.system("ai", "Платформа ИИ-сервисов", "Диагностика по снимкам и картам по запросу клиник; обучение моделей "
             "на псевдонимизированных данных в своём контуре", 1500, 530, w=260, h=130)
    p.system("ho", "Корпоративные сервисы головного офиса", "Финансовый учёт, персонал, закупки и инвентаризация, "
             "управление сетью клиник — вынесены из DWH", 300, 530, w=260, h=130)
    p.system("newb", "Новые бизнесы: фарма, медэлектроника", "Подключаются по шаблону домена: среда, контракт "
             "данных, место в каталоге", 1500, 730, external=True, w=260, h=120)

    # platforms
    p.system("intg", "Интеграционная платформа", "API Gateway для синхронных вызовов между доменами; Kafka с "
             "реестром схем для событий и data products", 820, 480, w=300, h=130)
    p.system("dp", "Платформа данных и портал самообслуживания", "Yandex Cloud: lakehouse, витрины, семантический "
             "слой, каталог, BI (DataLens), конструктор отчётов", 820, 820, kind="analytics", w=300, h=150)
    p.system("sec", "Платформа управления данными и безопасности", "IAM/SSO, ABAC-политики, KMS, аудит, "
             "мониторинг SLA, IaC-шаблон среды домена", 1260, 820, kind="privacy", w=300, h=150)

    # external
    p.system("reg_med", "Регуляторы здравоохранения", "Минздрав, РКН: 323-ФЗ, 152-ФЗ, врачебная тайна", 40, 340,
             external=True, w=200, h=110)
    p.system("reg_fin", "ЦБ РФ", "Банковская лицензия, 161-ФЗ, ГОСТ 57580, отчётность", 1900, 340, external=True,
             w=200, h=110)
    p.system("cloud", "Yandex Cloud", "Managed-сервисы, 3 зоны доступности, резервный регион", 1260, 1040,
             external=True, w=300, h=90)

    # people → systems
    p.rel("pat", "clin", "Приём, оплата", "", exit_=(0.5, 0), entry=(0.1, 1), points=[(140, 500), (326, 500)],
          lab=(0.2, -10))
    p.rel("op", "clin", "Записи, карты, снимки", "PowerBuilder-клиент", exit_=(0.5, 1), entry=(0.5, 0))
    p.rel("bank_cl", "fin", "Банковские операции", "Моб. банк, HTTPS", exit_=(0.5, 1), entry=(0.5, 0))
    p.rel("biz", "dp", "Отчёты, срезы, конструктор, подписки", "HTTPS, SSO, уровень доступа", exit_=(1, 0.3),
          entry=(0, 0.7), points=[(640, 1234)], lab=(0.3, 0))
    p.rel("mgmt", "dp", "Сквозные KPI группы", "HTTPS, SSO", exit_=(0.5, 0), entry=(0.3, 1))
    p.rel("de", "dp", "Публикация data product, контракты, качество", "Airflow, dbt, каталог", exit_=(0, 0.5),
          entry=(1, 0.8), points=[(1100, 1270)], lab=(0.1, 0))

    # domains ↔ integration
    p.rel("clin", "intg", "Счета пациентам, запрос диагностики ИИ; события «операции клиник» без медданных",
          "Camel-адаптер → API / Kafka", exit_=(1, 0.5), entry=(0, 0.3), points=[(700, 395), (700, 519)],
          lab=(0.2, 0))
    p.rel("ho", "intg", "Справочники, персонал, события финансов группы", "API / Kafka", exit_=(1, 0.5),
          entry=(0, 0.7), points=[(700, 595), (700, 571)], lab=(-0.3, 0))
    p.rel("fin", "intg", "Оплаты и кредиты для клиник; агрегаты финансов", "API / Kafka", exit_=(0, 0.5),
          entry=(1, 0.3), points=[(1260, 395), (1260, 519)], lab=(0.2, 0))
    p.rel("ai", "intg", "Заключения ИИ по запросу; метрики использования", "API / Kafka", exit_=(0, 0.5),
          entry=(1, 0.7), points=[(1260, 595), (1260, 571)], lab=(-0.3, 0))
    p.rel("newb", "intg", "Data product по контракту", "Kafka, Schema Registry", exit_=(0, 0.5), entry=(1, 0.9),
          dashed=True, points=[(1300, 790), (1300, 597)], lab=(0.3, 0))

    # integration → data platform, security
    p.rel("intg", "dp", "Data products доменов: только неперсональные операционные данные", "Kafka, CDC",
          exit_=(0.5, 1), entry=(0.5, 0))
    p.rel("dp", "sec", "SSO, ABAC, KMS, аудит", "", exit_=(1, 0.5), entry=(0, 0.5))
    p.rel("intg", "sec", "OAuth2-клиенты, ACL топиков", "OIDC, mTLS", exit_=(1, 0.5), entry=(0.3, 0),
          points=[(1350, 545), (1350, 760)], lab=(0.5, 0))
    p.rel("sec", "cloud", "Managed-сервисы, IAM, KMS, резервное копирование", "Terraform", exit_=(0.5, 1),
          entry=(0.5, 0))

    # regulators
    p.rel("clin", "reg_med", "Проверки", "", exit_=(0, 0.5), entry=(1, 0.5), dashed=True)
    p.rel("fin", "reg_fin", "Отчётность", "ЭДО", exit_=(1, 0.5), entry=(0, 0.5))

    p.text(SCENARIOS, 20, 1400, 1700, 40)
    p.text(LEGEND, 20, 1450, 1700, 60)
    d.write(os.path.join(OUT, "Future2_0_C4_context_to-be.drawio"))
    print("context written")


# ============================================================================ container
def container():
    d = C4Diagram()
    p = d.page("container")
    p.title("TO-BE: Диаграмма контейнеров C4 — «Будущее 2.0» через год: домены, интеграционная платформа, "
            "облачная платформа данных", w=2500)
    p.text("<i>Каждый домен владеет своими сервисами, данными и релизным циклом и публикует data product по "
           "контракту. Медицинские карты, истории болезни и результаты исследований не покидают контуров клиник и "
           "ИИ-сервисов. Платформа данных даёт витрину самообслуживания: отчёт по любому срезу в пределах уровня "
           "доступа без участия команды DWH.</i>", 20, 42, 2500, 40)

    # ---- people (top)
    p.person("op", "Оператор клиники", "Регистратура, врач: PowerBuilder-клиент", 60, 90)
    p.person("bank_cl", "Клиент банка", "Моб. банк, карты, кредиты", 610, 90, external=True)
    p.person("hr", "Сотрудник головного офиса", "Бухгалтерия, HR, закупки", 1610, 90)

    # ---- domain: clinics (legacy, frozen)      rows: y=380 (h≤120), y=520 (h=110); boundary 300..700
    p.boundary("b_clin", "Домен «Клиники» — медицинская система (легаси, заморожена на год)", "Software System",
               40, 300, 520, 400, stroke="#736782")
    p.container("pb", "Интерфейс оператора", "PowerBuilder", "Операционная работа клиник; развитие не планируется, "
                "замена — следующий этап", 60, 380, w=200, h=110, kind="legacy")
    p.container("mis", "Хранилище медсистемы (бывший DWH)", "SQL Server 2008 → 2019 (in-place)",
                "Медкарты, истории болезни, снимки, записи, счета клиник. Финтех- и ИИ-логика выведена; новые "
                "трансформации запрещены", 300, 380, w=240, h=120, kind="legacy", db=True)
    p.container("camel", "Адаптер легаси (anti-corruption)", "Apache Camel", "Единственный выход наружу: публикует "
                "операционные события без медданных; передаёт снимки ИИ только по запросу врача", 60, 520, w=200,
                h=110, kind="legacy")
    p.container("dp_clin", "Data product «Операции клиник»", "Debezium CDC + dbt", "Записи, загрузка врачей, "
                "выручка, персонал, инвентарь — без медданных, по контракту с тегами", 300, 520, w=240, h=110)
    tags(p, 300, 520, 240, ["S1", "S5"])

    # ---- domain: fintech
    p.boundary("b_fin", "Домен «Финтех» — банк (собственный контур ЦБ)", "Software System", 580, 300, 480, 400,
               stroke="#0E7DAD")
    p.container("bank", "Банковские сервисы", "Go, Java, Kubernetes", "Счета, платежи, кредиты, скоринг; "
                "собственный релизный цикл и SLA", 600, 380, w=220, h=110)
    tags(p, 600, 380, 220, ["S2"])
    p.container("fin_db", "Хранилища финтеха", "PostgreSQL, Kafka", "Банковская тайна: данные не покидают "
                "контур; ГОСТ 57580, 161-ФЗ", 840, 380, w=200, h=110, db=True)
    tags(p, 840, 380, 200, ["S5"])
    p.container("dp_fin", "Data product «Финансы клиентов»", "dbt + Kafka", "Агрегаты и обезличенные "
                "транзакции по контракту; детальные данные — только внутри домена", 600, 520, w=220, h=110)
    tags(p, 600, 520, 220, ["S1", "S2"])
    p.container("fin_reg", "Регуляторная отчётность", "Java", "Формы ЦБ, 115-ФЗ — строится из хранилищ домена, "
                "без DWH", 840, 520, w=200, h=110)
    tags(p, 840, 520, 200, ["S5"])

    # ---- domain: AI
    p.boundary("b_ai", "Домен «ИИ-сервисы» — медицинские данные в изолированном контуре", "Software System",
               1080, 300, 480, 400, stroke="#0E7DAD")
    p.container("ai_svc", "ИИ-сервисы диагностики", "Python, FastAPI", "Инференс по снимкам и картам по запросу "
                "клиник; результат возвращается врачу", 1100, 380, w=200, h=110)
    tags(p, 1100, 380, 200, ["S3"])
    p.container("ml", "ML-платформа", "Yandex DataSphere, MLflow", "Обучение, реестр моделей, feature store; "
                "выборки псевдонимизированы по соглашению с клиниками", 1340, 380, w=200, h=110)
    tags(p, 1340, 380, 200, ["S3"])
    p.container("ai_db", "Медицинское хранилище ИИ", "Object Storage + PostgreSQL", "Снимки и разметка; "
                "шифрование, отдельные ключи, доступ только сервисам домена", 1100, 520, w=200, h=110, db=True)
    tags(p, 1100, 520, 200, ["S5"])
    p.container("dp_ai", "Data product «Метрики ИИ»", "dbt + Kafka", "Объёмы, качество моделей, SLA, биллинг "
                "услуг ИИ — без медданных", 1340, 520, w=200, h=110)
    tags(p, 1340, 520, 200, ["S1"])

    # ---- domain: head office
    p.boundary("b_ho", "Домен «Головной офис» — корпоративные сервисы", "Software System", 1580, 300, 480, 400,
               stroke="#0E7DAD")
    p.container("erp", "Корпоративные сервисы", "ERP/HR (1С:ERP или аналог), Java", "Финансовый учёт, персонал, "
                "закупки, инвентаризация, управление сетью клиник — вынесены из DWH", 1600, 380, w=220, h=110)
    p.container("erp_db", "Корпоративная БД", "PostgreSQL", "Финансы группы, кадры, ТМЦ", 1840, 380, w=200,
                h=110, db=True)
    p.container("dp_ho", "Data product «Финансы и персонал группы»", "dbt + Kafka", "Консолидированные финансы, "
                "штат, инвентарь по клиникам — основа сквозных KPI", 1600, 520, w=440, h=110)
    tags(p, 1600, 520, 440, ["S1"])

    # ---- domain template: new businesses
    p.boundary("b_new", "Шаблон домена — новые бизнесы: фарма, медэлектроника (план)", "Software System", 2080,
               300, 460, 400, stroke=GOLD)
    p.container("nb_svc", "Доменные сервисы", "любой стек", "Разворачиваются в своей среде по IaC-шаблону", 2100,
                380, w=200, h=110)
    tags(p, 2100, 380, 200, ["S4"])
    p.container("nb_db", "БД домена", "на выбор домена", "Данные остаются у домена", 2320, 380, w=200, h=110,
                db=True)
    p.container("dp_new", "Data product по контракту", "dbt + Kafka", "Схема в реестре, теги в каталоге, SLA; "
                "подключение за недели без изменений в DWH и шине", 2100, 520, w=420, h=110)
    tags(p, 2100, 520, 420, ["S4"])

    # ---- integration platform                     boundary 760..940, containers 800..880
    p.boundary("b_int", "Интеграционная платформа", "Software System", 40, 760, 2500, 180, stroke="#0E7DAD")
    p.container("apigw", "API Gateway", "Yandex API Gateway / Kong", "Синхронные вызовы между доменами и к "
                "партнёрам: OAuth2, mTLS, версии контрактов, лимиты; заменяет ESB для новых интеграций", 60, 800,
                w=1000, h=80)
    tags(p, 60, 800, 1000, ["S2", "S3", "S4"])
    p.container("kafka", "Шина событий и data products", "Managed Kafka + Schema Registry", "Асинхронные события "
                "доменов и публикация data products; контракты Avro, ACL по доменам, ретеншен", 1300, 800,
                w=1220, h=80)
    tags(p, 1300, 800, 1220, ["S1", "S4", "S5"])

    # ---- data platform                            boundary 1000..1680; rows 1060, 1230, 1400
    p.boundary("b_dp", "Платформа данных и портал самообслуживания (Yandex Cloud)", "Software System", 40, 1000,
               1900, 680, stroke="#5B4480")
    A = dict(kind="analytics", h=120)
    R1, R2, R3 = 1060, 1230, 1400
    p.container("ingest", "Загрузка данных", "Data Transfer, Kafka Connect", "Подписка на data products и CDC; "
                "принимаются только контракты без медданных", 60, R1, w=220, **A)
    p.container("lake", "Lakehouse", "Object Storage + Apache Iceberg", "Слои raw → clean → marts по доменам; "
                "версии, time travel, хранение сотен ТБ", 320, R1, w=220, db=True, **A)
    tags(p, 320, R1, 220, ["S1", "S6"])
    p.container("engine", "Движок обработки", "Spark (Data Proc), Trino", "Трансформации и федеративные запросы; "
                "масштабируется по нагрузке", 580, R1, w=220, **A)
    tags(p, 580, R1, 220, ["S1", "S6"])
    p.container("orch", "Оркестрация и модели данных", "Managed Airflow + dbt", "Пайплайны data products, тесты, "
                "lineage в каталог; переиспользуемые трансформации", 840, R1, w=220, **A)
    tags(p, 840, R1, 220, ["S1"])
    p.container("dq", "Качество данных", "Soda / Great Expectations", "Проверки контрактов и SLA data products; "
                "алерт владельцу домена; результаты — в каталог", 1100, R1, w=220, **A)
    p.container("marts", "Витрины", "Managed ClickHouse", "Агрегаты для отчётов за секунды; срезы по доменам, "
                "TTL, реплики по зонам", 1360, R1, w=220, db=True, **A)
    tags(p, 1360, R1, 220, ["S1", "S6"])
    p.container("sandbox", "Песочницы доменов", "Trino + Object Storage", "Команда домена строит свои витрины "
                "без центральной очереди", 1620, R1, w=300, **A)
    tags(p, 1620, R1, 300, ["S2", "S3", "S4"])

    p.container("sem", "Семантический слой", "Cube / dbt Semantic Layer", "Единые метрики и измерения; RLS по "
                "домену и уровню доступа; сюда переносятся кастомизации Power BI", 60, R2, w=460, h=110,
                kind="analytics")
    tags(p, 60, R2, 460, ["S1", "S5"])
    p.container("catalog", "Каталог данных и контракты", "OpenMetadata", "Реестр data products: владельцы, SLA, "
                "теги (pii, fin, med-запрет), lineage; поиск данных пользователем", 560, R2, w=460, h=110,
                kind="analytics")
    tags(p, 560, R2, 460, ["S1", "S4", "S5"])
    p.container("dapi", "Data API", "REST / GraphQL, Go", "Программный доступ к витринам для доменов и партнёров",
                1060, R2, w=300, h=110, kind="analytics")
    tags(p, 1060, R2, 300, ["S4"])
    p.container("nb", "Среда аналитика", "Yandex DataSphere / JupyterHub", "Ноутбуки над витринами в пределах "
                "уровня доступа", 1400, R2, w=240, h=110, kind="analytics")
    p.container("export", "Подписки и рассылка", "Airflow + S3", "Регламентные отчёты по расписанию: Excel, PDF",
                1680, R2, w=240, h=110, kind="analytics")
    tags(p, 1680, R2, 240, ["S1"])

    p.container("portal", "Портал самообслуживания", "SPA TypeScript + API Go", "Единая точка входа: каталог "
                "отчётов, конструктор по срезам, заявки на доступ, подписки; уровень доступа из токена", 60, R3,
                w=460, h=110, kind="channel")
    tags(p, 60, R3, 460, ["S1"])
    p.container("bi", "BI и конструктор отчётов", "Yandex DataLens (embedded)", "Дашборды и self-service "
                "отчёты над семантическим слоем; заменяет Power BI", 560, R3, w=460, h=110, kind="channel")
    tags(p, 560, R3, 460, ["S1"])
    p.container("sql", "SQL-лаборатория", "Trino, DataLens SQL", "Ad-hoc запросы в пределах RLS", 1060, R3,
                w=300, h=110, kind="channel")
    p.text("<b>Надёжность и масштабирование (S6):</b> managed-сервисы в 3 зонах доступности, резервные копии в "
           "другом регионе, Terraform, автомасштабирование Data Proc и ClickHouse, среды выделены по доменам.",
           1400, R3 + 10, 520, 100)

    # ---- governance & security platform           boundary 1000..1680; left column adjoins the data platform
    p.boundary("b_sec", "Платформа управления данными и безопасности (сквозные блоки)", "Software System", 1980,
               1000, 560, 680, stroke=GREEN)
    G = dict(kind="privacy", w=250, h=120)
    L, R = 2000, 2270
    p.container("pdp", "Policy Decision Point", "OPA", "ABAC: домен × уровень доступа × теги; RLS для "
                "семантического слоя, SQL и Data API", L, R1, **G)
    tags(p, L, R1, 250, ["S5"])
    p.container("iam", "IAM / SSO", "Keycloak + Yandex Cloud IAM", "OIDC, MFA; в токене — домен, роль и уровень "
                "доступа сотрудника", R, R1, **G)
    tags(p, R, R1, 250, ["S5"])
    p.container("kms", "KMS и секреты", "Yandex KMS + Vault", "Ключи по доменам; шифрование Object Storage, "
                "ClickHouse, PostgreSQL", L, R2, **G)
    tags(p, L, R2, 250, ["S5"])
    p.container("mon", "Мониторинг и SLO", "Yandex Monitoring, VictoriaMetrics", "Свежесть витрин, время "
                "построения отчётов, SLA data products", R, R2, **G)
    tags(p, R, R2, 250, ["S1", "S6"])
    p.container("audit", "Аудит и SIEM", "OpenSearch", "Кто, что, когда по каждому обращению к тегированным "
                "данным; отчёты регуляторам", L, R3, **G)
    tags(p, L, R3, 250, ["S5"])
    p.container("iac", "IaC и среды доменов", "Terraform, Managed Kubernetes", "Шаблон среды нового домена: "
                "сеть, кластер, IAM, топики, место в каталоге", R, R3, **G)
    tags(p, R, R3, 250, ["S4", "S6"])
    p.text("<b>Исключено из витрины по решению бизнеса:</b> медкарты, истории болезни, результаты исследований. "
           "Контракт с тегом <i>med</i> отклоняется загрузкой и Privacy Gate в CI.", 2000, 1535, 520, 50)

    # ---- people (bottom)
    p.person("biz", "Бизнес-пользователь домена", "Отчёты и срезы в пределах уровня доступа", 60, 1760)
    p.person("mgmt", "Руководство группы", "Сквозные KPI по направлениям", 520, 1760)
    p.person("de", "Команда данных домена", "Владеет data product: контракт, качество, SLA", 980, 1760)
    p.person("steward", "Data steward / офис CDO", "Каталог, теги, политики доступа", 1400, 1760)

    # ================= relationships
    # people → domains
    p.rel("op", "pb", "Приём, записи, снимки", "десктоп", exit_=(0.5, 1), entry=(0.5, 0))
    p.rel("bank_cl", "bank", "Операции по счетам", "HTTPS, моб. банк", exit_=(0.5, 1), entry=(0.5, 0))
    p.rel("hr", "erp", "Учёт, кадры, закупки", "HTTPS, SSO", exit_=(0.5, 1), entry=(0.5, 0))

    # inside domains
    p.rel("pb", "mis", "ODBC", "", exit_=(1, 0.5), entry=(0, 0.4), lab=(0, -14))
    p.rel("mis", "camel", "Снимки по запросу врача", "", exit_=(0.1, 1), entry=(0.5, 0),
          points=[(324, 510), (160, 510)], lab=(0.3, -9))
    p.rel("mis", "dp_clin", "CDC без медтаблиц", "", exit_=(0.6, 1), entry=(0.6, 0), lab=(0, -52))
    p.rel("bank", "fin_db", "", "", exit_=(1, 0.5), entry=(0, 0.5))
    p.rel("fin_db", "dp_fin", "Агрегация, обезличивание", "", exit_=(0.3, 1), entry=(0.5, 0),
          points=[(900, 505), (710, 505)], lab=(0.3, -9))
    p.rel("fin_db", "fin_reg", "", "", exit_=(0.7, 1), entry=(0.7, 0))
    p.rel("ml", "ai_svc", "Модели", "", exit_=(0, 0.5), entry=(1, 0.5), lab=(0, -12))
    p.rel("ai_svc", "ai_db", "", "", exit_=(0.5, 1), entry=(0.5, 0))
    p.rel("ml", "ai_db", "Обучение", "", exit_=(0.3, 1), entry=(0.9, 0), points=[(1400, 505), (1280, 505)],
          lab=(0.3, -9))
    p.rel("ai_svc", "dp_ai", "", "", exit_=(1, 0.8), entry=(0, 0.5), points=[(1320, 468), (1320, 575)])
    p.rel("erp", "erp_db", "", "", exit_=(1, 0.5), entry=(0, 0.5))
    p.rel("erp_db", "dp_ho", "dbt", "", exit_=(0.5, 1), entry=(0.77, 0), lab=(0, 18))
    p.rel("nb_svc", "nb_db", "", "", exit_=(1, 0.5), entry=(0, 0.5))
    p.rel("nb_db", "dp_new", "dbt", "", exit_=(0.5, 1), entry=(0.76, 0), lab=(0, 18))

    # domains → API gateway (sync)
    p.rel("camel", "apigw", "Счёт пациенту, статус оплаты; запрос диагностики ИИ (без ФИО)",
          "REST, mTLS, OAuth2", exit_=(0.99, 1), entry=(0.198, 0), lab=(0, 0))
    p.rel("bank", "apigw", "Оплата услуг клиник, кредит на лечение", "REST, mTLS", exit_=(0, 0.8), entry=(0.53, 0),
          points=[(590, 468)], lab=(0.42, 0))
    p.rel("apigw", "ai_svc", "Запрос диагностики → заключение", "REST, mTLS", exit_=(0.95, 0), entry=(0, 0.5),
          points=[(1010, 760), (1070, 760), (1070, 435)], lab=(-0.35, 0))

    # data products → Kafka
    p.rel("dp_clin", "kafka", "Публикация", "Avro", exit_=(0.9, 1), entry=(0.02, 0),
          points=[(516, 750), (1324, 750)], lab=(0.9, 12))
    p.rel("dp_fin", "kafka", "Публикация", "Avro", exit_=(0.9, 1), entry=(0.08, 0),
          points=[(798, 738), (1398, 738)], lab=(0.5, -12))
    p.rel("dp_ai", "kafka", "Публикация", "Avro", exit_=(0.9, 1), entry=(0.18, 0), lab=(0, 36))
    p.rel("dp_ho", "kafka", "Публикация", "Avro", exit_=(0.5, 1), entry=(0.426, 0), lab=(0, 36))
    p.rel("dp_new", "kafka", "Публикация", "Avro", exit_=(0.5, 1), entry=(0.828, 0), dashed=True, lab=(0, 36))

    # integration → data platform
    p.rel("kafka", "ingest", "Подписка на data products", "Kafka, CDC", exit_=(0.02, 1), entry=(0.5, 0),
          points=[(1324, 975), (170, 975)], lab=(0, -12))
    p.rel("ingest", "lake", "raw", "", exit_=(1, 0.5), entry=(0, 0.5), lab=(0, -12))
    p.rel("engine", "lake", "clean, marts", "", exit_=(0, 0.5), entry=(1, 0.5), lab=(0, -12))
    p.rel("orch", "engine", "dbt, Spark", "", exit_=(0, 0.5), entry=(1, 0.5), lab=(0, -12))
    p.rel("dq", "orch", "проверки", "", exit_=(0, 0.5), entry=(1, 0.5), lab=(0, -12))
    p.rel("engine", "marts", "Агрегаты", "", exit_=(0.7, 0), entry=(0.5, 0),
          points=[(734, 1045), (1470, 1045)], lab=(0.5, -9))
    p.rel("lake", "sandbox", "Слои домена", "Trino", exit_=(0.5, 0), entry=(0.5, 0),
          points=[(430, 1030), (1770, 1030)], lab=(0.75, -9))
    p.rel("marts", "sem", "Витрины", "", exit_=(0.2, 1), entry=(0.9, 0), points=[(1404, 1205), (474, 1205)],
          lab=(0.3, -9))
    p.rel("orch", "catalog", "lineage", "", exit_=(0.5, 1), entry=(0.85, 0), lab=(0, 28))
    p.rel("marts", "dapi", "", "", exit_=(0.5, 1), entry=(0.9, 0), points=[(1470, 1215), (1330, 1215)])
    p.rel("marts", "nb", "", "", exit_=(0.73, 1), entry=(0.5, 0))
    p.rel("marts", "export", "", "", exit_=(0.95, 1), entry=(0.5, 0), points=[(1569, 1215), (1800, 1215)])
    p.rel("sem", "portal", "Метрики", "", exit_=(0.2, 1), entry=(0.2, 0), lab=(0, 24))
    p.rel("sem", "bi", "Метрики, измерения, RLS", "SQL API", exit_=(0.7, 1), entry=(0.3, 0),
          points=[(382, 1380), (698, 1380)], lab=(0.85, -12))
    p.rel("catalog", "portal", "Поиск данных, заявки на доступ", "", exit_=(0.1, 1), entry=(0.8, 0),
          points=[(606, 1365), (428, 1365)], lab=(0, -9))
    p.rel("portal", "bi", "embed, SSO", "", exit_=(1, 0.5), entry=(0, 0.5), lab=(0, -12))
    p.rel("sql", "marts", "Trino", "", exit_=(1, 0.5), entry=(0.1, 1), points=[(1382, 1455)], lab=(0.2, 14))

    # people → portal and platform
    p.rel("biz", "portal", "Отчёт по любому срезу своего уровня", "HTTPS, SSO", exit_=(0.5, 0), entry=(0.25, 1),
          lab=(-0.6, 0))
    p.rel("mgmt", "portal", "Сквозные KPI", "HTTPS, SSO", exit_=(0.5, 0), entry=(0.7, 1),
          points=[(620, 1720), (382, 1720)], lab=(0.3, -10))
    p.rel("de", "orch", "Пайплайны data product", "Git, Airflow", exit_=(0.5, 0), entry=(0.91, 1),
          points=[(1080, 1745), (1040, 1745)], lab=(-0.97, -12))
    p.rel("steward", "catalog", "Теги, владельцы, политики", "", exit_=(0.5, 0), entry=(0, 0.5),
          points=[(1500, 1725), (540, 1725), (540, 1285)], lab=(-0.6, -12))

    # security
    p.rel("portal", "iam", "Вход, токен с уровнем доступа", "OIDC", exit_=(0.5, 1), entry=(1, 0.5),
          points=[(290, 1610), (2560, 1610), (2560, 1120)], lab=(0.6, -14), color=GREEN)
    p.rel("apigw", "iam", "OAuth2-клиенты доменов", "OIDC, mTLS", exit_=(0.99, 1), entry=(0.5, 0),
          points=[(1050, 960), (2395, 960)], lab=(0.6, -14), color=GREEN)
    p.rel("b_dp", "pdp", "Решения ABAC / RLS", "OPA API", exit_=(1, 0.176), entry=(0, 0.5), lab=(0, -14),
          color=GREEN)
    p.rel("kms", "b_dp", "Ключи хранилищ", "KMS", exit_=(0, 0.5), entry=(1, 0.426), lab=(0, -14), color=GREEN,
          dashed=True)
    p.rel("b_dp", "audit", "События доступа", "", exit_=(1, 0.676), entry=(0, 0.5), lab=(0, -14), color=GREEN,
          dashed=True)
    p.rel("iac", "b_new", "Разворачивает среду домена", "Terraform", exit_=(1, 0.5), entry=(0.7, 1),
          points=[(2580, 1460), (2580, 730), (2402, 730)], lab=(0.8, -12), color=GOLD, dashed=True)

    p.text(SCENARIOS, 20, 2000, 2500, 40)
    p.text(LEGEND, 20, 2050, 2500, 60)
    d.write(os.path.join(OUT, "Future2_0_C4_container_to-be.drawio"))
    print("container written")


context()
container()
