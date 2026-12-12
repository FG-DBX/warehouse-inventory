# -*- coding: utf-8 -*-
"""生成课程项目答辩 PPT（俄语为主，配中文小注）。
运行：python tools/build_ppt_presentation.py
"""
import os
import sys

from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

ROOT = r"D:\deepseek\gzq1"
SHOTS = os.path.join(ROOT, "WarehouseApp", "screenshots")
SHOTS2 = os.path.join(ROOT, "tools", "shots")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "Дун Бансинь_Презентация.pptx")

NAVY = RGBColor(0x1F, 0x38, 0x64)
BLUE = RGBColor(0x2E, 0x5A, 0x9C)
ACCENT = RGBColor(0xC0, 0x55, 0x0F)
TEXT = RGBColor(0x26, 0x26, 0x26)
GRAY = RGBColor(0x6E, 0x6E, 0x6E)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT = RGBColor(0xEC, 0xF2, 0xFA)
CODEBG = RGBColor(0xF5, 0xF7, 0xFA)
LINE = RGBColor(0xC4, 0xD3, 0xE7)

SW, SH = 13.333, 7.5
M = 0.7
CW = SW - 2 * M

LATIN = "Arial"
EA = "Microsoft YaHei"
MONO = "Consolas"


# ---------------------------------------------------------------- helpers
def style_run(run, size, bold=False, color=TEXT, latin=LATIN, ea=EA):
    f = run.font
    f.size = Pt(size)
    f.bold = bold
    f.color.rgb = color
    f.name = latin
    rPr = run._r.get_or_add_rPr()
    latin_el = rPr.find(qn("a:latin"))
    for tag in ("a:ea", "a:cs"):
        for el in rPr.findall(qn(tag)):
            rPr.remove(el)
    if latin_el is not None:
        ea_el = etree.Element(qn("a:ea"))
        ea_el.set("typeface", ea)
        cs_el = etree.Element(qn("a:cs"))
        cs_el.set("typeface", latin)
        latin_el.addnext(ea_el)
        ea_el.addnext(cs_el)


def textbox(slide, x, y, w, h, anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    return tf


def put(tf, text, size, bold=False, color=TEXT, first=False, align=PP_ALIGN.LEFT,
        before=0, after=0, line=1.0, latin=LATIN):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.line_spacing = line
    p.space_before = Pt(before)
    p.space_after = Pt(after)
    r = p.add_run()
    r.text = text
    style_run(r, size, bold, color, latin=latin)
    return p


def footer(slide, num):
    tf = textbox(slide, M, 7.0, 8, 0.3)
    put(tf, "Дун Бансинь · группа ПРИк-223 · ВлГУ, 2026", 10, False, GRAY, first=True)
    tf2 = textbox(slide, SW - M - 0.8, 7.0, 0.8, 0.3)
    put(tf2, str(num), 10, False, GRAY, first=True, align=PP_ALIGN.RIGHT)


def header(slide, ru, zh, num):
    tf = textbox(slide, M, 0.40, CW, 0.8)
    put(tf, ru, 30, True, NAVY, first=True, line=0.95)
    tf2 = textbox(slide, M, 1.19, CW, 0.35)
    put(tf2, zh, 14, False, GRAY, first=True)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(M), Inches(1.62), Inches(CW), Pt(2))
    bar.fill.solid()
    bar.fill.fore_color.rgb = LINE
    bar.line.fill.background()
    bar.shadow.inherit = False
    footer(slide, num)


def bullets(slide, x, y, w, h, items, size=18, zh_size=12, gap=14):
    tf = textbox(slide, x, y, w, h)
    first = True
    for ru, zh in items:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.line_spacing = 1.0
        p.space_before = Pt(0)
        p.space_after = Pt(4)
        r = p.add_run()
        r.text = "•  " + ru
        style_run(r, size, False, TEXT)
        if zh:
            p2 = tf.add_paragraph()
            p2.line_spacing = 1.0
            p2.space_before = Pt(0)
            p2.space_after = Pt(gap)
            r2 = p2.add_run()
            r2.text = "    " + zh
            style_run(r2, zh_size, False, GRAY)


def table(slide, x, y, w, rows, widths, size=13, row_h=0.42, header_row=True):
    n_rows, n_cols = len(rows), len(rows[0])
    shape = slide.shapes.add_table(n_rows, n_cols, Inches(x), Inches(y), Inches(w), Inches(row_h * n_rows))
    tbl = shape.table
    tbl.first_row = header_row
    tbl.horz_banding = False
    total = float(sum(widths))
    for i, cw in enumerate(widths):
        tbl.columns[i].width = Emu(int(Inches(w) * cw / total))
    for ri, row in enumerate(rows):
        tbl.rows[ri].height = Inches(row_h)
        for ci, val in enumerate(row):
            cell = tbl.cell(ri, ci)
            cell.margin_left = Inches(0.09)
            cell.margin_right = Inches(0.06)
            cell.margin_top = Inches(0.02)
            cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            is_head = header_row and ri == 0
            cell.fill.fore_color.rgb = NAVY if is_head else (LIGHT if ri % 2 == 0 else WHITE)
            p = cell.text_frame.paragraphs[0]
            p.line_spacing = 0.95
            r = p.add_run()
            r.text = val
            style_run(r, size, is_head, WHITE if is_head else TEXT)


def phone(slide, name, x, y, h, folder=SHOTS):
    path = os.path.join(folder, name)
    with Image.open(path) as im:
        iw, ih = im.size
    pic = slide.shapes.add_picture(path, Inches(x), Inches(y), height=Inches(h))
    pic.line.color.rgb = LINE
    pic.line.width = Pt(1)
    return h * iw / ih


def box(slide, x, y, w, h, title, sub="", size=17, ssize=12, fill=LIGHT, tcolor=NAVY):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    sh.line.color.rgb = LINE
    sh.line.width = Pt(1.25)
    sh.shadow.inherit = False
    try:
        sh.adjustments[0] = 0.08
    except Exception:
        pass
    tf = sh.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.12)
    tf.margin_right = Inches(0.12)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = title
    style_run(r, size, True, tcolor)
    if sub:
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        r2 = p2.add_run()
        r2.text = sub
        style_run(r2, ssize, False, GRAY)


def arrow(slide, x, y, w, h):
    sh = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = RGBColor(0x9D, 0xB4, 0xD4)
    sh.line.fill.background()
    sh.shadow.inherit = False


def line(slide, x1, y1, x2, y2, color=NAVY, width=1.25, dash=None):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(width)
    if dash:
        c.line.dash_style = dash
    return c


def actor(slide, cx, y_head, label, sub=""):
    head = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx - 0.16), Inches(y_head), Inches(0.32), Inches(0.32))
    head.fill.solid()
    head.fill.fore_color.rgb = WHITE
    head.line.color.rgb = NAVY
    head.line.width = Pt(1.75)
    head.shadow.inherit = False
    line(slide, cx, y_head + 0.32, cx, y_head + 0.95, width=1.75)
    line(slide, cx - 0.28, y_head + 0.56, cx + 0.28, y_head + 0.56, width=1.75)
    line(slide, cx, y_head + 0.95, cx - 0.24, y_head + 1.35, width=1.75)
    line(slide, cx, y_head + 0.95, cx + 0.24, y_head + 1.35, width=1.75)
    tf = textbox(slide, cx - 1.05, y_head + 1.44, 2.1, 0.32)
    put(tf, label, 13, True, NAVY, first=True, align=PP_ALIGN.CENTER)
    if sub:
        tf2 = textbox(slide, cx - 1.05, y_head + 1.75, 2.1, 0.28)
        put(tf2, sub, 10, False, GRAY, first=True, align=PP_ALIGN.CENTER)


def usecase(slide, cx, cy, text, w=3.7, h=0.5, size=10.5):
    sh = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx - w / 2), Inches(cy - h / 2), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = LIGHT
    sh.line.color.rgb = LINE
    sh.line.width = Pt(1.0)
    sh.shadow.inherit = False
    tf = sh.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    p.line_spacing = 0.95
    r = p.add_run()
    r.text = text
    style_run(r, size, False, TEXT)


def code_block(slide, x, y, w, h, lines_, size=10.5):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = CODEBG
    sh.line.color.rgb = LINE
    sh.line.width = Pt(1)
    sh.shadow.inherit = False
    tf = sh.text_frame
    tf.word_wrap = False
    tf.margin_left = Inches(0.14)
    tf.margin_right = Inches(0.08)
    tf.margin_top = Inches(0.09)
    tf.margin_bottom = Inches(0.06)
    tf.vertical_anchor = MSO_ANCHOR.TOP
    for i, ln in enumerate(lines_):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.line_spacing = 1.0
        p.space_before = Pt(0)
        p.space_after = Pt(0)
        r = p.add_run()
        r.text = ln
        style_run(r, size, False, TEXT, latin=MONO)


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def blank(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])


# ---------------------------------------------------------------- deck
prs = Presentation()
prs.slide_width = Inches(SW)
prs.slide_height = Inches(SH)

# 1 -------------------------------------------------------------- title
s = blank(prs)
ind = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.28), Inches(SH))
ind.fill.solid()
ind.fill.fore_color.rgb = NAVY
ind.line.fill.background()
ind.shadow.inherit = False

tf = textbox(s, 1.1, 0.85, 11.4, 0.9)
put(tf, "Владимирский государственный университет", 14, False, GRAY, first=True, line=1.15)
put(tf, "им. А. Г. и Н. Г. Столетовых · кафедра ИСПИ", 14, False, GRAY, line=1.15)

tf = textbox(s, 1.1, 2.05, 11.4, 1.9)
put(tf, "Управление запасами склада", 44, True, NAVY, first=True, line=0.95)
put(tf, "Клиент-серверное мобильное приложение", 22, False, BLUE, before=10, line=1.1)

tf = textbox(s, 1.1, 4.05, 11.4, 1.0)
put(tf, "仓库库存管理系统 · 移动端 + 服务端", 16, False, GRAY, first=True, line=1.2)
put(tf, "Курсовой проект по дисциплине «Проектирование информационных систем»", 14, False, GRAY, before=6, line=1.2)

bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.1), Inches(5.35), Inches(3.2), Pt(2.5))
bar.fill.solid()
bar.fill.fore_color.rgb = ACCENT
bar.line.fill.background()
bar.shadow.inherit = False

tf = textbox(s, 1.1, 5.6, 8.0, 1.2)
put(tf, "Выполнил: Дун Бансинь, группа ПРИк-223", 16, False, TEXT, first=True, line=1.25)
put(tf, "Проверил: [ФИО руководителя]", 14, False, GRAY, before=4, line=1.25)

tf = textbox(s, 9.0, 6.55, 3.5, 0.4)
put(tf, "Владимир, 2026", 13, False, GRAY, first=True, align=PP_ALIGN.RIGHT)
notes(s, "开场：自我介绍 + 一句话说明题目——用手机管理仓库库存，后端 Django，前端 React Native。")

# 2 -------------------------------------------------------------- domain
s = blank(prs)
header(s, "Предметная область", "领域描述：业务对象、参与者、主要流程", 2)

tf = textbox(s, M, 1.85, 5.7, 0.3)
put(tf, "Объект автоматизации", 13, True, BLUE, first=True)
tf = textbox(s, M, 2.15, 5.7, 1.0)
put(tf, "Складское хранение товаров: номенклатура, склады, остатки и движения товара.",
    16, False, TEXT, first=True, line=1.15)
put(tf, "对象：商品、仓库、库存余量与出入库流水", 11, False, GRAY, before=3, line=1.1)

tf = textbox(s, M, 3.25, 5.7, 0.3)
put(tf, "Участники", 13, True, BLUE, first=True)
bullets(s, M, 3.55, 5.7, 1.8, [
    ("Кладовщик — оформляет приход и расход, смотрит остатки", "仓库管理员：出入库 + 查余量"),
    ("Администратор — ведёт справочники, пороги, пользователей", "管理员：维护商品、仓库、阈值、账号"),
], size=15, zh_size=11, gap=8)

tf = textbox(s, 6.95, 1.85, 5.65, 0.3)
put(tf, "Основные процессы", 13, True, BLUE, first=True)
bullets(s, 6.95, 2.15, 5.65, 3.3, [
    ("Приёмка товара (приход) с указанием поставщика", "收货入库，记录供应商"),
    ("Отпуск товара (расход) с указанием получателя", "发货出库，记录领用人"),
    ("Контроль остатка и оповещения о дефиците", "余量控制与缺货预警"),
    ("Ведение номенклатуры, складов и минимальных порогов", "商品、仓库、阈值维护"),
], size=15, zh_size=11, gap=10)

panel = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(M), Inches(5.35), Inches(CW), Inches(1.35))
panel.fill.solid()
panel.fill.fore_color.rgb = RGBColor(0xFB, 0xF3, 0xE9)
panel.line.color.rgb = RGBColor(0xE8, 0xC8, 0xA6)
panel.line.width = Pt(1)
panel.shadow.inherit = False
tf = textbox(s, M + 0.25, 5.5, CW - 0.5, 1.1)
put(tf, "Проблема: учёт ведётся вручную (Excel, бумага), остатки по складам расходятся,",
    15, False, TEXT, first=True, line=1.15)
put(tf, "дефицит выявляется с опозданием, ошибки и повторные списания не отслеживаются.",
    15, False, TEXT, line=1.15)
put(tf, "现在的痛点：手工记账、库存对不上、缺货发现滞后、重复出库查不出", 11, False, GRAY, before=3, line=1.1)
notes(s, "先讲业务：谁在用、做什么、现在哪里疼。这一页对应作业要求的“описание предметной области”。")

# 3 -------------------------------------------------------------- goal
s = blank(prs)
header(s, "Цель и задачи работы", "目标与任务", 3)
tf = textbox(s, M, 1.95, CW, 0.95)
put(tf, "Цель — разработать клиент-серверную систему учёта запасов склада,", 19, False, TEXT, first=True, line=1.1)
put(tf, "обеспечивающую достоверный остаток в реальном времени.", 19, False, TEXT, line=1.1)
put(tf, "目标：做一套仓库库存管理系统，保证余量数据实时准确", 12, False, GRAY, before=4, line=1.1)

bullets(s, M, 3.25, CW, 3.4, [
    ("Проанализировать предметную область и сформулировать требования", "分析业务、梳理需求"),
    ("Спроектировать модель данных и REST API", "设计数据模型与 REST 接口"),
    ("Реализовать серверную часть на Django + DRF", "实现服务端（Django + DRF）"),
    ("Реализовать мобильное приложение на React Native + Redux Toolkit", "实现移动端（React Native + Redux）"),
    ("Провести тестирование и подготовить демонстрационный стенд", "测试并准备演示环境"),
], size=17, gap=10)
notes(s, "目标一句话，任务五条，和后面的章节一一对应。")

# 4 -------------------------------------------------------------- use case
s = blank(prs)
header(s, "Функции системы и диаграмма прецедентов", "系统功能与用例图（UML）", 4)

frame = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(3.15), Inches(1.75), Inches(6.9), Inches(4.98))
frame.fill.solid()
frame.fill.fore_color.rgb = WHITE
frame.line.color.rgb = LINE
frame.line.width = Pt(1.25)
frame.shadow.inherit = False
tf = textbox(s, 3.35, 1.80, 6.5, 0.28)
put(tf, "Система «Управление запасами склада»", 11, False, GRAY, first=True)

uc_x = 6.6
uc_items = [
    "Войти в систему",
    "Зарегистрировать приход",
    "Зарегистрировать расход",
    "Просмотреть остатки",
    "Просмотреть журнал движений",
    "Вести номенклатуру и склады",
    "Вести пользователей и пороги",
]
ys = [2.36, 3.00, 3.64, 4.28, 4.92, 5.56, 6.20]

# 连线先画（端点会被椭圆覆盖）
for idx in (0, 1, 2, 3, 4):
    line(s, 1.62, 3.35, uc_x, ys[idx], RGBColor(0x8E, 0xA6, 0xC8), 1.0)
for idx in (0, 3, 4, 5, 6):
    line(s, 11.53, 3.35, uc_x, ys[idx], RGBColor(0x8E, 0xA6, 0xC8), 1.0)

for item, yc in zip(uc_items, ys):
    usecase(s, uc_x, yc, item)

actor(s, 1.62, 2.85, "Кладовщик", "仓库管理员")
actor(s, 11.53, 2.85, "Администратор", "管理员")

tf = textbox(s, M, 6.80, CW, 0.3)
put(tf, "Прямые линии — доступные участнику прецеденты; рамка — граница системы",
    10, False, GRAY, first=True, align=PP_ALIGN.CENTER)
notes(s, "逐个指：左边仓库管理员 5 个用例，右边管理员 5 个，登录/查看库存/看流水是共用的。")

# 5 -------------------------------------------------------------- architecture
s = blank(prs)
header(s, "Архитектура системы", "整体架构：客户端 — 服务器 — 数据库", 5)
box(s, 0.85, 2.55, 3.2, 1.9, "Мобильное приложение", "Android · React Native 0.88", size=18)
arrow(s, 4.28, 3.28, 1.0, 0.45)
box(s, 5.5, 2.55, 3.0, 1.9, "Сервер", "Django 5.2 + DRF", size=18)
arrow(s, 8.72, 3.28, 1.0, 0.45)
box(s, 9.95, 2.55, 2.6, 1.9, "База данных", "SQLite", size=18)

tf = textbox(s, M, 1.95, CW, 0.4)
put(tf, "HTTP / JSON · Token-аутентификация · REST", 15, False, BLUE, first=True, align=PP_ALIGN.CENTER)

bullets(s, M, 4.95, CW, 1.9, [
    ("Клиент не хранит логику учёта: все проверки остатка выполняются на сервере", "库存逻辑只在服务端，客户端不可信"),
    ("Обмен по REST, ответы в camelCase, авторизация по токену", "REST 接口，camelCase JSON，Token 认证"),
], size=16, zh_size=11, gap=8)
notes(s, "强调三点：分层、契约清晰、校验集中在服务端。")

# 6 -------------------------------------------------------------- server
s = blank(prs)
header(s, "Серверная часть: Django + DRF", "服务端实现要点", 6)
bullets(s, M, 2.0, CW, 4.5, [
    ("Django 5.2 и Django REST Framework 3.18, база SQLite", "Django 5.2 + DRF 3.18，库存在 SQLite"),
    ("Роли: кладовщик (операции) и администратор (справочники, пользователи)", "角色：仓库管理员 / 管理员，按角色限权"),
    ("Проведение операции — в транзакции с блокировкой строки (select_for_update)", "出入库在事务中执行并锁行，防止并发错账"),
    ("Недостаток остатка → HTTP 409 и фактическое доступное количество", "库存不足返回 409 并带上可用数量"),
    ("Валидация на сервере: количество > 0, товар и склад существуют, пользователь активен", "服务端校验数量、商品、仓库、账号状态"),
    ("Все изменения остатка попадают в журнал движений", "每次余量变动都写流水，可追溯"),
], size=16, zh_size=11, gap=9)
notes(s, "重点是事务 + 锁 + 409，这是系统正确性的核心。")

# 7 -------------------------------------------------------------- database structure
s = blank(prs)
header(s, "Структура базы данных", "数据库结构：5 张表与字段类型", 7)
table(s, M, 1.9, CW, [
    ["Сущность", "Поля и типы", "Ключи и связи"],
    ["User", "id, login, name, role, is_active", "PK id"],
    ["Product", "id, name, sku, unit, threshold", "PK id; 1 → N Stock, Movement"],
    ["Warehouse", "id, name, address", "PK id; 1 → N Stock, Movement"],
    ["Stock", "id, product_id, warehouse_id, qty", "PK id; FK product, warehouse; UNIQUE (product, warehouse)"],
    ["Movement", "id, product_id, warehouse_id, user_id, type, qty, party, note, created_at",
     "PK id; FK product, warehouse, user"],
], widths=[1.7, 5.4, 4.8], size=12, row_h=0.52)
tf = textbox(s, M, 5.2, CW, 1.5)
put(tf, "Связь «многие ко многим» между товаром и складом реализована через Stock",
    15, False, TEXT, first=True, line=1.15)
put(tf, "с уникальным индексом (product_id, warehouse_id): один товар — одна запись остатка на складе.",
    15, False, TEXT, line=1.15)
put(tf, "商品与仓库的多对多在 Stock 表上用唯一索引实现；余量与流水都挂在 товар + склад + 用户 三个外键上",
    11, False, GRAY, before=4, line=1.15)
notes(s, "作业要求“структура базы данных”：讲清 5 张表、主外键、以及 M:N 怎么落库。")

# 8 -------------------------------------------------------------- api
s = blank(prs)
header(s, "REST API системы", "接口清单（15 个端点）", 8)
table(s, M, 1.9, CW, [
    ["Метод", "Эндпоинт", "Назначение"],
    ["POST", "/api/auth/login/", "вход, выдача токена"],
    ["GET", "/api/auth/me/", "текущий пользователь"],
    ["GET/POST/PATCH/DELETE", "/api/products/", "номенклатура"],
    ["GET/POST/PATCH/DELETE", "/api/warehouses/", "склады"],
    ["GET", "/api/stock/", "остатки"],
    ["GET", "/api/stock/alerts/", "позиции ниже порога"],
    ["GET/POST", "/api/movements/", "журнал и проведение операции"],
    ["GET/POST/PATCH", "/api/users/", "пользователи (только админ)"],
], widths=[2.5, 4.3, 4.6], size=13, row_h=0.42)
notes(s, "不用逐个念，指出：认证两个、справочники 三组、остатки/предупреждения、проведение операции。")

# 9 -------------------------------------------------------------- client
s = blank(prs)
header(s, "Клиентское приложение", "移动端实现要点", 9)
bullets(s, M, 2.0, CW, 4.4, [
    ("React Native 0.88 + TypeScript, 12 экранов, 4 ролевых сценария", "RN + TypeScript，12 个界面"),
    ("Redux Toolkit + RTK Query: кеш данных, инвалидация по тегам", "RTK Query 统一管理请求与缓存，按标签自动刷新"),
    ("Единый UI-кит: кнопки, поля, карточки, тосты, состояния загрузки", "统一 UI 组件与加载/错误状态"),
    ("Навигация по ролям: кладовщик и администратор видят своё", "按角色分流：仓库管理员 / 管理员"),
    ("Адрес API определяется автоматически при запуске", "启动时自动探测服务器地址：模拟器与真机通用"),
    ("Сборка APK: 55,9 МБ → 14,7 МБ (arm64 + x86_64, сжатие библиотек)", "安装包从 55.9 MB 压到 14.7 MB"),
], size=16, zh_size=11, gap=9)
notes(s, "强调 RTK Query 带来的好处：所有界面数据都来自服务器，改一处全刷新。")

# 10 ------------------------------------------------------------- pages description
s = blank(prs)
header(s, "Описание страниц приложения", "页面说明：12 个界面及功能与权限", 10)
table(s, M, 1.86, CW, [
    ["№", "Экран", "Назначение", "Роль"],
    ["1", "Вход", "авторизация по логину и паролю", "все"],
    ["2", "Главный экран (кладовщик)", "сводка, счётчик оповещений, переходы", "кладовщик"],
    ["3", "Главный экран (администратор)", "то же плюс справочники и пользователи", "админ"],
    ["4", "Регистрация прихода", "оформление приёмки товара", "кладовщик"],
    ["5", "Регистрация расхода", "оформление отпуска товара", "кладовщик"],
    ["6", "Просмотр остатков", "поиск и фильтры по складу и товару", "все"],
    ["7", "Движение запасов", "журнал операций с фильтрами", "все"],
    ["8", "Оповещения о низком запасе", "позиции ниже порога", "все"],
    ["9", "Номенклатура (товары)", "просмотр, добавление, правка товаров", "админ"],
    ["10", "Склады", "просмотр, добавление, правка складов", "админ"],
    ["11", "Пользователи", "учётные записи и блокировка", "админ"],
    ["12", "Минимальные пороги", "настройка порога по товару", "админ"],
], widths=[0.5, 3.9, 5.4, 1.9], size=11.5, row_h=0.345)
notes(s, "作业要求“описание страниц”：这页是清单，下一页给截图对照。")

# 11 ------------------------------------------------------------- screens
s = blank(prs)
header(s, "Экраны приложения", "界面截图：登录、主界面、остатки", 11)
h = 4.6
y = 1.88
w1 = phone(s, "v2_login.png", 2.55, y, h, folder=SHOTS2)
phone(s, "02_clerk_home.png", 2.55 + w1 + 0.45, y, h)
phone(s, "v2_stock.png", 2.55 + 2 * (w1 + 0.45), y, h, folder=SHOTS2)
tf = textbox(s, M, 6.62, CW, 0.32)
put(tf, "Вход · Главный экран кладовщика · Просмотр остатков", 13, False, GRAY, first=True, align=PP_ALIGN.CENTER)
notes(s, "从左到右讲：登录 → 主界面（预警数来自服务器）→ 库存列表。")

# 12 ------------------------------------------------------------- receipt
s = blank(prs)
header(s, "Сценарий: приход товара", "业务流程：入库", 12)
bullets(s, M, 2.05, 5.6, 4.2, [
    ("Выбор товара и склада из справочников сервера", "从服务器取商品与仓库下拉"),
    ("Количество, поставщик, примечание", "填写数量、供应商、备注"),
    ("Отправка — сервер в одной транзакции увеличивает остаток и пишет движение", "提交后服务端一个事务里加库存 + 写流水"),
    ("Список остатков и журнал обновляются автоматически", "库存与流水界面自动刷新"),
], size=16, zh_size=11, gap=12)
h = 4.62
y = 1.95
x0 = 6.55
w1 = phone(s, "03_receipt_filled.png", x0, y, h)
phone(s, "03_receipt_saved.png", x0 + w1 + 0.35, y, h)
tf = textbox(s, 6.55, 6.7, 6.2, 0.3)
put(tf, "Заполненная форма · Операция проведена", 12, False, GRAY, first=True)
notes(s, "现场演示时就在这一步做入库 +7，然后回库存看数字变化。")

# 13 ------------------------------------------------------------- issue
s = blank(prs)
header(s, "Сценарий: расход и контроль остатка", "出库与余量校验", 13)
bullets(s, M, 2.05, 5.5, 4.2, [
    ("Показано доступное количество по выбранной позиции", "界面实时显示该商品可用数量"),
    ("Попытка списать больше остатка отклоняется сервером", "超量出库被服务端拒绝"),
    ("Ответ 409 содержит фактический остаток: «доступно 170 шт»", "409 响应带上真实可用数"),
    ("Склад при этом не изменяется — данных не «портится»", "库存不变，不会出现负库存"),
], size=16, zh_size=11, gap=12)
h = 4.62
y = 1.95
x0 = 6.55
w1 = phone(s, "04c_issue_error.png", x0, y, h)
phone(s, "04d_issue_success.png", x0 + w1 + 0.35, y, h)
tf = textbox(s, 6.55, 6.7, 6.2, 0.3)
put(tf, "Отказ при недостатке · Успешное списание", 12, False, GRAY, first=True)
notes(s, "对照两张图讲 409 的实现：客户端只是显示，判定完全在服务端。")

# 14 ------------------------------------------------------------- details
s = blank(prs)
header(s, "Особенности реализации", "几个关键实现决定", 14)
bullets(s, M, 2.0, CW, 4.5, [
    ("Единая точка контроля остатка на сервере: клиент можно считать недоверенным", "余量校验只在服务端，客户端不可信"),
    ("Блокировка строки при операции исключает гонки при одновременном списании", "操作时锁行，避免并发同时出库导致错账"),
    ("Идемпотентность операции: остаток меняется только вместе с записью движения", "库存变动与流水同时写入，不留半截数据"),
    ("Автоопределение адреса API: один APK для эмулятора и реального телефона", "一份 APK 同时适配模拟器与真机"),
    ("Размер APK снижен с 55,9 до 14,7 МБ без потери функциональности", "体积降到 14.7 MB，功能不减"),
], size=16, zh_size=11, gap=11)
notes(s, "这页是技术亮点，答辩老师常问“并发怎么办”“客户端能不能绕过校验”。")

# 15 ------------------------------------------------------------- testing
s = blank(prs)
header(s, "Тестирование", "测试与验证", 15)
table(s, M, 1.95, CW, [
    ["Что проверялось", "Как", "Результат"],
    ["API, права доступа, валидация, транзакции", "8 модульных тестов Django", "все проходят"],
    ["Сквозной сценарий: вход → приход → остаток → журнал", "реальное устройство по USB", "работает"],
    ["Отказ при недостатке остатка", "запрос на 999 шт при остатке 170", "HTTP 409, остаток не изменён"],
    ["Заблокированный пользователь", "вход под sdadmin", "вход запрещён"],
    ["Права администратора", "раздел «Пользователи» под кладовщиком", "доступ закрыт"],
], widths=[4.9, 4.0, 2.9], size=13, row_h=0.52)
notes(s, "强调不是只跑单元测试，真实设备上走完了完整流程。")

# 16 ------------------------------------------------------------- results
s = blank(prs)
header(s, "Результаты и выводы", "成果与结论", 16)
bullets(s, M, 1.95, CW, 4.6, [
    ("Работающая клиент-серверная система: 12 экранов, 15 эндпоинтов, 5 сущностей данных",
     "完整可运行：12 屏、15 接口、5 张表"),
    ("Данные всегда согласованы: клиент не хранит остатки, а запрашивает их у сервера",
     "余量只有一个来源：服务器"),
    ("Проведено на реальном устройстве и в эмуляторе, 8 модульных тестов проходят",
     "真机与模拟器实测，8 个单测通过"),
    ("Подготовлена документация: 4 отчёта по этапам, пояснительная записка, презентация",
     "配套文档：4 份阶段报告 + 说明书 + 演示稿"),
], size=16, zh_size=11, gap=12)

tf = textbox(s, M, 4.98, CW, 0.3)
put(tf, "Цель достигнута, все задачи выполнены. Направления развития:", 16, False, TEXT, first=True)
tf = textbox(s, M, 5.40, CW, 0.3)
put(tf, "Офлайн-кеш операций · хранение токена · HTTPS · пагинация · push-уведомления",
    14, False, TEXT, first=True)
put(tf, "离线缓存 · 令牌持久化 · 换 HTTPS · 分页 · push 通知", 10.5, False, GRAY, before=3)
notes(s, "先报数字，再说结论，最后一句带过后续方向，为下一页做铺垫。")

# 17 ------------------------------------------------------------- repo & run
s = blank(prs)
header(s, "Репозиторий и запуск", "代码仓库与运行说明", 17)

tf = textbox(s, M, 1.85, 5.4, 0.3)
put(tf, "Git-репозиторий", 13, True, BLUE, first=True)
tf = textbox(s, M, 2.15, 5.4, 0.45)
put(tf, "https://github.com/FG-DBX/warehouse-inventory", 15, False, NAVY, first=True, latin=MONO)
put(tf, "исходный код сервера и клиента / 项目代码仓库", 10, False, GRAY, before=2, latin=LATIN)

struct = [
    ("server/", "Django + DRF: модели, API, seed_demo, requirements.txt"),
    ("WarehouseApp/", "React Native: src/, android/, dist/*.apk"),
    ("docs/", "отчёты по этапам и пояснительная записка"),
    ("tools/", "скрипты сборки документов и утилиты"),
]
yy = 2.95
for name, desc in struct:
    tf = textbox(s, M, yy, 1.55, 0.3)
    put(tf, name, 12, True, TEXT, first=True, latin=MONO)
    tf = textbox(s, M + 1.65, yy, 3.75, 0.32)
    put(tf, desc, 11, False, GRAY, first=True)
    yy += 0.42

tf = textbox(s, M, 4.95, 5.4, 0.3)
put(tf, "Быстрый старт: две команды — сервер и клиент", 12, False, TEXT, first=True)
put(tf, "先起服务端，再装客户端，两个演示账号可直接登录", 10, False, GRAY, before=2)

tf = textbox(s, 6.55, 1.85, 6.1, 0.3)
put(tf, "Сервер (Django)", 12, True, BLUE, first=True)
code_block(s, 6.55, 2.12, 6.1, 1.42, [
    "cd server",
    "pip install -r requirements.txt",
    "python manage.py migrate",
    "python manage.py seed_demo",
    "python manage.py runserver 0.0.0.0:8000",
])

tf = textbox(s, 6.55, 3.72, 6.1, 0.3)
put(tf, "Клиент (React Native)", 12, True, BLUE, first=True)
code_block(s, 6.55, 3.99, 6.1, 1.42, [
    "cd WarehouseApp",
    "npm install",
    "npx react-native start",
    "# эмулятор:  npm run android",
    "# телефон:   adb install -r dist/Sklad-1.0-release.apk",
])

tf = textbox(s, M, 5.55, CW, 0.4)
put(tf, "Тестовые аккаунты:  ckadmin / 123456  (кладовщик)   ·   admin / 123456  (администратор)",
    12, False, TEXT, first=True)
put(tf, "演示账号已内置，装完直接登录；数据库需先跑 seed_demo 生成演示数据", 10, False, GRAY, before=2)

tf = textbox(s, M, 6.28, CW, 0.6)
put(tf, "Спасибо за внимание!", 24, True, NAVY, first=True, align=PP_ALIGN.CENTER)
put(tf, "谢谢，请提问", 11, False, GRAY, before=2, align=PP_ALIGN.CENTER)
notes(s, "作业要求的第 5 项：仓库链接和启动说明。记得把 [ЛОГИН] 换成自己的 GitHub 用户名，并确认仓库确实推到远端。")

prs.save(OUT)
print("saved:", OUT, os.path.getsize(OUT), "bytes,", len(prs.slides._sldIdLst), "slides")
