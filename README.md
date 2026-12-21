# NovaOS-API2

**Автор:** [Nova Vanta / qqwertywin](https://github.com/qqwertywin)

Экспериментальная ОС на Python и `pygame` с песочницей уровня Ring 3, проверкой модулей через `ModuleVerifier` и спецификацией **App API 2.0**.

> **Примечание:** этот репозиторий относится к ветке OS 1.4 / Python + pygame (ранее в черновиках встречалось название `MiniOS`). Отдельная нативная ОС NovaOS на ASM / C++ / Rust разрабатывается независимо.

## Структура репозитория

| Файл или папка | Назначение |
|---|---|
| `nova_os.py` | Ядро ОС и среда выполнения с разрешением экрана `960 × 600`. |
| `api_conf.txt` | Спецификация и контракт **App API 2.0**. |
| `system.txt` | Системная документация и правила `ModuleVerifier`. |
| `test_app.txt` | Пример приложения и smoke-тест для Ring 3. |
| `tests/test_sandbox.py` | Тесты песочницы для запуска на десктопе или в headless-режиме. |

## Быстрый старт

### 1. Клонирование репозитория

```bash
git clone https://github.com/qqwertywin/NovaOS-API2.git
cd NovaOS-API2
```

### 2. Проверка синтаксиса ядра

```bash
python3 -m py_compile nova_os.py
```

### 3. Запуск тестов песочницы

На десктопе или в headless-режиме:

```bash
SDL_VIDEODRIVER=dummy python3 tests/test_sandbox.py
```

### 4. Запуск примера приложения

Чтобы проверить `test_app.txt` как приложение в песочнице:

```bash
mkdir -p apps
cp test_app.txt apps/test_app.py
python3 nova_os.py
```

## Релизы и экосистема

- **Актуальный релиз:** [`v1.4-api2`](https://github.com/qqwertywin/NovaOS-API2/releases/tag/v1.4-api2) — OS 1.4 с App API 2.0.
- **Связанные проекты:**
  - [NovaOS-Sandbox-API-Experiment](https://github.com/qqwertywin/NovaOS-Sandbox-API-Experiment)
  - [NVL2.0](https://github.com/qqwertywin/NVL2.0)

Разработано [qqwertywin](https://github.com/qqwertywin) в рамках экосистемы **Nova Vanta**. Репозиторий распространяется по лицензии NOVA VANTA LICENSE 2.0.
