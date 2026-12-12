def lum(hexs):
    hexs = hexs.lstrip('#')
    r,g,b = [int(hexs[i:i+2],16)/255 for i in (0,2,4)]
    def f(c): return c/12.92 if c <= 0.03928 else ((c+0.055)/1.055)**2.4
    return 0.2126*f(r)+0.7152*f(g)+0.0722*f(b)
def cr(a,b):
    la,lb = lum(a),lum(b)
    hi,lo = max(la,lb),min(la,lb)
    return round((hi+0.05)/(lo+0.05),2)
pairs = [
 ("#EDEDED","#101010","основной текст / фон"),
 ("#9B9B9B","#101010","второстепенный текст / фон"),
 ("#FFFFFF","#4F72A8","текст кнопки / акцент"),
 ("#EDEDED","#1A1A1A","текст / карточка"),
 ("#8FD394","#1E3A22","успех"),
 ("#E39A9A","#3A1C1C","ошибка"),
 ("#E0B267","#3B2A0F","предупреждение"),
]
for a,b,name in pairs:
    print(f"{name}: {cr(a,b)}:1")
