# -*- coding: utf-8 -*-
"""
Все запросы к базе данных в одном месте, сгруппированные по сущностям.
Каждая функция сама открывает и закрывает соединение - это проще для
поддержки небольшим ботом на одном сервере.
"""

from datetime import datetime
from database.db import get_connection

# ==========================================================
# КАТЕГОРИИ И УСЛУГИ
# ==========================================================

async def get_categories():
    conn = await get_connection()
    try:
        cur = await conn.execute("SELECT * FROM categories ORDER BY sort_order, id")
        return await cur.fetchall()
    finally:
        await conn.close()


async def get_category(category_id: int):
    conn = await get_connection()
    try:
        cur = await conn.execute("SELECT * FROM categories WHERE id = ?", (category_id,))
        return await cur.fetchone()
    finally:
        await conn.close()


async def add_category(name: str) -> int:
    conn = await get_connection()
    try:
        cur = await conn.execute("INSERT INTO categories (name) VALUES (?)", (name,))
        await conn.commit()
        return cur.lastrowid
    finally:
        await conn.close()


async def delete_category(category_id: int):
    conn = await get_connection()
    try:
        await conn.execute("DELETE FROM categories WHERE id = ?", (category_id,))
        await conn.commit()
    finally:
        await conn.close()


async def get_services_by_category(category_id: int):
    conn = await get_connection()
    try:
        cur = await conn.execute(
            "SELECT * FROM services WHERE category_id = ? ORDER BY sort_order, id",
            (category_id,),
        )
        return await cur.fetchall()
    finally:
        await conn.close()


async def get_service(service_id: int):
    conn = await get_connection()
    try:
        cur = await conn.execute("SELECT * FROM services WHERE id = ?", (service_id,))
        return await cur.fetchone()
    finally:
        await conn.close()


async def get_all_services():
    conn = await get_connection()
    try:
        cur = await conn.execute("SELECT * FROM services ORDER BY category_id, sort_order, id")
        return await cur.fetchall()
    finally:
        await conn.close()


async def add_service(category_id: int, name: str, description: str, price: str) -> int:
    conn = await get_connection()
    try:
        cur = await conn.execute(
            "INSERT INTO services (category_id, name, description, price) VALUES (?, ?, ?, ?)",
            (category_id, name, description, price),
        )
        await conn.commit()
        return cur.lastrowid
    finally:
        await conn.close()


async def update_service_name(service_id: int, name: str):
    conn = await get_connection()
    try:
        await conn.execute("UPDATE services SET name = ? WHERE id = ?", (name, service_id))
        await conn.commit()
    finally:
        await conn.close()


async def update_service_price(service_id: int, price: str):
    conn = await get_connection()
    try:
        await conn.execute("UPDATE services SET price = ? WHERE id = ?", (price, service_id))
        await conn.commit()
    finally:
        await conn.close()


async def update_service_description(service_id: int, description: str):
    conn = await get_connection()
    try:
        await conn.execute(
            "UPDATE services SET description = ? WHERE id = ?", (description, service_id)
        )
        await conn.commit()
    finally:
        await conn.close()


async def delete_service(service_id: int):
    conn = await get_connection()
    try:
        await conn.execute("DELETE FROM services WHERE id = ?", (service_id,))
        await conn.commit()
    finally:
        await conn.close()


# ==========================================================
# ПОРТФОЛИО (Наши работы)
# ==========================================================

async def add_portfolio_item(photo_file_id: str, caption: str = ""):
    conn = await get_connection()
    try:
        cur = await conn.execute(
            "INSERT INTO portfolio (photo_file_id, caption) VALUES (?, ?)",
            (photo_file_id, caption),
        )
        await conn.commit()
        return cur.lastrowid
    finally:
        await conn.close()


async def get_portfolio():
    conn = await get_connection()
    try:
        cur = await conn.execute("SELECT * FROM portfolio ORDER BY id DESC")
        return await cur.fetchall()
    finally:
        await conn.close()


async def delete_portfolio_item(item_id: int):
    conn = await get_connection()
    try:
        await conn.execute("DELETE FROM portfolio WHERE id = ?", (item_id,))
        await conn.commit()
    finally:
        await conn.close()


# ==========================================================
# ОТЗЫВЫ
# ==========================================================

async def add_review(author_name: str, text: str, photo_file_id=None, is_approved: bool = False):
    conn = await get_connection()
    try:
        cur = await conn.execute(
            "INSERT INTO reviews (author_name, text, photo_file_id, is_approved) VALUES (?, ?, ?, ?)",
            (author_name, text, photo_file_id, int(is_approved)),
        )
        await conn.commit()
        return cur.lastrowid
    finally:
        await conn.close()


async def get_reviews(approved_only: bool = True):
    conn = await get_connection()
    try:
        if approved_only:
            cur = await conn.execute(
                "SELECT * FROM reviews WHERE is_approved = 1 ORDER BY id DESC"
            )
        else:
            cur = await conn.execute("SELECT * FROM reviews ORDER BY id DESC")
        return await cur.fetchall()
    finally:
        await conn.close()


async def get_pending_reviews():
    conn = await get_connection()
    try:
        cur = await conn.execute(
            "SELECT * FROM reviews WHERE is_approved = 0 ORDER BY id"
        )
        return await cur.fetchall()
    finally:
        await conn.close()


async def approve_review(review_id: int):
    conn = await get_connection()
    try:
        await conn.execute("UPDATE reviews SET is_approved = 1 WHERE id = ?", (review_id,))
        await conn.commit()
    finally:
        await conn.close()


async def delete_review(review_id: int):
    conn = await get_connection()
    try:
        await conn.execute("DELETE FROM reviews WHERE id = ?", (review_id,))
        await conn.commit()
    finally:
        await conn.close()


# ==========================================================
# АКЦИИ
# ==========================================================

async def add_promotion(title: str, text: str, photo_file_id=None):
    conn = await get_connection()
    try:
        cur = await conn.execute(
            "INSERT INTO promotions (title, text, photo_file_id) VALUES (?, ?, ?)",
            (title, text, photo_file_id),
        )
        await conn.commit()
        return cur.lastrowid
    finally:
        await conn.close()


async def get_promotions(active_only: bool = True):
    conn = await get_connection()
    try:
        if active_only:
            cur = await conn.execute(
                "SELECT * FROM promotions WHERE is_active = 1 ORDER BY id DESC"
            )
        else:
            cur = await conn.execute("SELECT * FROM promotions ORDER BY id DESC")
        return await cur.fetchall()
    finally:
        await conn.close()


async def toggle_promotion(promo_id: int):
    conn = await get_connection()
    try:
        cur = await conn.execute("SELECT is_active FROM promotions WHERE id = ?", (promo_id,))
        row = await cur.fetchone()
        if row:
            new_val = 0 if row["is_active"] else 1
            await conn.execute(
                "UPDATE promotions SET is_active = ? WHERE id = ?", (new_val, promo_id)
            )
            await conn.commit()
    finally:
        await conn.close()


async def delete_promotion(promo_id: int):
    conn = await get_connection()
    try:
        await conn.execute("DELETE FROM promotions WHERE id = ?", (promo_id,))
        await conn.commit()
    finally:
        await conn.close()


# ==========================================================
# FAQ
# ==========================================================

async def get_faq():
    conn = await get_connection()
    try:
        cur = await conn.execute("SELECT * FROM faq ORDER BY sort_order, id")
        return await cur.fetchall()
    finally:
        await conn.close()


async def add_faq(question: str, answer: str):
    conn = await get_connection()
    try:
        cur = await conn.execute(
            "INSERT INTO faq (question, answer) VALUES (?, ?)", (question, answer)
        )
        await conn.commit()
        return cur.lastrowid
    finally:
        await conn.close()


async def delete_faq(faq_id: int):
    conn = await get_connection()
    try:
        await conn.execute("DELETE FROM faq WHERE id = ?", (faq_id,))
        await conn.commit()
    finally:
        await conn.close()


# ==========================================================
# КЛИЕНТЫ
# ==========================================================

async def upsert_client(telegram_id: int, username: str, full_name: str):
    conn = await get_connection()
    try:
        now = datetime.now().isoformat(timespec="seconds")
        cur = await conn.execute(
            "SELECT id FROM clients WHERE telegram_id = ?", (telegram_id,)
        )
        row = await cur.fetchone()
        if row:
            await conn.execute(
                "UPDATE clients SET username = ?, full_name = ?, last_activity = ? WHERE telegram_id = ?",
                (username, full_name, now, telegram_id),
            )
        else:
            await conn.execute(
                "INSERT INTO clients (telegram_id, username, full_name, last_activity) VALUES (?, ?, ?, ?)",
                (telegram_id, username, full_name, now),
            )
        await conn.commit()
    finally:
        await conn.close()


async def set_client_phone(telegram_id: int, phone: str):
    conn = await get_connection()
    try:
        await conn.execute(
            "UPDATE clients SET phone = ? WHERE telegram_id = ?", (phone, telegram_id)
        )
        await conn.commit()
    finally:
        await conn.close()


async def get_all_clients():
    conn = await get_connection()
    try:
        cur = await conn.execute("SELECT * FROM clients ORDER BY id DESC")
        return await cur.fetchall()
    finally:
        await conn.close()


async def get_clients_count():
    conn = await get_connection()
    try:
        cur = await conn.execute("SELECT COUNT(*) as cnt FROM clients")
        row = await cur.fetchone()
        return row["cnt"] if row else 0
    finally:
        await conn.close()


async def get_all_client_ids():
    conn = await get_connection()
    try:
        cur = await conn.execute("SELECT telegram_id FROM clients")
        rows = await cur.fetchall()
        return [row["telegram_id"] for row in rows]
    finally:
        await conn.close()


# ==========================================================
# НАСТРОЙКИ САЛОНА (график, ссылка на запись и т.д.)
# ==========================================================

async def get_setting(key: str, default: str = "") -> str:
    conn = await get_connection()
    try:
        cur = await conn.execute("SELECT value FROM salon_settings WHERE key = ?", (key,))
        row = await cur.fetchone()
        return row["value"] if row and row["value"] is not None else default
    finally:
        await conn.close()


async def set_setting(key: str, value: str):
    conn = await get_connection()
    try:
        await conn.execute(
            "INSERT INTO salon_settings (key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, value),
        )
        await conn.commit()
    finally:
        await conn.close()
