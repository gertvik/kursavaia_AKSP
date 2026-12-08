"""Настройки сервиса из переменных окружения."""
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./loans.db")
CATALOG_URL = os.getenv("CATALOG_URL", "http://catalog-service:8000")
INTERNAL_TOKEN = os.getenv("INTERNAL_TOKEN", "dev-internal-token")
