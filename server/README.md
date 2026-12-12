# 仓库 API 服务器 / API-сервер «Склад»（Django + DRF）

移动应用的服务端：REST API、Token 认证、SQLite、Django 管理后台。
客户端（React Native + Redux Toolkit / RTK Query）通过 HTTP 调用这里。

Серверная часть мобильного приложения: REST API, авторизация по токену, SQLite,
админ-панель. Мобильный клиент обращается к серверу по HTTP.

## 启动 / Запуск

```powershell
cd D:\deepseek\gzq1\server
python manage.py migrate          # 建表，仅首次 / создать таблицы (один раз)
python manage.py seed_demo        # 演示数据与账号 / демо-данные и аккаунты
python manage.py runserver 0.0.0.0:8000
```

`0.0.0.0` 必须加，否则手机/模拟器连不上。
`0.0.0.0` обязателен, иначе телефон или эмулятор не подключится.

Django/DRF 安装在 `server\.pylibs`（未使用全局 Python），`manage.py` 会自动把该目录加入 `sys.path`。
Пакеты Django/DRF лежат в `server\.pylibs`; `manage.py` сам добавляет каталог в `sys.path`.

## 账号 / Аккаунты

| 登录名 / Логин | 密码 / Пароль | 角色 / Роль | 说明 / Примечание |
|---|---|---|---|
| `ckadmin` | `123456` | 仓库管理员 / Кладовщик | 正常 / активен |
| `admin` | `123456` | 管理员 / Администратор | 正常，可进 `/admin` |
| `sdadmin` | `123456` | 仓库管理员 / Кладовщик | 已锁定 / заблокирован（登录返回 403） |

## 接口 / Эндпоинты

| 方法 / Метод | 地址 / URL | 用途 / Назначение |
|---|---|---|
| POST | `/api/auth/login/` | 登录，返回 `{token, user}` / вход |
| GET | `/api/auth/me/` | 当前用户 / текущий пользователь |
| GET/POST/PATCH/DELETE | `/api/products/` | 商品（被使用则禁止删除）/ товары |
| GET/POST/PATCH/DELETE | `/api/warehouses/` | 仓库 / склады |
| GET | `/api/stock/?productId=&warehouseId=` | 库存 / остатки |
| GET | `/api/stock/alerts/` | 预警（库存 < 阈值）/ оповещения |
| GET | `/api/movements/?type=&productId=&warehouseId=` | 库存变动 / движение запасов |
| POST | `/api/movements/` | 办理入/出库 / провести приход или расход |
| GET/POST/PATCH | `/api/users/` | 账号（仅管理员）/ учётные записи |
| POST | `/api/users/{id}/toggle/` | 锁定/启用 / блокировка и активация |

认证头是 `Authorization: Token <token>`（不是 `Bearer`）。
Заголовок авторизации: `Authorization: Token <token>` — именно `Token`, не `Bearer`.

`POST /api/movements/` 在一个事务内校验库存、更新 `Stock`、写入 `Movement`，返回 `{movement, stock}`。
库存不足返回 **409**：

```json
{"error": "Недостаточно запаса", "code": "INSUFFICIENT_STOCK", "available": 165}
```

`POST /api/movements/` в одной транзакции проверяет остаток, меняет `Stock`,
пишет `Movement` и возвращает `{movement, stock}`. При нехватке — **409**.

## 测试 / Проверка

```powershell
python manage.py test          # 8 个测试：登录、封禁、201、409、预警、权限
python smoke_test.py           # 通过 HTTP 实测 localhost:8000
```

## 管理后台 / Админ-панель

`http://127.0.0.1:8000/admin/`，登录 `admin / 123456`。5 张表都可直接编辑，答辩演示方便。
Вход `admin / 123456`; все 5 моделей зарегистрированы, данные можно править вручную.

## 结构 / Структура

```
manage.py                 — 入口，把 .pylibs 加入 sys.path
warehouse/settings.py     — DRF、Token 认证、camelCase、SQLite
warehouse/urls.py         — /admin/ 与 /api/
api/models.py             — User, Product, Warehouse, Stock, Movement
api/serializers.py        — 面向客户端的 DTO（camelCase）
api/views.py              — ViewSet、登录、出入库事务
api/permissions.py        — IsAdminRole
api/management/commands/seed_demo.py — 演示数据
api/tests.py              — APITestCase
```
