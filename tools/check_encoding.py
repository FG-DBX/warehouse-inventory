import io

files = [
    r"D:\deepseek\gzq1\WarehouseApp\README.md",
    r"D:\deepseek\gzq1\server\README.md",
    r"D:\deepseek\gzq1\WarehouseApp\src\api\warehouseApi.ts",
    r"D:\deepseek\gzq1\server\api\views.py",
    r"D:\deepseek\gzq1\server\warehouse\settings.py",
]
for path in files:
    raw = open(path, "rb").read()
    ok = True
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        ok = False
        text = ""
        print("DECODE ERROR:", path, exc)
    if ok:
        first = text.splitlines()[0]
        print("OK", "BOM" if raw[:3] == b"\xef\xbb\xbf" else "no-bom", path.split("\\")[-1], "|", first[:80])
