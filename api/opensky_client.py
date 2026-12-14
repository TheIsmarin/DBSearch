"""Клиент OpenSky Network API для получения данных о самолётах."""

import requests

OPENSKY_URL = "https://opensky-network.org/api/states/all"

STATE_VECTOR_COLUMNS = [
    "icao24",
    "callsign",
    "origin_country",
    "time_position",
    "last_contact",
    "longitude",
    "latitude",
    "baro_altitude",
    "on_ground",
    "velocity",
    "true_track",
    "vertical_rate",
    "sensors",
    "geo_altitude",
    "squawk",
    "spi",
    "position_source",
]


class OpenSkyClient:
    """Обёртка над OpenSky REST API."""

    def __init__(self, auth: tuple[str, str] | None = None) -> None:
        """
        Инициализирует клиент.

        Args:
            auth: Опциональная пара (login, password).
        """
        self.auth = auth

    def get_aeroplanes_in_bbox(
        self, min_lat: float, max_lat: float, min_lon: float, max_lon: float
    ) -> list[dict]:
        """
        Возвращает список воздушных судов в заданной области.

        Args:
            min_lat: Минимальная широта.
            max_lat: Максимальная широта.
            min_lon: Минимальная долгота.
            max_lon: Максимальная долгота.

        Returns:
            Список словарей с данными самолётов.
        """
        params = {
            "lamin": min_lat,
            "lamax": max_lat,
            "lomin": min_lon,
            "lomax": max_lon,
        }
        response = requests.get(OPENSKY_URL, params=params, auth=self.auth, timeout=60)
        response.raise_for_status()
        data = response.json()

        states = data.get("states") or []
        result = []
        for state in states:
            row = state[: len(STATE_VECTOR_COLUMNS)]
            result.append(dict(zip(STATE_VECTOR_COLUMNS, row)))
        return result
