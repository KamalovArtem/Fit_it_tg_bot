"""
FitIt Telegram Bot
Главный файл запуска
"""

import asyncio
import logging
import os
import certifi

os.environ["SSL_CERT_FILE"] = certifi.where()

# Полное логирование
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(),
    ]
)

# Убираем лишний шум от библиотек
logging.getLogger("aiogram").setLevel(logging.INFO)
logging.getLogger("aiohttp").setLevel(logging.DEBUG)

logger = logging.getLogger(__name__)

from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from aiogram.fsm.storage.memory import MemoryStorage

from config import BOT_TOKEN
from handlers import start, auth, profile, meals, workouts, exercises, diets, favorites, photo_food
from middlewares.auth_middleware import AuthMiddleware


async def main():
    logger.info(f"BOT_TOKEN: {BOT_TOKEN[:20]}...")

    from config import AUTH_BACKEND_URL, FITNESS_BACKEND_URL
    logger.info(f"AUTH_BACKEND_URL: {AUTH_BACKEND_URL}")
    logger.info(f"FITNESS_BACKEND_URL: {FITNESS_BACKEND_URL}")

    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher(storage=MemoryStorage())

    dp.message.middleware(AuthMiddleware())
    dp.callback_query.middleware(AuthMiddleware())

    dp.include_router(start.router)
    dp.include_router(auth.router)
    dp.include_router(profile.router)
    dp.include_router(meals.router)
    dp.include_router(photo_food.router)
    dp.include_router(workouts.router)
    dp.include_router(exercises.router)
    dp.include_router(diets.router)
    dp.include_router(favorites.router)

    logger.info("🚀 FitIt Bot запущен!")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
