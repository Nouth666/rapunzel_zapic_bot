# -*- coding: utf-8 -*-
"""Клавиатуры для клиентской части бота."""

from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

from utils.callbacks import CategoryCB, NavCB, FaqItemCB, ReviewAddCB

# ---------- Тексты кнопок главного меню (используются и как маршрутизация) ----------

BTN_BOOKING = "🗓 Онлайн-запись"
BTN_PRICE = "💰 Прайс-лист"
BTN_PORTFOLIO = "📸 Наши работы"
BTN_REVIEWS = "⭐ Отзывы"
BTN_FAQ = "❓ FAQ"
BTN_CONTACTS = "📞 Контакты"
BTN_PROMOTIONS = "🎁 Акции"
BTN_SOCIAL = "🌐 Наши соцсети"


def main_menu_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_BOOKING), KeyboardButton(text=BTN_PRICE)],
            [KeyboardButton(text=BTN_PORTFOLIO), KeyboardButton(text=BTN_REVIEWS)],
            [KeyboardButton(text=BTN_PROMOTIONS), KeyboardButton(text=BTN_FAQ)],
            [KeyboardButton(text=BTN_CONTACTS), KeyboardButton(text=BTN_SOCIAL)],
        ],
        resize_keyboard=True,
    )


def booking_inline_kb(booking_url: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="🗓 Записаться онлайн", url=booking_url)
    builder.button(text="📞 Позвонить в салон", callback_data=NavCB(to="contacts"))
    builder.adjust(1)
    return builder.as_markup()


def categories_kb(categories) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for cat in categories:
        builder.button(text=cat["name"], callback_data=CategoryCB(id=cat["id"]))
    builder.button(text="⬅️ В главное меню", callback_data=NavCB(to="main_menu"))
    builder.adjust(1)
    return builder.as_markup()


def back_to_categories_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="⬅️ К категориям", callback_data=NavCB(to="price_list"))
    builder.button(text="🏠 Главное меню", callback_data=NavCB(to="main_menu"))
    builder.adjust(1)
    return builder.as_markup()


def back_kb(to: str, text: str = "⬅️ Назад") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text=text, callback_data=NavCB(to=to))
    builder.button(text="🏠 Главное меню", callback_data=NavCB(to="main_menu"))
    builder.adjust(1)
    return builder.as_markup()


def faq_list_kb(items) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for item in items:
        builder.button(text=f"❔ {item['question']}", callback_data=FaqItemCB(id=item["id"]))
    builder.button(text="⬅️ В главное меню", callback_data=NavCB(to="main_menu"))
    builder.adjust(1)
    return builder.as_markup()


def reviews_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✍️ Оставить отзыв", callback_data=ReviewAddCB(action="start"))
    builder.button(text="⬅️ В главное меню", callback_data=NavCB(to="main_menu"))
    builder.adjust(1)
    return builder.as_markup()


def skip_photo_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="Пропустить фото", callback_data=ReviewAddCB(action="skip_photo"))
    builder.adjust(1)
    return builder.as_markup()


def contacts_kb(tg_url: str, vk_url: str, max_url: str, instagram_url: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✈️ Telegram", url=tg_url)
    builder.button(text="🔵 ВКонтакте", url=vk_url)
    builder.button(text="🟣 MAX", url=max_url)
    builder.button(text="📷 Instagram", url=instagram_url)
    builder.button(text="⬅️ В главное меню", callback_data=NavCB(to="main_menu"))
    builder.adjust(2, 2, 1)
    return builder.as_markup()


def social_kb(tg_url: str, vk_url: str, max_url: str, instagram_url: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✈️ Telegram-канал", url=tg_url)
    builder.button(text="🔵 ВКонтакте", url=vk_url)
    builder.button(text="🟣 MAX", url=max_url)
    builder.button(text="📷 Instagram", url=instagram_url)
    builder.button(text="⬅️ В главное меню", callback_data=NavCB(to="main_menu"))
    builder.adjust(1)
    return builder.as_markup()
