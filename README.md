# NovaOS (by Nova Vanta / qqwertywin)

Экспериментальная ОС на Python + `pygame` с песочницей уровня Ring 3 и **App API 2.0** (на базе ветки OS 1.4, ранее в черновиках встречалось имя `MiniOS`).

## Быстрый старт

1. Положи ядро в корень репозитория как `nova_os.py`.
2. Проверь структуру:
   - `README.md` — обзор и запуск
   - `api_conf.txt` — спецификация App API 2.0
   - `test_app.txt` — пример приложения / тест-кейс (для загрузки скопируй в `apps/test_app.py`)
   - `system.txt` — системная документация и правила `ModuleVerifier`
   - `nova_os.py` — ядро ОС (добавляется вручную)
3. Запуск тестов песочницы (на десктопе):
   ```bash
   SDL_VIDEODRIVER=dummy python3 tests/test_sandbox.py
   ```
