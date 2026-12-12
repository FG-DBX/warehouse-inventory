from PIL import Image

src = r"C:\Users\asus\.dsh\attachments\v1\objects\8e\8e48b5e8b93c85d9bd2a971187e72b1a0648089a519765c08e1043ea500c6a9e"
im = Image.open(src).convert("RGB")
print("size", im.size)

# левый край таблицы: вертикальная полоса x=100..200, y=60..820
crop = im.crop((95, 55, 205, 830)).resize((110 * 3, 775 * 3), Image.NEAREST)
crop.save(r"D:\deepseek\gzq1\tools\edge_left.png")

# нижний край: x=100..400, y=690..760
crop2 = im.crop((100, 690, 420, 760)).resize((320 * 4, 70 * 4), Image.NEAREST)
crop2.save(r"D:\deepseek\gzq1\tools\edge_bottom.png")
print("saved")
