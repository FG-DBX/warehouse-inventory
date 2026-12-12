# -*- coding: utf-8 -*-
"""Документ «Задание №4. Redux (Redux Toolkit)»."""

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
OUT = os.path.join(ROOT, "Дун Бансинь_Задание_4.docx")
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
r = p.add_run("ЗАДАНИЕ №4")
r.font.name = FONT
r.font.size = Pt(22)
r.font.bold = True

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(10)
r = p.add_run("Подключение Redux и Redux Toolkit")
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
    "Цель задания — подключить к мобильному приложению библиотеку Redux Toolkit "
    "и перевести управление состоянием на единое хранилище: вынести туда данные "
    "пользователя и серверные данные, заменить локальные состояния экранов "
    "селекторами и действиями, а загрузку данных выполнять через RTK Query."
)
para("В ходе выполнения задания решались следующие задачи:", indent=1.25)
for t in (
    "обосновать переход от локального состояния к единому хранилищу;",
    "настроить store, срезы состояния и типизированные хуки;",
    "описать запросы к серверу как эндпоинты RTK Query;",
    "перевести экраны на селекторы, запросы и мутации;",
    "настроить кеширование и автоматическое обновление данных;",
    "проверить работу входом, операциями и переключением ролей.",
):
    bullet(t)

# --- 2 ---
doc.add_heading("2 Исходные данные и постановка задачи", level=1)
para(
    "Исходные данные — приложение «Склад» из заданий №1–3: 12 экранов, "
    "подключённый API-сервер на Django, слой запросов на RTK Query. На момент "
    "начала работы состояние было распределено: данные пользователя хранились "
    "в контексте React, серверные данные загружались каждым экраном "
    "самостоятельно, а часть списков дублировалась в локальных состояниях."
)
para(
    "Такая схема приводит к типичным проблемам: после операции нужно вручную "
    "обновлять списки на других экранах, состояние пользователя приходится "
    "передавать через параметры компонентов, а при переходе между экранами "
    "данные загружаются повторно. Задача — свести всё это в одно хранилище "
    "и один слой запросов."
)

# --- 3 ---
doc.add_heading("3 Почему Redux Toolkit", level=1)
para(
    "Классический Redux требует вручную описывать типы действий, генераторы "
    "действий и иммутабельные обновления. Redux Toolkit убирает этот шаблонный "
    "код: срез создаётся функцией createSlice, где мутации состояния пишутся "
    "обычным присваиванием, а иммутабельность обеспечивает встроенная библиотека "
    "Immer. Кроме того, в состав Toolkit входит RTK Query — готовый слой загрузки "
    "данных с кешем и инвалидацией."
)
para("Поэтому в проекте используются две возможности библиотеки:")
bullet("createSlice — для собственного состояния приложения (сессия пользователя);")
bullet("createApi (RTK Query) — для серверных данных и запросов.")
para(
    "Такой набор закрывает обе задачи: классический срез показывает работу "
    "с действиями и селекторами, а RTK Query снимает необходимость писать thunk "
    "и вручную кешировать ответы."
)
make_table(
    ("Библиотека", "Версия", "Назначение"),
    [
        ("@reduxjs/toolkit", "2.16.0", "createSlice, configureStore, createApi"),
        ("react-redux", "9.3.1", "Provider, useSelector, useDispatch"),
        ("React Native", "0.88.1", "платформа приложения"),
        ("React", "19.3.0", "компоненты и хуки"),
        ("TypeScript", "6.0.3", "типизация состояния и запросов"),
    ],
    widths=(6.4, 2.6, 7.5),
    caption_text="Таблица 1 — Библиотеки управления состоянием",
)

# --- 4 ---
doc.add_heading("4 Структура хранилища", level=1)
para(
    "Хранилище собирается в одном файле. В нём два редьюсера: срез авторизации "
    "и редьюсер RTK Query, который создаётся автоматически из описания API. "
    "Middleware кеша подключается к стандартному набору."
)
code([
    "export const store = configureStore({",
    "  reducer: {",
    "    auth: authReducer,",
    "    [warehouseApi.reducerPath]: warehouseApi.reducer,",
    "  },",
    "  middleware: getDefaultMiddleware =>",
    "    getDefaultMiddleware({ serializableCheck: false })",
    "      .concat(warehouseApi.middleware),",
    "});",
    "",
    "export type RootState = ReturnType<typeof store.getState>;",
    "export type AppDispatch = typeof store.dispatch;",
    "export const useAppDispatch = () => useDispatch<AppDispatch>();",
    "export const useAppSelector: TypedUseSelectorHook<RootState> = useSelector;",
])
para(
    "Типизированные хуки useAppDispatch и useAppSelector избавляют от приведения "
    "типов в каждом компоненте: компилятор сам подсказывает структуру состояния "
    "и допустимые действия."
)
para(
    "Форма состояния после входа выглядит так: в срезе auth лежат токен и "
    "пользователь, а в срезе warehouseApi — кеш запросов с их статусами и "
    "данными. Такой снимок удобно смотреть при отладке: сразу видно, какие "
    "запросы уже выполнены, а какие ещё в процессе."
)
code([
    "{",
    "  auth: {",
    "    token: 'a8f0e5e6…',",
    "    user: { id: 1, name: 'Иван', role: 'clerk' },",
    "  },",
    "  warehouseApi: {",
    "    queries: {",
    "      'getStock(undefined)': {",
    "        status: 'fulfilled',",
    "        data: [ /* массив остатков */ ],",
    "      },",
    "    },",
    "    mutations: {},",
    "  },",
    "}",
])
make_table(
    ("Файл", "Содержимое"),
    [
        ("src/store/store.ts", "configureStore, middleware, типизированные хуки"),
        ("src/store/authSlice.ts", "токен, пользователь, действия входа и выхода"),
        ("src/api/warehouseApi.ts", "createApi: 15 эндпоинтов и 6 тегов кеша"),
        ("src/store/toast.tsx", "всплывающие сообщения (локальный контекст)"),
        ("App.tsx", "Provider, связывающий хранилище с деревом компонентов"),
    ],
    widths=(6.4, 9.9),
    caption_text="Таблица 2 — Файлы, относящиеся к Redux",
)

# --- 5 ---
doc.add_heading("5 Срез состояния authSlice", level=1)
para(
    "Срез хранит токен и данные пользователя. Действие setCredentials вызывается "
    "после успешного входа, clearCredentials — при выходе. Селекторы позволяют "
    "экранам получать только нужный фрагмент состояния."
)
code([
    "const authSlice = createSlice({",
    "  name: 'auth',",
    "  initialState: { token: null, user: null },",
    "  reducers: {",
    "    setCredentials(state, action: PayloadAction<LoginResponse>) {",
    "      state.token = action.payload.token;",
    "      state.user = action.payload.user;",
    "    },",
    "    clearCredentials(state) {",
    "      state.token = null;",
    "      state.user = null;",
    "    },",
    "  },",
    "});",
    "",
    "export const { setCredentials, clearCredentials } = authSlice.actions;",
    "export const selectUser = (state: { auth: AuthState }) => state.auth.user;",
])
para(
    "Обратите внимание: внутри редьюсера состояние меняется напрямую — это "
    "особенность Immer, которая превращает такие записи в неизменяемые "
    "обновления. Снаружи состояние по-прежнему нельзя менять напрямую."
)

# --- 6 ---
doc.add_heading("6 Слой запросов на RTK Query", level=1)
para(
    "Все обращения к серверу описаны в одном объекте API. Базовый запрос задаёт "
    "адрес и автоматически подставляет токен из хранилища; список тегов "
    "определяет, какие данные считаются связанными."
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
    "Каждый эндпоинт — либо запрос (query), либо изменение (mutation). Запрос "
    "помечает данные тегом, изменение — объявляет, какие теги устарели. "
    "Этого достаточно, чтобы после проведения операции приложение само "
    "перезапросило остатки, журнал и оповещения."
)
code([
    "getStock: build.query<StockRow[], void>({",
    "  query: () => 'stock/',",
    "  providesTags: ['Stock'],",
    "}),",
    "createMovement: build.mutation<{ movement: Movement }, MovePayload>({",
    "  query: body => ({ url: 'movements/', method: 'POST', body }),",
    "  invalidatesTags: ['Stock', 'Movement', 'Alert'],",
    "}),",
])
make_table(
    ("Тег", "Кто предоставляет", "Что инвалидирует"),
    [
        ("Stock", "getStock", "createMovement, товары/склады"),
        ("Movement", "getMovements", "createMovement"),
        ("Alert", "getAlerts", "createMovement, изменение порога"),
        ("Product", "getProducts", "saveProduct, deleteProduct, setThreshold"),
        ("Warehouse", "getWarehouses", "saveWarehouse, deleteWarehouse"),
        ("User", "getUsers", "saveUser, toggleUser"),
    ],
    widths=(2.8, 5.6, 7.9),
    caption_text="Таблица 3 — Теги кеша и их связи",
)

# --- 7 ---
doc.add_heading("7 Подключение хранилища к приложению", level=1)
para(
    "Хранилище подключается один раз — в корневом компоненте. Все экраны "
    "находятся внутри Provider и получают доступ к состоянию и действиям."
)
code([
    "export default function App() {",
    "  return (",
    "    <Provider store={store}>",
    "      <SafeAreaProvider>",
    "        <ToastProvider>",
    "          <NavProvider>",
    "            <StatusBar barStyle=\"light-content\" />",
    "            <Router />",
    "          </NavProvider>",
    "        </ToastProvider>",
    "      </SafeAreaProvider>",
    "    </Provider>",
    "  );",
    "}",
])

# --- 8 ---
doc.add_heading("8 Использование в экранах", level=1)
para(
    "Экраны больше не создают собственные состояния для серверных данных. "
    "Вместо этого они вызывают хуки, которые возвращают данные, признаки "
    "загрузки и ошибки, а также функцию повторного запроса."
)
code([
    "export default function StockScreen() {",
    "  const stockQuery = useGetStockQuery();",
    "",
    "  if (stockQuery.isLoading) return <Loading />;",
    "  if (stockQuery.isError) {",
    "    return <ErrorBox text={apiErrorMessage(stockQuery.error)}",
    "                     onRetry={stockQuery.refetch} />;",
    "  }",
    "  return <Rows data={stockQuery.data ?? []} />;",
    "}",
])
para(
    "Изменения выполняются мутациями. После успешного ответа сервера кеш "
    "обновляется автоматически, а экран показывает сообщение и возвращается "
    "назад. Ошибка 409 приходит с доступным количеством и выводится "
    "пользователю как текст, а не как общий код."
)
code([
    "const [createMovement, { isLoading }] = useCreateMovementMutation();",
    "",
    "try {",
    "  await createMovement({ type: 'OUT', productId, warehouseId, qty }).unwrap();",
    "  toast.show('Расход проведён', 'success');",
    "  back();",
    "} catch (error) {",
    "  toast.show(apiErrorMessage(error), 'error');",
    "}",
])
para(
    "При выходе из системы очищаются и состояние сессии, и кеш запросов: "
    "следующий пользователь не должен видеть данные предыдущего."
)
code([
    "dispatch(clearCredentials());",
    "dispatch(warehouseApi.util.resetApiState());",
])

doc.add_heading("8.1 Отладка состояния", level=2)
para(
    "Redux Toolkit включает поддержку DevTools. В React Native удобнее всего "
    "смотреть действия и состояние через React Native Debugger или Flipper: "
    "там видно каждое действие, его полезную нагрузку и состояние до и после. "
    "Если инструменты не подключены, достаточно вывести снимок состояния в "
    "консоль в отладочной сборке — это помогает проверить, что запросы "
    "действительно попадают в кеш."
)
code([
    "if (__DEV__) {",
    "  console.log(store.getState());",
    "}",
])
para(
    "При проверке сценариев удобно смотреть на два признака: status запроса "
    "в кеше (pending, fulfilled, rejected) и содержимое среза auth после входа "
    "и выхода. Если после выхода в auth остались данные или кеш не очистился, "
    "значит, последовательность действий нарушена."
)

# --- 9 ---
doc.add_heading("9 Что изменилось по сравнению с локальным состоянием", level=1)
make_table(
    ("Было", "Стало"),
    [
        ("состояние в контексте React + useReducer", "единый store Redux Toolkit"),
        ("ручная передача пользователя через пропсы", "селектор selectUser в любом экране"),
        ("каждый экран вызывает fetch сам", "хуки RTK Query с общим кешем"),
        ("списки обновляются вручную после операции", "инвалидация тегов и автоперезапрос"),
        ("ошибки обрабатываются в каждом экране по-своему", "единый apiErrorMessage и тосты"),
        ("дублирование данных между экранами", "одна копия данных в кеше"),
    ],
    widths=(8.2, 8.1),
    caption_text="Таблица 4 — Сравнение подходов",
)
para(
    "Отдельно стоит отметить, что бизнес-логика осталась на сервере: Redux "
    "хранит только кеш ответов и состояние сессии, а не правила расчёта "
    "остатков. Это осознанное решение — иначе появились бы две копии правил, "
    "которые рано или поздно разошлись бы."
)

# --- 10 ---
doc.add_heading("10 Проверка работы", level=1)
para(
    "Сервер запускается отдельно, приложение подключается к нему по адресу, "
    "указанному в конфигурации. После установки приложения проверяются сценарии, "
    "затрагивающие состояние."
)
make_table(
    ("Сценарий", "Что проверяется", "Результат"),
    [
        ("Вход ckadmin / 123456", "токен и пользователь попадают в store", "главный экран по роли"),
        ("Переход между экранами", "данные берутся из кеша без повторного запроса", "без мигания загрузки"),
        ("Приход +7", "мутация и инвалидация тегов", "списки обновляются сами"),
        ("Расход больше остатка", "ошибка 409 и текст с количеством", "красное сообщение"),
        ("Выход и вход другим пользователем", "очистка сессии и кеша", "чужие данные не видны"),
        ("Остановка сервера", "состояние ошибки и кнопка «Повторить»", "экран не ломается"),
    ],
    widths=(5.6, 6.8, 4.1),
    caption_text="Таблица 5 — Проверенные сценарии",
)
para(
    "Дополнительно проверяется статическая типизация: команда tsc --noEmit "
    "не должна выдавать ошибок, а eslint — предупреждений. Это косвенно "
    "подтверждает, что все экраны используют состояние и запросы корректно."
)

# --- 11 ---
doc.add_heading("11 Результат в интерфейсе", level=1)
para(
    "Внешне приложение не изменилось — задача была внутренней. Однако "
    "поведение стало предсказуемым: после входа главный экран сразу показывает "
    "число оповещений, рассчитанное сервером, а списки на разных экранах "
    "согласованы между собой."
)
figure_row([
    (os.path.join(SHOTS, "v2_login.png"), "Экран входа"),
    (os.path.join(SHOTS, "v2_home4.png"), "Главный экран: состояние из store"),
])
figure_row([
    (os.path.join(SHOTS, "v2_stock_after.png"), "Остатки: данные из кеша RTK Query"),
    (os.path.join(SHOTS, "v2_movements.png"), "Журнал обновился после мутации"),
])

# --- 12 ---
doc.add_heading("12 Вывод", level=1)
para(
    "В результате выполнения задания к приложению подключены Redux и Redux "
    "Toolkit: создано единое хранилище с двумя редьюсерами, выделен срез "
    "авторизации с действиями и селекторами, а все обращения к серверу описаны "
    "как эндпоинты RTK Query с тегами кеша. Экраны переведены на типизированные "
    "хуки и не хранят серверные данные локально."
)
para(
    "Полученная схема упрощает развитие приложения: новый экран подключается "
    "двумя вызовами (селектор и хук запроса), а изменение данных автоматически "
    "отражается на всех экранах благодаря инвалидации тегов. Разделение "
    "ответственности сохранено: сервер отвечает за правила, Redux — за состояние "
    "и кеш на клиенте."
)

# --- источники ---
doc.add_heading("Список использованных источников", level=1)
sources = [
    "Redux Toolkit Documentation [Электронный ресурс]. — URL: https://redux-toolkit.js.org/ (дата обращения: 12.12.2026).",
    "RTK Query: Overview [Электронный ресурс]. — URL: https://redux-toolkit.js.org/rtk-query/overview (дата обращения: 12.12.2026).",
    "React Redux: Hooks [Электронный ресурс]. — URL: https://react-redux.js.org/api/hooks (дата обращения: 12.12.2026).",
    "React Native Documentation [Электронный ресурс]. — URL: https://reactnative.dev/docs/getting-started (дата обращения: 12.12.2026).",
    "Техническое задание «Система управления запасами склада» : внутренний документ проекта. — Владимир, 2026. — 15 с.",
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

doc.core_properties.title = "Задание №4. Подключение Redux и Redux Toolkit"
doc.core_properties.author = "Дун Бансинь"
doc.core_properties.subject = "Разработка пользовательских интерфейсов мобильных приложений"

doc.save(OUT)
print("saved:", OUT, os.path.getsize(OUT))
