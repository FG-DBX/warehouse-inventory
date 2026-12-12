# -*- coding: utf-8 -*-
"""Пояснительная записка к курсовому проекту."""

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
OUT = os.path.join(ROOT, "Дун Бансинь_Пояснительная_записка.docx")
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


def numbered(idx, text, size=13):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.left_indent = Cm(1.6)
    p.paragraph_format.first_line_indent = Cm(-0.8)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.4
    r = p.add_run("%d. %s" % (idx, text))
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
    from docx.enum.table import WD_ALIGN_VERTICAL

    cell.text = ""
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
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
        for j, w in enumerate(widths):
            if j < len(tbl.columns):
                tbl.columns[j].width = Cm(w)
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


TOC_ENTRIES = [
    (1, "ВВЕДЕНИЕ"),
    (1, "1 Анализ предметной области"),
    (2, "1.1 Описание деятельности склада"),
    (2, "1.2 Обзор существующих решений"),
    (2, "1.3 Требования к системе"),
    (1, "2 Постановка задачи и выбор технологий"),
    (2, "2.1 Роли и сценарии"),
    (2, "2.2 Выбор технологий"),
    (1, "3 Проектирование системы"),
    (2, "3.1 Архитектура"),
    (2, "3.2 Модель данных"),
    (2, "3.3 Программный интерфейс"),
    (2, "3.4 Проектирование интерфейса"),
    (2, "3.5 Взаимодействие компонентов"),
    (1, "4 Реализация"),
    (2, "4.1 Серверная часть"),
    (2, "4.2 Клиентская часть"),
    (2, "4.3 Разграничение прав"),
    (1, "5 Тестирование"),
    (2, "5.1 Методика"),
    (2, "5.2 Результаты"),
    (1, "6 Практическая значимость"),
    (1, "ЗАКЛЮЧЕНИЕ"),
    (1, "СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ"),
    (1, "ПРИЛОЖЕНИЕ А. Перечень экранов приложения"),
]


def load_toc_pages():
    path = os.path.join(ROOT, "tools", "toc_pages.json")
    if not os.path.exists(path):
        return {}
    import json
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def render_toc(pages):
    from docx.enum.text import WD_TAB_ALIGNMENT, WD_TAB_LEADER

    if not pages:
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.0
        p.add_run("").font.size = Pt(2)
        return

    for level, title in TOC_ENTRIES:
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.left_indent = Cm(0 if level == 1 else 0.8)
        p.paragraph_format.tab_stops.add_tab_stop(
            Cm(16.5), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS
        )
        page = pages.get(title, "")
        r = p.add_run("%s\t%s" % (title, page))
        r.font.name = FONT
        r.font.size = Pt(13 if level == 1 else 12)
        r.font.bold = level == 1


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
p.paragraph_format.space_before = Pt(16)
r = p.add_run("Кафедра информационных систем и программной инженерии")
r.font.name = FONT
r.font.size = Pt(12)

for _ in range(2):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(4)
r = p.add_run("ПОЯСНИТЕЛЬНАЯ ЗАПИСКА")
r.font.name = FONT
r.font.size = Pt(20)
r.font.bold = True

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(10)
r = p.add_run("к курсовому проекту")
r.font.name = FONT
r.font.size = Pt(15)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(0)
r = p.add_run("по дисциплине «Разработка пользовательских интерфейсов")
r.font.name = FONT
r.font.size = Pt(13)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(14)
r = p.add_run("мобильных приложений»")
r.font.name = FONT
r.font.size = Pt(13)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(0)
r = p.add_run("на тему: «Разработка мобильного приложения")
r.font.name = FONT
r.font.size = Pt(14)
r.font.bold = True

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(10)
r = p.add_run("для управления запасами склада»")
r.font.name = FONT
r.font.size = Pt(14)
r.font.bold = True

for _ in range(3):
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

for text in ("Руководитель:", "ст. преп. каф. ИСПИ Шамышев А.А."):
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

# ================= ОГЛАВЛЕНИЕ =================
toc_sec = doc.add_section(WD_SECTION.NEW_PAGE)
setup_section(toc_sec)
toc_sec.footer.is_linked_to_previous = False
fp = toc_sec.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
add_page_number(fp)
pg = OxmlElement("w:pgNumType")
pg.set(qn("w:start"), "2")
toc_sec._sectPr.append(pg)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(12)
r = p.add_run("СОДЕРЖАНИЕ")
r.font.name = FONT
r.font.size = Pt(16)
r.font.bold = True

add_toc_pages = load_toc_pages()
render_toc(add_toc_pages)

# ================= ВВЕДЕНИЕ =================
doc.add_page_break()
doc.add_heading("ВВЕДЕНИЕ", level=1)
para(
    "Малые и средние склады до сих пор часто ведут учёт вручную: записи в "
    "тетради, таблицы в Excel, сообщения в мессенджерах. При таком подходе "
    "остатки быстро расходятся с реальностью, приход и расход фиксируются "
    "с задержкой, а о снижении запаса до критического уровня узнают уже после "
    "того, как товар закончился. Ошибки в остатках приводят к отказам в "
    "обслуживании клиентов и к лишним закупкам."
)
para(
    "Мобильное приложение решает эту проблему иначе: сотрудник работает со "
    "смартфоном прямо на складе, операция фиксируется в момент выполнения, "
    "остаток пересчитывается автоматически, а данные доступны всем участникам "
    "одновременно. Для этого приложение подключается к серверу, который хранит "
    "данные и выполняет проверки."
)
para("Актуальность работы определяется следующими факторами:", indent=1.25)
bullet("ручной учёт занимает время и порождает ошибки, которые обнаруживаются слишком поздно;")
bullet("на складе нужна работа «с пола», а не за стационарным компьютером;")
bullet("данные должны быть общими для кладовщика и администратора;")
bullet("контроль минимального запаса позволяет заранее планировать закупки.")
para(
    "Цель курсового проекта — разработать мобильное приложение для управления "
    "запасами склада с серверной частью, обеспечивающее регистрацию прихода и "
    "расхода, автоматический расчёт остатков и оповещение о низком запасе."
)
para("Для достижения цели решаются следующие задачи:", indent=1.25)
for i, t in enumerate((
    "проанализировать предметную область и существующие решения;",
    "сформулировать функциональные и нефункциональные требования;",
    "спроектировать архитектуру «клиент — сервер» и модель данных;",
    "спроектировать пользовательский интерфейс и навигацию;",
    "реализовать серверную часть с REST API и базой данных;",
    "реализовать мобильный клиент и подключить его к серверу;",
    "провести тестирование и оценить результат.",
), 1):
    numbered(i, t)
para(
    "Объект исследования — процессы учёта запасов на малом складе. Предмет "
    "исследования — методы и средства разработки мобильного приложения, "
    "обеспечивающего такой учёт."
)
para(
    "При выполнении проекта использовались анализ предметной области, "
    "проектирование интерфейса на основе макетов, клиент-серверная архитектура "
    "и тестирование сценариев. Пояснительная записка состоит из введения, "
    "пяти разделов, заключения, списка источников и приложения."
)

# ================= 1 =================
doc.add_heading("1 Анализ предметной области", level=1)
doc.add_heading("1.1 Описание деятельности склада", level=2)
para(
    "Склад принимает товар от поставщиков, хранит его и отпускает получателям. "
    "Каждая операция изменяет остаток: приход увеличивает количество, расход "
    "уменьшает. Для контроля устанавливается минимальный порог — значение, ниже "
    "которого запас считается критическим и требует пополнения."
)
para(
    "В небольшом складе обычно работают две категории сотрудников. Кладовщик "
    "выполняет повседневные операции: принимает и отпускает товар, смотрит "
    "остатки, отслеживает движение. Администратор управляет справочниками "
    "(товары, склады, учётные записи), настраивает пороги и просматривает "
    "журнал операций."
)
para(
    "Особенность предметной области — жёсткая связь между операцией и остатком. "
    "Нельзя отпустить товар, которого нет; нельзя принять товар, не указав "
    "склад. Поэтому проверки должны выполняться в момент операции и в одном "
    "месте, иначе остатки на разных устройствах разойдутся."
)

doc.add_heading("1.2 Обзор существующих решений", level=2)
para(
    "На рынке существуют как универсальные системы учёта, так и специализированные "
    "WMS-решения. Их краткая характеристика приведена в таблице 1."
)
make_table(
    ("Решение", "Возможности", "Ограничения для малого склада"),
    [
        ("Бумажный журнал / Excel", "простота, нет затрат", "ошибки, нет общей базы, нет оповещений"),
        ("1С:Склад", "полный учёт, отчёты", "стоимость, сложность настройки, громоздкий интерфейс"),
        ("WMS-системы", "автоматизация зон, адресное хранение", "избыточность и цена для склада из 2–3 помещений"),
        ("Odoo Inventory", "широкий функционал, веб-интерфейс", "требует сервера и обучения, мобильность ограничена"),
        ("Разрабатываемое приложение", "мобильность, простые сценарии, автоматический пересчёт", "охватывает только базовые операции учёта"),
    ],
    widths=(4.6, 6.0, 5.9),
    caption_text="Таблица 1 — Сравнение подходов к учёту запасов",
)
para(
    "Анализ показывает, что существующие решения либо слишком дороги и "
    "избыточны, либо не обеспечивают мобильности. Отсюда требования к "
    "собственному приложению: минимальный набор операций, работа со смартфона, "
    "общая база данных и автоматический контроль порога."
)

doc.add_heading("1.3 Требования к системе", level=2)
para(
    "Требования сформулированы на основе анализа деятельности склада и "
    "технического задания. Функциональные требования приведены в таблице 2."
)
make_table(
    ("Группа", "Требование"),
    [
        ("Аутентификация", "вход по логину и паролю, определение роли, сохранение сессии, блокировка учётных записей"),
        ("Приход", "выбор товара и склада, количество, поставщик и примечание, автоматическое увеличение остатка"),
        ("Расход", "выбор склада и товара, проверка достаточности запаса, автоматическое уменьшение остатка"),
        ("Остатки", "просмотр по складу и товару, поиск, время последнего обновления"),
        ("Движение", "журнал операций с фильтрами по товару, складу, типу и дате"),
        ("Оповещения", "формирование при снижении ниже порога, список оповещений"),
        ("Администрирование", "справочники товаров, складов и учётных записей, настройка порога, журнал"),
    ],
    widths=(4.2, 12.1),
    caption_text="Таблица 2 — Функциональные требования",
)
para(
    "Нефункциональные требования: платформа Android 8.0 и выше, портретная "
    "ориентация, экран от 720×1280 точек; отклик интерфейса не более секунды, "
    "ответ сервера — не более двух; передача данных по HTTP в учебном варианте "
    "с переходом на HTTPS при внедрении; разграничение прав по ролям; "
    "сохранение оператора и времени каждой операции."
)

# ================= 2 =================
doc.add_heading("2 Постановка задачи и выбор технологий", level=1)
doc.add_heading("2.1 Роли и сценарии", level=2)
para(
    "В системе две роли. Кладовщик проходит цепочку: вход, регистрация прихода "
    "или расхода, просмотр остатков, просмотр движения запасов, просмотр "
    "оповещений, выход. Администратор дополнительно управляет справочниками, "
    "настраивает минимальный порог и просматривает журнал операций."
)
para(
    "Каждый сценарий заканчивается изменением данных на сервере и обновлением "
    "интерфейса. Это важно: приложение не хранит остатки у себя, поэтому "
    "результат операции виден сразу на всех экранах и на всех устройствах."
)

doc.add_heading("2.2 Выбор технологий", level=2)
para(
    "Клиентская часть реализована на React Native с TypeScript: одна кодовая "
    "база для Android и iOS, компонентный подход и возможность быстро проверить "
    "интерфейс на эмуляторе. Состояние вынесено в Redux Toolkit, а загрузка "
    "данных — в RTK Query, который кеширует ответы и обновляет списки после "
    "изменений."
)
para(
    "Серверная часть выполнена на Django с Django REST Framework. Выбор "
    "объясняется встроенными средствами: ORM и миграции создают таблицы из "
    "описания моделей, система аутентификации даёт токены, панель "
    "администратора позволяет просматривать данные, а SQLite не требует "
    "отдельного сервера базы данных — вся база хранится в одном файле."
)
make_table(
    ("Компонент", "Версия", "Назначение"),
    [
        ("React Native", "0.88.1", "мобильный клиент"),
        ("React", "19.3.0", "компонентная модель"),
        ("TypeScript", "6.0.3", "типизация"),
        ("Redux Toolkit / RTK Query", "2.16.0", "состояние и загрузка данных"),
        ("Django", "5.2.20", "серверный фреймворк, ORM, админ-панель"),
        ("Django REST Framework", "3.18.3", "REST API"),
        ("SQLite", "встроенная", "база данных"),
    ],
    widths=(6.2, 2.6, 7.7),
    caption_text="Таблица 3 — Стек технологий",
)

# ================= 3 =================
doc.add_heading("3 Проектирование системы", level=1)
doc.add_heading("3.1 Архитектура", level=2)
para(
    "Система построена по клиент-серверной схеме. Мобильное приложение отвечает "
    "за интерфейс и проверку ввода, сервер — за хранение данных и бизнес-правила. "
    "Обмен выполняется по HTTP в формате JSON."
)
code([
    "React Native (12 экранов)",
    "        │  RTK Query: запросы и мутации",
    "        ▼",
    "Redux store (сессия + кеш ответов)",
    "        │  HTTP/JSON, Authorization: Token …",
    "        ▼",
    "Django REST Framework  →  SQLite (db.sqlite3)",
])
para(
    "Такое разделение даёт три преимущества. Во-первых, правила расчёта остатков "
    "находятся в одном месте и не дублируются на клиенте. Во-вторых, данные "
    "общие: два сотрудника видят одно и то же состояние. В-третьих, клиент можно "
    "развивать независимо — новые экраны используют уже готовые эндпоинты."
)

doc.add_heading("3.2 Модель данных", level=2)
para(
    "Модель включает пять сущностей. Пользователь связан с операциями, товар и "
    "склад — с остатками и операциями. Остаток хранится отдельной записью для "
    "каждой пары «товар + склад», что соответствует реальному складу: один и тот "
    "же товар может лежать в разных помещениях."
)
make_table(
    ("Сущность", "Поля", "Связи"),
    [
        ("Пользователь", "логин, имя, роль, признак активности", "1 → N операции"),
        ("Товар", "наименование, артикул, цена, категория, единица, порог", "1 → N остатки и операции"),
        ("Склад", "наименование, адрес, заведующий, телефон", "1 → N остатки и операции"),
        ("Остаток", "товар, склад, количество, время обновления", "уникальная пара товар + склад"),
        ("Операция", "тип (приход/расход), количество, контрагент, примечание, оператор, время", "ссылки на товар, склад, пользователя"),
    ],
    widths=(3.4, 7.6, 5.5),
    caption_text="Таблица 4 — Сущности модели данных",
)

doc.add_heading("3.3 Программный интерфейс", level=2)
para(
    "API построено по принципам REST: каждая сущность имеет свой набор адресов, "
    "а операции чтения и записи различаются методом HTTP. Основные эндпоинты "
    "приведены в таблице 5."
)
make_table(
    ("Метод", "Адрес", "Назначение"),
    [
        ("POST", "/api/auth/login/", "вход, выдача токена"),
        ("GET", "/api/stock/", "остатки с фильтрами"),
        ("GET", "/api/stock/alerts/", "оповещения о низком запасе"),
        ("GET", "/api/movements/", "журнал операций"),
        ("POST", "/api/movements/", "проведение прихода или расхода"),
        ("GET/POST/PATCH/DELETE", "/api/products/", "справочник товаров"),
        ("GET/POST/PATCH/DELETE", "/api/warehouses/", "справочник складов"),
        ("GET/POST/PATCH", "/api/users/", "учётные записи (администратор)"),
    ],
    widths=(5.0, 6.2, 5.3),
    caption_text="Таблица 5 — Основные эндпоинты API",
)
para(
    "Отдельного внимания требует операция проведения. Она выполняется в одной "
    "транзакции: строка остатка блокируется, проверяется достаточность запаса, "
    "затем обновляется остаток и создаётся запись журнала. При нехватке "
    "возвращается код 409 и фактическое доступное количество — клиент показывает "
    "его пользователю."
)

doc.add_heading("3.4 Проектирование интерфейса", level=2)
para(
    "Интерфейс спроектирован по макетам, разработанным на первом этапе. "
    "Используется тёмная тема: на складе часто яркое верхнее освещение, и тёмный "
    "фон снижает блики. Палитра построена на нейтральных тонах с тремя "
    "смысловыми акцентами: синий — действия, зелёный — приход и успех, красный — "
    "расход и ошибки, жёлтый — предупреждения."
)
para(
    "Из повторяющихся элементов собрана библиотека компонентов: шапка экрана, "
    "карточка, поле ввода, выпадающий список в нижнем листе, кнопка, пункт меню, "
    "метка состояния и всплывающее сообщение. Благодаря этому 12 экранов "
    "выглядят единообразно, а изменение стиля выполняется в одном месте."
)

doc.add_heading("3.5 Взаимодействие компонентов", level=2)
para(
    "Последовательность обработки действия выглядит так: пользователь заполняет "
    "форму, экран проверяет ввод, вызывается мутация RTK Query, запрос уходит на "
    "сервер, сервер выполняет проверку и изменение в транзакции, возвращает "
    "результат, клиент обновляет кеш и показывает сообщение. Если операция "
    "затрагивает остаток, помечаются устаревшими связанные данные, и экраны "
    "остатков, журнала и оповещений перезапрашивают их автоматически."
)

# ================= 4 =================
doc.add_heading("4 Реализация", level=1)
doc.add_heading("4.1 Серверная часть", level=2)
para(
    "Серверная часть состоит из проекта Django и приложения api. Модели описаны "
    "классами, таблицы создаются миграциями. Фрагмент моделей остатка и операции "
    "приведён ниже."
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
])
para(
    "Ключевой эндпоинт проведения операции показан ниже. Транзакция и блокировка "
    "строки гарантируют, что два одновременных расхода не уведут остаток в "
    "отрицательные значения."
)
code([
    "with transaction.atomic():",
    "    stock, _ = Stock.objects.select_for_update().get_or_create(",
    "        product=product, warehouse=warehouse, defaults={'qty': 0})",
    "    if type_ == 'OUT' and qty > stock.qty:",
    "        return Response({'error': 'Недостаточно запаса',",
    "                         'available': stock.qty}, status=409)",
    "    stock.qty += qty if type_ == 'IN' else -qty",
    "    stock.save()",
    "    Movement.objects.create(..., operator=request.user)",
])
para(
    "Аутентификация выполнена по токену: вход возвращает ключ, который клиент "
    "передаёт в заголовке Authorization. Заблокированная учётная запись получает "
    "отдельный код 403, неверный пароль — 400. Это позволяет показать "
    "пользователю разные сообщения вместо общего «ошибка входа»."
)

doc.add_heading("4.2 Клиентская часть", level=2)
para(
    "Все запросы описаны в одном модуле через RTK Query. Базовый адрес задаёт "
    "префикс, заголовок авторизации подставляется автоматически из состояния, "
    "а теги описывают зависимости между данными."
)
code([
    "export const warehouseApi = createApi({",
    "  reducerPath: 'warehouseApi',",
    "  baseQuery: fetchBaseQuery({",
    "    baseUrl: BASE_URL,",
    "    prepareHeaders: (headers, { getState }) => {",
    "      const token = (getState() as RootState).auth.token;",
    "      if (token) headers.set('authorization', `Token ${token}`);",
    "      return headers;",
    "    },",
    "  }),",
    "  tagTypes: ['Stock', 'Movement', 'Alert', 'Product', 'Warehouse', 'User'],",
    "  endpoints: build => ({ /* 15 эндпоинтов */ }),",
    "});",
])
para(
    "Экраны используют хуки запросов и мутаций. Это снимает необходимость "
    "вручную отслеживать загрузку и ошибки: хук возвращает данные, признак "
    "загрузки, признак ошибки и функцию повторного запроса."
)
code([
    "const stockQuery = useGetStockQuery();",
    "if (stockQuery.isLoading) return <Loading />;",
    "if (stockQuery.isError) {",
    "  return <ErrorBox text={apiErrorMessage(stockQuery.error)}",
    "                   onRetry={stockQuery.refetch} />;",
    "}",
])
para(
    "Сессия пользователя хранится в отдельном срезе состояния: токен и данные "
    "пользователя записываются после входа и очищаются при выходе вместе с кешем "
    "запросов."
)

doc.add_heading("4.3 Разграничение прав", level=2)
para(
    "Права проверяются на сервере: справочники и учётные записи доступны только "
    "администратору, остальные эндпоинты — любому авторизованному пользователю. "
    "Клиент дополнительно строит меню по роли, но это лишь удобство интерфейса: "
    "обойти ограничение через прямой запрос нельзя, так как проверка выполняется "
    "на сервере."
)

# ================= 5 =================
doc.add_heading("5 Тестирование", level=1)
doc.add_heading("5.1 Методика", level=2)
para(
    "Тестирование проводилось на двух уровнях. Серверная логика проверяется "
    "автоматическими тестами Django: вход, отказ заблокированной записи, "
    "обязательность токена, проведение прихода, отказ при нехватке запаса, "
    "формирование оповещения и права администратора. Все восемь тестов "
    "проходят."
)
para(
    "Клиент проверялся сценариями на эмуляторе Android: вход, переходы между "
    "экранами, проведение операций, реакция на ошибки и на недоступность "
    "сервера."
)
make_table(
    ("Сценарий", "Ожидаемый результат"),
    [
        ("Вход ckadmin / 123456", "главный экран кладовщика, число оповещений с сервера"),
        ("Вход sdadmin", "сообщение о блокировке, вход не выполнен"),
        ("Приход +7", "остаток увеличился, в журнале новая запись"),
        ("Расход больше остатка", "сообщение с доступным количеством, остаток не изменился"),
        ("Расход ниже порога", "появилось новое оповещение"),
        ("Остановка сервера", "сообщение об ошибке и кнопка «Повторить»"),
        ("Выход и вход другим пользователем", "данные предыдущего пользователя не видны"),
    ],
    widths=(7.8, 8.5),
    caption_text="Таблица 6 — Сценарии тестирования",
)

doc.add_heading("5.2 Результаты", level=2)
para(
    "Все сценарии выполнены успешно. На рисунках ниже показаны основные экраны: "
    "вход, главный экран с числом оповещений, остатки после операции и журнал "
    "движения запасов."
)
figure_row([
    (os.path.join(SHOTS, "v2_login.png"), "Экран входа"),
    (os.path.join(SHOTS, "v2_home4.png"), "Главный экран кладовщика"),
])
figure_row([
    (os.path.join(SHOTS, "v2_stock_after.png"), "Остатки после прихода"),
    (os.path.join(SHOTS, "v2_movements.png"), "Журнал операций"),
])

# ================= 6 =================
doc.add_heading("6 Практическая значимость", level=1)
para(
    "Разработанное приложение закрывает базовые операции учёта на малом складе "
    "и не требует приобретения лицензий: клиент работает на обычном смартфоне, "
    "сервер разворачивается на одном компьютере, база данных хранится в файле. "
    "Для запуска достаточно установить пакет и указать адрес сервера."
)
para(
    "Архитектура допускает развитие: добавление новых складов и товаров не "
    "требует изменения кода, новые отчёты строятся на существующих эндпоинтах, "
    "а переход на полноценную СУБД выполняется заменой настроек без переписывания "
    "логики. При внедрении в реальную эксплуатацию достаточно заменить учебную "
    "схему авторизации и включить HTTPS."
)

# ================= ЗАКЛЮЧЕНИЕ =================
doc.add_heading("ЗАКЛЮЧЕНИЕ", level=1)
para(
    "В ходе курсового проекта разработано мобильное приложение для управления "
    "запасами склада с серверной частью. Проведён анализ предметной области, "
    "сформулированы требования, спроектированы архитектура, модель данных, "
    "программный интерфейс и пользовательский интерфейс."
)
para(
    "Реализованы серверная часть на Django с REST API и базой данных SQLite, "
    "аутентификация по токену, проверка достаточности запаса в транзакции, "
    "автоматическое формирование оповещений. Мобильный клиент на React Native "
    "включает 12 экранов, единое хранилище состояния на Redux Toolkit и слой "
    "запросов на RTK Query."
)
para(
    "Тестирование подтвердило работоспособность сценариев: вход, приход, расход, "
    "отказ при нехватке запаса, оповещения и разграничение прав. Поставленная "
    "цель достигнута, задачи выполнены. Дальнейшее развитие связано с "
    "расширением отчётности и переходом на защищённый протокол при внедрении."
)

# ================= ИСТОЧНИКИ =================
doc.add_heading("СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ", level=1)
sources = [
    "Техническое задание «Система управления запасами склада» : внутренний документ проекта. — Владимир, 2026. — 15 с.",
    "Django Documentation [Электронный ресурс]. — URL: https://docs.djangoproject.com/ (дата обращения: 12.12.2026).",
    "Django REST Framework [Электронный ресурс]. — URL: https://www.django-rest-framework.org/ (дата обращения: 12.12.2026).",
    "Redux Toolkit Documentation [Электронный ресурс]. — URL: https://redux-toolkit.js.org/ (дата обращения: 12.12.2026).",
    "RTK Query: Overview [Электронный ресурс]. — URL: https://redux-toolkit.js.org/rtk-query/overview (дата обращения: 12.12.2026).",
    "React Native Documentation [Электронный ресурс]. — URL: https://reactnative.dev/docs/getting-started (дата обращения: 12.12.2026).",
    "Web Content Accessibility Guidelines (WCAG) 2.1 [Электронный ресурс]. — URL: https://www.w3.org/TR/WCAG21/ (дата обращения: 12.12.2026).",
    "Material Design 3 : Foundations [Электронный ресурс]. — URL: https://m3.material.io/foundations (дата обращения: 12.12.2026).",
    "Нильсен Я. Веб-дизайн : книга Якоба Нильсена. — Санкт-Петербург : Символ-Плюс, 2020. — 512 с.",
    "ГОСТ 7.32–2017. Отчёт о научно-исследовательской работе. Структура и правила оформления. — Москва : Стандартинформ, 2017.",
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

# ================= ПРИЛОЖЕНИЕ =================
doc.add_page_break()
doc.add_heading("ПРИЛОЖЕНИЕ А. Перечень экранов приложения", level=1)
make_table(
    ("№", "Экран", "Назначение"),
    [
        ("1", "Вход", "аутентификация, выбор роли автоматически"),
        ("2", "Главный экран кладовщика", "меню операций и состояние склада"),
        ("3", "Главный экран администратора", "меню администрирования"),
        ("4", "Регистрация прихода", "оформление поступления"),
        ("5", "Регистрация расхода", "оформление отпуска с проверкой остатка"),
        ("6", "Остатки", "поиск и фильтры по складу и товару"),
        ("7", "Движение запасов", "журнал операций с фильтрами"),
        ("8", "Оповещения", "позиции ниже минимального порога"),
        ("9", "Товары", "справочник товаров и порогов"),
        ("10", "Склады", "справочник складов"),
        ("11", "Учётные записи", "пользователи, роли, блокировка"),
        ("12", "Настройка порога", "изменение минимального запаса"),
    ],
    widths=(1.4, 6.0, 8.9),
    caption_text="Таблица А.1 — Состав экранов",
)

doc.core_properties.title = "Пояснительная записка к курсовому проекту"
doc.core_properties.author = "Дун Бансинь"
doc.core_properties.subject = "Разработка пользовательских интерфейсов мобильных приложений"

doc.save(OUT)
print("saved:", OUT, os.path.getsize(OUT))
