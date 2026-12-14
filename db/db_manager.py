"""Класс DBManager для работы с данными DBSearch в PostgreSQL."""

import psycopg2


class DBManager:
    """Менеджер запросов к БД PostgreSQL."""

    def __init__(self, db_config: dict) -> None:
        """
        Инициализирует менеджер.

        Args:
            db_config: Параметры подключения psycopg2.
        """
        self.db_config = db_config

    def _get_connection(self):
        """Создаёт новое подключение к PostgreSQL."""
        return psycopg2.connect(**self.db_config)

    def get_countries_and_aeroplanes_count(self) -> list[tuple]:
        """
        Список всех стран и количества самолётов в их воздушном пространстве.

        Returns:
            [(country_name, aeroplanes_count), ...]
        """
        query = """
            SELECT c.name, COUNT(a.id)
            FROM countries c
            LEFT JOIN aeroplanes a ON a.country_id = c.id
            GROUP BY c.id, c.name
            ORDER BY COUNT(a.id) DESC, c.name
        """
        with self._get_connection() as conn, conn.cursor() as cur:
            cur.execute(query)
            return cur.fetchall()

    def get_all_aeroplanes(self) -> list[tuple]:
        """
        Все воздушные суда из БД.

        Returns:
            Список кортежей со всеми основными полями.
        """
        query = """
            SELECT icao24, callsign, origin_country, longitude, latitude,
                   baro_altitude, velocity, true_track, vertical_rate, on_ground
            FROM aeroplanes
            ORDER BY id
        """
        with self._get_connection() as conn, conn.cursor() as cur:
            cur.execute(query)
            return cur.fetchall()

    def get_avg_speed(self) -> float | None:
        """
        Средняя скорость по всем самолётам.

        Returns:
            Средняя скорость или None.
        """
        query = "SELECT AVG(velocity) FROM aeroplanes WHERE velocity IS NOT NULL"
        with self._get_connection() as conn, conn.cursor() as cur:
            cur.execute(query)
            row = cur.fetchone()
            return row[0] if row else None

    def get_aeroplanes_with_higher_speed(self) -> list[tuple]:
        """
        Самолёты со скоростью выше средней.

        Returns:
            Список кортежей (icao24, callsign, origin_country, velocity).
        """
        query = """
            SELECT icao24, callsign, origin_country, velocity
            FROM aeroplanes
            WHERE velocity > (
                SELECT AVG(velocity) FROM aeroplanes WHERE velocity IS NOT NULL
            )
            ORDER BY velocity DESC
        """
        with self._get_connection() as conn, conn.cursor() as cur:
            cur.execute(query)
            return cur.fetchall()

    def get_aeroplanes_with_keyword(self, keyword: str) -> list[tuple]:
        """
        Самолёты, в позывном которых содержится подстрока.

        Args:
            keyword: Искомая подстрока (например, 'ACA').

        Returns:
            Список кортежей (icao24, callsign, origin_country, velocity).
        """
        query = """
            SELECT icao24, callsign, origin_country, velocity
            FROM aeroplanes
            WHERE callsign ILIKE %s
            ORDER BY callsign
        """
        with self._get_connection() as conn, conn.cursor() as cur:
            cur.execute(query, (f"%{keyword}%",))
            return cur.fetchall()
