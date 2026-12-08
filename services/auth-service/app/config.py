"""Настройки сервиса из переменных окружения."""
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./auth.db")
JWT_SECRET = os.getenv("JWT_SECRET",
                       "dev-only-secret-change-me-in-production")
JWT_TTL_MIN = int(os.getenv("JWT_TTL_MIN", "60"))
LIBRARIAN_EMAIL = os.getenv("LIBRARIAN_EMAIL", "librarian@library.local")
LIBRARIAN_PASSWORD = os.getenv("LIBRARIAN_PASSWORD", "librarian123")
