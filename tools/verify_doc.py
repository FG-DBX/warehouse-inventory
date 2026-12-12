from docx import Document

p = r"D:\deepseek\gzq1\Дун Бансинь_Задание_1.docx"
d = Document(p)
print("paragraphs:", len(d.paragraphs))
print("tables:", len(d.tables))
print("images:", len(d.inline_shapes))
headings = [x.text for x in d.paragraphs if x.style.name.startswith("Heading")]
print("headings:")
for h in headings:
    print("  -", h)
