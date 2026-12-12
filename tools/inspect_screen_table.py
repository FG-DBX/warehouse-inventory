from docx import Document
from lxml import etree
import re

p = r"D:\deepseek\gzq1\Дун Бансинь_Задание_1.docx"
d = Document(p)
t = d.tables[5]
xml = etree.tostring(t._tbl, pretty_print=True).decode("utf-8")
xml = re.sub(r'xmlns:[a-z0-9]+="[^"]*"\s*', "", xml)
print(xml[:3000])
