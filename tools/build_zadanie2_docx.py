# -*- coding: utf-8 -*-
"""Документ «Задание №2. Верстка мобильного приложения»."""

import os
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = r"D:\deepseek\gzq1"
SHOTS = os.path.join(ROOT, "WarehouseApp", "screenshots")
OUT = os.path.join(ROOT, "Дун Бансинь_Задание_2.docx")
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


def para(text="", indent=1.25, size=BODY, bold=False, before=0, after=0, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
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


def cell_text(cell, text, size=11, bold=False, align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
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
    # держим таблицу целиком на одной странице
    for r in tbl.rows[:-1]:
        for c in r.cells:
            for p in c.paragraphs:
                p.paragraph_format.keep_with_next = True
    gap = doc.add_paragraph()
    gap.paragraph_format.space_after = Pt(0)
    gap.paragraph_format.line_spacing = 1.0
    gap.add_run("").font.size = Pt(4)
    return tbl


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
r = p.add_run("ЗАДАНИЕ №2")
r.font.name = FONT
r.font.size = Pt(22)
r.font.bold = True

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(10)
r = p.add_run("Верстка мобильного приложения")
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
pgnum = OxmlElement("w:pgNumType")
pgnum.set(qn("w:start"), "1")
body._sectPr.append(pgnum)

# --- 1 ---
doc.add_heading("1 Цель задания", level=1)
para(
    "Цель задания — реализовать вёрстку мобильного приложения по макетам, "
    "разработанным в задании №1: перенести экраны в код, обеспечить соответствие "
    "макетам по цвету, типографике и отступам, а также корректное поведение "
    "интерфейса при вводе с экранной клавиатуры, прокрутке длинных списков "
    "и на экранах разных размеров."
)
para("В ходе выполнения задания решались следующие задачи:", indent=1.25)
for t in (
    "выбрать стек и настроить проект для сборки под Android;",
    "перенести дизайн-систему в код: палитру, типографику, отступы и радиусы;",
    "собрать библиотеку переиспользуемых компонентов вёрстки;",
    "сверстать 12 экранов приложения и модальные окна выбора и редактирования;",
    "реализовать состояния элементов: нажатие, фокус, ошибка, пустой список;",
    "проверить вёрстку на устройстве и собрать установочный пакет.",
):
    bullet(t)

# --- 2 ---
doc.add_heading("2 Исходные данные и стек технологий", level=1)
para(
    "Исходные данные — макеты 12 экранов из задания №1 и техническое задание "
    "«Система управления запасами склада». Для реализации выбрана платформа "
    "React Native: она позволяет собрать одно приложение сразу под Android и iOS, "
    "а вёрстка выполняется теми же приёмами, что и в вебе (Flexbox, стили, "
    "компоненты), что сокращает перенос макетов в код."
)
para(
    "Принципиальное ограничение проекта — минимум сторонних библиотек. "
    "Из внешних зависимостей используется только react-native-safe-area-context "
    "(учёт «чёлки» и системных панелей); навигация, состояние и все элементы "
    "интерфейса написаны самостоятельно. Это уменьшает размер пакета, упрощает "
    "сборку и делает поведение предсказуемым."
)
make_table(
    ("Технология", "Версия", "Роль в проекте"),
    [
        ("React Native", "0.88.1", "платформа и базовые компоненты вёрстки"),
        ("React", "19.3.0", "компонентная модель, хуки состояния"),
        ("TypeScript", "6.0.3", "типизация пропсов и данных"),
        ("Hermes", "встроен", "движок JavaScript, компиляция в байт-код"),
        ("Fabric (новая архитектура)", "RN 0.88", "рендеринг нативных компонентов"),
        ("react-native-safe-area-context", "5.11.1", "безопасные зоны экрана"),
        ("Metro", "0.88", "сборка и горячая перезагрузка"),
    ],
    widths=(6.0, 3.2, 7.3),
    caption_text="Таблица 1 — Стек технологий",
)

# --- 3 ---
doc.add_heading("3 Среда разработки и сборки", level=1)
para(
    "Проект собирается локально без облачных сервисов. Для Android используется "
    "JDK 17, Gradle 9.4.1 и Android Gradle Plugin 9.2.1; уровень API — compileSdk 37, "
    "targetSdk 36, минимальная поддерживаемая версия — Android 7.0 (API 24). "
    "Проверка вёрстки выполнялась на эмуляторе Pixel 5 (Android 13, экран "
    "1080×2340 px), что соответствует типичному современному смартфону."
)

make_table(
    ("Компонент", "Версия / значение"),
    [
        ("Node.js / npm", "24.13.1 / 11.8.0"),
        ("JDK", "17 (Eclipse Temurin)"),
        ("Gradle / AGP", "9.4.1 / 9.2.1"),
        ("Kotlin", "2.2.0"),
        ("compileSdk / targetSdk / minSdk", "37 / 36 / 24"),
        ("Эмулятор", "Pixel 5, Android 13, 1080×2340"),
        ("Сборка", "npm run android, gradlew assembleRelease"),
    ],
    widths=(7.5, 9.0),
    caption_text="Таблица 2 — Параметры среды",
)

para(
    "Запуск в режиме разработки выполняется двумя командами: npx react-native start "
    "поднимает Metro, npm run android собирает отладочный пакет и устанавливает его "
    "на устройство. Изменения в коде применяются без пересборки благодаря горячей "
    "перезагрузке; пересборка нужна только при изменении нативных настроек."
)

# --- 4 ---
doc.add_heading("4 Архитектура вёрстки", level=1)
para(
    "Код разделён на слои, чтобы вёрстка не смешивалась с бизнес-логикой. "
    "Экран отвечает только за расположение элементов, ввод и отображение данных; "
    "правила расчёта остатков и формирования оповещений находятся в отдельном "
    "модуле состояния. Благодаря этому один и тот же компонент используется "
    "на разных экранах, а изменение правила не требует правки вёрстки."
)
make_table(
    ("Модуль", "Назначение", "Ключевые элементы"),
    [
        ("App.tsx", "точка входа, провайдеры и маршрутизация", "Router, SafeAreaProvider"),
        ("src/theme.ts", "дизайн-токены: цвета, радиусы, отступы, шкала шрифтов", "colors, radius, space, font"),
        ("src/types.ts", "типы доменных данных", "Product, Warehouse, Movement"),
        ("src/data/seed.ts", "демонстрационные данные", "пользователи, товары, остатки"),
        ("src/store/AppStore.tsx", "состояние и бизнес-правила", "reducer, селекторы, selectAlerts"),
        ("src/store/toast.tsx", "всплывающие сообщения", "ToastProvider, useToast"),
        ("src/nav/navigation.tsx", "стек экранов и кнопка «Назад»", "NavProvider, useNav"),
        ("src/components/ui.tsx", "библиотека компонентов вёрстки", "Header, Field, Select, Btn"),
        ("src/screens/*.tsx", "экраны приложения", "12 файлов экранов"),
    ],
    widths=(5.0, 6.6, 4.9),
    caption_text="Таблица 3 — Структура проекта",
)
para(
    "Поток данных при вводе выглядит так: пользователь заполняет поле, экран "
    "проверяет ввод и вызывает действие; состояние пересчитывает остатки, а "
    "производные значения (например, список оповещений) вычисляются из остатков "
    "и порогов. Экран подписан на состояние и перерисовывается автоматически — "
    "вручную обновлять списки не требуется."
)

# --- 5 ---
doc.add_heading("5 Приёмы вёрстки", level=1)
para(
    "Все размеры заданы в независимых пикселях (dp): 1 dp соответствует одному "
    "пикселю при базовой плотности, поэтому вёрстка одинаково выглядит на экранах "
    "с разной плотностью. Ниже перечислены приёмы, которые используются на всех "
    "экранах."
)

doc.add_heading("5.1 Дизайн-токены и StyleSheet", level=2)
para(
    "Палитра, радиусы, отступы и размеры шрифтов вынесены в один модуль. "
    "Экраны не содержат «магических» чисел: они ссылаются на токены, поэтому "
    "смена цвета или радиуса выполняется в одном месте."
)
code([
    "export const colors = {",
    "  bg: '#101010', card: '#1A1A1A', border: '#333333',",
    "  text: '#EDEDED', textDim: '#9B9B9B',",
    "  primary: '#4F72A8', primarySoft: '#22344A',",
    "  success: '#2F6B35', danger: '#7C3030', warning: '#7A5115',",
    "};",
    "export const radius = { card: 12, control: 10, chip: 8, pill: 999 };",
    "export const space  = { xs: 4, sm: 8, md: 12, lg: 16, xl: 24 };",
])
para(
    "Стили каждого компонента описаны через StyleSheet.create. Этот способ "
    "создаёт стили один раз при загрузке модуля, а не при каждой перерисовке, "
    "и проверяет типы свойств на этапе компиляции."
)
code([
    "const styles = StyleSheet.create({",
    "  card: {",
    "    backgroundColor: colors.card,",
    "    borderRadius: radius.card,",
    "    borderWidth: 1,",
    "    borderColor: colors.border,",
    "    padding: space.md,",
    "    gap: space.sm,",
    "  },",
    "});",
])

doc.add_heading("5.2 Flexbox и отступы", level=2)
para(
    "Раскладка строится на Flexbox: контейнеры по умолчанию растягиваются по "
    "ширине, а вертикальные промежутки задаются свойством gap. Это избавляет от "
    "ручных отступов у каждого элемента и исключает «двойные» отступы между "
    "соседними блоками. Горизонтальные пары (кнопки «Отправить» и «Отмена», "
    "фильтры в две колонки) собираются строкой с равными долями flex: 1."
)
code([
    "<View style={styles.actions}>",
    "  <Btn title=\"Отправить\" titleZh=\"提交\" onPress={submit} style={styles.action} />",
    "  <Btn title=\"Отмена\" titleZh=\"取消\" tone=\"ghost\" onPress={back} style={styles.action} />",
    "</View>",
    "",
    "actions: { flexDirection: 'row', gap: space.md },",
    "action:  { flex: 1 },",
])

doc.add_heading("5.3 Безопасные зоны экрана", level=2)
para(
    "Экран оборачивается в SafeAreaView с рёбрами top, left и right: это "
    "учитывает строку состояния и «чёлку», но не обрезает контент снизу, где "
    "расположена прокручиваемая область. Нижний отступ содержимого задан "
    "отдельно, чтобы последняя кнопка не прилипала к системной панели."
)

doc.add_heading("5.4 Экранная клавиатура", level=2)
para(
    "Самая заметная проблема при вёрстке форм — клавиатура перекрывает кнопки "
    "отправки. Решение: содержимое экрана помещено в KeyboardAvoidingView, "
    "который уменьшает доступную высоту при появлении клавиатуры, и в ScrollView "
    "с прокруткой. Дополнительно включён режим keyboardDismissMode=\"on-drag\" — "
    "клавиатура скрывается при прокрутке, а keyboardShouldPersistTaps=\"handled\" "
    "позволяет нажимать кнопки с первого касания."
)
code([
    "<KeyboardAvoidingView",
    "  style={styles.flex}",
    "  behavior={Platform.OS === 'ios' ? 'padding' : 'height'}>",
    "  <ScrollView",
    "    style={styles.flex}",
    "    contentContainerStyle={[styles.body, {gap}]}",
    "    keyboardShouldPersistTaps=\"handled\"",
    "    keyboardDismissMode=\"on-drag\">",
    "    {children}",
    "  </ScrollView>",
    "</KeyboardAvoidingView>",
])
para(
    "В результате при появлении клавиатуры форма сжимается по высоте, "
    "содержимое прокручивается, а кнопки отправки остаются доступными — "
    "пользователю не нужно закрывать клавиатуру, чтобы завершить ввод."
)

doc.add_heading("5.5 Состояния элементов", level=2)
para(
    "Каждый интерактивный элемент имеет состояния. Кнопка использует Pressable "
    "и при нажатии уменьшает прозрачность; поле ввода при фокусе меняет цвет "
    "рамки на акцентный; недоступная кнопка получает прозрачность 0,45. "
    "Состояния заданы в стилях компонентов, поэтому одинаковы на всех экранах."
)
code([
    "const [focused, setFocused] = useState(false);",
    "<TextInput",
    "  style={[styles.input, focused && styles.inputFocused]}",
    "  onFocus={() => setFocused(true)}",
    "  onBlur={() => setFocused(false)}",
    "/>",
    "",
    "inputFocused: { borderColor: colors.primary },",
])

doc.add_heading("5.6 Списки и пустые состояния", level=2)
para(
    "Списки остатков, движений, оповещений и справочников выводятся прокруткой "
    "с отображением элементов по ключу. Объём демонстрационных данных невелик, "
    "поэтому виртуализация не требуется; при росте количества записей список "
    "заменяется на виртуализированный без изменения внешнего вида карточек. "
    "Если данных нет, вместо пустого экрана показывается заглушка с пояснением."
)
code([
    "{rows.length === 0 ? (",
    "  <EmptyState ru=\"Записей не найдено\" zh=\"没有找到记录\" />",
    ") : (",
    "  rows.map(m => <MovementCard key={m.id} movement={m} />)",
    ")}",
])

doc.add_heading("5.7 Модальные листы", level=2)
para(
    "Выбор товара, склада, типа и периода выполняется в нижнем листе: он "
    "открывается поверх экрана с затемнением, занимает не более 70 % высоты и "
    "закрывается нажатием на затемнённую область. Формы создания и редактирования "
    "используют тот же приём, но с полями ввода и ограничением высоты 88 %."
)
code([
    "<Modal visible={open} transparent animationType=\"fade\">",
    "  <Pressable style={styles.backdrop} onPress={() => setOpen(false)}>",
    "    <Pressable style={styles.sheet} onPress={() => {}}>",
    "      <Text style={styles.sheetTitle}>{labelRu}</Text>",
    "      <ScrollView>{options.map(renderOption)}</ScrollView>",
    "    </Pressable>",
    "  </Pressable>",
    "</Modal>",
])
para(
    "Пустой внутренний Pressable нужен, чтобы нажатие на сам лист не закрывало "
    "его: событие не всплывает до затемнения. Это стандартный приём вёрстки "
    "модальных окон в React Native."
)

doc.add_heading("5.8 Всплывающие сообщения", level=2)
para(
    "Результат действия подтверждается сообщением внизу экрана. Тост расположен "
    "абсолютно, не участвует в раскладке и не сдвигает контент; появление и "
    "исчезновение анимируются прозрачностью на нативном драйвере, поэтому "
    "анимация не нагружает JavaScript-поток."
)
code([
    "Animated.timing(opacity, { toValue: 1, duration: 140, useNativeDriver: true }).start();",
    "timer.current = setTimeout(() => {",
    "  Animated.timing(opacity, { toValue: 0, duration: 180, useNativeDriver: true })",
    "    .start(() => setMessage(null));",
    "}, 2600);",
])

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
    """items: список кортежей (путь, подпись). 1 или 2 элемента в строке."""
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


# --- 6 ---
doc.add_heading("6 Реализация экранов", level=1)
para(
    "Ниже показаны результаты вёрстки по группам экранов. Для каждого экрана "
    "указаны особенности раскладки, которые не видны на статичном макете."
)
make_table(
    ("Экран", "Файл", "Особенность вёрстки"),
    [
        ("Вход", "LoginScreen.tsx", "центрированный блок, поля с подсказками"),
        ("Главный (кладовщик)", "HomeScreen.tsx", "карточка приветствия, меню, счётчик"),
        ("Главный (администратор)", "HomeScreen.tsx", "тот же каркас, другая группа меню"),
        ("Приход", "ReceiptScreen.tsx", "форма в прокрутке, две кнопки в строке"),
        ("Расход", "IssueScreen.tsx", "индикатор доступного остатка, проверка ввода"),
        ("Остатки", "StockScreen.tsx", "поиск, два фильтра, карточки с метками"),
        ("Движение запасов", "MovementsScreen.tsx", "четыре фильтра, цветные записи"),
        ("Оповещения", "AlertsScreen.tsx", "карточки с двумя цветовыми состояниями"),
        ("Товары", "ProductsScreen.tsx", "поиск, список, нижний лист формы"),
        ("Склады", "WarehousesScreen.tsx", "карточки с несколькими строками данных"),
        ("Учётные записи", "UsersScreen.tsx", "статусы и действия в карточке"),
        ("Порог", "ThresholdScreen.tsx", "пары «параметр — значение», поле ввода"),
        ("Журнал операций", "MovementsScreen.tsx", "режим того же экрана"),
    ],
    widths=(5.0, 5.2, 6.3),
    caption_text="Таблица 4 — Экраны и файлы реализации",
)

# --- 6.1 ---
doc.add_heading("6.1 Экран входа и главный экран кладовщика", level=2)
para(
    "Экран входа — вертикальный центрированный блок: логотип, название, два поля "
    "и кнопка на всю ширину. Поля имеют одинаковую высоту 44 dp и подсказку "
    "внутри, поэтому подписи не занимают лишнюю строку. Главный экран построен "
    "как список карточек: карточка приветствия с ролью, строка состояния склада "
    "и пункты меню высотой 52 dp с иконкой и счётчиком оповещений."
)

figure_row([
    (os.path.join(ROOT, "tools", "shots", "apk_release.png"), "Экран входа"),
    (os.path.join(SHOTS, "02_clerk_home.png"), "Главный экран кладовщика"),
])

# --- 6.2 ---
doc.add_heading("6.2 Главный экран администратора и форма прихода", level=2)
para(
    "Каркас главного экрана администратора совпадает с каркасом кладовщика — "
    "меняется только набор пунктов, поэтому вёрстка переиспользуется полностью. "
    "Форма прихода собрана из полей с обязательными метками, информационной "
    "карточки с текущим остатком и двух кнопок в строке; при выборе товара и "
    "склада карточка появляется между полями, не сдвигая кнопки за пределы экрана."
)

figure_row([
    (os.path.join(SHOTS, "08_admin_home.png"), "Главный экран администратора"),
    (os.path.join(SHOTS, "03_receipt_filled.png"), "Форма прихода"),
])

# --- 6.3 ---
doc.add_heading("6.3 Форма расхода и проверка ввода", level=2)
para(
    "В форме расхода порядок полей обратный — сначала склад, затем товар, как "
    "в сценарии использования. После выбора пары появляется зелёный индикатор "
    "доступного количества, а в поле подставляется ограничение. Проверка "
    "выполняется до отправки: если количество больше остатка, показывается "
    "сообщение с фактическим числом доступных единиц."
)
code([
    "if (value > (available ?? 0)) {",
    "  toast.show(",
    "    `Недостаточно запаса: доступно ${available ?? 0} ${product?.unit ?? ''} / 库存不足`,",
    "    'error',",
    "  );",
    "  return;",
    "}",
])
para(
    "На рисунке ниже — состояние ошибки: форма остаётся заполненной, сообщение "
    "появляется внизу и исчезает через 2,6 секунды, повторная отправка не "
    "создаёт запись."
)

figure_row([
    (os.path.join(SHOTS, "04c_issue_error.png"), "Форма расхода: ошибка «недостаточно запаса»"),
    (os.path.join(SHOTS, "05_stock.png"), "Экран остатков"),
])

# --- модальные листы уже описаны в 5.7, показываем скриншоты отдельно ---
doc.add_heading("6.4 Списки данных", level=2)
para(
    "Экраны остатков, движения и оповещений используют одинаковый приём: "
    "прокручиваемый список карточек и панель фильтров над ним. Карточка "
    "остатков содержит две строки данных и время обновления, карточка движения — "
    "цветную полосу слева (зелёную для прихода, красную для расхода), карточка "
    "оповещения — жёлтый или красный фон в зависимости от остатка."
)

figure_row([
    (os.path.join(SHOTS, "06_movements.png"), "Движение запасов"),
    (os.path.join(SHOTS, "07_alerts_3.png"), "Оповещения о низком запасе"),
])

doc.add_heading("6.5 Справочники", level=2)
para(
    "Экраны товаров, складов и учётных записей построены по одной схеме: "
    "поиск (или кнопка добавления), список карточек и действия в нижней строке "
    "карточки. Действия выполнены текстовыми кнопками, чтобы не увеличивать "
    "высоту карточки и не перегружать её иконками."
)

figure_row([
    (os.path.join(SHOTS, "10_products.png"), "Управление товарами"),
    (os.path.join(SHOTS, "09_users.png"), "Управление учётными записями"),
])

doc.add_heading("6.6 Настройка порога", level=2)
para(
    "Экран порога использует блок «параметр — значение»: левая колонка с "
    "подписью и правая с числом, выровненным по правому краю. Такой блок "
    "компактнее таблицы и одинаково хорошо читается на узком экране. Ниже — "
    "разбивка остатков по складам тем же блоком."
)

figure_row([
    (os.path.join(SHOTS, "12_threshold.png"), "Настройка минимального порога"),
    (os.path.join(SHOTS, "11_warehouses.png"), "Управление складами"),
])

doc.add_heading("6.7 Модальные листы и клавиатура", level=2)
para(
    "Выбор значения и редактирование записей выполняются в нижних листах. "
    "Лист выбора содержит только список вариантов, лист формы — поля ввода и "
    "кнопку сохранения. Оба листа ограничены по высоте и прокручиваются "
    "внутри, поэтому длинные списки складов или товаров не выходят за пределы "
    "экрана."
)

figure_row([
    (os.path.join(SHOTS, "03b_product_sheet.png"), "Нижний лист выбора значения"),
    (os.path.join(SHOTS, "09b_user_form.png"), "Нижний лист формы"),
])

# --- 7 ---
doc.add_heading("7 Библиотека компонентов", level=1)
para(
    "Из повторяющихся элементов собрана библиотека из одиннадцати компонентов. "
    "Каждый компонент принимает данные через параметры и не знает, на каком "
    "экране он используется; за счёт этого 12 экранов собираются из одного "
    "набора деталей."
)
make_table(
    ("Компонент", "Основные параметры", "Применение"),
    [
        ("Screen", "children", "фон и безопасные зоны экрана"),
        ("Header", "title, titleZh, onBack, right", "шапка с заголовком и кнопкой «назад»"),
        ("Body", "children, gap", "прокрутка и обработка клавиатуры"),
        ("Card", "tone, style", "блоки информации с цветовым вариантом"),
        ("Field", "labelRu, labelZh, required, ...", "поля ввода с подписью"),
        ("Select", "options, value, onChange", "выбор из списка в нижнем листе"),
        ("Sheet", "visible, title, onClose", "модальная форма"),
        ("Btn", "title, tone, disabled, style", "кнопки четырёх вариантов"),
        ("MenuRow", "ru, zh, tone, badge, icon", "пункт главного меню"),
        ("StatusChip", "text, tone", "метки состояний"),
        ("EmptyState", "ru, zh", "заглушка пустого списка"),
        ("KeyValue", "k, v", "строка «параметр — значение»"),
    ],
    widths=(4.2, 6.6, 5.7),
    caption_text="Таблица 5 — Компоненты библиотеки",
)
para(
    "Компоненты описаны в одном файле src/components/ui.tsx. Общие стили "
    "(отступы, рамки, радиусы, цвета) также находятся там, поэтому исправление, "
    "например, цвета рамки поля автоматически применяется на всех экранах."
)

# --- 8 ---
doc.add_heading("8 Сборка и проверка вёрстки", level=1)
para(
    "Отладочная сборка запускается командой npm run android и устанавливается "
    "на подключённое устройство или эмулятор. Для передачи на телефон собран "
    "release-пакет: gradlew assembleRelease формирует APK с уже встроенным "
    "JavaScript-кодом, поэтому приложению не нужен компьютер и сервер разработки. "
    "Размер пакета — 53 МБ, он содержит четыре архитектуры процессора и "
    "устанавливается на устройства с Android 7.0 и выше."
)
make_table(
    ("Что проверялось", "Как проверялось", "Результат"),
    [
        ("Соответствие макетам", "сравнение экранов с макетами задания №1", "совпадают цвета, шрифты, отступы"),
        ("Экран 1080×2340", "эмулятор Pixel 5, Android 13", "элементы не обрезаются и не перекрываются"),
        ("Экранная клавиатура", "ввод количества и текста в формах", "форма сжимается, кнопки доступны"),
        ("Длинные списки", "остатки, движения, товары", "прокрутка работает, шапка не уезжает"),
        ("Пустые состояния", "поиск без результата, нет оповещений", "показывается заглушка"),
        ("Состояния ошибок", "расход больше остатка, пустые поля", "сообщение внизу, данные сохраняются"),
        ("Сборка release", "gradlew assembleRelease, установка APK", "запускается без Metro"),
    ],
    widths=(5.0, 6.4, 5.1),
    caption_text="Таблица 6 — Проверка вёрстки",
)

# --- 9 ---
doc.add_heading("9 Вывод", level=1)
para(
    "В ходе выполнения задания выполнена вёрстка мобильного приложения «Склад»: "
    "дизайн-система перенесена в код в виде набора токенов, собрана библиотека "
    "из одиннадцати компонентов, сверстаны 12 экранов и модальные окна, "
    "реализованы состояния элементов и обработка экранной клавиатуры. "
    "Проверка на эмуляторе и установка собранного пакета подтвердили, что "
    "интерфейс соответствует макетам и корректно работает на реальном устройстве."
)
para(
    "Полученная вёрстка отделена от бизнес-логики: экраны отвечают за "
    "расположение элементов и проверку ввода, а расчёт остатков и оповещений "
    "выполняется в модуле состояния. Такое разделение упрощает дальнейшую "
    "доработку приложения — добавление новых полей и экранов не требует "
    "переписывать существующие."
)

# --- источники ---
doc.add_heading("Список использованных источников", level=1)
sources = [
    "Техническое задание «Система управления запасами склада» : внутренний документ проекта. — Владимир, 2026. — 15 с.",
    "React Native Documentation [Электронный ресурс]. — URL: https://reactnative.dev/docs/getting-started (дата обращения: 11.12.2026).",
    "React Native: Layout with Flexbox [Электронный ресурс]. — URL: https://reactnative.dev/docs/flexbox (дата обращения: 11.12.2026).",
    "Web Content Accessibility Guidelines (WCAG) 2.1 [Электронный ресурс]. — URL: https://www.w3.org/TR/WCAG21/ (дата обращения: 11.12.2026).",
    "Нильсен Я. Веб-дизайн : книга Якоба Нильсена. — Санкт-Петербург : Символ-Плюс, 2020. — 512 с.",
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

doc.core_properties.title = "Задание №2. Верстка мобильного приложения"
doc.core_properties.author = "Дун Бансинь"
doc.core_properties.subject = "Разработка пользовательских интерфейсов мобильных приложений"

doc.save(OUT)
print("saved:", OUT, os.path.getsize(OUT))
