from PIL import Image, ImageDraw, ImageFont
import os

shots = r"D:\deepseek\gzq1\tools\shots"
out = r"D:\deepseek\gzq1\WarehouseApp\screenshots\montage.png"
os.makedirs(os.path.dirname(out), exist_ok=True)

items = [
    ("01_login.png", "1. Вход"),
    ("02_clerk_home.png", "2. Главный экран\n(кладовщик)"),
    ("08_admin_home.png", "3. Главный экран\n(администратор)"),
    ("03_receipt_filled.png", "4. Регистрация\nприхода"),
    ("04_issue_top.png", "5. Регистрация\nрасхода"),
    ("05_stock.png", "6. Остатки"),
    ("06_movements.png", "7. Движение\nзапасов"),
    ("07_alerts_3.png", "8. Оповещения"),
    ("10_products.png", "9. Товары"),
    ("11_warehouses.png", "10. Склады"),
    ("09_users.png", "11. Учётные\nзаписи"),
    ("12_threshold.png", "12. Настройка\nпорога"),
    ("13_journal.png", "Журнал операций"),
]

thumb_w = 360
cols = 5
pad = 18
cap_h = 76

font_path = r"C:\Windows\Fonts\arial.ttf"
font = ImageFont.truetype(font_path, 22)
font_num = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 24)

# первая картинка для пропорций
probe = Image.open(os.path.join(shots, items[0][0]))
ratio = probe.height / probe.width
thumb_h = int(thumb_w * ratio)

rows = (len(items) + cols - 1) // cols
W = cols * thumb_w + (cols + 1) * pad
H = rows * (thumb_h + cap_h) + (rows + 1) * pad
canvas = Image.new("RGB", (W, H), (16, 16, 16))
draw = ImageDraw.Draw(canvas)

for idx, (name, caption) in enumerate(items):
    r, c = divmod(idx, cols)
    x = pad + c * (thumb_w + pad)
    y = pad + r * (thumb_h + cap_h + pad)
    im = Image.open(os.path.join(shots, name)).convert("RGB").resize(
        (thumb_w, thumb_h), Image.LANCZOS
    )
    canvas.paste(im, (x, y))
    draw.rectangle([x, y, x + thumb_w - 1, y + thumb_h - 1], outline=(60, 60, 60))
    draw.multiline_text(
        (x, y + thumb_h + 8), caption, font=font, fill=(220, 220, 220), spacing=4
    )

canvas.save(out, optimize=True)
print(out, canvas.size)
