"""
Конфигурация FitIt Bot
"""
import os
from dotenv import load_dotenv

load_dotenv()

# ───────────────────────── Telegram ─────────────────────────
BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")

# ───────────────────────── Backend URLs ─────────────────────
# Backend 1: Авторизация, профиль, дневник питания (Zeiron)
AUTH_BACKEND_URL = os.getenv("AUTH_BACKEND_URL", "http://localhost:8000")

# Backend 2: Упражнения, тренировки, диеты (Timur)
FITNESS_BACKEND_URL = os.getenv("FITNESS_BACKEND_URL", "http://localhost:8001")

# ───────────────────────── Константы ─────────────────────────
MAX_PHOTO_SIZE_MB = 10
ITEMS_PER_PAGE = 5
