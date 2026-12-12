from docx import Document
p = r"D:\deepseek\gzq1\Дун Бансинь_Задание_1.docx"
d = Document(p)
print("tables:", len(d.tables))
for i, t in enumerate(d.tables):
    style = t.style.name if t.style is not None else None
    print(i, "cols", len(t.columns), "rows", len(t.rows), "style", style)
    if i < 3:
        from lxml import etree
        print("  tblPr:", etree.tostring(t._tbl.tblPr, pretty_print=True).decode()[:600])
