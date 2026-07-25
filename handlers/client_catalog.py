# -*- coding: utf-8 -*-
"""Прайс-лист и портфолио работ - клиентская часть."""

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery

from database import queries as db
from keyboards.client import (
    BTN_PRICE, BTN_PORTFOLIO,
    categories_kb, back_to_categories_kb, back_kb,
)
from utils.callbacks import CategoryCB, NavCB

router = Router(name="client_catalog")


async def _safe_delete(message: Message):
    try:
        await message.delete()
    except Exception:
        pass


# ==========================================================
# ПРАЙС-ЛИСТ
# ==========================================================

async def show_price_categories(message: Message):
    categories = await db.get_categories()
    if not categories:
        await message.answer(
            "Прайс-лист пока не заполнен. Он появится здесь совсем скоро!",
            reply_markup=back_kb("main_menu"),
        )
        return
    await message.answer(
        "💰 <b>Прайс-лист</b>\n\nВыберите категорию услуг:",
        reply_markup=categories_kb(categories),
    )


@router.message(F.text == BTN_PRICE)
async def price_list_entry(message: Message):
    await show_price_categories(message)


@router.callback_query(NavCB.filter(F.to == "price_list"))
async def cb_price_list(callback: CallbackQuery):
    await _safe_delete(callback.message)
    await show_price_categories(callback.message)
    await callback.answer()


@router.callback_query(CategoryCB.filter())
async def cb_category(callback: CallbackQuery, callback_data: CategoryCB):
    category = await db.get_category(callback_data.id)
    services = await db.get_services_by_category(callback_data.id)
    if not category:
        await callback.answer("Категория не найдена", show_alert=True)
        return
    if not services:
        text = f"📂 <b>{category['name']}</b>\n\nВ этой категории пока нет услуг."
    else:
        lines = [f"📂 <b>{category['name']}</b>\n"]
        for s in services:
            lines.append(f"▫️ <b>{s['name']}</b> — {s['price']}")
            if s["description"]:
                lines.append(f"   <i>{s['description']}</i>")
        text = "\n".join(lines)
    await _safe_delete(callback.message)
    await callback.message.answer(text, reply_markup=back_to_categories_kb())
    await callback.answer()


# ==========================================================
# НАШИ РАБОТЫ (портфолио)
# ==========================================================

async def show_portfolio(message: Message):
    items = await db.get_portfolio()
    if not items:
        await message.answer(
            "Фотографии работ скоро появятся здесь. Следите за обновлениями!",
            reply_markup=back_kb("main_menu"),
        )
        return
    await message.answer(f"📸 Работы наших мастеров ({len(items)} фото):")
    for item in items[:10]:
        caption = item["caption"] or ""
        await message.answer_photo(item["photo_file_id"], caption=caption)
    await message.answer("Это все фото в этом разделе 🙂", reply_markup=back_kb("main_menu"))


@router.message(F.text == BTN_PORTFOLIO)
async def portfolio_entry(message: Message):
    await show_portfolio(message)


@router.callback_query(NavCB.filter(F.to == "portfolio"))
async def cb_portfolio(callback: CallbackQuery):
    await _safe_delete(callback.message)
    await show_portfolio(callback.message)
    await callback.answer()
