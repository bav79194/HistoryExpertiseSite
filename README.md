# Историко-культурная экспертиза ЧелГУ

Сайт на Django. Исходные материалы находятся в папке `ИКЭ_фото` и документе с информацией для сайта. Код приложения расположен в папке `курсовая бд`.

## Локальный запуск

Нужен Python 3.12 или новее.

```powershell
cd "курсовая бд"
py -3.12 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe manage.py migrate
.\venv\Scripts\python.exe manage.py loaddata site_content
.\venv\Scripts\python.exe manage.py createsuperuser
.\venv\Scripts\python.exe manage.py runserver
```

Сайт доступен по адресу http://127.0.0.1:8000/, панель управления — по адресу http://127.0.0.1:8000/admin/.

Выгрузка `site_content` содержит контент сайта и справочники. Пользователи, заявки и сессии в репозиторий не включены. Для обновления выгрузки используйте `manage.py dumpdata` с указанием моделей контента.

## Проверка

```powershell
.\venv\Scripts\python.exe manage.py test core --settings=config.test_settings
```

Для размещения в интернете необходимо настроить `DJANGO_SECRET_KEY`, отключить DEBUG, указать допустимые хосты и настроить защищённое окружение Django. Текущие настройки предназначены для локальной разработки.
