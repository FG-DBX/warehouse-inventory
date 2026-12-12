# WarehouseApp — 仓库库存管理系统 / «Склад»

基于 React Native 0.88.1 的移动应用，配套 Django REST Framework 服务器：12 个界面、
中文界面说明 + 俄语业务文案、数据保存在服务器，客户端状态用 Redux Toolkit + RTK Query。

Мобильное приложение на React Native 0.88.1 с сервером на Django REST Framework:
12 экранов, интерфейс на русском с китайскими подписями, данные хранятся на сервере,
состояние на клиенте — Redux Toolkit + RTK Query.

## 启动 / Запуск

先启动服务器（终端 1）：

```powershell
cd D:\deepseek\gzq1\server
python manage.py migrate
python manage.py seed_demo
python manage.py runserver 0.0.0.0:8000
```

再启动应用（终端 2、3）：

```powershell
cd D:\deepseek\gzq1\WarehouseApp
npm install                  # 首次安装依赖 / один раз
npx react-native start       # Metro
npm run android              # 编译并在模拟器运行 / сборка и запуск
```

没有服务器时，界面会显示「连接错误 + 重试」——这是正常的。
Без сервера приложение показывает ошибку связи и кнопку «Повторить» — это ожидаемо.

## 接口地址 / Адрес API

**地址在运行时自动探测**，同一个 APK 在模拟器和 USB 真机上都能直接用：

| 场景 / Сценарий | 地址 / Значение | 需要做什么 |
|---|---|---|
| Android 模拟器 | `http://10.0.2.2:8000/api` | 只启动 Django（`runserver 0.0.0.0:8000`） |
| USB 真机 | `http://localhost:8000/api` | 启动 Django + `adb reverse tcp:8000 tcp:8000` |
| 同一 WiFi 真机 | `http://[LAN_IP]:8000/api` | 改 `config.ts` 的 `API_HOSTS.lan` 并加入 `API_CANDIDATES`，重打包 |

启动时向 `API_CANDIDATES` 里的地址并发发一次 `GET /products/`，任何 HTTP 响应
（包括 401 未登录）都算「服务器在此」，结果缓存整个会话。逻辑在 `src/config.ts` 的
`resolveBaseUrl()`，基地址由 `src/api/warehouseApi.ts` 里的 `dynamicBaseQuery` 注入。

改地址或加局域网 IP 后需重打 release 包，开发模式下 Metro 里 Reload 即可。

### 打包与体积 / Сборка

`app/build.gradle` 里已开 **按 ABI 拆分 + 压 SO + 只留 ru/en 资源**，产物从 55 MB 降到 10–15 MB：

```powershell
cd android
.\gradlew.bat assembleRelease --no-daemon --max-workers=2 "-PreactNativeArchitectures=arm64-v8a,x86_64"
```

| 产物 | 大小 | 用途 |
|---|---|---|
| `app-universal-release.apk` | 14.7 MB | 真机 + 模拟器都能装（上交用这个） |
| `app-arm64-v8a-release.apk` | 10.2 MB | 只给真机 |
| `app-x86_64-release.apk` | 10.3 MB | 只给模拟器 |

打完复制到 `dist\`：`Sklad-1.0-release.apk`（universal）、`Sklad-1.0-arm64-only.apk`。
注意 `-PreactNativeArchitectures` 在 PowerShell 里必须用引号包住，否则逗号被当数组分隔符。

## 演示账号 / Аккаунты

| 登录名 / Логин | 密码 / Пароль | 角色 / Роль | 状态 / Статус |
|---|---|---|---|
| `ckadmin` | `123456` | 仓库管理员 / Кладовщик | 正常 / активен |
| `admin` | `123456` | 管理员 / Администратор | 正常 / активен |
| `sdadmin` | `123456` | 仓库管理员 / Кладовщик | 已锁定，禁止登录 / заблокирован |

## 界面（12 个）/ Экраны (12)

| № | 界面 / Экран | 文件 / Файл |
|---|---|---|
| 1 | 登录 / Вход | `src/screens/LoginScreen.tsx` |
| 2 | 仓库管理员主界面 / Главный экран кладовщика | `src/screens/HomeScreen.tsx` |
| 3 | 管理员主界面 / Главный экран администратора | `src/screens/HomeScreen.tsx` |
| 4 | 登记入库 / Регистрация прихода | `src/screens/ReceiptScreen.tsx` |
| 5 | 登记出库 / Регистрация расхода | `src/screens/IssueScreen.tsx` |
| 6 | 库存余量 / Остатки | `src/screens/StockScreen.tsx` |
| 7 | 库存变动 / Движение запасов | `src/screens/MovementsScreen.tsx` |
| 8 | 低库存预警 / Оповещения о низком запасе | `src/screens/AlertsScreen.tsx` |
| 9 | 商品管理 / Управление товарами | `src/screens/ProductsScreen.tsx` |
| 10 | 仓库管理 / Управление складами | `src/screens/WarehousesScreen.tsx` |
| 11 | 账号管理 / Управление учётными записями | `src/screens/UsersScreen.tsx` |
| 12 | 设置阈值 / Настройка порога | `src/screens/ThresholdScreen.tsx` |
| 附加 / доп. | 操作日志 / Журнал операций（复用第 7 屏） | `MovementsScreen` c `mode="journal"` |

## 架构 / Архитектура

- **界面**只负责展示和输入校验，不自己计算库存数字。
  **Экраны** только отображают данные и проверяют ввод; остатки не считают.
- **业务逻辑**（增减库存、库存不足返回 409、生成预警）在服务器端一个事务里完成。
  **Бизнес-логика** (увеличение/уменьшение остатка, 409 при нехватке, оповещения)
  выполняется на сервере в одной транзакции.
- **RTK Query** 缓存响应，操作后按 `Stock / Movement / Alert` 标签失效，列表自动刷新。
  **RTK Query** кеширует ответы и инвалидирует теги после операции — списки обновляются сами.
- **authSlice** 保存 token 和用户；退出时清空缓存（`resetApiState`）。
  **authSlice** хранит токен и пользователя; выход очищает кеш (`resetApiState`).

```
React Native (экраны)
      │  RTK Query: useGetStockQuery, useCreateMovementMutation …
      ▼
Redux store (auth + кеш RTK Query)
      │  HTTP/JSON, Authorization: Token …
      ▼
Django REST Framework (server/)  →  SQLite
```

## 项目结构 / Структура

```
App.tsx                      — Redux Provider + 路由 / провайдеры и маршрутизация
src/config.ts                — 服务器地址 / адрес API
src/api/warehouseApi.ts      — RTK Query：全部接口与 tag / все эндпоинты и теги
src/store/store.ts           — configureStore、类型化 hooks / store и хуки
src/store/authSlice.ts       — token 与用户 / токен и пользователь
src/store/toast.tsx          — 底部提示条 / всплывающие сообщения
src/nav/navigation.tsx       — 栈式导航与返回键 / стек экранов
src/components/ui.tsx        — 通用 UI 组件 / UI-kit
src/screens/*.tsx            — 12 个界面 / 12 экранов
server/                      — Django 项目（见 server/README.md） / Django-проект
```

## 已知限制 / Ограничения

- 无离线模式：没有服务器时显示错误和「重试」。
  Нет офлайн-режима: без сервера показывается ошибка и «Повторить».
- 未接入推送通知，预警仅在应用内展示。
  Push-уведомления не подключены — оповещения только внутри приложения.
- token 不持久化，重启应用需重新登录。
  Токен не сохраняется между запусками: после перезапуска нужен вход.
- release-APK разрешает HTTP (`usesCleartextTraffic`) только для учебной сборки;
  в продакшене нужен HTTPS.
  В release-сборке разрешён HTTP (`usesCleartextTraffic`) — только для учебного проекта,
  в продакшене нужен HTTPS.
