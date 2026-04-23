# Maritime Navigation

Веб-приложение на Django для управления морскими перевозками: суда, порты, маршруты, рейсы и грузы.

## Возможности

- отображение судов и портов на карте;
- создание маршрутов через порты и промежуточные точки;
- расчет расстояния маршрута и времени прибытия по скорости судна;
- назначение судов на маршруты;
- создание рейсов и привязка грузов к подходящим рейсам;
- фильтрация и просмотр грузов;
- REST API для геоданных;
- сценарий нагрузочного тестирования через Locust.

## Стек

- Python 3.9+
- Django 4.2
- Django REST Framework
- GeoDjango
- PostgreSQL + PostGIS
- Leaflet
- geopy
- Locust

## Структура

```text
mymap/
  manage.py
  mymap/       # настройки Django
  core/        # главная страница и справка
  markers/     # суда, порты, маршруты, GeoJSON/API
  voyages/     # рейсы
  cargo/       # грузы
templates/     # общие шаблоны, включая админку
```

## Переменные окружения

Перед запуском создайте локальный файл `.env` из примера:

```powershell
Copy-Item .env.example .env
```

Заполните значения под свою локальную базу:

| Переменная | Назначение |
| --- | --- |
| `DJANGO_SECRET_KEY` | секретный ключ Django |
| `DJANGO_DEBUG` | `True` для локальной разработки |
| `DJANGO_ALLOWED_HOSTS` | список хостов через запятую |
| `POSTGRES_DB` | имя базы данных |
| `POSTGRES_USER` | пользователь PostgreSQL |
| `POSTGRES_PASSWORD` | пароль PostgreSQL |
| `POSTGRES_HOST` | хост PostgreSQL |
| `POSTGRES_PORT` | порт PostgreSQL |

Файл `.env` содержит локальные настройки и не должен попадать в репозиторий.

## Локальный запуск

Создайте базу PostgreSQL и включите PostGIS:

```sql
CREATE DATABASE mymap;
\c mymap
CREATE EXTENSION postgis;
```

Установите зависимости и примените миграции:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r .\mymap\requirements.txt
cd .\mymap
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

После запуска:

- приложение: http://127.0.0.1:8000/
- карта/маршруты: http://127.0.0.1:8000/markers/ships/
- админка: http://127.0.0.1:8000/admin/

## Проверка

```powershell
cd .\mymap
python manage.py check
```

Нагрузочный сценарий:

```powershell
cd .\mymap
locust -f locustfile.py
```

## Подготовка репозитория

Если репозиторий еще не инициализирован:

```powershell
git init
git add .
git status
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/<username>/<repo-name>.git
git push -u origin main
```

Перед `git commit` проверьте, что в список файлов не попали:

- `.env`;
- `venv/`;
- `.idea/`;
- `db.sqlite3`;
- `__pycache__/`;
- локальные `.whl`-файлы;
- пароли, токены и персональные данные.

## Дальнейшее развитие

- добавить тестовые данные через fixtures или management command;
- покрыть тестами расчет маршрутов и подбор рейсов;
- вынести настройки окружений в отдельные конфигурации;
- добавить CI-проверки для линтинга и тестов;
- подготовить production-конфигурацию для запуска с PostGIS.
