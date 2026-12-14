"""Загрузка стран и самолётов в БД DBSearch."""

import logging

from api.nominatim_client import NominatimClient
from api.opensky_client import OpenSkyClient

logger = logging.getLogger(__name__)


def load_countries(
    conn, nominatim: NominatimClient, countries: list[str]
) -> dict[str, int]:
    """
    Загружает координаты стран в таблицу countries.

    Args:
        conn: Подключение psycopg2.
        nominatim: Клиент Nominatim.
        countries: Список названий стран.

    Returns:
        Маппинг {страна: id}.
    """
    country_ids: dict[str, int] = {}
    with conn.cursor() as cur:
        for country in countries:
            bbox = nominatim.get_country_bounding_box(country)
            if not bbox:
                logger.warning("Координаты не найдены: %s", country)
                continue
            cur.execute(
                """
                INSERT INTO countries (name, min_lat, max_lat, min_lon, max_lon)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (name) DO UPDATE SET
                    min_lat = EXCLUDED.min_lat,
                    max_lat = EXCLUDED.max_lat,
                    min_lon = EXCLUDED.min_lon,
                    max_lon = EXCLUDED.max_lon
                RETURNING id
                """,
                (
                    country,
                    bbox["min_lat"],
                    bbox["max_lat"],
                    bbox["min_lon"],
                    bbox["max_lon"],
                ),
            )
            country_ids[country] = cur.fetchone()[0]
            logger.info("Страна загружена: %s (id=%s)", country, country_ids[country])
    conn.commit()
    return country_ids


def load_aeroplanes(conn, opensky: OpenSkyClient, country_ids: dict[str, int]) -> int:
    """
    Загружает самолёты для каждой страны.

    Args:
        conn: Подключение psycopg2.
        opensky: Клиент OpenSky.
        country_ids: Маппинг {страна: id}.

    Returns:
        Количество добавленных записей.
    """
    total = 0
    with conn.cursor() as cur:
        for country_name, country_id in country_ids.items():
            cur.execute(
                "SELECT min_lat, max_lat, min_lon, max_lon FROM countries WHERE id = %s",
                (country_id,),
            )
            min_lat, max_lat, min_lon, max_lon = cur.fetchone()

            try:
                aeroplanes = opensky.get_aeroplanes_in_bbox(
                    min_lat, max_lat, min_lon, max_lon
                )
            except Exception as exc:
                logger.error("OpenSky ошибка для %s: %s", country_name, exc)
                continue

            for ap in aeroplanes:
                cur.execute(
                    """
                    INSERT INTO aeroplanes (
                        icao24, callsign, origin_country, longitude, latitude,
                        baro_altitude, velocity, true_track, vertical_rate,
                        on_ground, country_id
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        ap.get("icao24"),
                        (ap.get("callsign") or "").strip() or None,
                        ap.get("origin_country"),
                        ap.get("longitude"),
                        ap.get("latitude"),
                        ap.get("baro_altitude"),
                        ap.get("velocity"),
                        ap.get("true_track"),
                        ap.get("vertical_rate"),
                        ap.get("on_ground"),
                        country_id,
                    ),
                )
                total += 1
            logger.info("Самолёты для %s: %d", country_name, len(aeroplanes))
    conn.commit()
    return total
