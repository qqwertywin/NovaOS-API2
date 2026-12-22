# NovaOS-API2

Экспериментальная ОС на Python и `pygame` с песочницей уровня **Ring 3**, проверкой модулей через `ModuleVerifier` и спецификацией **App API 2.0**.

**Автор:** [Nova Vanta / qqwertywin](https://github.com/qqwertywin)  
**Репозиторий:** https://github.com/qqwertywin/NovaOS-API2

Ветка **OS 1.4 / Python + pygame** входит в экосистему Nova Vanta. Отдельная нативная NovaOS на ASM / C / C++ разрабатывается независимо.

## Структура

| Путь | Назначение |
|---|---|
| [`novaos.py`](novaos.py) | Ядро ОС и среда выполнения приложений. Логическое разрешение: `960 × 600`. |
| [`docs/api_conf.txt`](docs/api_conf.txt) | Контракт App API 2.0 и статус компонентов. |
| [`docs/system.txt`](docs/system.txt) | Архитектура системы, загрузка модулей, builtin-приложения и `boot.json`. |
| [`docs/version.txt`](docs/version.txt) | Версии, состав сборки, совместимость и журнал изменений. |
| [`examples/test_app.txt`](examples/test_app.txt) | Пример приложения и smoke-тест песочницы. |
| [`tests/test_sandbox.py`](tests/test_sandbox.py) | Автотесты песочницы в headless-режиме. |
| [`requirements.txt`](requirements.txt) | Python-зависимости: `pygame` и `numpy`. |
| [`LICENSE`](LICENSE) | Текст лицензии MIT. |

## Быстрый старт

### 1. Клонирование

```bash
git clone https://github.com/qqwertywin/NovaOS-API2.git
cd NovaOS-API2
```

### 2. Установка зависимостей

```bash
python3 -m pip install -r requirements.txt
```

Проверенная конфигурация использует `pygame 2.6.1`. При запрещённой глобальной установке используйте виртуальное окружение:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

### 3. Проверка синтаксиса

```bash
python3 -m py_compile novaos.py
```

Команда проверяет синтаксис ядра, но не гарантирует запуск ОС или работу всех модулей.

### 4. Тесты песочницы

Тесты работают без окна в headless-режиме:

```bash
SDL_VIDEODRIVER=dummy python3 tests/test_sandbox.py
```

Если ядро находится в другом месте:

```bash
NOVAOS_PATH=/путь/novaos.py SDL_VIDEODRIVER=dummy python3 tests/test_sandbox.py
```

Тесты используют временную папку и не изменяют существующие `fs.json` и `apps/`.

### 5. Запуск примера приложения

```bash
mkdir -p apps
cp examples/test_app.txt apps/test_app.py
python3 novaos.py
```

Для запуска самой ОС нужен экран; в headless-среде окно не откроется.

## App API 2.0

Приложение объявляет метаданные в `APP_INFO` и экспортирует функцию `register(api)`:

```python
APP_INFO = {
    "permissions": ["store", "notifications"],
    "api": (2, 0),
    "version": "1.0",
}


def register(api):
    held = api["held"]

    class Game(api["App"]):
        def start(self):
            self.p = api["Actor"](100, 100, 30, 40)

        def update(self, dt):
            dt = api["delta"](dt)
            self.p.move(
                left=held("left"),
                right=held("right"),
                dt=dt,
            )

        def draw(self, g):
            g.fill("#17251F")
            self.p.draw(g)

    return api["pack"]("Game", Game())
```

Полный контракт доступен в [`docs/api_conf.txt`](docs/api_conf.txt).

## Права приложений

| Право | Назначение |
|---|---|
| `notifications` | Системные уведомления. |
| `store` | Постоянное key-value хранилище приложения. |
| `filesystem.read` | Чтение файлов из `app_data/<app>/files/`. |
| `filesystem.write` | Запись, удаление и переименование файлов. |

При отсутствии права системный метод завершается ошибкой `E602`.

## Песочница

- `ModuleVerifier` проверяет AST до выполнения модуля.
- Небезопасные модули и вызовы блокируются до загрузки.
- Используется ограниченный набор builtins.
- Исключение в приложении переводит приложение в состояние `crashed` с кодом `E600`; ОС продолжает работать.
- Watchdog сообщает предупреждение `E603`, но не прерывает бесконечный цикл.
- Подпись модулей хранится в `apps/manifest.json` с SHA-256; модуль без действительной подписи или с изменённым содержимым не загружается с кодом `E606`.

Песочница выполняется в одном процессе Python и не является границей безопасности операционной системы. На iOS и в Pythonista отдельный процесс приложения не создаётся.

## Системные приложения

Через `AppRegistry.load_builtin()` загружаются:

`files`, `calc`, `editor`, `help`, `settings`, `terminal`, `logviewer`, `novastore`.

## Документация

- [`docs/api_conf.txt`](docs/api_conf.txt) — контракт App API 2.0.
- [`docs/system.txt`](docs/system.txt) — ядро и загрузка модулей.
- [`docs/version.txt`](docs/version.txt) — состав сборки и версии.

## Статус и лицензия

- **Версия App API:** `2.0`.
- **Версия OS:** `1.4`.
- **Актуальный релиз:** [`v1.4-api2`](https://github.com/qqwertywin/NovaOS-API2/releases/tag/v1.4-api2).
- **Лицензия:** [MIT](LICENSE).

Разработано [qqwertywin](https://github.com/qqwertywin) в рамках экосистемы **Nova Vanta**.
