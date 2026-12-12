from PIL import Image
im = Image.open(r"D:\deepseek\gzq1\WarehouseApp\screenshots\montage.png")
print(im.size)
w,h = im.size
im.crop((2*380, h-900, w, h)).save(r"D:\deepseek\gzq1\tools\montage_crop.png")
