# Зависимости проекта

## Среда

| Компонент | Версия | Назначение |
| --- | --- | --- |
| Python | 3.12+ | Запуск серверного приложения |
| SQLite | В составе Python | База данных по умолчанию |
| Django | 6.1 | Маршрутизация, шаблоны, ORM и панель администратора |
| Django REST Framework | 3.18.0 | REST API и проверка входных данных |
| djangorestframework-simplejwt | 5.5.1 | JWT-аутентификация API |
| asgiref | 3.12.1 | Поддержка ASGI и асинхронных интерфейсов Django |
| sqlparse | 0.6.0 | Разбор SQL |
| PyJWT | 2.13.0 | Работа с JWT-токенами |
| tzdata | 2026.3 | База часовых поясов для Windows |

Версии Python-пакетов для локального запуска закреплены в `requirements.txt`. Пакеты asgiref, sqlparse, PyJWT и tzdata используются как транзитивные зависимости.

## Установка

Из папки `курсовая бд` в PowerShell

```powershell
py -3.12 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe manage.py migrate
.\venv\Scripts\python.exe manage.py loaddata site_content
.\venv\Scripts\python.exe manage.py runserver
```

Для проверки приложения

```powershell
.\venv\Scripts\python.exe manage.py test core --settings=config.test_settings
```

## Дополнительные компоненты

Для подключения PostgreSQL установите `psycopg[binary]==3.3.4` и задайте переменные `DB_ENGINE=postgresql`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST` и `DB_PORT`. Без этих настроек используется SQLite.

Карты загружаются в браузере через внешний API Яндекс Карт 2.1. Для работы карт нужен доступ к сети. Интерфейс использует HTML, CSS и JavaScript без отдельного менеджера пакетов.
