"""Конфигурация проекта DBSearch."""

import os

from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5432"),
    "dbname": os.getenv("DB_NAME", "dbsearch"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", ""),
    "options": "-c client_encoding=UTF8",
}

COUNTRIES = [
    "Germany",
    "France",
    "United Kingdom",
    "Italy",
    "Spain",
    "Poland",
    "Netherlands",
    "Belgium",
    "Austria",
    "Switzerland",
    "Sweden",
    "Norway",
]
