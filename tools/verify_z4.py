from docx import Document

p = r"D:\deepseek\gzq1\Дун Бансинь_Задание_4.docx"
d = Document(p)
print("paragraphs:", len(d.paragraphs), "tables:", len(d.tables), "images:", len(d.inline_shapes))
for x in d.paragraphs:
    if x.style.name.startswith("Heading"):
        print(" ", x.style.name, "|", x.text)
