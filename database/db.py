# -*- coding: utf-8 -*-
"""
Подключение к базе данных SQLite и создание таблиц.
"""

import aiosqlite
from config import DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    sort_order INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS services (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    description TEXT DEFAULT '',
    price TEXT NOT NULL,
    sort_order INTEGER DEFAULT 0,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS portfolio (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    photo_file_id TEXT NOT NULL,
    caption TEXT DEFAULT '',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    author_name TEXT DEFAULT 'Гость',
    text TEXT DEFAULT '',
    photo_file_id TEXT,
    is_approved INTEGER DEFAULT 0,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS promotions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    text TEXT DEFAULT '',
    photo_file_id TEXT,
    is_active INTEGER DEFAULT 1,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS faq (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    sort_order INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS clients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    telegram_id INTEGER UNIQUE NOT NULL,
    username TEXT,
    full_name TEXT,
    phone TEXT,
    notes TEXT DEFAULT '',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    last_activity TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS salon_settings (
    key TEXT PRIMARY KEY,
    value TEXT
);
"""

DEFAULT_SETTINGS = {
    "working_hours": "Ежедневно с 10:00 до 20:00, без выходных",
    "closed_dates_note": "",
    "booking_url": "https://tbookme.ru/box/90654",
    "city": "Обнинск",
    "address": "г. Обнинск, пр. Ленина, д. 207 (центральный вход магазина «Пятёрочка», далее по лестнице вниз)",
    "phone": "+7 980 510 22 88",
    "phone_link": "tel:+79805102288",
    "telegram_url": "https://t.me/rapynzel_obninsk",
    "vk_url": "https://vk.ru/rapuntsel_obninsk",
    "max_url": "https://max.ru/join/i9tVnfUZSQhGgmyRFTwyrDmah-zG3IHZwtF4NIHAhFY",
    "instagram_url": "https://www.instagram.com/rapunzel_obninsk",
}


async def get_connection():
    """Возвращает новое подключение к базе данных."""
    conn = await aiosqlite.connect(DB_PATH)
    await conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = aiosqlite.Row
    return conn


async def init_db():
    """Создаёт таблицы, если их ещё нет, и заполняет настройки по умолчанию."""
    async with aiosqlite.connect(DB_PATH) as conn:
        await conn.executescript(SCHEMA)
        for key, value in DEFAULT_SETTINGS.items():
            await conn.execute(
                "INSERT OR IGNORE INTO salon_settings (key, value) VALUES (?, ?)",
                (key, value),
            )
        await conn.commit()
