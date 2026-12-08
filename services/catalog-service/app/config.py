"""Настройки сервиса из переменных окружения."""
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./catalog.db")
INTERNAL_TOKEN = os.getenv("INTERNAL_TOKEN", "dev-internal-token")
SEED_DEMO = os.getenv("SEED_DEMO", "1") == "1"
