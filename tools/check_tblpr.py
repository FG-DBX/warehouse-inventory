import re
from docx import Document
from lxml import etree

d = Document(r"D:\deepseek\gzq1\Дун Бансинь_Задание_1.docx")
t = d.tables[5]
x = etree.tostring(t._tbl.tblPr, pretty_print=True).decode("utf-8")
x = re.sub(r'xmlns:[a-z0-9]+="[^"]*"\s*', "", x)
print(x)
