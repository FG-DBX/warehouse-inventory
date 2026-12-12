# Управление запасами склада · 仓库库存管理系统

[![Download APK](https://img.shields.io/badge/APK-Download%20v1.0-2ea44f?logo=android&logoColor=white)](https://github.com/FG-DBX/warehouse-inventory/releases/latest)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-5.2-092E20?logo=django&logoColor=white)](https://www.djangoproject.com/)
[![React Native](https://img.shields.io/badge/React%20Native-0.88-61DAFB?logo=react&logoColor=white)](https://reactnative.dev/)

Клиент-серверное приложение для учёта складских запасов: сервер на Django + DRF,
мобильный клиент на React Native. Курсовой проект, ВлГУ, группа ПРИк-223.

客户端 + 服务端的仓库库存管理系统：后端 Django + DRF，前端 React Native。

- **Сервер**: Django 5.2, Django REST Framework 3.18, SQLite
- **Клиент**: React Native 0.88, TypeScript, Redux Toolkit / RTK Query
- **Формат обмена**: REST, JSON в camelCase, авторизация по токену

## Структура репозитория / 项目结构

```
server/          Django + DRF: модели, REST API, seed_demo, requirements.txt
WarehouseApp/    React Native: src/, android/, dist/*.apk
run-server.ps1   запуск сервера одной командой (Windows)
usb-test.ps1     настройка телефона по USB + установка APK
```

Исходники курсовой работы. Презентация и отчёты в репозиторий не входят —
они сдаются отдельно (см. раздел «Документация»).
仓库只放源码和启动脚本；演示稿和报告另交，不在仓库内。

## Требования / 环境要求

- Python 3.11+
- Node.js 20+ (для сборки клиента)
- JDK 17 + Android SDK (только если пересобирать APK)

## Запуск сервера / 启动服务端

**Самый быстрый способ (Windows)** — один скрипт делает всё
(venv, зависимости, миграции, демо-данные, запуск):

```powershell
git clone https://github.com/FG-DBX/warehouse-inventory.git
cd warehouse-inventory
.\run-server.ps1
```

Если PowerShell блокирует скрипты:
`powershell -ExecutionPolicy Bypass -File .\run-server.ps1`
Параметры: `-Port 8001`, `-SkipSeed`, `-UseMirror` (зеркало Tsinghua).

**Вручную** (любая ОС):

```bash
cd server
pip install -r requirements.txt
python manage.py migrate          # 建表（仅首次）
python manage.py seed_demo        # 演示数据与账号
python manage.py runserver 0.0.0.0:8000
```

`0.0.0.0` обязателен: иначе телефон и эмулятор не подключатся.
必须用 `0.0.0.0`，否则手机和模拟器连不上。

## Запуск клиента / 启动客户端

**Вариант 1 — готовый APK** (самый быстрый):

Скачать `Sklad-1.0-release.apk` со страницы релизов:
[releases/latest](https://github.com/FG-DBX/warehouse-inventory/releases/latest)

```bash
adb install -r Sklad-1.0-release.apk
```

APK уже содержит нативные библиотеки для arm64 (телефон) и x86_64 (эмулятор),
адрес API определяется автоматически при запуске.
Собрать самому: `cd WarehouseApp/android && ./gradlew assembleRelease`
(подробности — в `WarehouseApp/README.md`).

**Вариант 2 — из исходников** (для отладки, нужен Metro):

```bash
cd WarehouseApp
npm install
npx react-native start            # терминал 1
npm run android                   # терминал 2
```

Для телефона по USB дополнительно:

```bash
adb reverse tcp:8081 tcp:8081     # Metro
adb reverse tcp:8000 tcp:8000     # API
```

## Аккаунты / 演示账号

| Логин | Пароль | Роль |
|---|---|---|
| `ckadmin` | `123456` | кладовщик / 仓库管理员 |
| `admin` | `123456` | администратор / 管理员 |
| `sdadmin` | `123456` | заблокирован / 已锁定（вход запрещён） |

## Основные эндпоинты / 主要接口

| Метод | Эндпоинт | Назначение |
|---|---|---|
| POST | `/api/auth/login/` | вход, выдача токена |
| GET | `/api/auth/me/` | текущий пользователь |
| GET/POST/PATCH/DELETE | `/api/products/` | номенклатура |
| GET/POST/PATCH/DELETE | `/api/warehouses/` | склады |
| GET | `/api/stock/` | остатки |
| GET | `/api/stock/alerts/` | позиции ниже порога |
| GET/POST | `/api/movements/` | журнал и проведение операции |
| GET/POST/PATCH | `/api/users/` | пользователи (только админ) |

Заголовок авторизации: `Authorization: Token <token>` (именно `Token`, не `Bearer`).

`POST /api/movements/` выполняется в одной транзакции с блокировкой строки:
проверка остатка → обновление `Stock` → запись `Movement`. При недостатке
остатка возвращается **409** с фактическим доступным количеством.

## Тесты / 测试

```bash
cd server
python manage.py test      # 8 тестов: API, права, валидация, транзакции
```

## Документация / 文档

- `WarehouseApp/README.md` — детали клиента, сборка APK, адреса API
- `server/README.md` — детали сервера, формат запросов и ошибок

Презентация проекта, отчёты по этапам и пояснительная записка — это материалы для сдачи,
они не хранятся в репозитории с кодом.
演示稿、阶段报告和说明书属于作业材料，单独提交，不放进代码仓库。
