"""Точка входа DBSearch: загрузка данных и демонстрация DBManager."""

import logging

import psycopg2

from api.nominatim_client import NominatimClient
from api.opensky_client import OpenSkyClient
from config import COUNTRIES, DB_CONFIG
from db.data_loader import load_aeroplanes, load_countries
from db.db_manager import DBManager

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)


def init_schema(conn) -> None:
    """Создаёт таблицы в БД из models/schema.sql."""
    with open("models/schema.sql", "r", encoding="utf-8") as f:
        sql = f.read()
    with conn.cursor() as cur:
        cur.execute(sql)
    conn.commit()


def main() -> None:
    """Точка входа: загрузка данных и демонстрация запросов DBSearch."""
    nominatim = NominatimClient(delay=1.0)
    opensky = OpenSkyClient()

    conn = psycopg2.connect(**DB_CONFIG)
    init_schema(conn)

    logger.info("=== Загрузка стран ===")
    country_ids = load_countries(conn, nominatim, COUNTRIES)

    logger.info("=== Загрузка самолётов ===")
    total = load_aeroplanes(conn, opensky, country_ids)
    logger.info("Всего загружено самолётов: %d", total)

    conn.close()

    manager = DBManager(DB_CONFIG)

    print("\n=== Страны и количество самолётов ===")
    for row in manager.get_countries_and_aeroplanes_count():
        print(row)

    print("\n=== Средняя скорость ===")
    print(manager.get_avg_speed())

    print("\n=== Самолёты выше средней скорости (топ-10) ===")
    for row in manager.get_aeroplanes_with_higher_speed()[:10]:
        print(row)

    print("\n=== Самолёты с 'ACA' в позывном ===")
    for row in manager.get_aeroplanes_with_keyword("ACA"):
        print(row)


if __name__ == "__main__":
    main()
