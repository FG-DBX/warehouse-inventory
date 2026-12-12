p = r"D:\deepseek\gzq1\WarehouseApp\README.md"
raw = open(p,"rb").read()
print("bytes:", len(raw), "BOM:", raw[:3] == b"\xef\xbb\xbf")
t = raw.decode("utf-8")
print("lines:", t.count("\n")+1)
print("has RU:", "Запуск" in t, "has ZH:", "启动" in t)
print(t[-260:])
