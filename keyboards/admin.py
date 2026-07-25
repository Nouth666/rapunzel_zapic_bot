# -*- coding: utf-8 -*-
"""Клавиатуры для админ-панели (работает полностью внутри Telegram)."""

from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from utils.callbacks import (
    AdminMenuCB,
    AdminCategoryCB,
    AdminServiceCB,
    AdminReviewCB,
    AdminPromoCB,
    AdminFaqCB,
    AdminScheduleCB,
    AdminContactsCB,
    AdminPortfolioCB,
    AdminBroadcastCB,
    ConfirmCB,
)


def admin_main_menu_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="💇 Услуги и категории", callback_data=AdminMenuCB(section="services"))
    builder.button(text="📸 Наши работы", callback_data=AdminMenuCB(section="portfolio"))
    builder.button(text="🗓 График и настройки", callback_data=AdminMenuCB(section="schedule"))
    builder.button(text="📞 Контакты", callback_data=AdminMenuCB(section="contacts"))
    builder.button(text="👥 База клиентов", callback_data=AdminMenuCB(section="clients"))
    builder.button(text="📢 Рассылки", callback_data=AdminMenuCB(section="mailing"))
    builder.button(text="⭐ Отзывы (модерация)", callback_data=AdminMenuCB(section="reviews"))
    builder.button(text="🎁 Акции", callback_data=AdminMenuCB(section="promotions"))
    builder.button(text="❓ FAQ", callback_data=AdminMenuCB(section="faq"))
    builder.adjust(2)
    return builder.as_markup()


def admin_back_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="⬅️ В админ-меню", callback_data=AdminMenuCB(section="main"))
    return builder.as_markup()


# ---------- Услуги и категории ----------

def admin_categories_kb(categories) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for c in categories:
        builder.button(text=f"📂 {c['name']}", callback_data=AdminCategoryCB(action="view", id=c["id"]))
    builder.button(text="➕ Новая категория", callback_data=AdminCategoryCB(action="add"))
    builder.button(text="⬅️ В админ-меню", callback_data=AdminMenuCB(section="main"))
    builder.adjust(1)
    return builder.as_markup()


def admin_category_card_kb(category_id: int, services) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for s in services:
        builder.button(text=f"• {s['name']} — {s['price']}", callback_data=AdminServiceCB(action="view", id=s["id"]))
    builder.button(text="➕ Добавить услугу", callback_data=AdminServiceCB(action="add", category_id=category_id))
    builder.button(text="🗑 Удалить категорию", callback_data=AdminCategoryCB(action="delete", id=category_id))
    builder.button(text="⬅️ К категориям", callback_data=AdminMenuCB(section="services"))
    builder.adjust(1)
    return builder.as_markup()


def admin_service_card_kb(service_id: int, category_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✏️ Название", callback_data=AdminServiceCB(action="edit_field", id=service_id, field="name"))
    builder.button(text="✏️ Цена", callback_data=AdminServiceCB(action="edit_field", id=service_id, field="price"))
    builder.button(text="✏️ Описание", callback_data=AdminServiceCB(action="edit_field", id=service_id, field="description"))
    builder.button(text="🗑 Удалить услугу", callback_data=AdminServiceCB(action="delete", id=service_id))
    builder.button(text="⬅️ К категории", callback_data=AdminCategoryCB(action="view", id=category_id))
    builder.adjust(2, 1, 1, 1)
    return builder.as_markup()


# ---------- Отзывы ----------

def admin_review_moderation_kb(review_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Опубликовать", callback_data=AdminReviewCB(action="approve", id=review_id))
    builder.button(text="🗑 Удалить", callback_data=AdminReviewCB(action="delete", id=review_id))
    builder.adjust(2)
    return builder.as_markup()


def admin_review_published_kb(review_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="🗑 Удалить", callback_data=AdminReviewCB(action="delete", id=review_id))
    return builder.as_markup()


# ---------- Акции ----------

def admin_promo_card_kb(promo_id: int, is_active: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    toggle_text = "🚫 Снять с публикации" if is_active else "✅ Опубликовать"
    builder.button(text=toggle_text, callback_data=AdminPromoCB(action="toggle", id=promo_id))
    builder.button(text="🗑 Удалить", callback_data=AdminPromoCB(action="delete", id=promo_id))
    return builder.as_markup()


def admin_promotions_add_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="➕ Новая акция", callback_data=AdminMenuCB(section="promotions_add"))
    builder.button(text="⬅️ В админ-меню", callback_data=AdminMenuCB(section="main"))
    builder.adjust(1)
    return builder.as_markup()


# ---------- FAQ ----------

def admin_faq_kb(items) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for item in items:
        builder.button(text=f"🗑 {item['question'][:40]}", callback_data=AdminFaqCB(action="delete", id=item["id"]))
    builder.button(text="➕ Добавить вопрос", callback_data=AdminMenuCB(section="faq_add"))
    builder.button(text="⬅️ В админ-меню", callback_data=AdminMenuCB(section="main"))
    builder.adjust(1)
    return builder.as_markup()


# ---------- График / настройки ----------

def admin_schedule_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="🕒 Часы работы салона", callback_data=AdminScheduleCB(action="working_hours"))
    builder.button(text="📌 Выходные / объявление", callback_data=AdminScheduleCB(action="closed_note"))
    builder.button(text="🔗 Ссылка на онлайн-запись", callback_data=AdminScheduleCB(action="booking_url"))
    builder.button(text="⬅️ В админ-меню", callback_data=AdminMenuCB(section="main"))
    builder.adjust(1)
    return builder.as_markup()


# ---------- Контакты ----------

def admin_contacts_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="🏙 Город", callback_data=AdminContactsCB(field="city"))
    builder.button(text="📍 Адрес", callback_data=AdminContactsCB(field="address"))
    builder.button(text="☎️ Телефон", callback_data=AdminContactsCB(field="phone"))
    builder.button(text="✈️ Telegram", callback_data=AdminContactsCB(field="telegram_url"))
    builder.button(text="🔵 ВКонтакте", callback_data=AdminContactsCB(field="vk_url"))
    builder.button(text="🟣 MAX", callback_data=AdminContactsCB(field="max_url"))
    builder.button(text="📷 Instagram", callback_data=AdminContactsCB(field="instagram_url"))
    builder.button(text="⬅️ В админ-меню", callback_data=AdminMenuCB(section="main"))
    builder.adjust(2, 2, 2, 1, 1)
    return builder.as_markup()


# ---------- Портфолио ----------

def admin_portfolio_kb(items) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for item in items[:15]:
        cap = (item["caption"] or "без подписи")[:30]
        builder.button(text=f"🗑 {cap}", callback_data=AdminPortfolioCB(action="delete", id=item["id"]))
    builder.button(text="➕ Добавить фото работы", callback_data=AdminPortfolioCB(action="add"))
    builder.button(text="⬅️ В админ-меню", callback_data=AdminMenuCB(section="main"))
    builder.adjust(1)
    return builder.as_markup()


# ---------- Рассылки ----------

def admin_broadcast_confirm_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Отправить всем", callback_data=AdminBroadcastCB(action="confirm"))
    builder.button(text="❌ Отменить", callback_data=AdminBroadcastCB(action="cancel"))
    builder.adjust(2)
    return builder.as_markup()


def confirm_delete_kb(action: str, item_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Да, удалить", callback_data=ConfirmCB(action=action, id=item_id))
    builder.button(text="❌ Отмена", callback_data=AdminMenuCB(section="main"))
    builder.adjust(2)
    return builder.as_markup()
