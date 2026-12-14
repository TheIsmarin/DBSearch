"""Клиент Nominatim API для получения координат стран."""

import time

import requests

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
USER_AGENT = "DBSearch/1.0"


class NominatimClient:
    """Обёртка над Nominatim API для геокодирования стран."""

    def __init__(self, delay: float = 1.0) -> None:
        """
        Инициализирует клиент.

        Args:
            delay: Пауза между запросами (сек) для соблюдения rate limit.
        """
        self.headers = {"User-Agent": USER_AGENT}
        self.delay = delay

    def get_country_bounding_box(self, country_name: str) -> dict | None:
        """
        Возвращает bounding box страны.

        Args:
            country_name: Название страны на английском.

        Returns:
            dict с ключами min_lat, max_lat, min_lon, max_lon или None.
        """
        params = {
            "q": country_name,
            "format": "json",
            "limit": 1,
            "addressdetails": 1,
        }
        response = requests.get(
            NOMINATIM_URL, params=params, headers=self.headers, timeout=30
        )
        response.raise_for_status()
        results = response.json()
        time.sleep(self.delay)

        if not results:
            return None

        bbox = results[0].get("boundingbox")
        if not bbox or len(bbox) < 4:
            return None

        return {
            "country": country_name,
            "min_lat": float(bbox[0]),
            "max_lat": float(bbox[1]),
            "min_lon": float(bbox[2]),
            "max_lon": float(bbox[3]),
        }
