# ASYL GYM

Адаптивный сайт ASYL GYM с серверной подстановкой тарифов. Интерфейс написан на HTML и CSS, сервер и логика каталога — на Python.

## Запуск

Установка зависимостей для разработки и тестов:

```powershell
python -m pip install -e ".[dev]"
python -m playwright install chromium
pre-commit install
```

Запуск отрефакторированной версии V2:

```powershell
python app.py
```

Откройте `http://127.0.0.1:8000`.

Исходный baseline V1 запускается отдельно:

```powershell
python v1/app.py
```

Он доступен на `http://127.0.0.1:8001`. V1 намеренно сохраняет проблемы исходного кода для сравнения.

## Структура V2

| Модуль | Назначение |
|---|---|
| `app.py` | Точка входа |
| `asylgym/models.py` | Неизменяемые модели тарифов через `dataclass` |
| `asylgym/repository.py` | Хранение каталога тарифов в памяти |
| `asylgym/service.py` | Нормализация и поиск тарифов; словарная диспетчеризация |
| `asylgym/presentation.py` | Безопасное HTML-форматирование данных каталога |
| `asylgym/server.py` | HTTP-маршрутизация и раздача статических файлов |
| `asylgym/application.py` | Сборка зависимостей приложения |
| `asylgym/site/` | HTML-шаблон и статические ресурсы, включаемые в пакет |

Каталог сделан только для чтения и хранится в памяти: сайту не нужны аккаунты, транзакции или база данных. Тарифы определены в одном месте — в репозитории.

## Проверки

```powershell
pytest
pytest --cov=asylgym --cov-report=term-missing
ruff check .
ruff format --check .
mypy
pylint --persistent=n --score=n app.py asylgym
radon cc -s -a app.py asylgym
```

`pytest` содержит модульные проверки моделей, тарифов и HTML, HTTP-проверки успешных и ошибочных ответов, а также 2 браузерных E2E-сценария на Playwright для настольного и мобильного экранов. `pytest-cov` формирует фактический отчёт покрытия. `mypy` проверяет аннотации приложения в строгом режиме. Эти команды следует запускать после установки `.[dev]` и Chromium для Playwright.

## Метрики рефакторинга

Показатели проверены 18 декабря 2026 года для `v1/app.py` и V2 (`app.py` и пакет `asylgym`). Ruff намеренно исключает каталог `v1`, поэтому baseline проверяется отдельной командой. Тесты дали 22 успешных результата. Процент покрытия пока не указан: `pytest-cov` добавлен в dev-зависимости, но в текущем окружении не установлен.

| Метрика | Было (v1) | Стало (v2) |
|---|---:|---:|
| Нарушения Ruff (E, F, I, UP, B, SIM, C90) | 8 | 0 |
| Предупреждения Pylint | 13 | 0 |
| Максимальная сложность Radon (класс/функция/метод) | 6 | 5 |
| Модули Python в приложении (без тестов) | 1 | 8 |
| Покрытие Pytest | — | не измерено |

Команды для повторного измерения baseline:

```powershell
ruff check v1/app.py
pylint --persistent=n --score=n v1/app.py
radon cc -s -a v1/app.py
```

## Quality Gate

Установите Git hook командой `pre-commit install`. Перед коммитом он запускает `ruff check`, `ruff format --check`, `mypy` и `pytest`. GitHub Actions выполняет те же проверки для Pull Request и push в `main`.
