# -*- coding: utf-8 -*-
"""Перевод комментариев проекта на китайский язык."""

import io
import os
import sys

ROOT = r"D:\deepseek\gzq1"

REPL = [
    # ---------------- server ----------------
    ("server/manage.py",
     '"""Django\'s command-line utility for administrative tasks."""',
     '"""Django 命令行工具，用于执行项目管理任务。"""'),
    ("server/manage.py",
     "# Пакеты Django/DRF установлены локально в .pylibs (без глобального Python),\n"
     "# поэтому добавляем каталог в путь поиска модулей.",
     "# Django/DRF 安装在本地 .pylibs 目录（未使用全局 Python），\n"
     "# 因此把该目录加入模块搜索路径。"),
    ("server/manage.py",
     '"""Run administrative tasks."""',
     '"""执行管理命令。"""'),
    ("server/smoke_test.py",
     '"""Быстрая проверка API без Postman: python smoke_test.py [BASE_URL]."""',
     '"""无需 Postman 的接口自检：python smoke_test.py [BASE_URL]。"""'),
    ("server/api/models.py",
     '"""Пользователь с ролью. Блокировка — стандартный is_active."""',
     '"""带角色的用户；封禁账号使用 Django 自带的 is_active 字段。"""'),
    ("server/api/permissions.py",
     '"""Доступ только администратору (роль admin или суперпользователь)."""',
     '"""仅管理员可访问（角色为 admin 或超级用户）。"""'),
    ("server/api/serializers.py",
     '"""Формат, который ждёт мобильное приложение: name / login / role / active."""',
     '"""移动端期望的字段格式：name / login / role / active。"""'),
    ("server/api/views.py",
     '"""POST /api/auth/login/ — {username, password} → {token, user}."""',
     '"""POST /api/auth/login/ —— {username, password} → {token, user}。"""'),
    ("server/api/views.py",
     '"""GET /api/auth/me/ — текущий пользователь."""',
     '"""GET /api/auth/me/ —— 当前登录用户。"""'),
    ("server/api/views.py",
     '"""Оповещения вычисляются: остаток меньше минимального порога товара."""',
     '"""预警为派生数据：库存小于商品的最小阈值。"""'),
    ("server/api/views.py",
     '"""Проведение прихода/расхода: одна транзакция, проверка остатка, 409 при нехватке."""',
     '"""办理入库/出库：单事务、校验库存，库存不足返回 409。"""'),
    ("server/api/views.py",
     "# CamelCaseJSONParser переводит ключи в snake_case, поэтому читаем оба варианта.",
     "# CamelCaseJSONParser 会把请求键转成 snake_case，因此两种写法都读取。"),
    ("server/warehouse/settings.py",
     "Настройки проекта «Склад» (Django 5.2).",
     "项目「Склад」的 Django 配置（Django 5.2）。"),
    ("server/warehouse/settings.py",
     "# только токен: SessionAuthentication требует CSRF и ломает POST из мобильного клиента",
     "# 只用 Token 认证：SessionAuthentication 要求 CSRF，会让移动端 POST 失败"),
    ("server/warehouse/settings.py",
     "# Логи запросов в консоль — удобно при отладке с телефона.",
     "# 控制台打印请求日志，方便真机联调。"),
    ("server/warehouse/asgi.py",
     '"""\nASGI config for warehouse project.\n\n'
     'It exposes the ASGI callable as a module-level variable named ``application``.\n\n'
     'For more information on this file, see\n'
     'https://docs.djangoproject.com/en/5.2/howto/deployment/asgi/\n"""',
     '"""\nwarehouse 项目的 ASGI 配置。\n\n'
     '把 ASGI 应用暴露为模块级变量 ``application``。\n\n'
     '文档：https://docs.djangoproject.com/en/5.2/howto/deployment/asgi/\n"""'),
    ("server/warehouse/wsgi.py",
     '"""\nWSGI config for warehouse project.\n\n'
     'It exposes the WSGI callable as a module-level variable named ``application``.\n\n'
     'For more information on this file, see\n'
     'https://docs.djangoproject.com/en/5.2/howto/deployment/wsgi/\n"""',
     '"""\nwarehouse 项目的 WSGI 配置。\n\n'
     '把 WSGI 应用暴露为模块级变量 ``application``。\n\n'
     '文档：https://docs.djangoproject.com/en/5.2/howto/deployment/wsgi/\n"""'),
    # ---------------- app ----------------
    ("WarehouseApp/src/config.ts",
     "/**\n * Базовый адрес API (Django, префикс /api обязателен).\n *\n"
     " *  - эмулятор Android:        http://10.0.2.2:8000/api\n"
     " *  - реальный телефон по USB: adb reverse tcp:8000 tcp:8000 → http://localhost:8000/api\n"
     " *  - телефон по Wi-Fi:        http://<IP компьютера>:8000/api\n */",
     "/**\n * 接口基础地址（Django，必须带 /api 前缀）。\n *\n"
     " *  - Android 模拟器:      http://10.0.2.2:8000/api\n"
     " *  - USB 连接的真机:      adb reverse tcp:8000 tcp:8000 → http://localhost:8000/api\n"
     " *  - 同一 WiFi 的真机:    http://<电脑局域网 IP>:8000/api\n */"),
    ("WarehouseApp/src/api/warehouseApi.ts", "/* ---------- товары ---------- */", "/* ---------- 商品 ---------- */"),
    ("WarehouseApp/src/api/warehouseApi.ts", "/* ---------- склады ---------- */", "/* ---------- 仓库 ---------- */"),
    ("WarehouseApp/src/api/warehouseApi.ts", "/* ---------- остатки и оповещения ---------- */", "/* ---------- 库存与预警 ---------- */"),
    ("WarehouseApp/src/api/warehouseApi.ts", "/* ---------- движение запасов ---------- */", "/* ---------- 库存变动 ---------- */"),
    ("WarehouseApp/src/api/warehouseApi.ts", "/* ---------- порог ---------- */", "/* ---------- 阈值 ---------- */"),
    ("WarehouseApp/src/api/warehouseApi.ts", "/* ---------- учётные записи ---------- */", "/* ---------- 账号 ---------- */"),
    ("WarehouseApp/src/api/warehouseApi.ts",
     "/** Человекочитаемый текст ошибки из ответа Django. */",
     "/** 从 Django 错误响应中提取可读文案。 */"),
    ("WarehouseApp/src/components/ui.tsx",
     "/* ----------------------------- контейнеры ----------------------------- */",
     "/* ----------------------------- 容器 ----------------------------- */"),
    ("WarehouseApp/src/components/ui.tsx",
     "/* ------------------------------- текст -------------------------------- */",
     "/* ------------------------------- 文本 ------------------------------- */"),
    ("WarehouseApp/src/components/ui.tsx",
     "/* ------------------------------- ввод --------------------------------- */",
     "/* ------------------------------- 输入 ------------------------------- */"),
    ("WarehouseApp/src/components/ui.tsx",
     "/* ------------------------------ кнопки -------------------------------- */",
     "/* ------------------------------ 按钮 ------------------------------- */"),
    ("WarehouseApp/src/components/ui.tsx",
     "/* ------------------------------ элементы ------------------------------ */",
     "/* ------------------------------ 元素 ------------------------------- */"),
    ("WarehouseApp/src/components/ui.tsx",
     "/* ------------------------------- стили -------------------------------- */",
     "/* ------------------------------- 样式 ------------------------------- */"),
    ("WarehouseApp/src/utils/format.ts",
     "/** 15.01 14:30 — формат из макетов */",
     "/** 15.01 14:30 —— 原型图中的时间格式 */"),
    ("WarehouseApp/src/utils/format.ts",
     "/** «5 шт» / «5 件» — для двуязычных подписей */",
     "/** 「5 шт」/「5 件」—— 用于双语标签 */"),
    ("WarehouseApp/src/screens/IssueScreen.tsx",
     "// по сценарию ТЗ в расходе сначала выбирается склад, затем товар",
     "// 按技术任务书流程：出库先选仓库，再选商品"),
    ("WarehouseApp/src/screens/IssueScreen.tsx",
     "// 409 от сервера: «Недостаточно запаса: доступно N»",
     "// 服务器返回 409：库存不足，并附带可用数量"),
    ("WarehouseApp/src/theme.ts",
     "* Тема приложения «Склад» — тёмная палитра из макетов ТЗ (раздел 10).",
     "* 应用「Склад」主题 —— 取自技术任务书第 10 节的深色配色。"),
    ("WarehouseApp/src/store/store.ts",
     "// проверка сериализуемости не нужна: даты приходят строками ISO",
     "// 无需可序列化检查：日期以 ISO 字符串传入"),
    ("WarehouseApp/metro.config.js",
     "/**\n * Metro configuration\n * https://reactnative.dev/docs/metro\n *\n"
     " * @type {import('@react-native/metro-config').MetroConfig}\n */",
     "/**\n * Metro 打包配置\n * https://reactnative.dev/docs/metro\n *\n"
     " * @type {import('@react-native/metro-config').MetroConfig}\n */"),
]


def main() -> int:
    missing = []
    per_file = {}
    for rel, old, new in REPL:
        per_file.setdefault(rel, []).append((old, new))

    for rel, pairs in per_file.items():
        path = os.path.join(ROOT, rel)
        with io.open(path, encoding="utf-8") as fh:
            text = fh.read()
        original = text
        for old, new in pairs:
            if old not in text:
                missing.append((rel, old[:60]))
                continue
            text = text.replace(old, new, 1)
        if text != original:
            with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
            print("updated:", rel)

    if missing:
        print("NOT FOUND:")
        for rel, frag in missing:
            print("  ", rel, "|", frag)
        return 1
    print("all replacements applied")
    return 0


if __name__ == "__main__":
    sys.exit(main())
