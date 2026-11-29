"""Draw the Eisenhower matrix of Task 1 problems as a draw.io file.

    python3 tools/diagram/gen_matrix.py Task1

The quadrant contents are data below (problem id, short name, decision); the geometry is computed.
"""
import html
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c4_lib import C4Diagram  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else "Task1"
os.makedirs(OUT, exist_ok=True)

# (title, subtitle, fill, stroke, items); item = (id, short name, business goal)
QUADRANTS = [
    ("I. Срочно и важно — делать сейчас (Must)", "Блокируют цели промежуточного состояния и несут регуляторный риск",
     "#F8CECC", "#B85450", [
         ("P-02", "Отчёты строятся часами", "выручка, скорость решений"),
         ("P-03", "Нет самообслуживания в отчётности", "time-to-market отчётности"),
         ("P-05", "Мед- и финданные в общем хранилище", "регуляторика, доступ по уровню"),
         ("P-06", "Нет модели доступа по доменам и уровням", "без неё портал невозможен"),
         ("P-01", "Бизнес-логика всех направлений в DWH на SQL Server 2008", "TTM финтеха и ИИ, EOL-риск"),
         ("P-14", "Регуляторные требования к облаку не проработаны", "блокер миграции"),
     ]),
    ("II. Важно, не срочно — планировать (Should / Could)", "Фундамент целевой архитектуры: закладывается в "
     "ближайшие кварталы", "#DAE8FC", "#6C8EBF", [
         ("P-07", "ESB как единая точка интеграции", "подключение новых бизнесов"),
         ("P-08", "Нет доменных границ, владельцев и контрактов данных", "масштабирование, доверие к цифрам"),
         ("P-04", "Power BI с кастомизациями поверх DWH", "единые KPI, стоимость поддержки"),
         ("P-09", "Дублирование трансформаций", "TTM, нагрузка"),
         ("P-11", "On-prem без DR и масштабирования", "надёжность, затраты"),
         ("P-12", "Нет платформы данных для ML", "качество медсервисов"),
     ]),
    ("III. Срочно, не важно — делегировать", "Снимается инструментами и подрядчиками без участия архитектурной "
     "команды", "#FFF2CC", "#D6B656", [
         ("P-13", "Нет мониторинга качества данных и SLA отчётов", "платформенная команда: Soda + алерты"),
         ("P-10a", "Поддержка PowerBuilder-клиента", "подрядчик / вендор на год"),
     ]),
    ("IV. Не срочно, не важно — отложить (Won't на год)", "Легаси допустимо сохранить в домене клиник", "#F5F5F5",
     "#999999", [
         ("P-10b", "Замена PowerBuilder-клиента", "после выноса логики из DWH"),
         ("—", "Полная замена медсистемы клиник (DWH)", "следующий горизонт"),
         ("—", "Аналитика по медкартам", "исключена решением бизнеса"),
     ]),
]

S_Q = ("rounded=1;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};align=left;verticalAlign=top;"
       "spacing=14;fontSize=12;fontColor=#333333;")
S_AX = "text;html=1;align=center;verticalAlign=middle;fontSize=14;fontStyle=1;strokeColor=none;fillColor=none;"
S_AXV = S_AX + "rotation=-90;"


def esc(t):
    return html.escape(t, quote=False)


def quadrant_html(title, subtitle, items):
    rows = "".join(f"<tr><td style='padding:3px 8px 3px 0;white-space:nowrap;vertical-align:top'><b>{esc(i)}</b></td>"
                   f"<td style='padding:3px 8px 3px 0;vertical-align:top'>{esc(n)}</td>"
                   f"<td style='padding:3px 0;vertical-align:top;color:#555555'><i>{esc(g)}</i></td></tr>"
                   for i, n, g in items)
    return (f"<font style='font-size:15px'><b>{esc(title)}</b></font><br>"
            f"<font style='font-size:11px;color:#555555'>{esc(subtitle)}</font><br><br>"
            f"<table style='border-collapse:collapse;font-size:12px'>{rows}</table>")


def matrix():
    d = C4Diagram()
    p = d.page("eisenhower")
    p.title("Матрица Эйзенхауэра — проблемы ИТ-ландшафта «Будущего 2.0» (см. 02-problems.md, 03-prioritization.md)",
            w=1400)
    p.text("<i>Срочность — блокирует ли проблема цели промежуточного состояния (2–3 месяца) или несёт текущий "
           "регуляторный/операционный риск; важность — влияние на выручку, time-to-market и качество медицинских "
           "и финансовых сервисов в горизонте года.</i>", 20, 42, 1400, 40)
    X0, Y0, W, H, GAP = 100, 130, 640, 250, 20
    pos = [(X0, Y0), (X0 + W + GAP, Y0), (X0, Y0 + H + GAP), (X0 + W + GAP, Y0 + H + GAP)]
    for (title, sub, fill, stroke, items), (x, y) in zip(QUADRANTS, pos):
        p._plain(quadrant_html(title, sub, items), S_Q.format(fill=fill, stroke=stroke), x, y, W, H)
    # axes
    p._plain("<b>ВАЖНО</b> ↑", S_AXV, X0 - 80, Y0 + H // 2 - 20, 100, 40)
    p._plain("<b>НЕ ВАЖНО</b>", S_AXV, X0 - 80, Y0 + H + GAP + H // 2 - 20, 100, 40)
    p._plain("<b>СРОЧНО</b>", S_AX, X0, Y0 + 2 * H + GAP + 10, W, 30)
    p._plain("<b>НЕ СРОЧНО</b> →", S_AX, X0 + W + GAP, Y0 + 2 * H + GAP + 10, W, 30)
    p.text("<b>Связь с целями бизнеса:</b> квадрант I — то, без чего не появится витрина самообслуживания и что "
           "держит группу в зоне регуляторного риска; квадрант II — архитектурный фундамент для независимого развития "
           "направлений и подключения новых бизнесов; квадрант III — операционные задачи, которые закрываются "
           "инструментами и подрядчиками; квадрант IV — легаси, сохранение которого на год разрешено бизнесом.",
           X0, Y0 + 2 * H + GAP + 60, 2 * W + GAP, 60)
    d.write(os.path.join(OUT, "Future2_0_eisenhower_matrix.drawio"))
    print("matrix written")


matrix()
