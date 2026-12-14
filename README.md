# DBSearch

Сервис для сбора и анализа данных о воздушных судах, находящихся в воздухе,
с использованием открытых API Nominatim (OpenStreetMap) и OpenSky Network.

Проект получает географические координаты выбранных стран, запрашивает
находящиеся в их воздушном пространстве самолёты и сохраняет данные в
PostgreSQL. Поверх сохранённых данных реализован класс DBManager с набором
аналитических запросов.

## Стек

- Python 3.11+
- Poetry — управление зависимостями и виртуальным окружением
- PostgreSQL — хранение данных
- requests — HTTP-клиент для работы с API
- psycopg2-binary — драйвер PostgreSQL
- python-dotenv — загрузка переменных окружения из .env
- flake8 — линтер (dev-зависимость)

## Структура проекта

- api/nominatim_client.py — клиент Nominatim API (координаты стран)
- api/opensky_client.py — клиент OpenSky API (данные о самолётах)
- db/db_manager.py — класс DBManager (аналитические запросы)
- db/data_loader.py — загрузка стран и самолётов в БД
- models/schema.sql — SQL-схема таблиц
- config.py — конфигурация (DB_CONFIG, COUNTRIES)
- main.py — точка входа
- .env — локальные переменные окружения (не коммитится)
- .flake8 — конфигурация линтера
- .gitignore — исключения Git
- pyproject.toml — метаданные и зависимости Poetry
- poetry.lock — зафиксированные версии зависимостей
- README.md — документация проекта

## Установка

### 1. Требования

- Python 3.11 или выше
- PostgreSQL 14+ (запущенный локально или доступный по сети)
- Poetry

Установка Poetry (если ещё не установлен):

```bash
python3 -m pip install --user pipx
python3 -m pipx ensurepath
pipx install poetry
```

### 2. Клонировать репозиторий

```bash
git clone <your-repo-url>
cd DBSearch
```

### 3. Установить зависимости

```bash
poetry install
```

Poetry создаст виртуальное окружение и установит все зависимости из
pyproject.toml / poetry.lock.

### 4. Настроить переменные окружения

Создайте файл .env в корне проекта:

```dotenv
DB_HOST=localhost
DB_PORT=5432
DB_NAME=dbsearch
DB_USER=postgres
DB_PASSWORD=your_password
```

Файл .env добавлен в .gitignore и не должен попадать в репозиторий.

### 5. Создать базу данных

```bash
psql -U postgres -c "CREATE DATABASE dbsearch;"
```

## Запуск

```bash
poetry run python main.py
```

Программа:

1. Создаст таблицы countries и aeroplanes (из models/schema.sql).
2. Загрузит координаты 12 стран через Nominatim API.
3. Загрузит самолёты в воздушном пространстве каждой страны через OpenSky API.
4. Выведет результаты всех методов DBManager.

Nominatim ограничивает частоту запросов (1 запрос/сек) — в NominatimClient
предусмотрена пауза delay=1.0. Полная загрузка 12 стран занимает ~12–20 секунд.

## Класс DBManager

Класс DBManager (db/db_manager.py) подключается к PostgreSQL через psycopg2
и предоставляет методы для анализа данных.

Создание экземпляра:

```python
from config import DB_CONFIG
from db.db_manager import DBManager

manager = DBManager(DB_CONFIG)
```

### get_countries_and_aeroplanes_count()

Возвращает список всех стран и количество самолётов в их воздушном
пространстве.

```python
from config import DB_CONFIG
from db.db_manager import DBManager

manager = DBManager(DB_CONFIG)
result = manager.get_countries_and_aeroplanes_count()
# [('Germany', 120), ('France', 95), ('Italy', 60), ...]
```

SQL: LEFT JOIN стран с самолётами + GROUP BY.

### get_all_aeroplanes()

Возвращает список всех воздушных судов из БД.

```python
from config import DB_CONFIG
from db.db_manager import DBManager

manager = DBManager(DB_CONFIG)
result = manager.get_all_aeroplanes()
# [('abc123', 'DLH123', 'Germany', 10.0, 50.0, 10000.0, 250.0, ...), ...]
```

### get_avg_speed()

Возвращает среднюю скорость по всем самолётам.

```python
from config import DB_CONFIG
from db.db_manager import DBManager

manager = DBManager(DB_CONFIG)
avg = manager.get_avg_speed()
# 245.67
```

### get_aeroplanes_with_higher_speed()

Возвращает список самолётов, скорость которых выше средней.

```python
from config import DB_CONFIG
from db.db_manager import DBManager

manager = DBManager(DB_CONFIG)
result = manager.get_aeroplanes_with_higher_speed()
# [('def456', 'BAW789', 'United Kingdom', 320.0), ...]
```

### get_aeroplanes_with_keyword(keyword)

Возвращает список самолётов, в позывном которых содержится подстрока
keyword (поиск без учёта регистра).

```python
from config import DB_CONFIG
from db.db_manager import DBManager

manager = DBManager(DB_CONFIG)
result = manager.get_aeroplanes_with_keyword('ACA')
# [('abc789', 'ACA123', 'Canada', 260.0), ...]
```

## Схема базы данных

### Таблица countries

- id — SERIAL PRIMARY KEY — идентификатор страны
- name — VARCHAR(100) UNIQUE — название страны
- min_lat — DOUBLE PRECISION — минимальная широта bounding box
- max_lat — DOUBLE PRECISION — максимальная широта bounding box
- min_lon — DOUBLE PRECISION — минимальная долгота bounding box
- max_lon — DOUBLE PRECISION — максимальная долгота bounding box
- created_at — TIMESTAMP — время создания записи

### Таблица aeroplanes

- id — SERIAL PRIMARY KEY — идентификатор записи
- icao24 — VARCHAR(10) — ICAO24-адрес самолёта
- callsign — VARCHAR(20) — позывной
- origin_country — VARCHAR(100) — страна регистрации
- longitude — DOUBLE PRECISION — долгота
- latitude — DOUBLE PRECISION — широта
- baro_altitude — DOUBLE PRECISION — барометрическая высота
- velocity — DOUBLE PRECISION — скорость, м/с
- true_track — DOUBLE PRECISION — курс
- vertical_rate — DOUBLE PRECISION — вертикальная скорость
- on_ground — BOOLEAN — на земле
- country_id — INTEGER FOREIGN KEY — ссылка на countries.id
- fetched_at — TIMESTAMP — время загрузки

## Используемые API

- Nominatim — геокодирование стран:
  https://nominatim.org/release-docs/latest/api/Overview/
- OpenSky Network — данные о самолётах в воздухе:
  https://openskynetwork.github.io/opensky-api/rest.html

Публичный API OpenSky имеет ограничения по частоте запросов. Для стабильной
работы можно зарегистрироваться на https://opensky-network.org/ и передать
OpenSkyClient(auth=("login", "password")).

## Разработка

### Линтер

```bash
poetry run flake8 .
```

### Проверка импортов

```bash
poetry run python -c "from api.nominatim_client import NominatimClient; from api.opensky_client import OpenSkyClient; from db.db_manager import DBManager; from db.data_loader import load_countries, load_aeroplanes; from config import DB_CONFIG, COUNTRIES; print('imports OK')"
```

## Лицензия

Учебный проект. Свободное использование в образовательных целях.