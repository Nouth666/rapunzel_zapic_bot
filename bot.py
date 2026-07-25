# -*- coding: utf-8 -*-
"""
Точка входа в Telegram-бота салона красоты "Рапунцель".

Запуск:  python bot.py

При первом запуске бот сам:
1) создаёт файл базы данных rapunzel.db со всеми нужными таблицами;
2) заполняет её реальным прайс-листом и примерами FAQ/акций/отзывов - при следующих
   запусках демо-данные не перезаписываются, если база уже не пустая.
"""

import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand

import config
from database.db import init_db
from seed_data.seed import seed_demo_data

from handlers import client_start, client_catalog, client_content, menu_guard
from handlers.admin import admin_menu, admin_services, admin_content

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


async def set_bot_commands(bot: Bot):
    await bot.set_my_commands(
        [
            BotCommand(command="start", description="Главное меню"),
            BotCommand(command="admin", description="Админ-панель (только для владельца)"),
        ]
    )


async def main():
    if not config.BOT_TOKEN:
        logger.error(
            "Не найден BOT_TOKEN. Создайте файл .env на основе .env.example "
            "и укажите там токен бота, полученный у @BotFather."
        )
        sys.exit(1)

    if not config.ADMIN_IDS:
        logger.warning(
            "Список ADMIN_IDS пуст - никто не сможет зайти в админ-панель. "
            "Укажите свой Telegram ID в файле .env (переменная ADMIN_IDS)."
        )

    logger.info("Инициализация базы данных...")
    await init_db()
    await seed_demo_data()
    logger.info("База данных готова: %s", config.DB_PATH)

    bot = Bot(
        token=config.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=MemoryStorage())

    # Порядок регистрации важен: более специфичные роутеры - раньше.
    # menu_guard - самый первый: гарантирует, что кнопки главного меню
    # всегда срабатывают, даже если где-то осталось незавершённое действие.
    dp.include_router(menu_guard.router)
    dp.include_router(admin_menu.router)
    dp.include_router(admin_services.router)
    dp.include_router(admin_content.router)
    dp.include_router(client_start.router)
    dp.include_router(client_catalog.router)
    dp.include_router(client_content.router)

    await set_bot_commands(bot)

    logger.info("Бот салона «%s» запущен и готов принимать сообщения!", config.SALON_NAME)
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Бот остановлен.")
