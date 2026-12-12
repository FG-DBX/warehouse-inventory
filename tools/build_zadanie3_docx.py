# -*- coding: utf-8 -*-
"""Документ «Задание №3. Подключить мобильное приложение к серверу»."""

import os
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = r"D:\deepseek\gzq1"
SHOTS = os.path.join(ROOT, "tools", "shots")
OUT = os.path.join(ROOT, "Дун Бансинь_Задание_3.docx")
FONT = "Times New Roman"
MONO = "Courier New"
BODY = 14

doc = Document()

normal = doc.styles["Normal"]
normal.font.name = FONT
normal.font.size = Pt(BODY)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.space_after = Pt(0)

for lvl, size, before, after in ((1, 16, 18, 10), (2, 14, 14, 8)):
    st = doc.styles[f"Heading {lvl}"]
    st.font.name = FONT
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = RGBColor(0, 0, 0)
    st.paragraph_format.space_before = Pt(before)
    st.paragraph_format.space_after = Pt(after)
    st.paragraph_format.keep_with_next = True
    st.paragraph_format.line_spacing = 1.5


def setup_section(section):
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(3)
    section.right_margin = Cm(1.5)
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)


setup_section(doc.sections[0])


def para(text="", indent=1.25, size=BODY, bold=False, before=0, after=0,
         align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.first_line_indent = Cm(indent)
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = 1.5
    if text:
        r = p.add_run(text)
        r.font.name = FONT
        r.font.size = Pt(size)
        r.font.bold = bold
    return p


def bullet(text, size=13):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.left_indent = Cm(1.25)
    p.paragraph_format.first_line_indent = Cm(-0.45)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.4
    r = p.add_run("– " + text)
    r.font.name = FONT
    r.font.size = Pt(size)
    return p


def code(lines):
    text = "\n".join(lines)
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(0.6)
    pf.space_before = Pt(6)
    pf.space_after = Pt(10)
    pf.line_spacing = 1.0
    pf.keep_together = True
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), "F4F4F4")
    spacing = pPr.find(qn("w:spacing"))
    if spacing is not None:
        spacing.addprevious(shd)
    else:
        pPr.append(shd)
    for i, line in enumerate(text.split("\n")):
        if i:
            p.add_run().add_break()
        r = p.add_run(line)
        r.font.name = MONO
        r.font.size = Pt(8.5)
    return p


def table_caption(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = FONT
    r.font.size = Pt(12)
    r.font.italic = True
    return p


def cell_text(cell, text, size=11, bold=False):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.line_spacing = 1.0
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    r = p.add_run(text)
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = bold


def make_table(headers, rows, widths=None, caption_text=None):
    if caption_text:
        table_caption(caption_text)
    tbl = doc.add_table(rows=1, cols=len(headers))
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell_text(tbl.rows[0].cells[i], h, size=11, bold=True)
    for row in rows:
        cells = tbl.add_row().cells
        for i, value in enumerate(row):
            cell_text(cells[i], value, size=10.5)
    trPr = tbl.rows[0]._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    for r in tbl.rows:
        rp = r._tr.get_or_add_trPr()
        if rp.find(qn("w:cantSplit")) is None:
            rp.append(OxmlElement("w:cantSplit"))
    if widths:
        tbl.autofit = False
        for r in tbl.rows:
            for j, w in enumerate(widths):
                if j < len(r.cells):
                    r.cells[j].width = Cm(w)
    for r in tbl.rows[:-1]:
        for c in r.cells:
            for p in c.paragraphs:
                p.paragraph_format.keep_with_next = True
    gap = doc.add_paragraph()
    gap.paragraph_format.space_after = Pt(0)
    gap.paragraph_format.line_spacing = 1.0
    gap.add_run("").font.size = Pt(4)
    return tbl


def set_no_borders(table):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement("w:%s" % edge)
        el.set(qn("w:val"), "none")
        el.set(qn("w:sz"), "0")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "auto")
        borders.append(el)
    layout = tblPr.find(qn("w:tblLayout"))
    if layout is not None:
        layout.addprevious(borders)
    else:
        tblPr.append(borders)


def cell_no_margins(cell, value=40):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement("w:%s" % edge)
        el.set(qn("w:val"), "nil")
        borders.append(el)
    mar = OxmlElement("w:tcMar")
    for side in ("top", "left", "bottom", "right"):
        el = OxmlElement("w:%s" % side)
        el.set(qn("w:w"), str(value))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tcPr.append(borders)
    tcPr.append(mar)


FIG = {"n": 0}


def figure_row(items):
    table = doc.add_table(rows=1, cols=2)
    table.autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_no_borders(table)
    row = table.rows[0]
    row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    for idx, cell in enumerate(row.cells):
        cell.width = Cm(8.2)
        cell_no_margins(cell)
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(2)
        if idx < len(items):
            path, title = items[idx]
            FIG["n"] += 1
            p.add_run().add_picture(path, width=Cm(5.9))
            cp = cell.add_paragraph()
            cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cp.paragraph_format.space_before = Pt(4)
            cp.paragraph_format.space_after = Pt(2)
            r = cp.add_run("Рисунок %d — %s" % (FIG["n"], title))
            r.font.name = FONT
            r.font.size = Pt(11)
            r.font.bold = True
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(2)
    spacer.paragraph_format.line_spacing = 1.0


def add_page_number(paragraph):
    run = paragraph.add_run()
    f1 = OxmlElement("w:fldChar")
    f1.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = "PAGE"
    f2 = OxmlElement("w:fldChar")
    f2.set(qn("w:fldCharType"), "end")
    run._r.append(f1)
    run._r.append(it)
    run._r.append(f2)
    run.font.name = FONT
    run.font.size = Pt(12)


# ================= ТИТУЛЬНЫЙ ЛИСТ =================
for text in (
    "Министерство науки и высшего образования Российской Федерации",
    "Федеральное государственное бюджетное образовательное учреждение",
    "высшего образования",
    "«Владимирский государственный университет",
    "имени Александра Григорьевича и Николая Григорьевича Столетовых»",
    "(ВлГУ)",
):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(text)
    r.font.name = FONT
    r.font.size = Pt(12)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(18)
r = p.add_run("Кафедра информационных систем и программной инженерии")
r.font.name = FONT
r.font.size = Pt(12)

for _ in range(3):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(6)
r = p.add_run("ЗАДАНИЕ №3")
r.font.name = FONT
r.font.size = Pt(22)
r.font.bold = True

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(10)
r = p.add_run("Подключить мобильное приложение к серверу")
r.font.name = FONT
r.font.size = Pt(17)
r.font.bold = True

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(0)
r = p.add_run("по дисциплине")
r.font.name = FONT
r.font.size = Pt(14)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("«Разработка пользовательских интерфейсов мобильных приложений»")
r.font.name = FONT
r.font.size = Pt(14)

for _ in range(4):
    doc.add_paragraph()

for text in ("Выполнил:", "студент гр. ПРИк-223", "Дун Бансинь"):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(text)
    r.font.name = FONT
    r.font.size = Pt(13)

doc.add_paragraph()

for text in ("Принял:", "ст. преп. каф. ИСПИ Шамышев А.А."):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(text)
    r.font.name = FONT
    r.font.size = Pt(13)

for _ in range(3):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Владимир, 2026")
r.font.name = FONT
r.font.size = Pt(13)

# ================= ОСНОВНАЯ ЧАСТЬ =================
body_sec = doc.add_section(WD_SECTION.NEW_PAGE)
setup_section(body_sec)
body_sec.footer.is_linked_to_previous = False
fp = body_sec.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
add_page_number(fp)
pg = OxmlElement("w:pgNumType")
pg.set(qn("w:start"), "1")
body_sec._sectPr.append(pg)

# --- 1 ---
doc.add_heading("1 Цель задания", level=1)
para(
    "Цель задания — разработать API-сервер для мобильного приложения и подключить "
    "к нему клиент: настроить обмен данными по HTTP в формате JSON, перенести "
    "хранение данных из памяти приложения на сервер и убедиться, что операции, "
    "выполненные в интерфейсе, сохраняются в базе данных и отображаются на других "
    "экранах."
)
para("В ходе выполнения задания решались следующие задачи:", indent=1.25)
for t in (
    "выбрать технологию сервера и обосновать выбор;",
    "спроектировать модель данных из пяти сущностей и создать таблицы;",
    "реализовать REST API, включая авторизацию по токену;",
    "перенести бизнес-правила (расчёт остатков, проверку запаса) на сервер;",
    "заменить в приложении локальное состояние запросами к серверу;",
    "проверить сценарии: вход, приход, расход, отказ при нехватке запаса, оповещения.",
):
    bullet(t)

# --- 2 ---
doc.add_heading("2 Исходные данные", level=1)
para(
    "Исходные данные — приложение «Склад», разработанное в заданиях №1 и №2: "
    "12 экранов, макеты, дизайн-система и готовый интерфейс на React Native. "
    "На предыдущем этапе данные хранились в памяти приложения: массив товаров, "
    "складов и остатков заполнялся при запуске, а действия меняли только "
    "локальное состояние — после перезапуска всё возвращалось к исходному виду, "
    "и два пользователя не могли работать с одними данными."
)
para(
    "Требование третьего задания — создать API-сервер и выполнить из приложения "
    "запрос к нему. Поэтому локальное хранилище заменяется серверным: приложение "
    "запрашивает данные по HTTP и отправляет команды, а сервер хранит состояние "
    "в базе данных и выполняет проверки."
)

# --- 3 ---
doc.add_heading("3 Выбор технологий", level=1)
para(
    "Сервер реализован на Django с библиотекой Django REST Framework. Причины: "
    "встроенный ORM и миграции (таблицы создаются из моделей), готовая система "
    "аутентификации и токенов, панель администратора для просмотра и правки "
    "данных, а также SQLite в качестве базы по умолчанию — отдельный сервер базы "
    "данных не требуется, вся база хранится в одном файле db.sqlite3."
)
para(
    "На клиенте используется React Native с TypeScript; запросы выполняются через "
    "RTK Query — часть Redux Toolkit, которая кеширует ответы и автоматически "
    "обновляет списки после изменения данных. Такой слой убирает ручные запросы "
    "и повторяющийся код загрузки и ошибок."
)
make_table(
    ("Компонент", "Версия", "Роль"),
    [
        ("Python", "3.13", "среда выполнения сервера"),
        ("Django", "5.2.20", "веб-фреймворк, ORM, миграции, админ-панель"),
        ("Django REST Framework", "3.18.3", "сериализация и REST-эндпоинты"),
        ("djangorestframework-camel-case", "1.4.2", "camelCase в JSON для клиента"),
        ("SQLite", "встроенная", "база данных (файл db.sqlite3)"),
        ("React Native", "0.88.1", "мобильный клиент"),
        ("Redux Toolkit / RTK Query", "2.16.0", "состояние и загрузка данных"),
        ("react-redux", "9.3.1", "связывание store с компонентами"),
    ],
    widths=(6.2, 2.6, 7.7),
    caption_text="Таблица 1 — Стек серверной и клиентской части",
)

# --- 4 ---
doc.add_heading("4 Архитектура «клиент — сервер»", level=1)
para(
    "Приложение разделено на два независимых процесса. Мобильный клиент отвечает "
    "только за отображение и проверку ввода; сервер — за хранение данных и "
    "бизнес-правила. Обмен идёт по HTTP в формате JSON."
)
code([
    "React Native (экраны)",
    "        │  RTK Query: useGetStockQuery, useCreateMovementMutation …",
    "        ▼",
    "Redux store (auth + кеш ответов)",
    "        │  HTTP/JSON, заголовок Authorization: Token …",
    "        ▼",
    "Django REST Framework (server/)  →  SQLite (db.sqlite3)",
])
para(
    "Ключевой принцип — единственный источник истины. Остаток не считается в "
    "интерфейсе: приложение отправляет команду, сервер в одной транзакции "
    "проверяет данные, меняет остаток и записывает операцию, после чего клиент "
    "получает новое состояние. Поэтому цифры на экране остатков, движения и "
    "оповещений всегда согласованы между собой."
)
para(
    "После успешного изменения RTK Query помечает связанные данные устаревшими "
    "(теги Stock, Movement, Alert) и повторно запрашивает их. Экраны не содержат "
    "кода «обнови список после сохранения» — обновление происходит автоматически."
)

# --- 5 ---
doc.add_heading("5 Модель данных", level=1)
para(
    "На сервере созданы пять моделей. Таблицы генерируются миграциями Django, "
    "поэтому структура базы всегда соответствует коду."
)
make_table(
    ("Модель", "Основные поля", "Связи"),
    [
        ("User", "username, first_name, role, is_active", "1 → N Movement (оператор)"),
        ("Product", "name, sku, price, category, unit, threshold", "1 → N Stock, Movement"),
        ("Warehouse", "name, address, manager, phone", "1 → N Stock, Movement"),
        ("Stock", "product, warehouse, qty, updated_at", "уникальная пара товар + склад"),
        ("Movement", "type (IN/OUT), qty, party, note, operator, created_at", "ссылки на товар, склад, пользователя"),
    ],
    widths=(3.6, 7.4, 5.5),
    caption_text="Таблица 2 — Модели данных",
)
para(
    "Остаток хранится отдельной таблицей Stock, а не вычисляется по журналу "
    "операций: это ускоряет выборку и упрощает проверку при расходе. Журнал "
    "Movement при этом остаётся полной историей: тип операции, количество, "
    "контрагент, оператор и время."
)

# --- 6 ---
doc.add_heading("6 Серверная часть", level=1)
doc.add_heading("6.1 Настройка Django REST Framework", level=2)
para(
    "В настройках заданы четыре принципиальных параметра: аутентификация только "
    "по токену (сессионная требует CSRF и не подходит мобильному клиенту), "
    "рендерер и парсер camelCase (клиент получает productId и updatedAt вместо "
    "product_id), отключённая пагинация (списки небольшие, нужен обычный массив) "
    "и разрешение по умолчанию «только авторизованным»."
)
code([
    "REST_FRAMEWORK = {",
    "    'DEFAULT_AUTHENTICATION_CLASSES': [",
    "        'rest_framework.authentication.TokenAuthentication',",
    "    ],",
    "    'DEFAULT_PERMISSION_CLASSES': [",
    "        'rest_framework.permissions.IsAuthenticated',",
    "    ],",
    "    'DEFAULT_RENDERER_CLASSES': [",
    "        'djangorestframework_camel_case.render.CamelCaseJSONRenderer',",
    "    ],",
    "    'DEFAULT_PAGINATION_CLASS': None,",
    "}",
])

doc.add_heading("6.2 Модели", level=2)
para(
    "Фрагмент моделей: остаток и операция. Для Stock задано ограничение "
    "уникальности пары «товар + склад», иначе на одном складе могло бы появиться "
    "две строки одного товара."
)
code([
    "class Stock(models.Model):",
    "    product = models.ForeignKey(Product, on_delete=models.CASCADE)",
    "    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE)",
    "    qty = models.IntegerField(default=0)",
    "    updated_at = models.DateTimeField(auto_now=True)",
    "",
    "    class Meta:",
    "        unique_together = ('product', 'warehouse')",
    "",
    "class Movement(models.Model):",
    "    class Type(models.TextChoices):",
    "        IN = 'IN', 'Приход'",
    "        OUT = 'OUT', 'Расход'",
    "    type = models.CharField(max_length=3, choices=Type.choices)",
    "    product = models.ForeignKey(Product, on_delete=models.PROTECT)",
    "    warehouse = models.ForeignKey(Warehouse, on_delete=models.PROTECT)",
    "    qty = models.PositiveIntegerField()",
    "    operator = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)",
    "    created_at = models.DateTimeField(auto_now_add=True)",
])

doc.add_heading("6.3 Эндпоинты", level=2)
para(
    "API построено по REST: одна сущность — один набор адресов. Для журнала и "
    "остатков используются фильтры через параметры запроса."
)
make_table(
    ("Метод", "URL", "Назначение"),
    [
        ("POST", "/api/auth/login/", "вход, возвращает токен и пользователя"),
        ("GET", "/api/auth/me/", "текущий пользователь"),
        ("GET/POST/PATCH/DELETE", "/api/products/", "товары и их порог"),
        ("GET/POST/PATCH/DELETE", "/api/warehouses/", "склады"),
        ("GET", "/api/stock/?productId=&warehouseId=", "остатки с фильтрами"),
        ("GET", "/api/stock/alerts/", "оповещения: остаток ниже порога"),
        ("GET", "/api/movements/?type=&productId=", "журнал операций"),
        ("POST", "/api/movements/", "провести приход или расход"),
        ("GET/POST/PATCH", "/api/users/", "учётные записи (только админ)"),
        ("POST", "/api/users/{id}/toggle/", "блокировка и активация"),
    ],
    widths=(5.4, 6.8, 4.3),
    caption_text="Таблица 3 — Эндпоинты API",
)

doc.add_heading("6.4 Проведение прихода и расхода", level=2)
para(
    "Самый важный эндпоинт — создание операции. Он выполняется в одной транзакции: "
    "строка остатка блокируется на время изменения (select_for_update), затем "
    "проверяется достаточность запаса. При нехватке возвращается код 409 и "
    "фактическое доступное количество, при успехе — созданная операция и новое "
    "состояние остатка."
)
code([
    "with transaction.atomic():",
    "    stock, _ = Stock.objects.select_for_update().get_or_create(",
    "        product=product, warehouse=warehouse, defaults={'qty': 0})",
    "    if type_ == 'OUT' and qty > stock.qty:",
    "        return Response({",
    "            'error': 'Недостаточно запаса',",
    "            'code': 'INSUFFICIENT_STOCK',",
    "            'available': stock.qty,",
    "        }, status=409)",
    "    stock.qty += qty if type_ == 'IN' else -qty",
    "    stock.save()",
    "    movement = Movement.objects.create(..., operator=request.user)",
    "return Response({'movement': ..., 'stock': ...}, status=201)",
])
para(
    "Блокировка строки важна при одновременной работе: без неё два параллельных "
    "расхода могли бы прочитать одинаковый остаток и увести склад в минус."
)

doc.add_heading("6.5 Аутентификация", level=2)
para(
    "Вход возвращает токен, который клиент прикладывает к каждому следующему "
    "запросу. Заблокированная учётная запись получает отдельный код 403, "
    "неверный пароль — 400; это позволяет показать пользователю разные сообщения."
)
code([
    "user = User.objects.filter(username__iexact=username).first()",
    "if user is None or not user.check_password(password):",
    "    return Response({'error': 'Неверный логин или пароль',",
    "                     'code': 'BAD_CREDENTIALS'}, status=400)",
    "if not user.is_active:",
    "    return Response({'error': 'Учётная запись заблокирована',",
    "                     'code': 'ACCOUNT_BLOCKED'}, status=403)",
    "token, _ = Token.objects.get_or_create(user=user)",
    "return Response({'token': token.key, 'user': UserSerializer(user).data})",
])

# --- 7 ---
doc.add_heading("7 Подключение клиента", level=1)
doc.add_heading("7.1 Слой API на RTK Query", level=2)
para(
    "Все запросы описаны в одном модуле. Базовый адрес задаёт префикс /api, "
    "заголовок авторизации подставляется автоматически из состояния, а теги "
    "описывают, какие данные устаревают после каждой мутации."
)
code([
    "export const warehouseApi = createApi({",
    "  reducerPath: 'warehouseApi',",
    "  baseQuery: fetchBaseQuery({",
    "    baseUrl: BASE_URL,                 // http://10.0.2.2:8000/api",
    "    prepareHeaders: (headers, { getState }) => {",
    "      const token = (getState() as RootState).auth.token;",
    "      if (token) headers.set('authorization', `Token ${token}`);",
    "      return headers;",
    "    },",
    "  }),",
    "  tagTypes: ['Stock', 'Movement', 'Alert', 'Product', 'Warehouse', 'User'],",
    "  endpoints: build => ({",
    "    getStock: build.query<StockRow[], void>({",
    "      query: () => 'stock/', providesTags: ['Stock'],",
    "    }),",
    "    createMovement: build.mutation<..., MovePayload>({",
    "      query: body => ({ url: 'movements/', method: 'POST', body }),",
    "      invalidatesTags: ['Stock', 'Movement', 'Alert'],",
    "    }),",
    "  }),",
    "});",
])

doc.add_heading("7.2 Состояние и авторизация", level=2)
para(
    "Токен и пользователь хранятся в отдельном срезе состояния. Выход очищает "
    "этот срез и кеш запросов, чтобы следующий пользователь не увидел чужие данные."
)
code([
    "dispatch(setCredentials({ token, user }));      // после входа",
    "dispatch(clearCredentials());                   // при выходе",
    "dispatch(warehouseApi.util.resetApiState());    // очистка кеша",
])

doc.add_heading("7.3 Переход экранов на серверные данные", level=2)
para(
    "Локальный редьюсер, который раньше прибавлял и вычитал остатки, удалён. "
    "Каждый экран теперь получает данные запросом и показывает три состояния: "
    "загрузка, ошибка с кнопкой «Повторить» и сами данные."
)
make_table(
    ("Экран", "Источник данных", "Изменение"),
    [
        ("Вход", "POST /api/auth/login/", "токен в состоянии"),
        ("Остатки", "GET /api/stock/", "поиск и фильтры на клиенте"),
        ("Движение", "GET /api/movements/", "фильтры через параметры"),
        ("Оповещения", "GET /api/stock/alerts/", "список с порогами"),
        ("Приход / Расход", "POST /api/movements/", "остаток считает сервер"),
        ("Товары, склады, учётные записи", "GET/POST/PATCH/DELETE", "справочники"),
        ("Порог", "PATCH /api/products/{id}/", "пересчёт оповещений"),
    ],
    widths=(5.6, 6.2, 4.7),
    caption_text="Таблица 4 — Соответствие экранов и запросов",
)

doc.add_heading("7.4 Обработка ошибок", level=2)
para(
    "Сервер возвращает ошибки в едином формате, поэтому клиент показывает текст "
    "из ответа, а не общее «что-то пошло не так». Для отказа по запасу "
    "дополнительно подставляется доступное количество."
)
code([
    "if (value > (available ?? 0)) {",
    "  toast.show(`Недостаточно запаса: доступно ${available}`, 'error');",
    "  return;",
    "}",
    "try {",
    "  await createMovement({ type: 'OUT', productId, warehouseId, qty }).unwrap();",
    "  toast.show('Расход проведён', 'success');",
    "  back();",
    "} catch (error) {",
    "  toast.show(apiErrorMessage(error), 'error');   // 409/400/403",
    "}",
])

# --- 8 ---
doc.add_heading("8 Сетевая конфигурация", level=1)
para(
    "Адрес сервера зависит от того, где запущено приложение: внутри эмулятора "
    "localhost указывает на сам эмулятор, поэтому используется специальный адрес "
    "10.0.2.2 — он ведёт на компьютер."
)
make_table(
    ("Сценарий", "Адрес", "Дополнительно"),
    [
        ("Эмулятор Android", "http://10.0.2.2:8000/api", "—"),
        ("Телефон по USB", "http://localhost:8000/api", "adb reverse tcp:8000 tcp:8000"),
        ("Телефон по Wi-Fi", "http://<IP компьютера>:8000/api", "сервер запускается на 0.0.0.0, порт открыт в брандмауэре"),
    ],
    widths=(4.6, 6.8, 5.1),
    caption_text="Таблица 5 — Адрес API в разных условиях",
)
para(
    "Отдельный нюанс — разрешение на HTTP. В release-сборке Android по умолчанию "
    "запрещает незашифрованные запросы, поэтому для учебного варианта в манифесте "
    "включён параметр usesCleartextTraffic. В рабочем проекте это заменяется на "
    "HTTPS: сервер получает сертификат, а клиент обращается по защищённому "
    "протоколу."
)

# --- 9 ---
doc.add_heading("9 Проверка работы", level=1)
para(
    "Сервер запускается командой runserver на всех интерфейсах, затем приложение "
    "подключается к нему. Перед показом демонстрационные данные создаются командой "
    "seed_demo."
)
code([
    "cd D:\\deepseek\\gzq1\\server",
    "python manage.py migrate",
    "python manage.py seed_demo",
    "python manage.py runserver 0.0.0.0:8000",
])
para(
    "Серверная логика покрыта автоматическими тестами: проверяются вход, отказ "
    "заблокированной записи, обязательность токена, проведение прихода, отказ 409 "
    "при нехватке, формирование оповещения и права администратора. Все восемь "
    "тестов проходят."
)
make_table(
    ("Проверка", "Ожидаемый результат", "Результат"),
    [
        ("Вход ckadmin / 123456", "200, токен и роль clerk", "выполнено"),
        ("Вход sdadmin (заблокирован)", "403 ACCOUNT_BLOCKED", "выполнено"),
        ("Запрос без токена", "401", "выполнено"),
        ("Приход +20", "201, остаток увеличился", "выполнено"),
        ("Расход больше остатка", "409 и доступное количество", "выполнено"),
        ("Расход ниже порога", "201 и новая строка в оповещениях", "выполнено"),
        ("Справочники под администратором", "200; под кладовщиком 403", "выполнено"),
    ],
    widths=(5.6, 6.6, 4.3),
    caption_text="Таблица 6 — Результаты проверки",
)

doc.add_heading("9.1 Вход и главный экран", level=2)
para(
    "После входа приложение получает токен и строит меню по роли. Строка "
    "«Оповещений о низком запасе: 2» рассчитана сервером по текущим остаткам и "
    "порогам, а не задана в коде."
)
figure_row([
    (os.path.join(SHOTS, "v2_login.png"), "Экран входа"),
    (os.path.join(SHOTS, "v2_home4.png"), "Главный экран после входа"),
])

doc.add_heading("9.2 Приход: запрос из приложения", level=2)
para(
    "В форме прихода после выбора товара и склада подставляется текущий остаток, "
    "полученный запросом. При отправке создаётся операция, сервер увеличивает "
    "остаток и возвращает новое значение; приложение показывает подтверждение."
)
figure_row([
    (os.path.join(SHOTS, "v2_receipt_filled.png"), "Форма прихода с остатком с сервера"),
    (os.path.join(SHOTS, "v2_receipt_toast.png"), "Подтверждение проведения операции"),
])

doc.add_heading("9.3 Результат на других экранах", level=2)
para(
    "Остаток и журнал обновились автоматически: после прихода на 7 единиц значение "
    "стало 162, а в журнале появилась запись с оператором и временем. Это "
    "подтверждает, что данные хранятся на сервере, а экраны получают их запросами."
)
figure_row([
    (os.path.join(SHOTS, "v2_stock_after.png"), "Остатки после операции"),
    (os.path.join(SHOTS, "v2_movements.png"), "Журнал операций"),
])

# --- 10 ---
doc.add_heading("10 Вывод", level=1)
para(
    "В результате выполнения задания создан API-сервер на Django и Django REST "
    "Framework с базой данных SQLite и пятью сущностями, реализованы эндпоинты "
    "для всех экранов приложения, авторизация по токену и серверная проверка "
    "запаса. Мобильное приложение подключено к серверу: данные загружаются "
    "запросами, операции отправляются на сервер и сохраняются в базе, а списки "
    "обновляются автоматически после изменения."
)
para(
    "Проверка показала, что сценарии работают end-to-end: вход, приход, расход, "
    "отказ при нехватке запаса, формирование оповещений и разграничение прав. "
    "Разделение на клиент и сервер упрощает развитие проекта: новые экраны "
    "используют готовые эндпоинты, а правила расчёта остатков остаются в одном месте."
)

# --- источники ---
doc.add_heading("Список использованных источников", level=1)
sources = [
    "Техническое задание «Система управления запасами склада» : внутренний документ проекта. — Владимир, 2026. — 15 с.",
    "Django Documentation [Электронный ресурс]. — URL: https://docs.djangoproject.com/ (дата обращения: 12.12.2026).",
    "Django REST Framework [Электронный ресурс]. — URL: https://www.django-rest-framework.org/ (дата обращения: 12.12.2026).",
    "Redux Toolkit: RTK Query [Электронный ресурс]. — URL: https://redux-toolkit.js.org/rtk-query/overview (дата обращения: 12.12.2026).",
    "React Native Documentation [Электронный ресурс]. — URL: https://reactnative.dev/docs/getting-started (дата обращения: 12.12.2026).",
]
for i, src in enumerate(sources, 1):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.left_indent = Cm(0.75)
    p.paragraph_format.first_line_indent = Cm(-0.75)
    p.paragraph_format.line_spacing = 1.4
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    r = p.add_run("%d. %s" % (i, src))
    r.font.name = FONT
    r.font.size = Pt(12)

doc.core_properties.title = "Задание №3. Подключить мобильное приложение к серверу"
doc.core_properties.author = "Дун Бансинь"
doc.core_properties.subject = "Разработка пользовательских интерфейсов мобильных приложений"

doc.save(OUT)
print("saved:", OUT, os.path.getsize(OUT))
