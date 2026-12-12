# -*- coding: utf-8 -*-
"""Генерация документа «Задание №1. Рисование интерфейса мобильного приложения»."""

import os
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = r"D:\deepseek\gzq1"
SHOTS = os.path.join(ROOT, "WarehouseApp", "screenshots")
OUT = os.path.join(ROOT, "Дун Бансинь_Задание_1.docx")

FONT = "Times New Roman"
BODY_SIZE = 14

doc = Document()

# ---------- базовые стили ----------
normal = doc.styles["Normal"]
normal.font.name = FONT
normal.font.size = Pt(BODY_SIZE)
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


def para(text="", align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=1.25, size=BODY_SIZE,
         bold=False, space_before=0, space_after=0, line=1.5):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.first_line_indent = Cm(indent)
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = line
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


def caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(10)
    r = p.add_run(text)
    r.font.name = FONT
    r.font.size = Pt(12)
    r.font.italic = True
    return p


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
lines = [
    ("Министерство науки и высшего образования Российской Федерации", 12, False),
    ("Федеральное государственное бюджетное образовательное учреждение", 12, False),
    ("высшего образования", 12, False),
    ("«Владимирский государственный университет", 12, False),
    ("имени Александра Григорьевича и Николая Григорьевича Столетовых»", 12, False),
    ("(ВлГУ)", 12, False),
]
for text, size, bold in lines:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(text)
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = bold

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
r = p.add_run("ЗАДАНИЕ №1")
r.font.name = FONT
r.font.size = Pt(22)
r.font.bold = True

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(10)
r = p.add_run("Рисование интерфейса мобильного приложения")
r.font.name = FONT
r.font.size = Pt(18)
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
body = doc.add_section(WD_SECTION.NEW_PAGE)
setup_section(body)
body.footer.is_linked_to_previous = False
fp = body.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
add_page_number(fp)
pg = OxmlElement("w:pgNumType")
pg.set(qn("w:start"), "1")
body._sectPr.append(pg)

# --- 1. Цель задания ---
doc.add_heading("1 Цель задания", level=1)
para(
    "Цель задания — спроектировать пользовательский интерфейс мобильного приложения "
    "для управления запасами склада: определить состав экранов, визуальный язык, "
    "структуру навигации и состояния элементов так, чтобы макеты были готовы "
    "к непосредственной реализации."
)
para("В ходе выполнения задания решались следующие задачи:", indent=1.25)
for t in (
    "определить перечень экранов исходя из сценариев двух ролей — кладовщика и администратора;",
    "разработать визуальный стиль: цветовую палитру, типографику, сетку и базовые компоненты;",
    "нарисовать макеты всех экранов приложения;",
    "описать навигацию между экранами и состояния элементов (успех, ошибка, пустое состояние);",
    "проверить соответствие макетов функциональным требованиям технического задания.",
):
    bullet(t)

# --- 2. Исходные данные ---
doc.add_heading("2 Исходные данные", level=1)
para(
    "Проектируется мобильное приложение «Склад» для малых и средних складов. "
    "Приложение решает задачи ручного учёта: регистрацию прихода и расхода, "
    "автоматический расчёт остатков, контроль достаточности запаса, оповещение "
    "о снижении остатка ниже минимального порога, разграничение прав по ролям "
    "и журналирование операций. Источник требований — техническое задание "
    "«Система управления запасами склада»."
)
para(
    "В системе две роли. Кладовщик выполняет повседневные операции: приход, расход, "
    "просмотр остатков и движения запасов, просмотр оповещений. Администратор "
    "дополнительно управляет товарами, складами, учётными записями, настраивает "
    "минимальный порог запаса и просматривает журнал операций."
)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.LEFT
r = p.add_run("Таблица 1 — Характеристики проектируемого интерфейса")
r.font.name = FONT
r.font.size = Pt(12)
r.font.italic = True
p.paragraph_format.space_before = Pt(6)
p.paragraph_format.space_after = Pt(4)

tbl = doc.add_table(rows=1, cols=2)
tbl.style = "Table Grid"
tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
hdr = tbl.rows[0].cells
for i, text in enumerate(("Параметр", "Значение")):
    hdr[i].text = ""
    r = hdr[i].paragraphs[0].add_run(text)
    r.font.name = FONT
    r.font.size = Pt(12)
    r.font.bold = True

rows = [
    ("Платформа", "Android 8.0 и выше, портретная ориентация"),
    ("Разрешение экрана", "от 720×1280 px"),
    ("Аудитория", "сотрудники склада, базовые навыки работы со смартфоном"),
    ("Язык интерфейса", "русский, дополнительно — китайские подписи"),
    ("Тема оформления", "тёмная"),
    ("Количество экранов", "12 основных и 1 дополнительный (журнал операций)"),
]
for a, b in rows:
    cells = tbl.add_row().cells
    for cell, text, bold in ((cells[0], a, False), (cells[1], b, False)):
        cell.text = ""
        r = cell.paragraphs[0].add_run(text)
        r.font.name = FONT
        r.font.size = Pt(12)
        r.font.bold = bold

# --- 3. Инструменты и подход ---
doc.add_heading("3 Инструменты и подход к проектированию", level=1)
para(
    "Макеты выполнены в виде набора экранов размером 1080×2340 px (соотношение "
    "сторон современного смартфона). Работа велась в порядке «сначала дизайн-система, "
    "затем экраны»: сначала определена палитра, типографика и сетка, затем из них "
    "собраны базовые компоненты, и только после этого нарисованы экраны. Такой порядок "
    "обеспечивает единообразие: однотипные элементы на разных экранах выглядят "
    "одинаково и описываются один раз."
)
para(
    "Второй принцип — проверка макетов на реальном устройстве. Все экраны реализованы "
    "в React Native 0.88.1 и запущены на эмуляторе Pixel 5 (Android 13). Поэтому "
    "изображения в разделе 6 — это не рисунки, а фактические экраны работающего "
    "приложения: по ним видно реальные размеры шрифтов, отступы и поведение элементов "
    "при заполнении данными. Такой подход позволил сразу обнаружить и исправить "
    "проблемы, которые на статичном макете незаметны (например, перекрытие формы "
    "экранной клавиатурой)."
)

# --- 4. Дизайн-система ---
doc.add_heading("4 Дизайн-система", level=1)
doc.add_heading("4.1 Цветовая палитра", level=2)
para(
    "Выбрана тёмная тема: складские помещения часто имеют яркое верхнее освещение, "
    "а тёмный фон снижает блики и уменьшает расход энергии на OLED-экранах. Палитра "
    "построена на нейтральных серых тонах и трёх смысловых акцентах — синем "
    "(действия), зелёном (успех, приход), красном (ошибка, расход, выход) "
    "и жёлтом (предупреждение, низкий запас)."
)

p = doc.add_paragraph()
r = p.add_run("Таблица 2 — Цветовая палитра интерфейса")
r.font.name = FONT
r.font.size = Pt(12)
r.font.italic = True
p.paragraph_format.space_before = Pt(6)
p.paragraph_format.space_after = Pt(4)

tbl = doc.add_table(rows=1, cols=3)
tbl.style = "Table Grid"
tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
hdr = tbl.rows[0].cells
for i, text in enumerate(("Назначение", "HEX", "Где применяется")):
    cell = hdr[i]
    cell.text = ""
    r = cell.paragraphs[0].add_run(text)
    r.font.name = FONT
    r.font.size = Pt(12)
    r.font.bold = True
tbl.columns[0].width = Cm(5.2)
tbl.columns[1].width = Cm(2.6)
tbl.columns[2].width = Cm(8.7)

colors = [
    ("Фон экрана", "#101010", "подложка всех экранов"),
    ("Карточка", "#1A1A1A", "блоки информации, строки списков"),
    ("Поле ввода", "#151515", "текстовые поля и выпадающие списки"),
    ("Границы", "#333333", "рамки карточек и полей"),
    ("Основной текст", "#EDEDED", "заголовки, значения, названия"),
    ("Второстепенный текст", "#9B9B9B", "подписи, единицы измерения"),
    ("Акцент", "#4F72A8", "основные кнопки, активные элементы"),
    ("Фон акцента", "#22344A", "пункты меню, информационные блоки"),
    ("Успех", "#2F6B35", "кнопки сохранения, записи прихода"),
    ("Фон успеха", "#1E3A22", "карточки в норме, положительные сообщения"),
    ("Ошибка", "#7C3030", "кнопка выхода, записи расхода"),
    ("Фон ошибки", "#3A1C1C", "ошибки, заблокированные записи"),
    ("Предупреждение", "#7A5115", "пункт «Оповещения», предупреждения"),
    ("Фон предупреждения", "#3B2A0F", "карточки низкого запаса"),
]
for a, b, c in colors:
    cells = tbl.add_row().cells
    for cell, text in ((cells[0], a), (cells[1], b), (cells[2], c)):
        cell.text = ""
        r = cell.paragraphs[0].add_run(text)
        r.font.name = FONT
        r.font.size = Pt(11)
    cells[1].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

para(
    "Контраст текста проверен по требованиям WCAG 2.1: основной текст к фону — "
    "16,3:1, второстепенный — 6,9:1, текст на кнопке — 4,9:1, что превышает "
    "порог AA (4,5:1) для обычного текста. Смысловые цвета продублированы не только "
    "цветом, но и подписью («ниже порога», «Активен», «Заблокирован»), поэтому "
    "интерфейс остаётся понятным при нарушении цветовосприятия.",
    space_before=6,
)

doc.add_heading("4.2 Типографика", level=2)
para(
    "Используется один шрифт — системный шрифт платформы (Roboto на Android), "
    "что исключает загрузку дополнительных файлов и обеспечивает корректное "
    "отображение кириллицы. Размеры подчинены пятиступенчатой шкале."
)

p = doc.add_paragraph()
r = p.add_run("Таблица 3 — Типографическая шкала")
r.font.name = FONT
r.font.size = Pt(12)
r.font.italic = True
p.paragraph_format.space_before = Pt(6)
p.paragraph_format.space_after = Pt(4)

tbl = doc.add_table(rows=1, cols=4)
tbl.style = "Table Grid"
tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
hdr = tbl.rows[0].cells
for i, text in enumerate(("Стиль", "Размер", "Начертание", "Применение")):
    cell = hdr[i]
    cell.text = ""
    r = cell.paragraphs[0].add_run(text)
    r.font.name = FONT
    r.font.size = Pt(12)
    r.font.bold = True

for a, b, c, d in (
    ("Заголовок экрана", "16", "полужирное", "шапка экрана"),
    ("Крупный заголовок", "22", "полужирное", "приветствие, названия блоков"),
    ("Заголовок блока", "18", "полужирное", "карточки главного экрана"),
    ("Основной текст", "15", "обычное", "поля, значения, пункты меню"),
    ("Подпись", "13", "обычное", "пояснения к полям"),
    ("Микроподпись", "11", "обычное", "китайские подписи, служебные метки"),
):
    cells = tbl.add_row().cells
    for cell, text in ((cells[0], a), (cells[1], b), (cells[2], c), (cells[3], d)):
        cell.text = ""
        r = cell.paragraphs[0].add_run(text)
        r.font.name = FONT
        r.font.size = Pt(11)

doc.add_heading("4.3 Сетка, отступы и размеры", level=2)
para(
    "Базовый шаг сетки — 4 px. Все отступы кратны ему: 4, 8, 12, 16 и 24 px. "
    "Такой шаг даёт предсказуемые промежутки между элементами и позволяет "
    "переиспользовать компоненты без ручной подгонки."
)
for t in (
    "внешние отступы экрана — 16 px, промежуток между блоками — 12 px;",
    "радиусы скругления: карточки — 12 px, поля и кнопки — 10 px, метки — 8 px;",
    "высота кнопки — 48 px, поля ввода — 44 px, шапки экрана — 56 px;",
    "минимальная зона нажатия — 48×48 px (требование доступности);",
    "изображения и иконки — пиктограммы размером 14–22 px, без растровых иллюстраций.",
):
    bullet(t)

doc.add_heading("4.4 Базовые компоненты", level=2)
para(
    "Из повторяющихся элементов собрана библиотека компонентов. Каждый экран "
    "строится из них, поэтому визуальный язык остаётся единым, а изменения "
    "вносятся в одном месте."
)

p = doc.add_paragraph()
r = p.add_run("Таблица 4 — Состав библиотеки компонентов")
r.font.name = FONT
r.font.size = Pt(12)
r.font.italic = True
p.paragraph_format.space_before = Pt(6)
p.paragraph_format.space_after = Pt(4)

tbl = doc.add_table(rows=1, cols=3)
tbl.style = "Table Grid"
tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
hdr = tbl.rows[0].cells
for i, text in enumerate(("Компонент", "Назначение", "Где используется")):
    cell = hdr[i]
    cell.text = ""
    r = cell.paragraphs[0].add_run(text)
    r.font.name = FONT
    r.font.size = Pt(12)
    r.font.bold = True

for a, b, c in (
    ("Header", "шапка с заголовком, подзаголовком и кнопкой «назад»", "все экраны, кроме входа"),
    ("Card", "контейнер информации с цветовым вариантом", "списки, карточки товаров, ошибки"),
    ("Field", "поле ввода с подписью и признаком обязательности", "формы прихода, расхода, справочники"),
    ("Select", "выбор из списка в нижнем листе", "товар, склад, тип, период"),
    ("Sheet", "модальная форма снизу", "создание и редактирование записей"),
    ("Btn", "кнопка с вариантами primary / success / danger / ghost", "все формы и действия"),
    ("MenuRow", "пункт главного меню с иконкой и счётчиком", "главные экраны двух ролей"),
    ("StatusChip", "компактная метка состояния", "«ниже порога», «Активен», «IN/OUT»"),
    ("Toast", "всплывающее сообщение об успехе или ошибке", "результат любого действия"),
    ("EmptyState", "заглушка при отсутствии данных", "поиск, оповещения, справочники"),
    ("KeyValue", "строка «параметр — значение»", "карточка порога, детали записи"),
):
    cells = tbl.add_row().cells
    for cell, text in ((cells[0], a), (cells[1], b), (cells[2], c)):
        cell.text = ""
        r = cell.paragraphs[0].add_run(text)
        r.font.name = FONT
        r.font.size = Pt(11)

# --- 5. Навигация ---
doc.add_heading("5 Навигация", level=1)
para(
    "Навигация построена по схеме «авторизация → главный экран роли → функция → "
    "возврат». После входа система определяет роль и строит меню: кладовщик видит "
    "операции, администратор — администрирование. Экраны открываются поверх главного "
    "в стеке, поэтому возврат всегда ведёт на предыдущий экран — как кнопкой в шапке, "
    "так и аппаратной кнопкой «Назад»."
)

p = doc.add_paragraph()
r = p.add_run("Таблица 5 — Переходы между экранами")
r.font.name = FONT
r.font.size = Pt(12)
r.font.italic = True
p.paragraph_format.space_before = Pt(6)
p.paragraph_format.space_after = Pt(4)

tbl = doc.add_table(rows=1, cols=3)
tbl.style = "Table Grid"
tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
hdr = tbl.rows[0].cells
for i, text in enumerate(("Экран", "Куда ведёт", "Как вернуться")):
    cell = hdr[i]
    cell.text = ""
    r = cell.paragraphs[0].add_run(text)
    r.font.name = FONT
    r.font.size = Pt(12)
    r.font.bold = True

for a, b, c in (
    ("Вход", "главный экран кладовщика или администратора", "—"),
    ("Главный экран кладовщика", "приход, расход, остатки, движение, оповещения, выход", "кнопка «Выход»"),
    ("Главный экран администратора", "учётные записи, товары, склады, порог, журнал, выход", "кнопка «Выход»"),
    ("Приход", "—", "«Отмена» или «назад»"),
    ("Расход", "—", "«Отмена» или «назад»"),
    ("Остатки", "карточка позиции", "«назад»"),
    ("Движение запасов", "—", "«назад»"),
    ("Оповещения", "приход (по ссылке «Оформить приход»)", "«назад»"),
    ("Товары", "редактирование, настройка порога, удаление", "«назад»"),
    ("Склады", "создание и редактирование", "«назад»"),
    ("Учётные записи", "создание, редактирование, блокировка", "«назад»"),
    ("Настройка порога", "оповещения по товару", "«назад»"),
    ("Журнал операций", "—", "«назад»"),
):
    cells = tbl.add_row().cells
    for cell, text in ((cells[0], a), (cells[1], b), (cells[2], c)):
        cell.text = ""
        r = cell.paragraphs[0].add_run(text)
        r.font.name = FONT
        r.font.size = Pt(11)

# --- 6. Макеты ---
doc.add_heading("6 Макеты экранов", level=1)
para(
    "Ниже приведены все экраны приложения в порядке прохождения сценариев: "
    "авторизация, главные экраны двух ролей, операции прихода и расхода, просмотр "
    "данных, администрирование справочников и дополнительный экран журнала. "
    "Под каждым макетом перечислены элементы экрана и реализованные состояния."
)

doc.add_picture(os.path.join(SHOTS, "montage.png"), width=Cm(12.4))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
caption("Рисунок 1 — Общий состав экранов приложения")

SCREENS = [
    {
        "num": 2,
        "title": "Экран входа",
        "img": os.path.join(ROOT, "tools", "shots", "apk_release.png"),
        "bullets": [
            "логотип-заглушка и название системы;",
            "поля «Логин» и «Пароль» с подсказками внутри;",
            "основная кнопка «Войти» на всю ширину;",
            "блок демонстрационных учётных записей;",
            "состояния: неверный пароль, заблокированная запись — красное сообщение.",
        ],
    },
    {
        "num": 3,
        "title": "Главный экран кладовщика",
        "img": os.path.join(SHOTS, "02_clerk_home.png"),
        "bullets": [
            "приветствие с именем и текущей ролью;",
            "строка состояния оповещений (жёлтая при наличии, зелёная при отсутствии);",
            "меню операций: приход, расход, остатки, движение, оповещения;",
            "пункт «Оповещения» с числовым счётчиком;",
            "кнопка «Выход» красного тона.",
        ],
    },
    {
        "num": 4,
        "title": "Главный экран администратора",
        "img": os.path.join(SHOTS, "08_admin_home.png"),
        "bullets": [
            "тот же каркас: приветствие и состояние склада;",
            "меню администрирования: учётные записи, товары, склады, порог, журнал;",
            "зелёная группа — действия администратора;",
            "кнопка «Выход» отделена цветом и отступом.",
        ],
    },
    {
        "num": 5,
        "title": "Регистрация прихода",
        "img": os.path.join(SHOTS, "03_receipt_filled.png"),
        "bullets": [
            "обязательные поля «Товар», «Склад», «Количество» помечены звёздочкой;",
            "информационная карточка с текущим остатком после выбора;",
            "необязательные поля «Поставщик» и «Примечание»;",
            "кнопки «Отправить» и «Отмена» в одной строке;",
            "состояния: не заполнены обязательные поля, количество ≤ 0.",
        ],
    },
    {
        "num": 6,
        "title": "Регистрация расхода",
        "img": os.path.join(SHOTS, "04_issue_top.png"),
        "bullets": [
            "порядок полей «Склад → Товар», как в сценарии использования;",
            "зелёный индикатор «Доступно: N шт»;",
            "подсказка «Не более N» и остаток на выбранном складе;",
            "блок предупреждения о формировании оповещения;",
            "состояние ошибки: недостаточно запаса — красное сообщение с доступным количеством.",
        ],
    },
    {
        "num": 7,
        "title": "Остатки",
        "img": os.path.join(SHOTS, "05_stock.png"),
        "bullets": [
            "поиск по названию товара и артикулу;",
            "фильтры «Склад» и «Товар» в две колонки;",
            "карточки остатков с временем последнего обновления;",
            "метка «ниже порога» у критичных позиций;",
            "кнопки «Обновить» и сброс фильтров.",
        ],
    },
    {
        "num": 8,
        "title": "Движение запасов",
        "img": os.path.join(SHOTS, "06_movements.png"),
        "bullets": [
            "четыре фильтра: товар, склад, тип, период;",
            "цветовая маркировка записей: приход — зелёный, расход — красный;",
            "состав записи: тип, товар, склад, количество, контрагент;",
            "оператор и дата-время фиксируются автоматически;",
            "пустое состояние при отсутствии записей.",
        ],
    },
    {
        "num": 9,
        "title": "Оповещения о низком запасе",
        "img": os.path.join(SHOTS, "07_alerts_3.png"),
        "bullets": [
            "карточки с товаром, складом, остатком и порогом;",
            "жёлтый тон при остатке ниже порога, красный — при нулевом остатке;",
            "время фиксации и переход «Оформить приход»;",
            "пустое состояние «Нет оповещений»;",
            "пояснение правила формирования оповещения внизу экрана.",
        ],
    },
    {
        "num": 10,
        "title": "Управление товарами",
        "img": os.path.join(SHOTS, "10_products.png"),
        "bullets": [
            "поиск и кнопка добавления товара;",
            "карточка: название, артикул, цена, единица, категория, порог;",
            "действия «Редактировать», «Порог», «Удалить»;",
            "форма создания и редактирования в нижнем листе;",
            "запрет удаления товара, использованного в операциях.",
        ],
    },
    {
        "num": 11,
        "title": "Управление складами",
        "img": os.path.join(SHOTS, "11_warehouses.png"),
        "bullets": [
            "карточка склада: адрес, заведующий, телефон;",
            "счётчик позиций и суммарное количество единиц;",
            "добавление и редактирование в нижнем листе;",
            "запрет удаления склада, на котором есть остатки.",
        ],
    },
    {
        "num": 12,
        "title": "Управление учётными записями",
        "img": os.path.join(SHOTS, "09_users.png"),
        "bullets": [
            "список пользователей с логином и ролью;",
            "статус «Активен» / «Заблокирован» отдельной меткой;",
            "действия: редактировать, заблокировать, активировать;",
            "форма создания с выбором роли;",
            "запрет блокировки собственной учётной записи.",
        ],
    },
    {
        "num": 13,
        "title": "Настройка минимального порога",
        "img": os.path.join(SHOTS, "12_threshold.png"),
        "bullets": [
            "выбор товара из списка;",
            "карточка: категория, цена, суммарный остаток, действующий порог;",
            "разбивка остатков по складам;",
            "поле «Минимальный порог» и кнопка сохранения;",
            "статус «ниже порога» / «в норме» и переход к оповещениям.",
        ],
    },
    {
        "num": 14,
        "title": "Журнал операций",
        "img": os.path.join(SHOTS, "13_journal.png"),
        "bullets": [
            "тот же экран движения в режиме журнала;",
            "доступен только администратору;",
            "фильтры по товару, складу, типу и дате;",
            "показывает операции всех пользователей с указанием оператора.",
        ],
    },
]


def set_no_borders(table):
    tbl = table._tbl
    tblPr = tbl.tblPr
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


def fill_screen_cell(cell, screen):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(screen["img"], width=Cm(5.9))

    cap = cell.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before = Pt(2)
    cap.paragraph_format.space_after = Pt(4)
    r = cap.add_run("Рисунок %d — %s" % (screen["num"], screen["title"]))
    r.font.name = FONT
    r.font.size = Pt(11)
    r.font.bold = True

    for text in screen["bullets"]:
        bp = cell.add_paragraph()
        bp.alignment = WD_ALIGN_PARAGRAPH.LEFT
        bp.paragraph_format.left_indent = Cm(0.3)
        bp.paragraph_format.first_line_indent = Cm(-0.25)
        bp.paragraph_format.space_after = Pt(1)
        bp.paragraph_format.line_spacing = 1.05
        br = bp.add_run("• " + text)
        br.font.name = FONT
        br.font.size = Pt(10)


for i in range(0, len(SCREENS), 2):
    table = doc.add_table(rows=1, cols=2)
    table.autofit = False
    set_no_borders(table)
    row = table.rows[0]
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))
    left, right = row.cells
    left.width = Cm(8.2)
    right.width = Cm(8.2)
    cell_no_margins(left)
    cell_no_margins(right)
    fill_screen_cell(left, SCREENS[i])
    if i + 1 < len(SCREENS):
        fill_screen_cell(right, SCREENS[i + 1])
    else:
        right.paragraphs[0].text = ""

# --- 7. Соответствие требованиям ---
doc.add_heading("7 Соответствие макетов требованиям технического задания", level=1)
para(
    "Каждый пункт функциональных требований технического задания закреплён за "
    "конкретными экранами. Это проверка полноты: если требование не удаётся "
    "привязать к экрану, значит, интерфейс спроектирован не полностью."
)

p = doc.add_paragraph()
r = p.add_run("Таблица 6 — Требования и реализующие их экраны")
r.font.name = FONT
r.font.size = Pt(12)
r.font.italic = True
p.paragraph_format.space_before = Pt(6)
p.paragraph_format.space_after = Pt(4)

tbl = doc.add_table(rows=1, cols=3)
tbl.style = "Table Grid"
tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
hdr = tbl.rows[0].cells
for i, text in enumerate(("Требование", "Экраны", "Что обеспечивает")):
    cell = hdr[i]
    cell.text = ""
    r = cell.paragraphs[0].add_run(text)
    r.font.name = FONT
    r.font.size = Pt(12)
    r.font.bold = True

for a, b, c in (
    ("8.1 Аутентификация и права доступа", "1, 2, 3", "вход, определение роли, разное меню"),
    ("8.2 Функции администратора", "3, 9, 10, 11, 12, 13", "справочники, порог, журнал"),
    ("8.3 Регистрация прихода", "4", "форма, увеличение остатка, оператор и время"),
    ("8.4 Регистрация расхода", "5", "проверка остатка, уменьшение, оповещение"),
    ("8.5 Просмотр остатков", "6", "поиск, фильтры, время обновления"),
    ("8.6 Записи о движении запасов", "7, 14", "фильтры, состав записи, журнал"),
    ("8.7 Оповещения о низком запасе", "8, 13", "список оповещений, настройка порога"),
    ("8.8 Общие функции", "все", "адаптация под экран, язык, сообщения об ошибках"),
):
    cells = tbl.add_row().cells
    for cell, text in ((cells[0], a), (cells[1], b), (cells[2], c)):
        cell.text = ""
        r = cell.paragraphs[0].add_run(text)
        r.font.name = FONT
        r.font.size = Pt(11)

# --- 8. Принципы ---
doc.add_heading("8 Принципы, заложенные в макеты", level=1)
for t in (
    "Единая точка входа и предсказуемая навигация: любой экран закрывается кнопкой "
    "«назад» в шапке или аппаратной кнопкой, глубина стека не превышает трёх экранов.",
    "Крупные зоны нажатия (не менее 48×48 px) и один основной акцентный цвет на экран — "
    "интерфейс рассчитан на работу в перчатках и на ходу.",
    "Обязательные поля помечены звёздочкой, ошибки формулируются действием: "
    "«Недостаточно запаса: доступно 170 шт» вместо «Ошибка валидации».",
    "Результат каждого действия подтверждается сообщением: успех — зелёный тост, "
    "ошибка — красный, что исключает двойную отправку формы.",
    "Состояния данных видны всегда: время обновления остатков, оператор и время "
    "операции, метки «ниже порога» и «заблокирован».",
    "Дублирование смысла цветом и текстом обеспечивает доступность для пользователей "
    "с нарушением цветовосприятия.",
    "Двуязычные подписи (русский и китайский) упрощают демонстрацию приложения "
    "и подготовку к локализации.",
):
    bullet(t)

# --- 9. Вывод ---
doc.add_heading("9 Вывод", level=1)
para(
    "В результате выполнения задания спроектирован интерфейс мобильного приложения "
    "«Склад»: определены 12 основных и один дополнительный экран, разработана "
    "дизайн-система (палитра, типографика, сетка, библиотека из одиннадцати "
    "компонентов), описаны навигация и состояния элементов, проверено соответствие "
    "макетов функциональным требованиям технического задания."
)
para(
    "Макеты прошли проверку реализацией: приложение собрано на React Native 0.88.1 "
    "и запущено на эмуляторе, поэтому изображения в разделе 6 отражают фактическое "
    "поведение интерфейса, а не только его эскиз. Полученный набор экранов и "
    "компонентов может использоваться как основа для дальнейшей разработки, "
    "тестирования и оформления пояснительной записки."
)

# --- 10. Источники ---
doc.add_heading("Список использованных источников", level=1)
sources = [
    "Техническое задание «Система управления запасами склада» : внутренний документ проекта. — Владимир, 2026. — 15 с.",
    "React Native Documentation [Электронный ресурс]. — URL: https://reactnative.dev/docs/getting-started (дата обращения: 10.12.2026).",
    "Material Design 3 : Foundations [Электронный ресурс]. — URL: https://m3.material.io/foundations (дата обращения: 10.12.2026).",
    "Web Content Accessibility Guidelines (WCAG) 2.1 [Электронный ресурс]. — URL: https://www.w3.org/TR/WCAG21/ (дата обращения: 10.12.2026).",
    "Нильсен Я. Веб-дизайн : книга Якоба Нильсена. — Санкт-Петербург : Символ-Плюс, 2020. — 512 с.",
]
for i, src in enumerate(sources, 1):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.left_indent = Cm(0.75)
    p.paragraph_format.first_line_indent = Cm(-0.75)
    p.paragraph_format.line_spacing = 1.4
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("%d. %s" % (i, src))
    r.font.name = FONT
    r.font.size = Pt(12)

# --- постобработка таблиц: компактные строки, повтор шапки, запрет разрыва ---
for p in doc.paragraphs:
    if p.text.strip().startswith("Таблица "):
        p.paragraph_format.keep_with_next = True

for tbl in doc.tables:
    if tbl.style is None:
        continue
    for row in tbl.rows:
        trPr = row._tr.get_or_add_trPr()
        if trPr.find(qn("w:cantSplit")) is None:
            trPr.append(OxmlElement("w:cantSplit"))
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.line_spacing = 1.0
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
    if len(tbl.rows) > 1:
        head_trPr = tbl.rows[0]._tr.get_or_add_trPr()
        if head_trPr.find(qn("w:tblHeader")) is None:
            head_trPr.append(OxmlElement("w:tblHeader"))

# ширины колонок для таблиц с данными (индексы соответствуют порядку создания)
WIDTHS = {
    0: (5.5, 11.0),
    1: (5.0, 2.6, 8.9),
    2: (4.0, 2.6, 3.4, 6.5),
    3: (3.6, 6.4, 6.5),
    4: (4.6, 7.2, 4.7),
    12: (5.6, 3.4, 7.5),
}
for idx, widths in WIDTHS.items():
    if idx < len(doc.tables):
        tbl = doc.tables[idx]
        tbl.autofit = False
        for row in tbl.rows:
            for j, w in enumerate(widths):
                if j < len(row.cells):
                    row.cells[j].width = Cm(w)

doc.core_properties.title = "Задание №1. Рисование интерфейса мобильного приложения"
doc.core_properties.author = "Дун Бансинь"
doc.core_properties.subject = "Разработка пользовательских интерфейсов мобильных приложений"

doc.save(OUT)
print("saved:", OUT, os.path.getsize(OUT))
