p = r"D:\deepseek\gzq1\WarehouseApp\android\app\src\main\res\values\strings.xml"
raw = open(p,"rb").read()
print("BOM:", raw[:3]==b"\xef\xbb\xbf", "len", len(raw))
t = raw.decode("utf-8-sig")
open(p,"wb").write(t.encode("utf-8"))
print("rewritten no BOM:", open(p,"rb").read()[:3]!=b"\xef\xbb\xbf")
print(t)
