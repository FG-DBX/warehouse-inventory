from docx import Document
from docx.shared import Cm

d = Document(r"D:\deepseek\gzq1\Дун Бансинь_Пояснительная_запись_placeholder.docx".replace("_placeholder", "").replace("запись", "записка"))
t = d.tables[-1]
print("cols:", len(t.columns), "rows:", len(t.rows))
print("grid:", [c.width.cm if c.width else None for c in t.columns])
print("row0 cells:", [c.width.cm if c.width else None for c in t.rows[0].cells])
print("tblW:", t._tbl.tblPr.find('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}tblW'))
print("layout:", t._tbl.tblPr.find('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}tblLayout'))
