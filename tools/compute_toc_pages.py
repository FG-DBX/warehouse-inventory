# -*- coding: utf-8 -*-
"""Считает номера страниц заголовков по PDF и пишет tools/toc_pages.json."""

import json
import os
import re
import sys

from pypdf import PdfReader

ROOT = r"D:\deepseek\gzq1"
PDF = sys.argv[1]
OUT = os.path.join(ROOT, "tools", "toc_pages.json")

TITLES = [
    "ВВЕДЕНИЕ",
    "1 Анализ предметной области",
    "1.1 Описание деятельности склада",
    "1.2 Обзор существующих решений",
    "1.3 Требования к системе",
    "2 Постановка задачи и выбор технологий",
    "2.1 Роли и сценарии",
    "2.2 Выбор технологий",
    "3 Проектирование системы",
    "3.1 Архитектура",
    "3.2 Модель данных",
    "3.3 Программный интерфейс",
    "3.4 Проектирование интерфейса",
    "3.5 Взаимодействие компонентов",
    "4 Реализация",
    "4.1 Серверная часть",
    "4.2 Клиентская часть",
    "4.3 Разграничение прав",
    "5 Тестирование",
    "5.1 Методика",
    "5.2 Результаты",
    "6 Практическая значимость",
    "ЗАКЛЮЧЕНИЕ",
    "СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ",
    "ПРИЛОЖЕНИЕ А. Перечень экранов приложения",
]


def norm(text: str) -> str:
    text = text.replace("\u00ad", "")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


reader = PdfReader(PDF)
pages = [norm(page.extract_text() or "") for page in reader.pages]
print("pages:", len(pages))

result = {}
last_found = 2
for title in TITLES:
    needle = norm(title)
    found = None
    for idx in range(2, len(pages)):          # пропускаем титул и содержание
        if needle in pages[idx]:
            found = idx + 1                    # печатный номер = индекс PDF + 1
            break
    if found is None:
        print("NOT FOUND:", title)
        found = last_found
    result[title] = found
    last_found = found
    print(f"{found:>3}  {title}")

with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(result, fh, ensure_ascii=False, indent=2)
print("saved:", OUT)
