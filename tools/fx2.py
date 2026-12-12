p = r"D:\deepseek\gzq1\WarehouseApp\android\app\src\main\res\values\strings.xml"
raw = open(p,"rb").read()
print("hex:", raw.hex())
t = raw.decode("utf-8")
print("codepoints:", [hex(ord(c)) for c in t if ord(c) > 127])
print("expected:", "Склад".encode("utf-8").hex())
